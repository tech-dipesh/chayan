from src.retrieval.rewrite import rewrite


def test_quarter_with_year():
    assert rewrite("Q3 2025 operating profit") == "three months ended 30 September 2025 operating profit"

def test_full_year():
    assert rewrite("FY2025 revenue") == "year ended 31 December 2025 revenue"

def test_half_year():
    assert rewrite("H1 2026 revenue") == "six months ended 30 June 2026 revenue"

def test_plain_question_is_untouched():
    assert rewrite("who is the chairman") == "who is the chairman"
