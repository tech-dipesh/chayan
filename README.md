<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo-dark.svg">
    <img alt="chayan" src="docs/logo-light.svg" width="320">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/tech-dipesh/chayan/actions/workflows/ci.yml"><img alt="ci" src="https://github.com/tech-dipesh/chayan/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="python" src="https://img.shields.io/badge/python-3.11-3776ab">
  <img alt="local only" src="https://img.shields.io/badge/cloud%20apis-none-2ea44f">
  <img alt="coverage gate" src="https://img.shields.io/badge/coverage%20gate-75%25-2ea44f">
  <img alt="last commit" src="https://img.shields.io/github/last-commit/tech-dipesh/chayan">
</p>

<p align="center"><img alt="terminal session" src="docs/demo.svg" width="640"></p>

Most RAG demos pick a chunker, a retriever and a prompt, then show one good answer.
Chayan does the opposite: every choice is a measured experiment, and the losers stay in the repo.
Two public Tencent reports, one 3B model on a 4 GB laptop GPU, no cloud calls.

## Start

```
ollama pull qwen2.5:3b && ollama pull nomic-embed-text
uv sync
uv run dev          # ask questions, put data/tecent.pdf in place first
uv run report       # the whole experiment table
```

Second document: `DOC=interim uv run dev`. Tests: `uv run pytest`.

## How a question travels

```mermaid
flowchart LR
  Q[question] --> R[rewrite Q3 and FY to report wording]
  R --> S[split two-part questions]
  S --> B[bm25 over table-row chunks]
  B --> G{qwen judge 0-10}
  G -- low --> H[hybrid fallback]
  H --> G2{judge again}
  G -- ok --> A[qwen answers with page numbers]
  G2 -- ok --> A
  G2 -- low --> U[I am unaware about it]
```

A table row becomes one chunk, "Revenues: 2025 751,766, 2024 660,257", so the number and its period never get separated.
The judge is the only place the LLM can say no. If the evidence is weak the answer is a refusal, not a guess.

## What the numbers say

| Question | Result |
|---|---|
| Best retrieval, annual report | table chunks + bm25: hit@5 0.89, mrr 0.79 |
| Two-part questions ("X and Y for 2025") | splitting lifts both-found@5 to 0.80 annual, 0.93 interim |
| Second document, no retuning | sentence chunks + bm25: hit@5 0.95, mrr 0.84 |
| ChromaDB vs plain numpy cosine | identical rankings |
| Trained embedding adapter | no gain on 86 chunks, kept as a negative result |
| 3B agent with tools vs plain pipeline | agent wins one document, loses the other, and is slower |
| Gate: qwen judge vs scikit-learn | judge 0.89, logreg 0.86, both 0.91 (judge 1702 ms, logreg under 1 ms) |

Details and caveats: [docs/results.md](docs/results.md).

## Why this stack and not the usual one

| Choice | Instead of | Reason |
|---|---|---|
| bm25 in 20 lines of Python | vector search first | financial reports are full of exact terms and numbers that keyword matching handles well |
| numpy `.npy` cache | a vector database | Chroma gave identical rankings, so the extra service bought nothing |
| LlamaIndex for retrievers and agent | LangChain | one framework, used where it measured something; the core path stays framework free |
| Ollama + qwen2.5:3b | hosted API | free, offline, and the small model makes pipeline mistakes visible |
| scikit-learn logistic regression | a second LLM call | 1 ms instead of 1.7 s for most of the accuracy |
| uv, pytest, GitHub Actions | pip, none | one command to a reproducible setup |

## Not in here, on purpose

An offline single-user tool has no webhooks, no tokens to revoke, no rate limits and no multi-step payments, so none were invented for show.
What does apply is covered: the index cache is keyed by a hash of chunks and model (re-running is idempotent), every external input to the agent tools is validated with pydantic, and the calculator tool is an `ast` whitelist, not `eval`.
See [docs/decisions.md](docs/decisions.md).

## Layout

```
src/ingest      pdf -> pages and tables
src/chunking    fixed, recursive, table, sentence
src/retrieval   bm25, dense, hybrid, rewrite, split
src/answer      judge, gate, pipeline
src/evaluation  hit@k, mrr, failure labels, report
src/training    embedding adapter, sklearn gate
src/llama       chroma + llamaindex retrievers
src/agent       tool-calling agents and their eval
```

Thanks for reading.
