from src.retrieval.bm25 import bm25_search, build, tokens


chunks = [{"page": 1, "text": "Revenues for the year were 751,766 million"}, {"page": 2, "text": "The chairman thanked the board"}, {"page": 3, "text": "Dividend per share was 4.5"}]

def test_plural_matches_singular():
    assert tokens("Revenues services class") == ["revenue", "service", "class"]

def test_ranks_the_matching_chunk_first():
    hits = bm25_search("revenue", chunks, build(chunks), 2)
    assert hits[0]["page"] == 1

def test_returns_k_hits_with_scores():
    hits = bm25_search("dividend", chunks, build(chunks), 2)
    assert len(hits) == 2 and hits[0]["score"] > hits[1]["score"]
