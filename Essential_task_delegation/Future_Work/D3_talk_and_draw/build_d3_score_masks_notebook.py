"""Builds d3_score_masks/d3-score-masks.ipynb: D3's rules 2 and 3, from the drawn masks (README.md, "Build"; the rule
was fixed 17 Dec, before training).

A copy of D3's training notebook for acc2 (d3_train_abrar2222864642/, built by build_d3_notebook.py, untouched) with an
evaluation switch: the training script builds everything as it trained (the 4-bit 3B, step 2b's fp32 fix, the chat
template, the image size, the hooks on the vision tower, the head), loads D3's final adapter and head instead of the
starting points, and, before the trainer would start, draws a mask for each scoring item, split across the two T4s:
- rule 2: the benchmark's 2,002 fair building-counting questions (largest option 20 or less, optical; picked exactly as
  Champion_Task/l2-step4d-counts-without-options.ipynb picks them, same IDs), each turned into a drawing request for the
  class it asks about, with one fixed wording per class (the most common of training's five). The count is the number
  of 8-connected parts of the drawn mask; scored as there: snapped to the nearest option, against the blind rule
  (exact McNemar, p < 0.05). per_question.csv carries the same columns, so B3's comparison script reads it.
- rule 3: the building-mask drawing requests of the held-out scenes (the 1-in-20 rule the 3B's and D3's training
  excluded), with their own wording: gIoU (mean of per-request IoU) and cIoU (summed intersection over summed union).
Usage: python build_d3_score_masks_notebook.py [--full]   (default: SMOKE_TEST = True, 24 items)
"""
import ast
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FULL = "--full" in sys.argv
SRC = HERE / "d3_train_abrar2222864642"
OUT = HERE / "d3_score_masks"
OWNER = "abrar2222864642"
nb = json.loads((SRC / "d3-train-talk-draw.ipynb").read_text(encoding="utf-8"))
cells = nb["cells"]


def src(i):
    return "".join(cells[i]["source"])


def put(i, text):
    cells[i]["source"] = text.splitlines(keepends=True)
    if cells[i]["cell_type"] == "code":
        cells[i]["outputs"], cells[i]["execution_count"] = [], None


def swap(text, old, new):
    assert text.count(old) == 1, f"expected once: {old[:70]!r} ({text.count(old)})"
    return text.replace(old, new)


put(0, """# Future work D3 (score, rules 2 and 3): counting from the drawn mask, and how well the masks match (GPU T4 x2)

A copy of D3's training notebook (`Future_Work/D3_talk_and_draw/d3_train_abrar2222864642/`, untouched) with an evaluation switch, built by `build_d3_score_masks_notebook.py`. Everything is built as in training (the 4-bit 3B, step 2b's fp32 fix, the chat template, the image size, the hooks, the head); D3's final adapter and head (`d3-talk-draw/final`) are loaded, and a mask is drawn for each scoring item instead of training.

**Rule 2 (fixed 17 Dec, before training):** counting with no options, from the drawn mask (its 8-connected parts), beats the blind rule's 40.9% beyond chance (exact McNemar, p < 0.05) on the benchmark's 2,002 fair building-counting questions. Each question becomes a drawing request for the class it asks about (intact, damaged or destroyed), with one fixed wording per class, the most common of training's five.

**Rule 3:** referring segmentation, gIoU and cIoU, reported, on the building-mask requests of the held-out scenes (never trained on).

Outputs in `/kaggle/working/D3-score-masks/`: `per_question.csv` (counting, the columns B3's comparison reads), `segmentation.csv`, `d3_score_summary.json`.
""")

c = src(2)
smoke_line = next(l for l in c.splitlines() if l.startswith("SMOKE_TEST = "))
c = swap(c, smoke_line, f"SMOKE_TEST = {not FULL}             # D3 score: 24 items first, then all")
c = swap(c, 'WORK = Path("/kaggle/working/D3-talk-draw")', 'WORK = Path("/kaggle/working/D3-score-masks")')
c = swap(c, 'path_in_repo="d3-talk-draw/config.json"', 'path_in_repo="d3-score/config.json"')   # training's config stays
c = swap(c, 'allow_patterns=["c/final/*"], token=os.environ["HF_TOKEN"])) / "c" / "final")',
         'allow_patterns=["d3-talk-draw/final/*"], token=os.environ["HF_TOKEN"])) / "d3-talk-draw" / "final")   # D3 score: the trained adapter')
