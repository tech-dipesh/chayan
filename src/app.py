import sys

import streamlit as st
from streamlit.web import cli

from src.answer.llm import ask_llm
from src.answer.pipeline import find, load_cutoff
from src.config import top_k
from src.retrieval.bm25 import build
from src.retrieval.index import load_index
from src.retrieval.rewrite import rewrite


@st.cache_resource
def load():
    chunks, vectors = load_index("table")
    return chunks, vectors, build(chunks), load_cutoff()

def page():
    chunks, vectors, idx, cutoff = load()
    st.title("chayan")
    raw = st.text_input("Ask about the Tencent 2025 annual report")
    if not raw: return
    q = rewrite(raw)
    if q != raw: st.caption(f"searching: {q}")
    hits, score = find(q, chunks, vectors, idx, top_k, cutoff)
    st.write("I am unaware about it") if score < cutoff else st.write_stream(ask_llm(q, hits))
    st.caption(f"sources: {', '.join('p' + str(h['page']) for h in hits)} | check {score}/10")
    for h in hits:
        with st.expander(f"page {h['page']}"): st.text(h["text"])

def run():
    sys.argv = ["streamlit", "run", __file__]
    sys.exit(cli.main())

if __name__ == "__main__":
    page()
