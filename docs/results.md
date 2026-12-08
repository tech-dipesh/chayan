# Results

All numbers come from `uv run report`, `uv run eval <mode>` and `uv run gatecv`. Questions are generated from pages, not chunks, so no chunker gets an unfair edge. Page hit means the right page and the normalised answer both appear in the chunk.

## Retrieval

| Setup | Annual hit@5 | Annual mrr | Interim hit@5 | Interim mrr |
|---|---|---|---|---|
| table chunks + bm25 | 0.89 | 0.79 | - | 0.78 to 0.81 |
| sentence chunks + bm25 | - | - | 0.95 | 0.84 |

Two-part questions, both facts in the top 5: 0.80 annual, 0.93 interim with `split_question`.

Dense search through ChromaDB returns exactly the numpy dense ranking. LlamaIndex bm25 beats the hand-written bm25 on the interim report only.

## Things that did not work

- Embedding adapter: a linear map trained on generated pairs. Validation is held out by chunk, and the trainer keeps the identity matrix unless a trained one is better. It never was, with 86 chunks.
- Agents on a 3B model. Questions are "by how much did X change from A to B", 6 per document.

| System | Annual correct | Interim correct | Calculator used | sec/q |
|---|---|---|---|---|
| plain pipeline | 0.50 | 0.17 | no | 3 to 5 |
| function agent | 0.17 | 0.33 | 0.50 | 6 to 9 |
| react agent | 0.33 | 0.33 | 0.67 to 0.83 | 6 to 11 |

Six questions per document is a small sample, so read the interim row as a tie, not a win.

## The gate

57 questions, 27 answerable, 5-fold cross-validation. The cutoff is chosen on the training folds only.

| System | accuracy | answerable kept | unanswerable rejected |
|---|---|---|---|
| always refuse | 0.53 | 0.00 | 1.00 |
| qwen judge, cutoff | 0.89 | 0.78 | 1.00 |
| logreg on top bm25 score, gap, question length | 0.86 | 0.74 | 0.97 |
| logreg + qwen score | 0.91 | 0.81 | 1.00 |

The learned weights say the top bm25 score matters most (2.13), a long question helps a little (0.76) and a large gap to the second hit does not help (-0.60).

## Known limits

- The pages 5 to 22 range of the interim report leaves out the six-month income statement, so some "unaware" answers about H1 revenue are correct.
- The gate has 57 questions. A difference of one or two points is noise.
