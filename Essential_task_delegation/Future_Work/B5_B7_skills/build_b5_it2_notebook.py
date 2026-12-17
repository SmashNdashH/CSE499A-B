"""B5 with a dedicated translator (17-18 Dec, Abrar's "okay try this"): the 60 checked English reports of the ten-scene
run into Bangla with IndicTrans2 (AI4Bharat, English to 22 Indic languages, about 1B parameters), inside the second
version's harness: line by line, numbers, citation IDs and file names as placeholders, any piece that fails a check kept
in English. The rule is in README.md, "B5 with IndicTrans2", fixed before the run.

Why: the second version kept every number and ID right but left 12.5% of pieces in English, because our 7B loops or
echoes its instruction; a translation model with beam search shouldn't do either.

Model: ai4bharat/indictrans2-en-indic-1B (the published one; gated, auto-approved, needs the Hugging Face token's account
to have accepted it). If it can't be loaded, prajdabre/rotary-indictrans2-en-indic-1B (the authors' rotary-position
reproduction, same size and toolkit, not gated). The notebook records which one ran.
Placeholders are <ID1>, <ID2>, ...: the form IndicTransToolkit itself uses, so the model was built to carry them.

Builds a new notebook (no source notebook to copy): b5_bangla_it2/b5-bangla-indictrans2.ipynb, for acc2.
Local check of the harness with a fake translator: python build_b5_it2_notebook.py --selftest
"""
import ast
import glob
import json
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE.parents[1] / "Offline_RAG_KR2" / "results" / "t2_step8_ten" / "t2_step8_ten_internet_off"
OWNER = "abrar2222864642"                            # acc2: most GPU hours left this week, HF_TOKEN secret set

reports = {}
for f in sorted(glob.glob(str(RUNS / "run_*" / "reports" / "offline" / "*.txt"))):
    run = Path(f).parents[2].name
    reports.setdefault(run, {})[Path(f).name] = Path(f).read_text(encoding="utf-8")
assert len(reports) == 10 and all(len(v) == 6 for v in reports.values()), {k: len(v) for k, v in reports.items()}
assert '"""' not in json.dumps(reports, ensure_ascii=False)

SETUP = r'''# Setup: transformers 4.51.3 (IndicTrans2's model code predates transformers 5; the toolkit asks for >= 4.51) and the toolkit
import subprocess, sys, os, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "transformers==4.51.3", "indictranstoolkit==1.1.1", "sentencepiece"], check=True)
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
import glob
from pathlib import Path
for _tf in glob.glob("/kaggle/input/**/hf_write_token.txt", recursive=True):   # the private token dataset, as D3 reads it
    os.environ["HF_TOKEN"] = Path(_tf).read_text(encoding="utf-8").strip()
    break
if not os.environ.get("HF_TOKEN"):
    try:
        from kaggle_secrets import UserSecretsClient
        os.environ["HF_TOKEN"] = UserSecretsClient().get_secret("HF_TOKEN")
    except Exception as err:
        print(f"HF token: not available ({type(err).__name__}); the gated official model will be skipped")
print("HF token:", "found" if os.environ.get("HF_TOKEN") else "missing")
import transformers, torch
print("transformers", transformers.__version__, "| torch", torch.__version__, "| GPU", torch.cuda.get_device_name(0))
T0 = time.time()
WORK = "/kaggle/working/b5_it2"
os.makedirs(WORK, exist_ok=True)
'''

