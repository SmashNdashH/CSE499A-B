"""B5, second version (17 Dec): the 60 checked English reports of the ten-scene run into Bangla again, now line by line,
with numbers, citation IDs and file names swapped for placeholders, no cut-offs, and any line that fails a check kept
in English. The rule is in README.md, "B5 second version", fixed before the run.

Why: in the full run, 107 of 430 paragraphs hit the output cap (12 tokens per English word + 200; Bangla needs about
8 per word, up to 16) and were cut off; that explains 200 of the 271 dropped numbers, 64 of the 85 lost IDs and 70 of
the 78 added ones. Of the 323 paragraphs that finished, 40 still had a problem.

Copies b5_bangla_translate/b5-bangla-translate-probe.ipynb (untouched), as the full run did, to b5_bangla_v2/, and
changes its first cell, its run cell and the server's parallel requests (8 -> 16; the KV cache holds 198k tokens).
Run: python build_b5_v2_notebook.py [--smoke]   (--smoke: Turkey's Expert report only)
Local check of the run cell with a fake model: python build_b5_v2_notebook.py --selftest
"""
import ast
import glob
import json
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
SMOKE = "--smoke" in sys.argv
RUNS = HERE.parents[1] / "Offline_RAG_KR2" / "results" / "t2_step8_ten" / "t2_step8_ten_internet_off"

reports = {}
for f in sorted(glob.glob(str(RUNS / "run_*" / "reports" / "offline" / "*.txt"))):
    run = Path(f).parents[2].name
    reports.setdefault(run, {})[Path(f).name] = Path(f).read_text(encoding="utf-8")
assert len(reports) == 10 and all(len(v) == 6 for v in reports.values()), {k: len(v) for k, v in reports.items()}

