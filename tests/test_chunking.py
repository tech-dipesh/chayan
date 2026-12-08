from src.chunking.fixed import split as fixed_split
from src.chunking.recursive import split as recursive_split
from src.chunking.table import row_text


def test_fixed_chunks_overlap():
    text = "".join(str(i % 10) for i in range(300))
    parts = fixed_split(text, 100, 20)
    assert all(len(p) <= 100 for p in parts)
    assert parts[0][-20:] == parts[1][:20]

def test_fixed_drops_tiny_tail():
    assert fixed_split("a" * 120, 100, 20) == ["a" * 100]

def test_recursive_prefers_paragraph_breaks():
    text = ("first paragraph " * 5).strip() + "\n\n" + ("second paragraph " * 5).strip()
    assert recursive_split(text, 100) == [("first paragraph " * 5).strip(), ("second paragraph " * 5).strip()]

def test_recursive_never_exceeds_size_on_one_long_line():
    assert all(len(p) <= 50 for p in recursive_split("word " * 100, 50))

def test_row_text_pairs_periods_with_values():
    line = row_text("Revenues", ["751,766", "660,257"], ["2025", "2024"])
    assert line == "Revenues: 2025 751,766, 2024 660,257"
