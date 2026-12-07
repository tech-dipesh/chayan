import os
from pathlib import Path


root = Path(__file__).resolve().parents[1]
doc = os.environ.get("DOC", "annual")
pdf_path = root / "data" / ("tecent.pdf" if doc == "annual" else "agm.pdf")
first_page, last_page = 5, 26
chunk_size, overlap = 800, 100
top_k = 4
llm = "qwen2.5:3b"
embed = "nomic-embed-text"

def data(name, d=None):
    d = d or doc
    stem, ext = name.rsplit(".", 1)
    return root / "data" / (name if d == "annual" else f"{stem}_{d}.{ext}")