MODEL = r'''# The translator: the official IndicTrans2 1B, else the authors' rotary reproduction; a 2-sentence check first
import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
try:
    from IndicTransToolkit.processor import IndicProcessor
except ImportError:
    from IndicTransToolkit import IndicProcessor
ip = IndicProcessor(inference=True)
MODEL_ID = None
for mid, max_len in (("ai4bharat/indictrans2-en-indic-1B", 256), ("prajdabre/rotary-indictrans2-en-indic-1B", 1024)):
    try:
        tok = AutoTokenizer.from_pretrained(mid, trust_remote_code=True, token=os.environ.get("HF_TOKEN"))
        model = AutoModelForSeq2SeqLM.from_pretrained(mid, trust_remote_code=True, torch_dtype=torch.float16,
                                                      token=os.environ.get("HF_TOKEN")).to("cuda").eval()
        MODEL_ID, MAX_LEN = mid, max_len
        break
    except Exception as err:
        print(f"{mid}: not loaded ({type(err).__name__}: {str(err)[:300]})")
assert MODEL_ID, "neither IndicTrans2 model could be loaded"
print("translator:", MODEL_ID, "| max length", MAX_LEN)


def translate_batch(texts):
    """English texts -> [(Bangla, cut off?, output tokens)]; beam search 5, as the model card. The output may run to
    2.5 x the batch's longest input + 16 tokens (a flat 1,024 x 32 pieces x 5 beams ran out of memory on the first try);
    a batch that still runs out of memory is halved and retried."""
    try:
        batch = ip.preprocess_batch(texts, src_lang="eng_Latn", tgt_lang="ben_Beng")
        enc = tok(batch, padding="longest", truncation=True, max_length=MAX_LEN, return_tensors="pt").to("cuda")
        src_len = enc["attention_mask"].sum(dim=1).tolist()
        gen_max = min(MAX_LEN, int(2.5 * max(src_len)) + 16)
        with torch.inference_mode():
            out = model.generate(**enc, num_beams=5, num_return_sequences=1, max_new_tokens=gen_max)
    except torch.cuda.OutOfMemoryError:
        torch.cuda.empty_cache()
        if len(texts) == 1:
            return [(texts[0], True, 0)]              # counts as cut off: the piece stays English
        half = len(texts) // 2
        return translate_batch(texts[:half]) + translate_batch(texts[half:])
    out_len = (out != tok.pad_token_id).sum(dim=1).tolist()
    dec = tok.batch_decode(out, skip_special_tokens=True, clean_up_tokenization_spaces=True)
    bn = ip.postprocess_batch(dec, lang="ben_Beng")
    return [(b, s >= MAX_LEN or o >= gen_max, o) for b, s, o in zip(bn, src_len, out_len)]


for b, cut, n in translate_batch(["All counts are model estimates and must be checked on the ground.",
                                  "<ID1> of the buildings near (<ID2>, <ID3>) were destroyed <ID4>."]):
    print(f"check: {b} | cut off {cut} | {n} tokens")
print(f"model ready in {(time.time() - T0) / 60:.1f} min")
'''

