import json

import src.training.gate_model as gm


def test_cached_rows_are_reused_and_main_prints(monkeypatch, tmp_path, capsys):
    rows = [{"q": "q", "y": i % 2, "x": [10 * (i % 2) + i % 3, 1, 5], "qwen": 8 * (i % 2), "ms": 100} for i in range(40)]
    f = tmp_path / "rows.json"
    f.write_text(json.dumps(rows))
    monkeypatch.setattr(gm, "data", lambda name: f)
    assert gm.collect() == rows
    gm.main()
    out = capsys.readouterr().out
    assert "40 questions" in out and "logreg + qwen" in out and "weights" in out
