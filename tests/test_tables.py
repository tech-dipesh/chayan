from src.ingest.tables import read_tables, split_row


page = {"page": 9, "text": "Three months ended 31 March 2025 31 March 2024\nRevenues 204,785 184,504\nGross profit 110,000 99,000\nOperating profit 67,276 60,104\nnotes follow here"}

def test_split_row_takes_trailing_numbers():
    assert split_row("Operating profit 67,276 (1,312) 5%") == ("Operating profit", ["67,276", "(1,312)", "5%"])

def test_table_has_periods_and_rows():
    [t] = read_tables([page])
    assert t["cols"] == ["31 March 2025", "31 March 2024"]
    assert t["rows"][0] == ("Revenues", ["204,785", "184,504"]) and len(t["rows"]) == 3

def test_year_only_rows_are_not_tables():
    assert read_tables([{"page": 1, "text": "Years\n2024 2025\n2023 2024\n2022 2023"}]) == []