RUN = r'''# --- B5 with IndicTrans2: line by line, <ID> placeholders for numbers, IDs and file names; a failing piece stays English ---
import collections, csv, json, re
EN_REPORTS = json.loads(r"""__REPORTS__""")    # {run folder: {report file: English text}}, the ten-scene run of 7 Dec

BN_TO_ASCII = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
CITE = re.compile(r"\[[^\]]+\]")
FILE = re.compile(r"[A-Za-z0-9_]+\.(?:png|jpg|txt)")
NUM = re.compile(r"\d+(?:[.,]\d+)*")
VALUE = re.compile("|".join(p.pattern for p in (CITE, FILE, NUM)))   # one pass, so a placeholder's digit is never masked
# a placeholder as the model may write it back: <ID1>, [ID 1], < id1 >, <আইডি১> ... (brackets required on both sides)
SLOT = re.compile(r"[<\[]\s*(?:ID|Id|id|আইডি|আই\s*\.?\s*ডি\s*\.?)\s*(\d+)\s*[>\]]")
PREFIX = re.compile(r"^\s*(?:#{1,6}\s+|[-*+]\s+|\d+[.)]\s+)?")       # a heading or list marker, kept out of the model
SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\[(*\"'])")
LONG_LINE = 60                                      # words; longer lines (prose paragraphs) go sentence by sentence
BATCH = 32


def mask(text):
    values = []
    def slot(m):
        values.append(m.group(0))
        return f"<ID{len(values)}>"
    return VALUE.sub(slot, text), values


def letters(text):
    return sum(1 for ch in SLOT.sub(" ", text) if ch.isalpha())


def bengali_ratio(text):
    t = SLOT.sub(" ", text)
    bn = sum(1 for ch in t if "ঀ" <= ch <= "৿" and ch.isalpha())
    en = sum(1 for ch in t if ("A" <= ch <= "Z") or ("a" <= ch <= "z"))
    return bn / (bn + en) if bn + en else 1.0


def check(masked_en, out, n_slots, cut):
    if cut:
        return "cut off"
    a = out.translate(BN_TO_ASCII)
    got = collections.Counter(int(x) for x in SLOT.findall(a))
    if got != collections.Counter(range(1, n_slots + 1)):
        return "placeholders " + ("lost" if sum(got.values()) < n_slots else "changed or repeated")
    if re.search(r"\d", SLOT.sub(" ", a)):
        return "new number"
    if letters(masked_en) >= 40 and bengali_ratio(a) < 0.5:
        return "not Bangla"
    return ""


def restore(out, values):
    return SLOT.sub(lambda m: values[int(m.group(1)) - 1], out.translate(BN_TO_ASCII))


units = []                                          # (run, report, paragraph, line, piece, prefix, English body)
for run, reps in EN_REPORTS.items():
    for rep, text in reps.items():
        for pi, para in enumerate(p for p in text.split("\n\n") if p.strip()):
            for li, line in enumerate(para.split("\n")):
                pieces = SENT.split(line) if len(line.split()) > LONG_LINE else [line]
                for si, piece in enumerate(pieces):
                    pre = PREFIX.match(piece).group(0)
                    units.append((run, rep, pi, li, si, pre, piece[len(pre):]))
todo = [u for u in units if letters(mask(u[6])[0]) > 0]
print(f"{len(units)} pieces, {len(todo)} to translate, in batches of {BATCH} (shortest first)")

T_RUN = time.time()
results = {}
order = sorted(todo, key=lambda u: len(u[6]))
for b in range(0, len(order), BATCH):
    chunk = order[b:b + BATCH]
    masked = [mask(u[6]) for u in chunk]
    for u, (m, values), (out, cut, n) in zip(chunk, masked, translate_batch([m for m, _ in masked])):
        why = check(m, out, len(values), cut)
        results[u] = (out, why, n, u[5] + (u[6] if why else restore(out, values)))
    if (b // BATCH) % 10 == 0 or b + BATCH >= len(order):
        kept = sum(1 for r in results.values() if r[1])
        print(f"{(time.time() - T_RUN) / 60:.1f} min  {len(results)}/{len(order)} pieces; kept in English so far {kept}")

rows, done = [], {}
for u in units:
    run, rep, pi, li, si, pre, en = u
    out, why, n, final = results.get(u, (en, "", 0, pre + en))
    done[(run, rep, pi, li, si)] = final
    rows.append({"run": run, "report": rep, "paragraph": pi, "line": li, "piece": si, "en_words": len(en.split()),
                 "translated": u in results, "kept_english": bool(why), "why": why, "tokens": n,
                 "english": pre + en, "model_output": out, "final": final})

OUT_DIR = f"{WORK}/bangla_reports_it2"
para_stats = []
for run, reps in EN_REPORTS.items():
    for rep, text in reps.items():
        out_paras = []
        for pi, para in enumerate(p for p in text.split("\n\n") if p.strip()):
            out_lines = []
            for li, line in enumerate(para.split("\n")):
                n_pieces = len(SENT.split(line)) if len(line.split()) > LONG_LINE else 1
                out_lines.append(" ".join(done[(run, rep, pi, li, si)] for si in range(n_pieces)))
            out_paras.append("\n".join(out_lines))
            mine = [r for r in rows if (r["run"], r["report"], r["paragraph"]) == (run, rep, pi) and r["translated"]]
            para_stats.append(not any(r["kept_english"] for r in mine))
        os.makedirs(f"{OUT_DIR}/{run}", exist_ok=True)
        with open(f"{OUT_DIR}/{run}/{rep}", "w", encoding="utf-8") as fh:
            fh.write("\n\n".join(out_paras) + "\n")

with open(f"{WORK}/b5_it2_units.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)


def numbers(text):
    return collections.Counter(NUM.findall(CITE.sub(" ", text.translate(BN_TO_ASCII))))


added = dropped = ids_missing = 0
for r in rows:
    added += sum((numbers(r["final"]) - numbers(r["english"])).values())
    dropped += sum((numbers(r["english"]) - numbers(r["final"])).values())
    ids_missing += len(set(CITE.findall(r["english"])) - set(CITE.findall(r["final"])))
tr = [r for r in rows if r["translated"]]
kept = [r for r in tr if r["kept_english"]]
summary = {
    "translator": MODEL_ID, "units": len(rows), "units_translated": len(tr), "minutes": round((time.time() - T_RUN) / 60, 1),
    "kept_in_english": len(kept), "kept_in_english_pct": round(100 * len(kept) / max(len(tr), 1), 2),
    "why_kept": dict(collections.Counter(r["why"] for r in kept)),
    "kept_by_report": dict(collections.Counter(r["report"] for r in kept)),
    "paragraphs": len(para_stats), "paragraphs_all_bangla": sum(para_stats),
    "paragraphs_all_bangla_pct": round(100 * sum(para_stats) / max(len(para_stats), 1), 1),
    "rule1_numbers_added": added, "rule3_ids_missing": ids_missing, "numbers_dropped": dropped,
    "output_tokens": sum(r["tokens"] for r in rows),
}
summary["passes"] = summary["kept_in_english_pct"] <= 5.0 and added == 0 and ids_missing == 0
with open(f"{WORK}/b5_it2_summary.json", "w", encoding="utf-8") as fh:
    json.dump(summary, fh, indent=2, ensure_ascii=False)
print(json.dumps(summary, indent=2, ensure_ascii=False))
print("\nkept in English, the first 15:")
for r in kept[:15]:
    print(r["run"], r["report"], r["paragraph"], r["line"], r["piece"], "|", r["why"], "|", str(r["model_output"])[:120])
print("\nthe first 8 translated pieces of Turkey's Expert report:")
for r in [r for r in tr if r["run"] == "run_turkey_earthquake4_post_327" and r["report"] == "Expert_team_report.txt"][:8]:
    print("EN:", r["english"][:160], "\nBN:", r["final"][:200], "\n")
'''.replace("__REPORTS__", json.dumps(reports, ensure_ascii=False).replace('"""', '\\"\\"\\"'))
for code in (SETUP, MODEL, RUN):
    ast.parse(code)


