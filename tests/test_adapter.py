import numpy as np

import src.training.adapter as adapter


def toy(n=120, size=32, chunks=20, seed=0):
    rng = np.random.default_rng(seed)
    d = rng.normal(size=(chunks, size)).astype("float32")
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    y = rng.integers(0, chunks, n)
    x = (d[y] + rng.normal(size=(n, size)).astype("float32") * 0.5)
    return x / np.linalg.norm(x, axis=1, keepdims=True), d, y

def test_mrr_is_one_for_perfect_queries():
    x, d, y = toy()
    assert adapter.mrr(np.eye(32, dtype="float32"), d[y], d, y) == 1.0

def test_fit_never_does_worse_than_identity_on_unseen_chunks():
    x, d, y = toy()
    w = adapter.fit(x, d, y, steps=30)
    ids = np.unique(y)
    held = np.isin(y, np.random.default_rng(2).choice(ids, max(1, len(ids) // 5), replace=False))
    assert adapter.mrr(w, x[held], d, y[held]) >= adapter.mrr(np.eye(32, dtype="float32"), x[held], d, y[held])

def test_missing_adapter_file_returns_none(monkeypatch, tmp_path):
    monkeypatch.setattr(adapter, "path", tmp_path / "none.npy")
    assert adapter.load_adapter() is None
