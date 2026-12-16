"""B5 full run (17 Dec): translate all 60 checked English reports of the ten-scene run into Bangla, paragraph by paragraph,
and check numbers, citation IDs and script (the rule is in README.md, "B5 full run", fixed before the run).

Copies b5_bangla_translate/b5-bangla-translate-probe.ipynb (untouched) to b5_bangla_full/ and changes only its first cell
(what this run is) and its run cell (the probe's 2 overviews -> all 430 paragraphs, 8 at a time). The 60 English reports
travel inside the notebook, read from Offline_RAG_KR2/results/t2_step8_ten/t2_step8_ten_internet_off/run_*/reports/offline/.
Run: python build_b5_full_notebook.py [--smoke]   (--smoke: one report, Turkey's Expert report, 7 paragraphs)
"""
import ast
import glob
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SMOKE = "--smoke" in sys.argv
RUNS = HERE.parents[1] / "Offline_RAG_KR2" / "results" / "t2_step8_ten" / "t2_step8_ten_internet_off"
nb = json.loads((HERE / "b5_bangla_translate" / "b5-bangla-translate-probe.ipynb").read_text(encoding="utf-8"))
cells = nb["cells"]

reports = {}
for f in sorted(glob.glob(str(RUNS / "run_*" / "reports" / "offline" / "*.txt"))):
    run = Path(f).parents[2].name
    reports.setdefault(run, {})[Path(f).name] = Path(f).read_text(encoding="utf-8")
assert len(reports) == 10 and all(len(v) == 6 for v in reports.values()), {k: len(v) for k, v in reports.items()}


def put(i, text):
    cells[i]["source"] = text.splitlines(keepends=True)
    if cells[i]["cell_type"] == "code":
        cells[i]["outputs"], cells[i]["execution_count"] = [], None


assert "".join(cells[17]["source"]).startswith("# --- B5 Step 2: Translate checked English overview")
assert "".join(cells[19]["source"]).startswith("print(json.dumps(probe_summary")

put(0, """# Future Work B5, full run: all 60 reports of the ten held-out test pairs, translated into Bangla (17 Dec)

Copied from `b5_bangla_translate/b5-bangla-translate-probe.ipynb` (untouched). Only this cell and the run cell change: the probe translated 2 overviews; this run translates every paragraph of the 60 checked English reports of the ten-scene run (7 Dec), 6 reports for each of 10 test pairs: 430 paragraphs, 31,452 words, 1,446 numbers, 280 guideline citation IDs. Same model (our fine-tuned 7B), prompt and 1-shot example, plus "keep text in square brackets and file names unchanged". Internet off; 8 paragraphs at a time.

**Pass rule (fixed 17 Dec, before the run; `Future_Work/B5_B7_skills/README.md`, "B5 full run"):**
1. 0 numbers in a Bangla paragraph that are not in its English paragraph.
2. Every paragraph with at least 40 letters is at least 50% Bengali letters (citation IDs and file names excluded).
3. Every citation ID of an English paragraph appears unchanged in its Bangla paragraph.

Reported, not gating: numbers dropped, minutes; a Bangla reader's fluency check later, by hand.
""")

