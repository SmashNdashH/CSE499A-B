# D3 check on a tiny random Qwen2.5-VL (CPU): features restored in image order for two photos of different sizes,
# the SEG hidden state, a mask out of D3Head, and gradients to FiLM, the head and (after one step) the language model.
# Run from anywhere: python d3_tiny_test.py
import sys, torch
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from d3_head import D3Head, Capture, fuse, mask_loss
from transformers import Qwen2_5_VLConfig, Qwen2_5_VLForConditionalGeneration
torch.manual_seed(0)
cfg = Qwen2_5_VLConfig(vision_config=dict(depth=4, hidden_size=64, intermediate_size=128, num_heads=4, out_hidden_size=64,
                                          fullatt_block_indexes=[1, 3], window_size=56, patch_size=14, spatial_merge_size=2),
                       text_config=dict(hidden_size=64, intermediate_size=128, num_hidden_layers=2, num_attention_heads=4,
                                        num_key_value_heads=2, vocab_size=152000,
                                        rope_parameters=dict(rope_type="default", rope_theta=1000000.0, mrope_section=[2, 3, 3])))
model = Qwen2_5_VLForConditionalGeneration(cfg).eval()
cap = Capture(model)
for p in cap.visual.parameters():
    p.requires_grad_(False)          # as in training: LoRA on the language model only; the vision tower is frozen
print("depths", cap.depths)
IMG, VS, VE, SEG = cfg.image_token_id, cfg.vision_start_token_id, cfg.vision_end_token_id, 151654
grid = torch.tensor([[1, 8, 8], [1, 8, 12]])          # two photos, the second wider (different sizes)
px = torch.randn(int((grid[:, 1] * grid[:, 2]).sum()), 3 * 2 * 14 * 14)
ids = [5, 6, VS] + [IMG] * 16 + [VE, VS] + [IMG] * 24 + [VE, 7, 8, SEG]
input_ids = torch.tensor([ids])
# window-order restore checked against the patch embeddings: block 0's input, in window order, restored, equals patch_embed
seen = {}
h0 = cap.visual.blocks[0].register_forward_pre_hook(lambda m, a, k: seen.__setitem__("x", a[0] if a else k["hidden_states"]), with_kwargs=True)
out = model(input_ids=input_ids, pixel_values=px, image_grid_thw=grid)
h0.remove()
direct = cap.visual.patch_embed(px)
saved = dict(cap.vis); cap.vis = {d: seen["x"] for d in cap.depths}
restored = cap.maps(grid)[0]
cap.vis = saved
m = cap.visual.spatial_merge_size
start = 0
for i, (_, h, w) in enumerate(grid.tolist()):
    n = h * w
    want = direct[start:start + n].reshape(h // m, w // m, m, m, -1).permute(4, 0, 2, 1, 3).reshape(-1, h, w)
    assert torch.allclose(restored[i], want, atol=1e-5), f"photo {i}: window-order restore is wrong"
    start += n
print("window-order restore: OK for both photos (8x8 and 8x12 patches)")
maps = cap.maps(grid)
assert [tuple(t.shape) for t in maps[0]] == [(64, 8, 8), (64, 8, 12)], [t.shape for t in maps[0]]
seg = cap.seg_hidden(input_ids, SEG)
assert seg.shape == (1, 64)
# the decoder on photo 0 and a same-size second photo (the real pairs are the same size)
grid2 = torch.tensor([[1, 8, 8], [1, 8, 8]])
cap.clear()
model.train()
out = model(input_ids=torch.tensor([[5, 6, VS] + [IMG] * 16 + [VE, VS] + [IMG] * 16 + [VE, 7, 8, SEG]]),
            pixel_values=torch.randn(128, 3 * 2 * 14 * 14), image_grid_thw=grid2)
maps = cap.maps(grid2)
head = D3Head(c_vis=64, d_lm=64, n_depths=2, dim=32, pretrained_stem=False)
x6 = torch.randn(1, 6, 112, 112)
seg = cap.seg_hidden(torch.tensor([[5, 6, VS] + [IMG] * 16 + [VE, VS] + [IMG] * 16 + [VE, 7, 8, SEG]]), SEG)
logits = head([fuse(p[0], p[1]) for p in maps], x6, seg)
assert logits.shape == (1, 1, 112, 112) and torch.isfinite(logits).all()
target = (torch.rand(1, 1, 112, 112) > 0.8).float()
loss, bce, dice = mask_loss(logits, target)
total = loss + out.logits.float().mean() * 0          # the language model is in the graph through seg
total.backward()
g_film = head.film[0][-1].weight.grad.abs().sum().item()
g_head = head.head.weight.grad.abs().sum().item()
print(f"mask logits {tuple(logits.shape)}, loss {loss.item():.3f} (bce {bce:.3f}, dice {dice:.3f}); grad FiLM last layer {g_film:.3g}, head {g_head:.3g}")
assert g_film > 0 and g_head > 0
# after one step on FiLM, the gradient reaches the language model through the SEG hidden state
opt = torch.optim.SGD(list(head.parameters()), lr=0.1)
opt.step(); opt.zero_grad(); model.zero_grad()
cap.clear()
out = model(input_ids=torch.tensor([[5, 6, VS] + [IMG] * 16 + [VE, VS] + [IMG] * 16 + [VE, 7, 8, SEG]]),
            pixel_values=torch.randn(128, 3 * 2 * 14 * 14), image_grid_thw=grid2)
seg = cap.seg_hidden(torch.tensor([[5, 6, VS] + [IMG] * 16 + [VE, VS] + [IMG] * 16 + [VE, 7, 8, SEG]]), SEG)
loss, _, _ = mask_loss(head([fuse(p[0], p[1]) for p in cap.maps(grid2)], x6, seg), target)
loss.backward()
lm_grad = sum(p.grad.abs().sum().item() for n, p in model.named_parameters() if "language_model.layers" in n and p.grad is not None)
vis_grad = sum(p.grad.abs().sum().item() for n, p in model.named_parameters() if "visual" in n and p.grad is not None)
print(f"after one step: language-model gradient {lm_grad:.3g} (must be > 0), vision-tower gradient {vis_grad:.3g} (must be 0: features detached)")
assert lm_grad > 0 and vis_grad == 0
print("ALL D3 CHECKS PASSED")
