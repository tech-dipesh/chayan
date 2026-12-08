import pytest
from pydantic import ValidationError

from src.agent.models import Calc, Search, Table
from src.llama.models import Chunk


def test_chunk_needs_text_and_page():
    with pytest.raises(ValidationError):
        Chunk(page=5, text="")
    assert Chunk.model_validate({"page": "7", "text": "hello", "score": 1}).page == 7

def test_tool_arguments_are_checked():
    for model, bad in ((Search, {"query": "ab"}), (Table, {"page": 0}), (Calc, {"expr": ""})):
        with pytest.raises(ValidationError):
            model(**bad)
