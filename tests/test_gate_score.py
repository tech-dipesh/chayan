import src.answer.pipeline as pipeline


hits = [{"page": 1, "text": "ebitda"}, {"page": 2, "text": "notes payable"}]

def test_each_part_is_judged_and_the_weakest_wins(monkeypatch):
    monkeypatch.setattr(pipeline, "score_chunk", lambda q, t: 8 if q.split()[2] in t else 0)
    assert pipeline.gate_score("What was ebitda and what was notes payable?", hits) == 8

def test_missing_fact_drops_the_score(monkeypatch):
    monkeypatch.setattr(pipeline, "score_chunk", lambda q, t: 9 if "ebitda" in q and "ebitda" in t else 0)
    assert pipeline.gate_score("What was ebitda and what was cash?", hits) == 0

def test_fallback_uses_hybrid_when_bm25_scores_low(monkeypatch):
    monkeypatch.setattr(pipeline, "run", lambda *a: [{"text": "bm25"}])
    monkeypatch.setattr(pipeline, "hybrid_search", lambda *a: [{"text": "hybrid"}])
    monkeypatch.setattr(pipeline, "score_chunk", lambda q, t: 7 if t == "hybrid" else 0)
    found, score = pipeline.find("ceo", [], None, None, 4, 1)
    assert found == [{"text": "hybrid"}] and score == 7
