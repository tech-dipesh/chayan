import numpy as np

from src.training.gate_model import compare, cutoff_predict, features


def make_rows(n=60, seed=1):
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n):
        y = i % 2
        top = rng.normal(12 if y else 3, 1.5)
        rows.append({"q": "q", "y": y, "x": [top, top - 2, 6], "qwen": int(np.clip(rng.normal(8 if y else 1, 1), 0, 10))})
    return rows

def test_features_pad_when_one_hit():
    assert features("what was profit", [{"score": 9.0}]) == [9.0, 9.0, 3]

def test_cutoff_picks_the_separating_score():
    scores, y = np.array([1, 2, 8, 9] * 5), np.array([0, 0, 1, 1] * 5)
    folds = [(np.arange(10), np.arange(10, 20))]
    assert (cutoff_predict(scores, y, folds)[10:] == y[10:]).all()

def test_separable_data_beats_the_majority_baseline():
    res = compare(make_rows())
    assert res["logreg 3 features"]["acc"] > 0.9 and res["majority"]["acc"] == 0.5
    assert set(res["qwen cutoff"]) == {"acc", "kept", "rejected"}