RUN = r'''# --- B5 second version: line by line, placeholders for numbers, IDs and file names; a failing line stays English ---
import collections, concurrent.futures as cf, csv, re
SMOKE_TEST = __SMOKE__
EN_REPORTS = json.loads(r"""__REPORTS__""")    # {run folder: {report file: English text}}, the ten-scene run of 7 Dec
sys.path.insert(0, DT_DIR)
import local_model

BN_TO_ASCII = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
CITE = re.compile(r"\[[^\]]+\]")
FILE = re.compile(r"[A-Za-z0-9_]+\.(?:png|jpg|txt)")
NUM = re.compile(r"\d+(?:[.,]\d+)*")
SLOT = re.compile(r"\{\s*(\d+)\s*\}")
SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\[(*\"'])")
LONG_LINE = 60                                      # words; longer lines (prose paragraphs) go sentence by sentence


VALUE = re.compile("|".join(p.pattern for p in (CITE, FILE, NUM)))   # one pass, so a placeholder's own digit is never masked


def mask(text):
    """Swap citation IDs, file names and numbers for {1}, {2}, ... in one pass; return the text and the values."""
    values = []
    def slot(m):
        values.append(m.group(0))
        return "{" + str(len(values)) + "}"
    return VALUE.sub(slot, text), values


def letters(text):
    return sum(1 for ch in SLOT.sub(" ", text) if ch.isalpha())


def bengali_ratio(text):
    t = SLOT.sub(" ", text)
    bn = sum(1 for ch in t if "ঀ" <= ch <= "৿" and ch.isalpha())
    en = sum(1 for ch in t if ("A" <= ch <= "Z") or ("a" <= ch <= "z"))
    return bn / (bn + en) if bn + en else 1.0


def check(masked_en, out, n_slots, finish):
    """Why a translation can't be used ("" if it can): cut off, a placeholder lost, changed or repeated,
    a number that isn't a placeholder, or not mostly Bangla."""
    if finish == "length":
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


TRANSLATE_SYSTEM = ("আপনি একজন বাংলা অনুবাদক। শুধুমাত্র বাংলা লিপিতে অনুবাদ লিখবেন, ইংরেজিতে নয়। "
                    "{1}, {2} এর মতো বন্ধনী-চিহ্নগুলো হুবহু একবার করে রাখবেন, বদলাবেন না।")
TRANSLATE_PROMPT = """নিচের ইংরেজি দুর্যোগ প্রতিবেদনের অংশটি শুধুমাত্র বাংলায় (বাংলা লিপিতে) অনুবাদ করুন। {1}, {2} এর মতো বন্ধনী-চিহ্নগুলো হুবহু একবার করে রাখুন; শিরোনামের # ও তালিকার - চিহ্ন যেমন আছে তেমন রাখুন। কিছু বাদ দেবেন না।

উদাহরণ:
ইংরেজি: {1}% of the buildings were destroyed near ({2}, {3}) {4}. All counts are model estimates.
বাংলা: ({2}, {3}) এলাকার কাছে {1}% ভবন ধ্বংস হয়েছে {4}। সব সংখ্যা মডেলের আনুমানিক হিসাব।

এখন নিচের অংশটি বাংলায় অনুবাদ করুন (শুধু বাংলা অনুবাদ লিখুন):
ইংরেজি: __TEXT__
বাংলা:"""

# units: every line of every paragraph; a line over LONG_LINE words is split into sentences
units = []                                          # (run, report, paragraph, line, piece, English text, joiner)
for run, reps in EN_REPORTS.items():
    if SMOKE_TEST and run != "run_turkey_earthquake4_post_327":
        continue
    for rep, text in reps.items():
        if SMOKE_TEST and rep != "Expert_team_report.txt":
            continue
        for pi, para in enumerate(p for p in text.split("\n\n") if p.strip()):
            for li, line in enumerate(para.split("\n")):
                pieces = SENT.split(line) if len(line.split()) > LONG_LINE else [line]
                for si, piece in enumerate(pieces):
                    units.append((run, rep, pi, li, si, piece))
print(f"{len(units)} units (lines, long lines by sentence){' [SMOKE TEST]' if SMOKE_TEST else ''}")


def translate(unit):
    run, rep, pi, li, si, en = unit
    masked, values = mask(en)
    if letters(masked) == 0:                        # nothing to translate (a rule, a bare number, a blank line)
        return unit, en, en, "", 0, 0.0, "stop"
    t = time.time()
    out, finish, tokens = "", "error", 0
    for attempt in range(2):
        try:
            r = local_model._openai_client().chat.completions.create(
                model=local_model.MODEL, temperature=local_model.TEMPERATURE, seed=local_model.SEED,
                max_tokens=32 * len(en.split()) + 64,          # about twice the longest Bangla seen (16 per word)
                messages=[{"role": "system", "content": TRANSLATE_SYSTEM},
                          {"role": "user", "content": TRANSLATE_PROMPT.replace("__TEXT__", masked)}])
            out, finish = (r.choices[0].message.content or "").strip(), r.choices[0].finish_reason
            tokens = r.usage.completion_tokens if r.usage else 0
            break
        except Exception as err:
            out, finish = f"[error: {type(err).__name__}]", "error"
            time.sleep(5)
    why = "error" if finish == "error" else check(masked, out, len(values), finish)
    final = en if why else restore(out, values)
    return unit, out, final, why, tokens, round(time.time() - t, 1), finish


T_RUN = time.time()
rows, done = [], {}
with cf.ThreadPoolExecutor(max_workers=16) as pool:
    for n, (unit, out, final, why, tokens, secs, finish) in enumerate(pool.map(translate, units), 1):
        run, rep, pi, li, si, en = unit
        done[unit[:5]] = final
        rows.append({"run": run, "report": rep, "paragraph": pi, "line": li, "piece": si, "en_words": len(en.split()),
                     "translated": letters(mask(en)[0]) > 0, "kept_english": bool(why), "why": why,
                     "tokens": tokens, "seconds": secs, "english": en, "model_output": out, "final": final})
        if n % 100 == 0 or n == len(units):
            k = [r for r in rows if r["translated"]]
            print(f"{minutes()}  {n}/{len(units)} units; kept in English so far {sum(r['kept_english'] for r in k)} of {len(k)}")

# the Bangla reports, rebuilt in the English layout
OUT_DIR = f"{WORK}/bangla_reports_v2"
para_stats = []
for run, reps in EN_REPORTS.items():
    for rep, text in reps.items():
        paras = [p for p in text.split("\n\n") if p.strip()]
        if (run, rep, 0, 0, 0) not in done:
            continue
        out_paras = []
        for pi, para in enumerate(paras):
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

with open(f"{WORK}/b5_v2_units.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

# the full run's three rules, on the final text: by construction rules 1 and 3 must be 0 (non-zero = a bug here)
def numbers(text):
    t = CITE.sub(" ", text.translate(BN_TO_ASCII))
    return collections.Counter(NUM.findall(t))
added = dropped = ids_missing = 0
for r in rows:
    added += sum((numbers(r["final"]) - numbers(r["english"])).values())
    dropped += sum((numbers(r["english"]) - numbers(r["final"])).values())
    ids_missing += len(set(CITE.findall(r["english"])) - set(CITE.findall(r["final"])))
tr = [r for r in rows if r["translated"]]
kept = [r for r in tr if r["kept_english"]]
summary = {
    "smoke_test": SMOKE_TEST, "units": len(rows), "units_translated": len(tr), "minutes": round((time.time() - T_RUN) / 60, 1),
    "kept_in_english": len(kept), "kept_in_english_pct": round(100 * len(kept) / max(len(tr), 1), 2),
    "why_kept": dict(collections.Counter(r["why"] for r in kept)),
    "kept_by_report": dict(collections.Counter(r["report"] for r in kept)),
    "paragraphs": len(para_stats), "paragraphs_all_bangla": sum(para_stats),
    "paragraphs_all_bangla_pct": round(100 * sum(para_stats) / max(len(para_stats), 1), 1),
    "rule1_numbers_added": added, "rule3_ids_missing": ids_missing, "numbers_dropped": dropped,
    "output_tokens": sum(r["tokens"] for r in rows),
}
summary["passes"] = summary["kept_in_english_pct"] <= 5.0 and added == 0 and ids_missing == 0
probe_summary = summary                              # the next cell prints it
RESULTS = summary                                    # the notebook's last cell (the probe's) records it
with open(f"{WORK}/b5_v2_summary.json", "w", encoding="utf-8") as fh:
    json.dump(summary, fh, indent=2, ensure_ascii=False)
print(json.dumps(summary, indent=2, ensure_ascii=False))
print(f"\nkept in English, the first 15:")
for r in kept[:15]:
    print(r["run"], r["report"], r["paragraph"], r["line"], r["piece"], "|", r["why"], "|", r["model_output"][:120].replace("\n", " "))
'''.replace("__SMOKE__", str(SMOKE)).replace("__REPORTS__", json.dumps(reports, ensure_ascii=False).replace('"""', '\\"\\"\\"'))
assert '"""' not in json.dumps(reports, ensure_ascii=False)
ast.parse(RUN)


