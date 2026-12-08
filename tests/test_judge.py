import src.answer.judge as judge


def reply(text): return lambda **k: {"message": {"content": text}}

def test_reads_the_first_number(monkeypatch):
    monkeypatch.setattr(judge.ollama, "chat", reply("Score: 7 out of 10"))
    assert judge.score_chunk("q", "t") == 7

def test_clamps_to_ten(monkeypatch):
    monkeypatch.setattr(judge.ollama, "chat", reply("85"))
    assert judge.score_chunk("q", "t") == 10

def test_no_number_means_zero(monkeypatch):
    monkeypatch.setattr(judge.ollama, "chat", reply("not relevant"))
    assert judge.score_chunk("q", "t") == 0
