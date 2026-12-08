import src.agent.questions as aq


table = {"page": 9, "head": "h", "cols": ["2025", "2024"], "rows": [("Revenues", ["200", "100"]), ("Gross profit", ["50", "50"]), ("Operating profit", ["(30)", "10"])]}

def test_questions_come_from_changing_rows_only(monkeypatch, tmp_path):
    monkeypatch.setattr(aq, "path", tmp_path / "q.json")
    monkeypatch.setattr(aq, "read_pages", lambda: [])
    monkeypatch.setattr(aq, "read_tables", lambda pages: [table])
    out = aq.make_agent_questions(10)
    got = {q["question"]: q["answer"] for q in out}
    assert got == {"By how much did Revenues change from 2024 to 2025?": 100.0, "By how much did Operating profit change from 2024 to 2025?": 40.0}

def test_saved_questions_are_reused(monkeypatch, tmp_path):
    f = tmp_path / "q.json"
    f.write_text('[{"question": "a", "answer": 1, "page": 1}, {"question": "b", "answer": 2, "page": 2}]')
    monkeypatch.setattr(aq, "path", f)
    assert [q["question"] for q in aq.make_agent_questions(1)] == ["a"]