c = swap(c, 'CFG["d3_decoder_file"] = hf_hub_download(CFG["adapter_repo"], "d2a/D2a/final_model.pth", token=os.environ["HF_TOKEN"])\n',
         'CFG["d3_decoder_file"] = hf_hub_download(CFG["adapter_repo"], "d2a/D2a/final_model.pth", token=os.environ["HF_TOKEN"])\n'
         'CFG["d3_eval"] = True                    # D3 score: draw masks for the scoring items instead of training\n'
         'CFG["d3_head_file"] = str(Path(CFG["d3_lora_dir"]) / "d3_head.pt")\n'
         'assert Path(CFG["d3_head_file"]).exists(), "d3-talk-draw/final has no d3_head.pt: has D3 finished training?"\n')
put(2, c)

EVAL = r'''
# ── D3 score (19 Dec): rules 2 and 3 from drawn masks, instead of training; split across the processes ──
if CFG.get("d3_eval"):
    import ast as _ast
    import glob as _glob
    from scipy import ndimage as _ndi
    head = model.d3_head
    head.load_state_dict(torch.load(CFG["d3_head_file"], map_location=D3_DEVICE))
    head.eval()
    model.eval()
    PROMPTS = {"intact": "Segment the buildings that are unaffected by the disaster.",          # training's most common
               "damaged": "Classify and separate the partially affected buildings.",             # wording per class
               "destroyed": "Classify and separate the completely destroyed buildings."}

    def bdc_class(p):
        p = p.lower()
        if re.search(r"intact|undamaged|unharmed|survived|remain(?:ed)? (?:standing|intact)|no damage|not damaged", p):
            return "intact"
        if re.search(r"partial|moderate|incomplete|compromised|harmed|minor|major damage|some damage|slight", p):
            return "damaged"
        if re.search(r"destroy|demolish|collaps|obliterat|ruin|levell?ed|razed|devastat|total(?:ly)? (?:lost|wrecked)", p):
            return "destroyed"
        raise ValueError(f"no class in the question: {p!r}")

    def option_values(e):                 # as in l2-step4d
        o = e["options_list"]
        o = _ast.literal_eval(o) if isinstance(o, str) else o
        return [float(str(x).rstrip("%")) for x in o]

    def name_of(path):
        return Path(str(path).replace("\\", "/")).name

    def letters(text):
        t = str(text).upper().replace("THE ANSWER IS", "").replace("OPTION", "")
        return set(re.findall(r"[A-Z]", t))

    items = []
    for k, e in enumerate(res_entries):   # rule 3: the held-out scenes' building-mask requests, with their own wording
        if (e.get("post_image_type") or e.get("image_type") or "Optical") != "Optical" or not held_out(e):
            continue
        gt = str(e.get("ground_truth", "")).replace("\\", "/")
        if gt.split("/")[1] not in D3C["mask_folders"]:
            continue
        imgs, mpath = images_of(e), resolve_image_path(gt)
        if None in imgs or len(imgs) != 2 or mpath is None:
            continue
        items.append({"set": "res", "id": f"res_{k}", "images": imgs, "prompt": prompt_of(e).strip(), "mask": mpath,
                      "class": gt.split("/")[1]})
    bench = json.load(open(next(iter(_glob.glob("/kaggle/input/**/benchmark_release.json", recursive=True))), encoding="utf-8"))
    bench_index = {}
    for p in _glob.glob("/kaggle/input/**/test_images/**/*.png", recursive=True):
        bench_index.setdefault(Path(p).name, p)
    n_fair = 0
    for i, e in enumerate(x for x in bench if x.get("task") == "Building Damage Counting"):   # rule 2, ids as in step 4d
        if (e.get("post_image_type") or e.get("image_type") or "Optical") != "Optical":
            continue
        values = option_values(e)
        if max(values) > 20:
            continue
        q = e.get("prompts", "")
        q = q[0] if isinstance(q, list) else q
        right = sorted(letters(e["ground_truth_option"]))[0]
        cls = bdc_class(q)
        n_fair += 1
        items.append({"set": "count", "id": f"building_damage_counting_{i}", "question": q, "class": cls,
                      "images": [bench_index.get(name_of(e[kk])) for kk in ("pre_image_path", "post_image_path")],
                      "prompt": PROMPTS[cls], "mask": None, "values": values, "truth_letter": right,
                      "truth_value": values["ABCDE".index(right)]})
    assert n_fair == 2002, f"{n_fair} fair questions, expected step 4d's 2,002"
    log(f"D3 score: {sum(x['set'] == 'res' for x in items):,} held-out drawing requests, {n_fair:,} counting questions")
    if SMOKE:
        items = [x for x in items if x["set"] == "res"][:12] + [x for x in items if x["set"] == "count"][:12]
    mine = items[RANK::WORLD]
    rows_out, t_eval = [], time.time()
    # Each item is written and flushed as soon as it is scored, so a crash keeps the work done (20 Dec: the first full run
    # lost 27 min to one unreadable photo, with nothing saved).
    fh = open(WORK / f"d3_score_rank{RANK}.jsonl", "w", encoding="utf-8")
    def keep(row):
        rows_out.append(row)
        fh.write(json.dumps(row) + "\n")
        fh.flush()
    for n, x in enumerate(mine):
        row = {k: v for k, v in x.items() if k not in ("images", "mask")}
        if None in x["images"]:
            row["missing"] = True
            keep(row)
            continue
        try:
            b_img, a_img = [sized(Image.open(p).convert("RGB")) for p in x["images"]]
        except OSError as err:   # an unreadable photo (tuscaloosa_tornado_00000278_pre, 20 Dec): no answer, counted wrong,
            row.update(missing=True, unreadable=str(err)[:160])   # as B3's and B6's scoring counted it
            keep(row)
            continue
        size = (a_img.height, a_img.width)
        ex = {"marked": None, "prompt": x["prompt"]}
        messages = [{"role": "user", "content": content_of(ex, 2)},
                    {"role": "assistant", "content": [{"type": "text", "text": SEG_TOKEN}]}]
        text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)
        inputs = processor(text=[text], images=[b_img, a_img], padding=True, return_tensors="pt").to(D3_DEVICE)
        with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16, enabled=CUDA):
            CAPTURE.clear()
            model(**inputs)
            grid = inputs["image_grid_thw"]
            patch = CAPTURE.visual.patch_size
            H, W = int(grid[1, 1]) * patch, int(grid[1, 2]) * patch
            x6 = x6_of(b_img, a_img, size).to(D3_DEVICE)
            if x6.shape[-2:] != (H, W):
                x6 = F.interpolate(x6, size=(H, W), mode="bilinear", align_corners=False)
            maps = CAPTURE.maps(grid)
            seg = CAPTURE.seg_hidden(inputs["input_ids"], SEG_ID)
            logits = head([fuse(m[0], m[1]) for m in maps], x6, seg)
        pred = (logits[0, 0].float() > 0).cpu().numpy()
        lab, ncomp = _ndi.label(pred, structure=np.ones((3, 3)))
        parts = np.bincount(lab.ravel())[1:] if ncomp else np.zeros(0, int)
        row.update(pred_px=int(pred.sum()), number=int(ncomp), number_parts_50px=int((parts >= 50).sum()), H=H, W=W)
        if x["mask"] is not None:
            try:
                gt = np.asarray(Image.open(x["mask"]).convert("L").resize((W, H), Image.NEAREST)) > 0
                inter, union = int((pred & gt).sum()), int((pred | gt).sum())
                row.update(inter=inter, union=union, gt_px=int(gt.sum()), iou=(inter / union if union else 1.0))
            except OSError as err:   # an unreadable true mask: the request counts as missing for rule 3
                row.update(missing=True, unreadable=str(err)[:160])
        keep(row)
        if MAIN and n % 100 == 0:
            log(f"D3 score: {n:,}/{len(mine):,} on process 0, {(time.time() - t_eval) / 60:.1f} min")
    fh.close()
    print(f"[process {RANK}] D3 score: {len(rows_out):,} items in {(time.time() - t_eval) / 60:.1f} min, "
          f"{sum('unreadable' in r for r in rows_out)} unreadable", flush=True)
    raise SystemExit(0)

'''
c = src(3)
c = swap(c, "trainer = DistillTrainer(model=model,", EVAL + "trainer = DistillTrainer(model=model,")
put(3, c)

