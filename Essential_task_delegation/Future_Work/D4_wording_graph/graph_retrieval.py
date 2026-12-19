"""D4 v1, phase 2 (19 Dec): graph-guided retrieval on the retrieval test's 30 questions (reported, not gating).

Every passage of the index (405) is joined to topic nodes: its document's main topic (EMS-98: damage grades; INSARAG:
search and rescue; Sphere: shelter; xBD and IWG-SEM: satellite damage mapping) plus any topic its own words show
(v1's lexicons). A question goes to its topics by the same lexicons; only passages joined to one of them compete, and
keyword ranking (BM25, k1 1.5, b 0.75, statistics over all 405) orders them. Scored like the test: a question counts
when one of its expected passages is in the top 3.
Compared with: the same BM25 on all passages (no graph), and the saved hybrid search's top 3 (27 Oct, 27 of 30),
alone and fused with the graph's ranking (reciprocal rank fusion, k 60).
Standard library only. Run: python graph_retrieval.py   Writes results_v1/graph_retrieval.json and .csv.
"""
import csv
import json
import math
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RT = ROOT / "Offline_RAG_KR2" / "retrieval_test"
CHUNKS = [json.loads(l) for l in (ROOT / "Offline_RAG_KR2" / "guideline_chunks.jsonl").open(encoding="utf-8")]
import importlib.util
spec = importlib.util.spec_from_file_location("d4v1", HERE / "wording_graph_v1.py")
v1 = importlib.util.module_from_spec(spec)
__import__("sys").modules["d4v1"] = v1
spec.loader.exec_module(v1)

TOPICS = dict(v1.TOPICS)
TOPICS["damage_mapping"] = (r"satellite|imagery|remote sensing|joint damage scale|\bxbd\b|copernicus|\bmapping\b"
                            r"|annotat|\blabels?\b|no visible damage|aerial|image interpretation")
DOC_TOPIC = {"EMS-98": "damage_grade", "INSARAG": "search_rescue", "Sphere": "shelter", "xBD": "damage_mapping",
             "IWG-SEM": "damage_mapping"}
TOPIC_RE = {t: re.compile(p, re.IGNORECASE) for t, p in TOPICS.items()}
TOKEN = re.compile(r"[a-z0-9]+")


def doc_topic(doc):
    return next(t for key, t in DOC_TOPIC.items() if doc.startswith(key))


EDGES = {c["id"]: {doc_topic(c["doc"])} | {t for t, r in TOPIC_RE.items() if r.search(c["section"] + " " + c["text"])}
         for c in CHUNKS}
DOCS = {c["id"]: TOKEN.findall((c["section"] + " " + c["text"]).lower()) for c in CHUNKS}
N = len(DOCS)
AVG = sum(len(d) for d in DOCS.values()) / N
DF = Counter(t for d in DOCS.values() for t in set(d))
TF = {i: Counter(d) for i, d in DOCS.items()}


def bm25(query, ids, k1=1.5, b=0.75):
    q = TOKEN.findall(query.lower())
    scores = {}
    for i in ids:
        tf, dl, s = TF[i], len(DOCS[i]), 0.0
        for t in q:
            if t in tf:
                idf = math.log(1 + (N - DF[t] + 0.5) / (DF[t] + 0.5))
                s += idf * tf[t] * (k1 + 1) / (tf[t] + k1 * (1 - b + b * dl / AVG))
        scores[i] = s
    return [i for i, _ in sorted(scores.items(), key=lambda x: -x[1])]


def graph_rank(query):
    topics = {t for t, r in TOPIC_RE.items() if r.search(query)}
    for key, t in DOC_TOPIC.items():                       # a question that names a document goes to its topic
        if key.lower() in query.lower():
            topics.add(t)
    ids = [i for i, ts in EDGES.items() if ts & topics] if topics else list(DOCS)
    return bm25(query, ids or list(DOCS)), sorted(topics)


def rrf(*rankings, k=60):
    s = Counter()
    for r in rankings:
        for pos, i in enumerate(r):
            s[i] += 1 / (k + pos + 1)
    return [i for i, _ in s.most_common()]


def main():
    qs = list(csv.DictReader((RT / "questions.csv").open(encoding="utf-8")))
    saved = {r["question"]: r["top3_ids"].split(";") for r in csv.DictReader((RT / "results.csv").open(encoding="utf-8"))}
    rows, hits = [], Counter()
    for q in qs:
        exp = set(q["expected_ids"].split(";"))
        g, topics = graph_rank(q["question"])
        plain = bm25(q["question"], list(DOCS))
        hyb = saved.get(q["question"], [])
        fused = rrf(g[:10], hyb)
        row = {"question": q["question"], "source": q["source"], "topics": ";".join(topics)}
        for name, rank in (("graph", g), ("bm25_all", plain), ("hybrid_saved", hyb), ("graph_plus_hybrid", fused)):
            hit = bool(exp & set(rank[:3]))
            hits[name] += hit
            row[f"{name}_top3"] = ";".join(rank[:3])
            row[f"{name}_hit"] = hit
        rows.append(row)
    out = HERE / "results_v1"
    out.mkdir(exist_ok=True)
    with (out / "graph_retrieval.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    by_source = {}
    for r in rows:
        s = by_source.setdefault(r["source"], Counter())
        s["n"] += 1
        for name in ("graph", "bm25_all", "hybrid_saved", "graph_plus_hybrid"):
            s[name] += r[f"{name}_hit"]
    summary = {"questions": len(rows), "found_in_top3": dict(hits),
               "per_source": {k: dict(v) for k, v in by_source.items()},
               "passages_with_topic_edges": sum(1 for ts in EDGES.values() if ts), "passages": N,
               "graph_misses": [r["question"][:100] for r in rows if not r["graph_hit"]]}
    (out / "graph_retrieval.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
