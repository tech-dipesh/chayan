from src.chunking import table
from src.chunking.fixed import make_chunks
from src.chunking.table import table_chunks

t = {"page": 8, "head": "Three months ended", "cols": ["2025", "2024"], "rows": [(f"Item {i}", ["1,000", "900"]) for i in range(40)]}

def test_long_table_splits_and_repeats_the_head():
    out = table_chunks(t)
    assert len(out) > 1 and all(c["text"].startswith("Three months ended") for c in out)
    assert all(c["kind"] == "table" and c["page"] == 8 for c in out)

def test_short_table_is_one_chunk():
    assert len(table_chunks({**t, "rows": t["rows"][:3]})) == 1

def test_every_row_survives_the_split():
    text = " ".join(c["text"] for c in table_chunks(t))
    assert all(f"Item {i}:" in text for i in range(40))

def test_make_chunks_keeps_page_numbers():
    out = make_chunks([{"page": 3, "text": "word " * 200}])
    assert out and {c["page"] for c in out} == {3}

def test_make_table_chunks_adds_tables_to_prose(monkeypatch):
    monkeypatch.setattr(table, "read_tables", lambda pages: [t])
    monkeypatch.setattr(table, "make_recursive", lambda pages: [{"page": 1, "text": "prose"}])
    out = table.make_table_chunks([])
    assert out[0]["text"] == "prose" and out[-1]["kind"] == "table"
