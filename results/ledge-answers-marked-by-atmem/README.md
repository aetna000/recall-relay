# LEDGE 3.5 answers, marked by AtMem · 25 December 2026

We marked both of TACTICO's blind files from [recall-relay-ledge35-pilot](https://github.com/tacticodotsi/recall-relay-ledge35-pilot). All 50 questions in each file are marked.

| File | Compares |
|---|---|
| [ledge-embeddings-marked.json](ledge-embeddings-marked.json) | AtMem without embeddings and LEDGE with BGE embeddings |
| [ledge-no-embeddings-marked.json](ledge-no-embeddings-marked.json) | AtMem without embeddings and LEDGE without embeddings |

**The score per engine is not known yet.** A and B are in random order and only TACTICO has the keys.

## Get the final score

TACTICO can do this from the repository root, where the two runs and their keys are:

1. Mark the original blind files independently, before opening ours.
2. Compare the marks and agree on any differences.
3. Save the agreed marks as `review/review.json` next to `key.private.json`, then run `python relay.py grade runs/helium-bge-50/review`, and the same for `runs/helium-lexical-50/review`.

To see the score from our marks alone, use our two files in step 3.

## How we marked

- The marker was an AI model, Claude, working for the AtMem team. It followed [PROTOCOL.md](../../PROTOCOL.md) and saw the question, the reference and answers A and B, with IDs hidden. It had no access to the keys.
- It had seen both engines' search results by question before marking.
- The first file was marked and saved before the second was opened.
- Judgement calls were the preference questions and one answer that gave the right age with a condition attached, which was marked correct.

SHA-256:

- With embeddings `748f3e91ce60b610f5ec9144bc61ddc0ef95148db0cdeb6c8057c5cbc9b51507`
- Without embeddings `98cc8f776895fb88f975707dbeaad4c39967dcc5c4faa77fb336b22e3434f8f1`
