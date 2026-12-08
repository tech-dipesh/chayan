import json
import time

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.answer.pipeline import gate_score, run
from src.config import data
from src.evaluation.page_questions import make_page_questions
from src.evaluation.unaware import unaware
from src.retrieval.bm25 import build
from src.retrieval.index import load_index
from src.retrieval.rewrite import rewrite


def features(q, hits):
    s = [h["score"] for h in hits] + [0, 0]
    return [s[0], s[0] - s[1], len(q.split())]

def collect():
    f = data("gate_rows.json")
    if f.exists(): return json.loads(f.read_text())
    chunks, _ = load_index("table")
    idx = build(chunks)
    pairs = [(q["question"], 1) for q in make_page_questions()] + [(q, 0) for q in unaware]
    rows = []
    for q, y in pairs:
        q = rewrite(q)
        hits = run(q, chunks, idx)
        start = time.time()
        qwen = gate_score(q, hits)
        rows.append({"q": q, "y": y, "x": features(q, hits), "qwen": qwen, "ms": (time.time() - start) * 1000})
    f.write_text(json.dumps(rows))
    return rows

def cutoff_predict(scores, y, folds):
    pred = np.zeros(len(y), dtype=int)
    for tr, te in folds:
        best = max(range(11), key=lambda c: (np.mean((scores[tr] >= c) == y[tr]), -c))
        pred[te] = scores[te] >= best
    return pred

def model_predict(x, y, folds):
    return cross_val_predict(make_pipeline(StandardScaler(), LogisticRegression()), x, y, cv=folds)

def compare(rows, seed=7):
    y = np.array([r["y"] for r in rows])
    x = np.array([r["x"] for r in rows], dtype=float)
    qwen = np.array([r["qwen"] for r in rows], dtype=float)
    folds = list(StratifiedKFold(5, shuffle=True, random_state=seed).split(x, y))
    preds = {
        "majority": np.full(len(y), int(y.mean() >= 0.5)),
        "qwen cutoff": cutoff_predict(qwen, y, folds),
        "logreg 3 features": model_predict(x, y, folds),
        "logreg + qwen": model_predict(np.column_stack([x, qwen]), y, folds),
    }
    return {n: {"acc": float(np.mean(p == y)), "kept": float(np.mean(p[y == 1] == 1)), "rejected": float(np.mean(p[y == 0] == 0))} for n, p in preds.items()}

def main():
    rows = collect()
    res = compare(rows)
    print(f"{len(rows)} questions, {sum(r['y'] for r in rows)} answerable, 5-fold cv")
    print("system              acc   kept  rejected")
    for n, r in res.items(): print(f"{n:18s} {r['acc']:5.2f}  {r['kept']:5.2f}  {r['rejected']:7.2f}")
    ms = np.mean([r["ms"] for r in rows])
    print(f"\nqwen gate {ms:.0f} ms/q, logreg under 1 ms/q")
    y = np.array([r["y"] for r in rows])
    x = np.array([r["x"] for r in rows], dtype=float)
    fit = make_pipeline(StandardScaler(), LogisticRegression()).fit(x, y)
    print("weights (top score, gap, words):", np.round(fit[-1].coef_[0], 2))

if __name__ == "__main__":
    main()
