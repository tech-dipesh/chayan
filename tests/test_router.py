from src.retrieval.router import expand, pick


def test_numbers_and_money_words_go_to_bm25():
    assert pick("what was the dividend") == "bm25" and pick("2025 plans") == "bm25"

def test_open_questions_go_to_hybrid():
    assert pick("who leads the board") == "hybrid"

def test_quarter_names_are_expanded():
    assert expand("Q2 profit") == "three months ended 30 June profit"