put(6, r'''# ── Cell 5 (D3 score): rules 2 and 3 from the two processes' files ──
import pandas as pd
from scipy.stats import binomtest

rows = [json.loads(l) for r in range(2) for l in open(WORK / f"d3_score_rank{r}.jsonl", encoding="utf-8")]
R = pd.DataFrame(rows)
res, cnt = R[R["set"] == "res"].copy(), R[R["set"] == "count"].copy()
seg = {"requests": len(res), "missing": int(res.get("missing", pd.Series(dtype=bool)).fillna(False).sum()),
       "gIoU": round(float(res["iou"].mean()), 4), "cIoU": round(float(res["inter"].sum() / res["union"].sum()), 4),
       "by_class": {c: {"n": int(len(g)), "gIoU": round(float(g["iou"].mean()), 4),
                        "cIoU": round(float(g["inter"].sum() / g["union"].sum()), 4)} for c, g in res.groupby("class")}}

def nearest_letter(values, n):            # as in step 4d (the first on a tie)
    return "ABCDE"[min(range(len(values)), key=lambda k: abs(values[k] - n))] if n == n else ""

def blind(vals):                          # step 4d's blind rule, which never looks at the photo
    s = sorted(vals)
    return s[2] if s[4] > 20 else s[1]

cnt["nearest_letter"] = [nearest_letter(v, n) for v, n in zip(cnt["values"], cnt["number"])]
cnt["nearest_right"] = cnt["nearest_letter"] == cnt["truth_letter"]
cnt["exact"] = cnt["number"] == cnt["truth_value"]
cnt["abs_error"] = (cnt["number"] - cnt["truth_value"]).abs()
cnt["blind_right"] = [blind(v) == t for v, t in zip(cnt["values"], cnt["truth_value"])]
only_d3 = int((cnt["nearest_right"] & ~cnt["blind_right"]).sum())
only_blind = int((~cnt["nearest_right"] & cnt["blind_right"]).sum())
p = float(binomtest(only_d3, only_d3 + only_blind, 0.5).pvalue) if only_d3 + only_blind else 1.0
pct = lambda s: round(100 * float(s.mean()), 2)
count = {"questions": len(cnt), "missing_counted_wrong": int(cnt.get("missing", pd.Series(dtype=bool)).fillna(False).astype(bool).sum()),
         "snapped_right_pct": pct(cnt["nearest_right"]), "blind_right_pct": pct(cnt["blind_right"]),
         "only_d3_right": only_d3, "only_blind_right": only_blind, "mcnemar_p": p,
         "passes": bool(cnt["nearest_right"].sum() > cnt["blind_right"].sum() and p < 0.05),
         "exact_pct": pct(cnt["exact"]), "mean_abs_error": round(float(cnt["abs_error"].mean()), 2),
         "by_class_snapped_pct": {c: pct(g["nearest_right"]) for c, g in cnt.groupby("class")},
         "with_parts_of_50px_or_more_snapped_pct": pct(pd.Series([nearest_letter(v, n) == t for v, n, t in
                                                                   zip(cnt["values"], cnt["number_parts_50px"], cnt["truth_letter"])]))}
summary = {"smoke_test": SMOKE_TEST, "rule2_counting_from_the_mask": count, "rule3_segmentation": seg}
cnt.to_csv(WORK / "per_question.csv", index=False)
res.to_csv(WORK / "segmentation.csv", index=False)
(WORK / "d3_score_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
print(json.dumps(summary, indent=1))
''')

for i, cell in enumerate(cells):
    if cell["cell_type"] == "code":
        body = "\n".join("" if ln.lstrip().startswith(("!", "%")) else ln for ln in src(i).splitlines())
        ast.parse(body)

OUT.mkdir(exist_ok=True)
(OUT / "d3-score-masks.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
meta = json.loads((SRC / "kernel-metadata.json").read_text(encoding="utf-8"))
meta.update(id=f"{OWNER}/d3-score-masks", title="d3-score-masks", code_file="d3-score-masks.ipynb")
if "redwannewaz/disasterm3-bench-mirror-v2" not in meta["dataset_sources"]:
    meta["dataset_sources"].append("redwannewaz/disasterm3-bench-mirror-v2")     # the benchmark's questions and photos
(OUT / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print(f"wrote {OUT} (SMOKE_TEST = {not FULL})")