def selftest():
    """Run the run cell on the PC against a fake model: it 'translates' each letter to a Bengali one and keeps every
    placeholder, except on chosen units, where it drops a placeholder, adds a digit, answers in English or is cut off.
    Checks the faults are caught and kept in English, the rest restored exactly, and rules 1 and 3 are 0."""
    import tempfile
    import time as _time
    faults, mode = {}, {"identity": False}

    class Resp:
        def __init__(self, text, finish):
            self.choices = [types.SimpleNamespace(message=types.SimpleNamespace(content=text), finish_reason=finish)]
            self.usage = types.SimpleNamespace(completion_tokens=len(text) // 2)

    def create(model, temperature, seed, max_tokens, messages):
        en = messages[1]["content"].split("ইংরেজি: ")[-1].rsplit("\nবাংলা:", 1)[0]
        if mode["identity"]:                        # hands the masked English back: every report must rebuild exactly
            return Resp(en, "stop")
        bn = "".join("ক" if ch.isalpha() else ch for ch in en)
        k = len(faults)
        kind = ["drop", "digit", "english", "cut", "bengali-digit-slot", "ok"][k % 6] if k < 12 else "ok"
        faults[en] = kind
        if kind == "drop" and "{1}" in bn:
            bn = bn.replace("{1}", "", 1)
        elif kind == "digit":
            bn += " 7"
        elif kind == "english" and len(en) > 60:
            bn = en
        elif kind == "bengali-digit-slot":
            bn = bn.replace("{1}", "{১}")
        return Resp(bn, "length" if kind == "cut" else "stop")

    client = types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=create)))
    sys.modules["local_model"] = types.SimpleNamespace(_openai_client=lambda: client, MODEL="m", TEMPERATURE=0.2, SEED=0)
    work = tempfile.mkdtemp(prefix="b5v2_")
    g = {"json": json, "sys": sys, "time": _time, "os": __import__("os"), "WORK": work, "DT_DIR": work,
         "minutes": lambda: f"{(_time.time() - g['T_RUN']) / 60:.1f} min"}
    exec(compile(RUN, "run_cell", "exec"), g)
    s = g["summary"]
    assert s["rule1_numbers_added"] == 0 and s["rule3_ids_missing"] == 0 and s["numbers_dropped"] == 0, s
    rows = g["rows"]
    for r in rows:
        if r["translated"] and not r["kept_english"]:
            # a used translation keeps every value of its English unit, exactly
            assert sorted(g["mask"](r["english"])[1]) == sorted(g["mask"](r["final"].replace("ক", "x"))[1]), r
    whys = set(r["why"] for r in rows if r["kept_english"])
    assert {"cut off", "new number"} <= whys and any(w.startswith("placeholders") for w in whys), whys
    print(f"faults: {s['units']} units, {s['units_translated']} translated, kept in English {s['kept_in_english']} "
          f"({s['why_kept']}); rules 1 and 3 = 0, numbers dropped 0")
    # layout: with the English handed back unchanged, every report rebuilds as the original (sentence gaps -> one space)
    mode["identity"] = True
    work2 = tempfile.mkdtemp(prefix="b5v2_id_")
    g.update(WORK=work2)
    exec(compile(RUN, "run_cell", "exec"), g)
    norm = lambda t: _re_spaces(t).strip()
    n = 0
    for run, reps in reports.items():
        for rep, text in reps.items():
            got = open(f"{work2}/bangla_reports_v2/{run}/{rep}", encoding="utf-8").read()
            want = "\n\n".join(p for p in text.split("\n\n") if p.strip())
            assert norm(got) == norm(want), (run, rep)
            n += 1
    print(f"layout: all {n} reports rebuild exactly from their units")
    print("selftest OK")


