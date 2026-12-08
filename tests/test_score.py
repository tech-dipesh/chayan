from src.evaluation.score import covered, hit_rank, hit_rank_page, norm, summarize


hits = [{"page": 5, "text": "Revenues 751,766"}, {"page": 6, "text": "Profit 224,842 and more"}]

def test_norm_drops_punctuation_and_case():
    assert norm("1,595 (RMB)") == "1595rmb"

def test_page_hit_needs_the_right_page():
    assert hit_rank_page(hits, {"answer": "224,842", "page": 6}) == 2
    assert hit_rank_page(hits, {"answer": "224,842", "page": 5}) is None

def test_chunk_hit_rank():
    assert hit_rank(hits, "Profit") == 2 and hit_rank(hits, "missing") is None

def test_hit_at_k_and_mrr():
    hit, mrr = summarize([1, 3, None, 2])
    assert hit[1] == 0.25 and hit[3] == 0.75 and hit[5] == 0.75
    assert round(mrr, 4) == round((1 + 1 / 3 + 0.5) / 4, 4)

def test_two_part_coverage():
    q = {"answers": [{"answer": "751,766", "page": 5}, {"answer": "999", "page": 6}]}
    assert covered(hits, q) == 1
