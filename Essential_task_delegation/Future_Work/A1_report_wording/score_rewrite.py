"""Report rewriting (19 Dec): scores the 60 new reports against the rule (README.md, "Report rewriting"), beside the
7 Dec ten-scene reports, with the same code for both:
  1. flagged sentences, by the A1 checker, unchanged (its own offline context: build_run_context);
  2. wrong numbers, by T2 step 7's number check (Offline_RAG_KR2/t2_step7_number_check.ipynb's logic, rule version 2;
     each report's sources rebuilt from the run's own logs, the code-written grades section skipped);
  3. words kept.
Also, from the new run's log: sections asked again for wording, kept second, and sentences the guard removed.
Run: python score_rewrite.py   Writes rewrite_run/score/ (summary.json, flags_new.csv, numbers_new.csv).
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
T2 = ROOT / "Offline_RAG_KR2"
OLD = T2 / "results" / "t2_step8_ten" / "t2_step8_ten_internet_off"
NEW = HERE / "rewrite_run" / "full_out" / "a1_rewrite_ten"
OUT = HERE / "rewrite_run" / "score"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(T2 / "disasteller_offline"))
import wording_check as wc  # noqa: E402
import number_check as nc  # noqa: E402

GRADES_HEADING = "Disaster grade of each location"
SPECS = {"Expert_team_report.txt": {"map": False, "ems98": True},
         "Alerts_team_report_for_social_media.txt": {"map": True, "ems98": False},
         "Emergency_team_report.txt": {"map": True, "ems98": False},
         "Emergency_service_human_resource_allocation.txt": {"map": False, "ems98": False},
         "Public_community_report.txt": {"map": False, "ems98": False},
         "Reconstruction_plan.txt": {"map": False, "ems98": True}}
CHUNKS = {c["id"]: c for c in map(json.loads, open(T2 / "guideline_chunks.jsonl", encoding="utf-8"))}


def passage(section_id):
    c = CHUNKS[section_id]
    pages = f"p. {c['page_start']}" if c["page_start"] == c["page_end"] else f"pp. {c['page_start']}-{c['page_end']}"
    return f"[{section_id}] ({c['doc']}, {pages})\n{c['text']}"


def between(text, start, end="\n\nReport: "):
    i = text.index(start) + len(start)
    return text[i:text.index(end, i)].strip()


def report_sources(scene_dir):
    """T2 step 7's: {report: the facts it was given, without the photo descriptions and the earlier reports}."""
    log = (scene_dir / "run_log.txt").read_text(encoding="utf-8")
    facts = between(log, "C4's damage facts, given to every report:\n")
    reading = between(log, "Map reading made by the code from the hot spots:\n")
    searched, pending = {}, []
    for rec in map(json.loads, open(scene_dir / "llm_calls.jsonl", encoding="utf-8")):
        if rec["kind"] == "search":
            pending += rec["ids"]
        elif rec.get("report") and pending:
            searched.setdefault(rec["report"], []).extend(pending)
            pending = []
    ems98 = list(dict.fromkeys(searched.get("Expert_team_report.txt", [])))
    out = {}
    for report, spec in SPECS.items():
        ids = list(dict.fromkeys(searched.get(report, []) + (ems98 if spec["ems98"] else [])))
        parts = [("damage facts for the photo pair (from the system's damage model; estimates)", facts)]
        if spec["map"]:
            parts.append(("map reading (made by the code from the damage model's hot spots and safe areas)", reading))
        if ids:
            parts.append(("guideline sections (from the guideline search; cite these IDs)", "\n\n".join(map(passage, ids))))
        out[report] = "\n\n".join(f"=== Facts: {t} ===\n{b}" for t, b in parts)
    return out


def score(run_root):
    chunks = wc.load_guideline_chunks()
    flags, numbers, words = [], Counter(), 0
    for scene_dir in sorted(run_root.glob("run_*")):
        rep_dir = scene_dir / "reports" / "offline"
        ctx = wc.build_run_context(scene_dir.name, "ten", scene_dir, rep_dir, chunks)
        sources = report_sources(scene_dir)
        for report in SPECS:
            text = (rep_dir / report).read_text(encoding="utf-8")
            words += len(text.split())
            for span in wc.split_sentences(text):
                hits = wc.check_sentence(span.text, ctx)
                if hits:
                    flags.append({"scene": scene_dir.name[4:], "report": report, "rules": ";".join(sorted({r for r, _ in hits})),
                                  "sentence": span.text.strip()})
            k = nc.known(*nc.sources_of(sources[report]))
            parts = re.split(r"^## (.+)$", text, flags=re.MULTILINE)
            for heading, body in zip(parts[1::2], parts[2::2]):
                if heading.strip() == GRADES_HEADING:
                    continue
                for n in nc.check(body, k, version=2):
                    numbers[n["verdict"]] += 1
    return flags, numbers, words


def rewrite_stats(run_root):
    asked = second = left = 0
    removed = Counter()
    for scene_dir in sorted(run_root.glob("run_*")):
        for rec in map(json.loads, open(scene_dir / "llm_calls.jsonl", encoding="utf-8")):
            if rec.get("kind") == "check":
                probs = " ".join(map(str, rec.get("problems", [])))
                if "wording_" in probs:
                    asked += 1
                    second += rec.get("kept") == "second"
                    left += "wording_" in " ".join(map(str, rec.get("problems_left", [])))
            elif rec.get("kind") == "wording_guard":
                for r in rec["removed"]:
                    removed[";".join(r["rules"])] += 1
    return {"sections_asked_again_for_wording": asked, "of_them_second_answer_kept": second,
            "of_them_still_flagged_after_the_second_answer": left,
            "sentences_removed_by_the_guard": sum(removed.values()), "removed_by_rule": dict(removed)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    old_flags, old_numbers, old_words = score(OLD)
    new_flags, new_numbers, new_words = score(NEW)
    wrong = lambda n: n.get("wrong", 0) + n.get("unsourced", 0) + n.get("misused", 0)
    summary = {
        "old_7dec": {"flags": len(old_flags), "reports_with_flags": len({(f["scene"], f["report"]) for f in old_flags}),
                     "numbers": dict(old_numbers), "words": old_words},
        "new_rewrite": {"flags": len(new_flags), "reports_with_flags": len({(f["scene"], f["report"]) for f in new_flags}),
                        "flags_by_rule": dict(Counter(r for f in new_flags for r in f["rules"].split(";"))),
                        "numbers": dict(new_numbers), "words": new_words},
        "rewrite_in_the_flow": rewrite_stats(NEW),
    }
    summary["rule"] = {
        "1_flags_at_most_15": {"value": len(new_flags), "passes": len(new_flags) <= 15},
        "2_wrong_numbers_0": {"value": wrong(new_numbers), "passes": wrong(new_numbers) == 0},
        "3_words_at_least_85pct": {"value_pct": round(100 * new_words / old_words, 1), "passes": new_words >= 0.85 * old_words},
    }
    summary["passes"] = all(v["passes"] for v in summary["rule"].values())
    with (OUT / "flags_new.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["scene", "report", "rules", "sentence"])
        w.writeheader()
        w.writerows(new_flags)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
