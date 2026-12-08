from src.retrieval.split import split_question


def test_two_facts_share_the_period():
    q = "What was Adjusted EBITDA and what was Notes payable for 31 December 2025?"
    assert split_question(q) == ["What was Adjusted EBITDA for 31 December 2025", "what was Notes payable for 31 December 2025"]

def test_each_part_keeps_its_own_period():
    q = "What was X for 2024 and what was Y for 2025?"
    assert split_question(q) == ["What was X for 2024", "what was Y for 2025"]

def test_single_question_is_untouched():
    q = "What was profit for 2025?"
    assert split_question(q) == [q]

def test_and_inside_a_label_does_not_split():
    q = "What was Interest and related expenses for 2025?"
    assert split_question(q) == [q]
