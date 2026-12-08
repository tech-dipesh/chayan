import json

import src.answer.pipeline as pipeline
from src.retrieval.bm25 import build


chunks = [{"page": 1, "text": "ebitda was high this year"}, {"page": 2, "text": "notes payable were low this year"}, {"page": 3, "text": "nothing else here at all"}]

def test_two_part_question_finds_both_facts():
    hits = pipeline.run("What was ebitda and what was notes payable?", chunks, build(chunks), 4)
    assert {h["page"] for h in hits[:2]} == {1, 2}

def test_duplicate_hits_are_dropped():
    hits = pipeline.run("ebitda", chunks, build(chunks), 3)
    assert len({h["text"] for h in hits}) == len(hits)

def test_cutoff_file_wins_over_default(monkeypatch, tmp_path):
    f = tmp_path / "cutoff.json"
    f.write_text(json.dumps({"min_score": 3}))
    monkeypatch.setattr(pipeline, "data", lambda name: f)
    assert pipeline.load_cutoff() == 3

def test_default_cutoff_without_file(monkeypatch, tmp_path):
    monkeypatch.setattr(pipeline, "data", lambda name: tmp_path / "none.json")
    assert pipeline.load_cutoff() == 5

def test_find_keeps_bm25_hits_when_score_is_good(monkeypatch):
    monkeypatch.setattr(pipeline, "score_chunk", lambda q, t: 9)
    hits, score = pipeline.find("ebitda", chunks, None, build(chunks), 2, 5)
    assert score == 9 and hits[0]["page"] == 1
