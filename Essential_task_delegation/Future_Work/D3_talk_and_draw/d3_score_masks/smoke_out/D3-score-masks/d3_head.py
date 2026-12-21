"""D3: the 3B's <SEG> token steers a damage-map decoder over the 3B's own vision features (LISA-style, Lai et al., CVPR 2024).

Shared by the training notebook (inlined into its script) and the evaluation notebook. No Kaggle paths here.
- The 3B reads the before- and after-photo and a request ("segment the destroyed buildings"); it answers with SEG_TOKEN,
  an existing Qwen2.5-VL grounding token (no new vocabulary, so no embedding to train).
- Forward hooks keep the vision tower's full-attention block outputs (blocks 7, 15, 23, 31 in the 3B) from the same forward
  pass; they are put back in image order (the tower keeps them in window order) and split per photo.
- D3Head is D2a's decoder (same layer names, so D2a's trained weights load) plus a FiLM scale-and-shift per depth computed
  from the last-layer hidden state at SEG_TOKEN (zero-initialised: at the start the request changes nothing) and a new
  1-channel head (the requested class only).
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision

SEG_TOKEN = "<|quad_start|>"
IN_MEAN = (0.485, 0.456, 0.406)      # R11's and D2's ImageNet normalisation for the detail branch
IN_STD = (0.229, 0.224, 0.225)


class ConvGN(nn.Sequential):
    def __init__(self, cin, cout, k=3):
        super().__init__(nn.Conv2d(cin, cout, k, padding=k // 2, bias=False), nn.GroupNorm(16, cout), nn.GELU())


class Residual(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.body = nn.Sequential(ConvGN(c, c), ConvGN(c, c))

    def forward(self, x):
        return x + self.body(x)


class D3Head(nn.Module):
    """D2a's decoder (reduce, refine, stem, layer1, up4, up2) + FiLM from the SEG hidden state + a 1-channel head."""

    def __init__(self, c_vis, d_lm, n_depths=4, dim=256, pretrained_stem=True):
        super().__init__()
        self.reduce = nn.ModuleList([ConvGN(3 * c_vis, dim, 1) for _ in range(n_depths)])
        self.refine = nn.ModuleList([Residual(dim) for _ in range(n_depths)])
        r18 = torchvision.models.resnet18(weights=torchvision.models.ResNet18_Weights.IMAGENET1K_V1 if pretrained_stem else None)
        conv = nn.Conv2d(6, 64, 7, 2, 3, bias=False)
        conv.weight.data = torch.cat([r18.conv1.weight.data] * 2, 1) / 2
        self.stem = nn.Sequential(conv, r18.bn1, r18.relu)
        self.layer1 = nn.Sequential(r18.maxpool, r18.layer1)
        self.up4 = ConvGN(dim + 64, 128)
        self.up2 = ConvGN(128 + 64, 64)
        self.film = nn.ModuleList([nn.Sequential(nn.Linear(d_lm, 512), nn.GELU(), nn.Linear(512, 2 * dim)) for _ in range(n_depths)])
        for f in self.film:
            nn.init.zeros_(f[-1].weight)
            nn.init.zeros_(f[-1].bias)
        self.head = nn.Conv2d(64, 1, 1)

    def load_d2a(self, state):
        """D2a's trained decoder; its 4-class head is left out. Returns the keys that stay at their initial values."""
        state = {k: v for k, v in state.items() if not k.startswith("head.")}
        res = self.load_state_dict(state, strict=False)
        assert not res.unexpected_keys, res.unexpected_keys
        assert all(k.startswith(("film.", "head.")) for k in res.missing_keys), res.missing_keys
        return res.missing_keys

    def forward(self, maps, x6, seg):
        """maps: per depth (1, 3*c_vis, h, w) as [before, after, |after - before|]; x6: (1, 6, H, W), channels 0-2 after,
        3-5 before, ImageNet-normalised; seg: (1, d_lm). Returns mask logits (1, 1, H, W).
        The whole head runs in fp32 with autocast off: in fp16 its 756 px convolutions overflowed under the loss scaler
        (the first smoke test, 17 Dec: grad_norm nan on every step), and 3 x 1280 channels summed in fp16 overflow (D2a)."""
        with torch.autocast(x6.device.type, enabled=False):
            x6, seg = x6.float(), seg.float()
            f = None
            for d in reversed(range(len(maps))):
                g = self.reduce[d](maps[d].float())
                gamma, beta = self.film[d](seg).chunk(2, -1)
                g = g * (1 + gamma[..., None, None]) + beta[..., None, None]
                f = self.refine[d](g if f is None else f + g)
            s2 = self.stem(x6)
            s4 = self.layer1(s2)
            f = self.up4(torch.cat([F.interpolate(f, size=s4.shape[-2:], mode="bilinear", align_corners=False), s4], 1))
            f = self.up2(torch.cat([F.interpolate(f, size=s2.shape[-2:], mode="bilinear", align_corners=False), s2], 1))
            return F.interpolate(self.head(f), size=x6.shape[-2:], mode="bilinear", align_corners=False)