def selftest():
    """The run cell on the PC with a fake translator that turns letters into ক and keeps <IDk>, except on chosen pieces:
    a lost placeholder, one written back as [আইডি ১] (must be accepted), an added digit, a cut-off. Then a fake that hands
    the English back: every report must rebuild exactly."""
    import tempfile
    import time as _time
    state = {"n": 0, "slot_faults": 0, "identity": False}

    def fake(texts):
        res = []
        for t in texts:
            if state["identity"]:
                res.append((t, False, len(t)))
                continue
            bn = "".join("ক" if ch.isalpha() else ch for ch in t).replace("<কক", "<ID")   # keep the placeholders' "ID"
            kind = "ok"
            if "<ID1>" in bn and state["slot_faults"] < 4:      # placeholder faults on pieces that have one
                kind = ["drop", "bengali"][state["slot_faults"] % 2]
                state["slot_faults"] += 1
            elif state["n"] < 6:
                kind = ["digit", "cut", "ok"][state["n"] % 3]
                state["n"] += 1
            if kind == "drop" and "<ID1>" in bn:
                bn = bn.replace("<ID1>", "", 1)
            elif kind == "bengali":
                bn = bn.replace("<ID1>", "[আইডি ১]")
            elif kind == "digit":
                bn += " ৭"
            res.append((bn, kind == "cut", len(bn)))
        return res

    work = tempfile.mkdtemp(prefix="b5it2_")
    g = {"translate_batch": fake, "time": _time, "os": __import__("os"), "WORK": work, "MODEL_ID": "fake"}
    exec(compile(RUN, "run_cell", "exec"), g)
    s = g["summary"]
    assert s["rule1_numbers_added"] == 0 and s["rule3_ids_missing"] == 0 and s["numbers_dropped"] == 0, s
    whys = set(s["why_kept"])
    assert {"cut off", "new number"} <= whys and any(w.startswith("placeholders") for w in whys), whys
    bengali_ok = [r for r in g["rows"] if "[আইডি ১]" in str(r["model_output"]) and not r["kept_english"]]
    assert bengali_ok, "a placeholder written back as [আইডি ১] should be accepted"
    for r in g["rows"]:
        if r["translated"] and not r["kept_english"]:
            assert sorted(g["mask"](r["english"])[1]) == sorted(g["mask"](r["final"].replace("ক", "x"))[1]), r
    print(f"faults: {s['units']} pieces, {s['units_translated']} translated, kept in English {s['kept_in_english']} "
          f"{s['why_kept']}; [আইডি ১] accepted; rules 1 and 3 = 0, numbers dropped 0")
    state["identity"] = True
    work2 = tempfile.mkdtemp(prefix="b5it2_id_")
    g.update(WORK=work2)
    exec(compile(RUN, "run_cell", "exec"), g)
    import re
    norm = lambda t: re.sub(r"[ \t]+", " ", t).strip()
    n = 0
    for run, reps in reports.items():
        for rep, text in reps.items():
            got = open(f"{work2}/bangla_reports_it2/{run}/{rep}", encoding="utf-8").read()
            assert norm(got) == norm("\n\n".join(p for p in text.split("\n\n") if p.strip())), (run, rep)
            n += 1
    print(f"layout: all {n} reports rebuild exactly; selftest OK")


