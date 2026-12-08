import pytest

from src.agent.eval import right
from src.agent.questions import to_num
from src.agent.tools import calculate


def test_commas_and_percentages():
    assert calculate("(5,000 - 3,000) / 3,000 * 100") == "66.6667"

def test_unary_minus_and_power():
    assert calculate("-2 ** 2 + 10") == "6"

@pytest.mark.parametrize("bad", ["__import__('os')", "open('x')", "a + 1", "[1, 2]"])
def test_anything_but_numbers_is_refused(bad):
    with pytest.raises((ValueError, SyntaxError)):
        calculate(bad)

def test_brackets_mean_negative_and_percent_is_skipped():
    assert to_num("(1,234)") == -1234 and to_num("12%") is None and to_num("–") is None

def test_answer_check_allows_small_rounding():
    assert right("It rose by 1,050.", 1050) and right("about 1,052", 1050) and not right("about 900", 1050)
