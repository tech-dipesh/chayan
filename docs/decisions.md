# Decisions

## Evaluation before features
Each step was added only after a measured table, and negative results were kept (adapter, agents). The report script reruns everything, so claims in the README can be checked rather than trusted.

## Rewrite and split are rules, not an LLM
Q1 to Q4, FY and H1 map to the report's own wording ("three months ended 30 September"). Two-part questions are split into one query per part, and the gate takes the weakest part. Rules are testable offline, cost nothing at query time and are covered by pytest.

## One chunk per table row
Fixed chunks cut tables mid-row and detach numbers from their period. Table chunks repeat the column period in every row.

## Judge as the gate
The LLM never decides what is true, only whether the retrieved text answers the question. Below the cutoff the app says it is unaware. The cutoff is stored in `data/cutoff.json` and picked from the measured trade-off.

## Plain code where a framework would only wrap it
bm25, rrf, the adapter and the calculator are short and tested directly. LlamaIndex is used where it adds something to compare against (retrievers, agents). LangChain was left out: it would add a second framework to explain without adding an experiment.

## Reliability checklist
- Idempotency: the index cache key is a hash of chunks, chunker and model, so repeated runs reuse the same files.
- Validation: tool arguments and chunks are pydantic models; the calculator parses with an `ast` whitelist.
- Failures: Ollama being down raises a clear connection error and the agent eval reports per-question errors instead of crashing.
- Not applicable to an offline tool: webhooks, rate limiting, token revocation, multi-step transactions.

## Testing
50 tests, no Ollama needed, 75 percent coverage gate. Modules that need a running model or the PDFs are excluded from coverage and covered by the eval scripts instead. CI runs the same command.