if "--selftest" in sys.argv:
    selftest()
    sys.exit()


def cell(kind, text):
    c = {"cell_type": kind, "metadata": {}, "source": text.splitlines(keepends=True)}
    if kind == "code":
        c.update(outputs=[], execution_count=None)
    return c


INTRO = """# Future Work B5 with a dedicated translator: the 60 reports into Bangla with IndicTrans2 (17-18 Dec)

**What:** the 60 checked English reports of the ten-scene run (6 reports for each of 10 held-out test pairs) into Bangla with **IndicTrans2** (AI4Bharat; English to 22 Indic languages; about 1B parameters; beam search 5), inside the second version's harness: line by line (a line over 60 words, sentence by sentence); numbers, citation IDs and file names as `<ID1>`, `<ID2>`, ... (the toolkit's own placeholder form) and put back after; a heading or list marker kept out of the model; a piece that is cut off, loses or changes a placeholder, adds a number, or isn't mostly Bangla stays in English.

**Why:** with our fine-tuned 7B as the translator, 12.5% of pieces stayed in English, because it loops or echoes its instruction.

**Model:** `ai4bharat/indictrans2-en-indic-1B` (published; gated, needs the token's account to have accepted it); if it can't be loaded, `prajdabre/rotary-indictrans2-en-indic-1B` (the authors' reproduction with rotary positions, same size and toolkit). The summary records which one ran. Downloaded once; the translation itself makes no network calls.

**Rule (fixed before the run; `Future_Work/B5_B7_skills/README.md`, "B5 with IndicTrans2"):** at most 5% of the translated pieces stay in English, and the final reports add 0 numbers and lose 0 citation IDs.
"""
nb = {"cells": [cell("markdown", INTRO), cell("code", SETUP), cell("code", MODEL), cell("code", RUN)],
      "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                   "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
out_dir = HERE / "b5_bangla_it2"
out_dir.mkdir(exist_ok=True)
(out_dir / "b5-bangla-indictrans2.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
meta = {"id": f"{OWNER}/b5-bangla-indictrans2", "title": "b5-bangla-indictrans2", "code_file": "b5-bangla-indictrans2.ipynb",
        "language": "python", "kernel_type": "notebook", "is_private": True, "enable_gpu": True, "enable_tpu": False,
        "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "keywords": [],
        "dataset_sources": [f"{OWNER}/l2-hf-write-token"],          # the HF token (secrets don't attach to API pushes)
        "kernel_sources": [], "competition_sources": [], "model_sources": []}
(out_dir / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print(f"wrote {out_dir}")