def find_visual(model):
    towers = [m for n, m in model.named_modules() if n.endswith("visual") and hasattr(m, "blocks")]
    assert len(towers) == 1, f"{len(towers)} vision towers"
    return towers[0]


def find_lm_norm(model):
    norms = [m for n, m in model.named_modules() if n.endswith("language_model.norm")]
    assert len(norms) == 1, f"{len(norms)} language-model norms"
    return norms[0]


class Capture:
    """Forward hooks: the vision tower's full-attention block outputs and the language model's last hidden states."""

    def __init__(self, model):
        self.visual = find_visual(model)
        self.depths = tuple(int(i) for i in self.visual.fullatt_block_indexes)
        self.vis, self.lm = {}, None
        for d in self.depths:
            self.visual.blocks[d].register_forward_hook(
                lambda mod, inp, out, d=d: self.vis.__setitem__(d, (out if torch.is_tensor(out) else out[0]).detach()))
        find_lm_norm(model).register_forward_hook(lambda mod, inp, out: setattr(self, "lm", out))

    def clear(self):
        self.vis, self.lm = {}, None

    def window_index(self, grid):
        v = self.visual
        try:
            from transformers.vision_utils import get_vision_window_index
            return get_vision_window_index(grid, spatial_merge_size=v.spatial_merge_size, window_size=v.window_size,
                                           patch_size=v.patch_size)[0]
        except ImportError:
            return v.get_window_index(grid)[0]

    def maps(self, grid_thw):
        """Per depth, a list over photos of (C, h, w) feature maps in image order (grid_thw: (n_photos, 3), t = 1)."""
        m = self.visual.spatial_merge_size
        rev = torch.argsort(self.window_index(grid_thw)).to(next(iter(self.vis.values())).device)
        out = []
        for d in self.depths:
            t = self.vis[d]
            t = t.reshape(-1, m * m, t.shape[-1])[rev]                  # merge units, in image order, photos one after another
            per, start = [], 0
            for _, h, w in grid_thw.tolist():
                units = (h // m) * (w // m)
                u = t[start:start + units].reshape(h // m, w // m, m, m, -1).permute(4, 0, 2, 1, 3).reshape(-1, h, w)
                per.append(u)
                start += units
            assert start == t.shape[0], (start, t.shape)
            out.append(per)
        return out

    def seg_hidden(self, input_ids, seg_id):
        """The last hidden state at the last SEG token of row 0 (one example per micro-batch)."""
        pos = (input_ids[0] == seg_id).nonzero()
        assert len(pos), "no SEG token in a segmentation example"
        return self.lm[0, pos[-1, 0]][None]


def fuse(before, after):
    """D2's fusion: [before, after, |after - before|] along channels, batch of one."""
    return torch.cat([before, after, (after - before).abs()], 0)[None]


def x6_of(before_img, after_img, size):
    """The detail branch's input from the two PIL photos at the size the 3B saw them: after first (R11's order)."""
    import numpy as np
    mean = torch.tensor(IN_MEAN).view(3, 1, 1)
    std = torch.tensor(IN_STD).view(3, 1, 1)
    t = [(torch.from_numpy(np.asarray(im.convert("RGB").resize(size[::-1]), dtype=np.float32)).permute(2, 0, 1) / 255 - mean) / std
         for im in (after_img, before_img)]
    return torch.cat(t, 0)[None]


def mask_loss(logits, target, w_bce=2.0, w_dice=0.5):
    """LISA's mask loss: 2 x binary cross-entropy + 0.5 x Dice, in fp32."""
    logits, target = logits.float(), target.float()
    bce = F.binary_cross_entropy_with_logits(logits, target)
    p = torch.sigmoid(logits)
    dice = 1 - (2 * (p * target).sum() + 1) / (p.sum() + target.sum() + 1)
    return w_bce * bce + w_dice * dice, float(bce.detach()), float(dice.detach())