RUN = r'''# --- B5 full run: translate every paragraph of the 60 checked English reports; check numbers, citation IDs, script ---
import collections, concurrent.futures as cf, csv, re
SMOKE_TEST = __SMOKE__
EN_REPORTS = json.loads(r"""__REPORTS__""")    # {run folder: {report file: English text}}, the ten-scene run of 7 Dec
sys.path.insert(0, DT_DIR)
import local_model
local_model.CALL_LOG = f"{WORK}/b5_full_llm_calls.jsonl"

BN_TO_ASCII = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
CITE = re.compile(r"\[[^\]]+\]")
FILE = re.compile(r"[A-Za-z0-9_]+\.(?:png|jpg|txt)")
NUM = re.compile(r"\d+(?:\.\d+)?")


def numbers(text):
    t = CITE.sub(" ", text.translate(BN_TO_ASCII))
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)        # 1,027 -> 1027
    return collections.Counter(NUM.findall(t))


def bengali_ratio(text):
    t = FILE.sub(" ", CITE.sub(" ", text))
    bn = sum(1 for ch in t if "ঀ" <= ch <= "৿" and ch.isalpha())
    en = sum(1 for ch in t if ("A" <= ch <= "Z") or ("a" <= ch <= "z"))
    return bn, en, (bn / (bn + en) if bn + en else 1.0)


TRANSLATE_SYSTEM = ("আপনি একজন বাংলা অনুবাদক। শুধুমাত্র বাংলা লিপিতে অনুবাদ লিখবেন, ইংরেজিতে নয়। "
                    "সব সংখ্যা ও স্থানাঙ্ক (x, y) হুবহু ঠিক রাখবেন। বর্গবন্ধনীর [ ] ভেতরের লেখা এবং ফাইলের নাম অপরিবর্তিত রাখবেন।")
TRANSLATE_PROMPT = """নিচের ইংরেজি দুর্যোগ প্রতিবেদনের অংশটি শুধুমাত্র বাংলায় (বাংলা লিপিতে) অনুবাদ করুন। সব সংখ্যা, শতাংশ (%) এবং স্থানাঙ্ক (x, y) হুবহু অপরিবর্তিত রাখুন। বর্গবন্ধনীর [ ] ভেতরের লেখা, ফাইলের নাম এবং শিরোনামের # ও তালিকার - চিহ্ন যেমন আছে তেমন রাখুন।

উদাহরণ:
ইংরেজি: 10% of the buildings were destroyed near (100, 200) [EMS98-masonry-grade-5]. All counts are model estimates.
বাংলা: (100, 200) এলাকার কাছে 10% ভবন ধ্বংস হয়েছে [EMS98-masonry-grade-5]। সব সংখ্যা মডেলের আনুমানিক হিসাব।

এখন নিচের অংশটি বাংলায় অনুবাদ করুন (শুধু বাংলা অনুবাদ লিখুন):
ইংরেজি: {english_text}
বাংলা:"""

jobs = []
for run, reps in EN_REPORTS.items():
    for rep, text in reps.items():
        paras = [p for p in text.split("\n\n") if p.strip()]
        for i, p in enumerate(paras):
            jobs.append((run, rep, i, p))
if SMOKE_TEST:
    jobs = [j for j in jobs if j[0] == "run_turkey_earthquake4_post_327" and j[1] == "Expert_team_report.txt"]
print(f"{len(jobs)} paragraphs to translate{' [SMOKE TEST]' if SMOKE_TEST else ''}")


def translate(job):
    run, rep, i, p = job
    t = time.time()
    try:
        bn = local_model.ask_text(TRANSLATE_SYSTEM, TRANSLATE_PROMPT.format(english_text=p),
                                  max_tokens=min(6000, 12 * len(p.split()) + 200),
                                  report=f"B5_full_{rep}", section=f"{run}#{i}")
    except Exception as err:                       # one failed paragraph must not stop the run; it fails rule 2
        bn = f"[translation failed: {type(err).__name__}]"
    return job, bn.strip(), round(time.time() - t, 1)


T_RUN = time.time()
rows, out = [], collections.defaultdict(dict)
with cf.ThreadPoolExecutor(max_workers=8) as pool:
    for n, ((run, rep, i, p), bn, secs) in enumerate(pool.map(translate, jobs), 1):
        en_n, bn_n = numbers(p), numbers(bn)
        added = sum((bn_n - en_n).values())
        dropped = sum((en_n - bn_n).values())
        missing_ids = sorted(set(CITE.findall(p)) - set(CITE.findall(bn)))
        b, e, ratio = bengali_ratio(bn)
        letters_en = sum(1 for ch in FILE.sub(" ", CITE.sub(" ", p)) if ch.isalpha())
        script_ok = letters_en < 40 or ratio >= 0.50
        out[run][(rep, i)] = bn
        rows.append({"run": run, "report": rep, "paragraph": i, "seconds": secs, "en_words": len(p.split()),
                     "numbers_en": sum(en_n.values()), "added": added, "dropped": dropped,
                     "added_values": " ".join(sorted((bn_n - en_n).elements())),
                     "ids_en": len(CITE.findall(p)), "ids_missing": len(missing_ids), "missing": " ".join(missing_ids),
                     "bengali_ratio": round(ratio, 3), "script_ok": script_ok})
        if n % 25 == 0 or n == len(jobs):
            print(f"{minutes()}  {n}/{len(jobs)} paragraphs; added so far {sum(r['added'] for r in rows)}, "
                  f"ids missing {sum(r['ids_missing'] for r in rows)}, script failures {sum(not r['script_ok'] for r in rows)}")

OUT_DIR = f"{WORK}/bangla_reports"
for run, reps in EN_REPORTS.items():
    for rep, text in reps.items():
        n_par = len([p for p in text.split("\n\n") if p.strip()])
        if (rep, 0) not in out.get(run, {}):
            continue
        os.makedirs(f"{OUT_DIR}/{run}", exist_ok=True)
        with open(f"{OUT_DIR}/{run}/{rep}", "w", encoding="utf-8") as fh:
            fh.write("\n\n".join(out[run][(rep, i)] for i in range(n_par)) + "\n")
with open(f"{WORK}/b5_full_paragraphs.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

numbers_en = sum(r["numbers_en"] for r in rows)
summary = {
    "smoke_test": SMOKE_TEST, "paragraphs": len(rows), "reports": len({(r["run"], r["report"]) for r in rows}),
    "minutes": round((time.time() - T_RUN) / 60, 1), "numbers_en": numbers_en,
    "rule1_numbers_added": sum(r["added"] for r in rows),
    "rule2_script_failures": sum(not r["script_ok"] for r in rows),
    "rule3_ids_missing": sum(r["ids_missing"] for r in rows), "ids_en": sum(r["ids_en"] for r in rows),
    "numbers_dropped": sum(r["dropped"] for r in rows),
    "numbers_dropped_pct": round(100 * sum(r["dropped"] for r in rows) / max(numbers_en, 1), 2),
    "median_bengali_ratio": sorted(r["bengali_ratio"] for r in rows)[len(rows) // 2],
}
summary["passes"] = summary["rule1_numbers_added"] == 0 and summary["rule2_script_failures"] == 0 and summary["rule3_ids_missing"] == 0
probe_summary = summary                              # the next cell prints it
RESULTS = summary                                    # the notebook's last cell (the probe's) records it as "scenes"
with open(f"{WORK}/b5_full_summary.json", "w", encoding="utf-8") as fh:
    json.dump(summary, fh, indent=2, ensure_ascii=False)
print(json.dumps(summary, indent=2, ensure_ascii=False))
bad = [r for r in rows if r["added"] or r["ids_missing"] or not r["script_ok"]]
print(f"\n{len(bad)} paragraphs flagged by a rule; the first 15:")
for r in bad[:15]:
    print(r["run"], r["report"], r["paragraph"], "| added:", r["added_values"], "| missing:", r["missing"], "| bn ratio", r["bengali_ratio"])
'''.replace("__SMOKE__", str(SMOKE)).replace("__REPORTS__", json.dumps(reports, ensure_ascii=False).replace('"""', '\\"\\"\\"'))
assert '"""' not in json.dumps(reports, ensure_ascii=False)
put(17, RUN)
ast.parse(RUN)

nb["cells"] = cells
out_dir = HERE / "b5_bangla_full"
out_dir.mkdir(exist_ok=True)
(out_dir / "b5-bangla-full-reports.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
meta = json.loads((HERE / "b5_bangla_translate" / "kernel-metadata.json").read_text(encoding="utf-8"))
meta.update(id="redwannewaz/b5-bangla-full-reports", title="b5-bangla-full-reports", code_file="b5-bangla-full-reports.ipynb")
(out_dir / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print(f"wrote {out_dir} ({'smoke' if SMOKE else 'full'}; {sum(len(v) for v in reports.values())} reports)")
