from src.retrieval.hybrid import rrf


def test_chunk_found_by_both_lists_wins():
    a = [{"text": "x"}, {"text": "y"}]
    b = [{"text": "z"}, {"text": "y"}]
    assert rrf([a, b], k=1)[0]["text"] == "y"

def test_respects_k_and_keeps_fields():
    hits = rrf([[{"text": "a", "page": 5}, {"text": "b", "page": 6}]], k=1)
    assert len(hits) == 1 and hits[0]["page"] == 5