def _re_spaces(t):
    import re
    return re.sub(r"[ \t]+", " ", t)


if "--selftest" in sys.argv:
    selftest()
    sys.exit()

nb = json.loads((HERE / "b5_bangla_translate" / "b5-bangla-translate-probe.ipynb").read_text(encoding="utf-8"))
cells = nb["cells"]


def put(i, text):
    cells[i]["source"] = text.splitlines(keepends=True)
    if cells[i]["cell_type"] == "code":
        cells[i]["outputs"], cells[i]["execution_count"] = [], None


assert "".join(cells[17]["source"]).startswith("# --- B5 Step 2: Translate checked English overview")
assert "".join(cells[19]["source"]).startswith("print(json.dumps(probe_summary")
seqs = [i for i, c in enumerate(cells) if '"--max-num-seqs", "8"' in "".join(c["source"])]
assert len(seqs) == 1, seqs
put(seqs[0], "".join(cells[seqs[0]]["source"]).replace('"--max-num-seqs", "8"', '"--max-num-seqs", "16"'))

put(0, """# Future Work B5, second version: the 60 reports of the ten held-out test pairs into Bangla, line by line (17 Dec)

Copied from `b5_bangla_translate/b5-bangla-translate-probe.ipynb` (untouched), as the full run was. Changes: this cell, the run cell, and 16 parallel requests to the server (was 8).

**Why a second version:** in the full run, 107 of 430 paragraphs hit the output cap and were cut off; that explains most of its failures (200 of 271 dropped numbers, 64 of 85 lost IDs, 70 of 78 added numbers).

**What changes:** each line is translated on its own (a line over 60 words, sentence by sentence); numbers, citation IDs and file names become placeholders `{1}`, `{2}`, ... and are put back after; the cap is 32 tokens per English word + 64 (about twice the longest Bangla seen); a line that is cut off, loses, changes or repeats a placeholder, adds a number, or isn't mostly Bangla stays in English.

**Pass rule (fixed 17 Dec, before the run; `Future_Work/B5_B7_skills/README.md`, "B5 second version"):** at most 5% of the translated lines stay in English, and the final reports add 0 numbers and lose 0 citation IDs (true by construction; checked anyway). Reported: paragraphs entirely in Bangla, why lines stayed English, minutes. Meaning still needs a Bangla reader.
""")
put(17, RUN)

nb["cells"] = cells
out_dir = HERE / "b5_bangla_v2"
out_dir.mkdir(exist_ok=True)
(out_dir / "b5-bangla-reports-v2.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
meta = json.loads((HERE / "b5_bangla_translate" / "kernel-metadata.json").read_text(encoding="utf-8"))
meta.update(id="redwannewaz/b5-bangla-reports-v2", title="b5-bangla-reports-v2", code_file="b5-bangla-reports-v2.ipynb")
(out_dir / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print(f"wrote {out_dir} ({'smoke' if SMOKE else 'full'}; {sum(len(v) for v in reports.values())} reports)")
