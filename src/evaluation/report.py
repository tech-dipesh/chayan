import json

from src.config import data

docs = ("annual", "interim")
steps = [("fixed chunks + dense", "fixed", "dense"), ("fixed chunks + bm25", "fixed", "bm25"), ("table chunks + bm25", "table", "bm25"), ("table chunks + dense", "table", "dense"), ("table + dense + adapter", "table", "dense+a"), ("table + ChromaDB dense", "table", "chroma"), ("table + LlamaIndex hybrid", "table", "li-hybrid")]

def load(name, d):
    f = data(name, d)
    return json.loads(f.read_text()) if f.exists() else []

def find(rows, chunker, kind): return next((r for r in rows if r["chunker"] == chunker and r["retriever"] == kind), None)

def page_report(d):
    rows = load("eval_page.json", d)
    print(f"\n{d}: page questions")
    print(f"{'step':26} hit@5   mrr  table")
    for name, chunker, kind in steps:
        r = find(rows, chunker, kind)
        print(f"{name:26} {r['hit']['5']:5.2f} {r['mrr']:5.2f} {r['by_kind']['table']:6.2f}" if r else f"{name:26} not run")

def multi_report(d):
    rows = load("eval_multi.json", d)
    one, two = find(rows, "table", "bm25"), find(rows, "table", "split")
    if one and two: print(f"two-part questions, both found: bm25 {one['both']:.2f}, split {two['both']:.2f}")

def gate_report(d):
    f = data("cutoff.json", d)
    if not f.exists(): return
    c = json.loads(f.read_text())
    good, bad, m = c["answerable"], c["unaware"], c["min_score"]
    print(f"gate cutoff {m}: keeps {sum(s >= m for s in good) / len(good):.0%} answerable, rejects {sum(s < m for s in bad) / len(bad):.0%} unrelated")

def main():
    for d in docs:
        page_report(d)
        multi_report(d)
        gate_report(d)

if __name__ == "__main__":
    main()
