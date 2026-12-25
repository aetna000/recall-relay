# AtMem vs LEDGE 3.5 · 25 December 2026

AtMem 2.9.3 without embeddings against LEDGE 3.5 with BGE embeddings. Same 50 questions, same reader, same rules.

| 50 questions | AtMem | LEDGE 3.5 |
|---|---:|---:|
| **Correct answers** | **42 (84%)** | **36 (72%)** |
| Right session first (Hit@1) | 43 | 43 |
| Right session in top five (Hit@5) | 49 | 46 |
| All needed sessions in top five (All@5) | 44 | 40 |
| Median search time | 0.13 s | 12.6 s |
| Median ingest time | 2.9 s | 0.35 s |

Search scores and times are from [TACTICO's own run](../tactico-ledge35/README.md) of both engines on one Linux machine. LEDGE encodes passages during search, and AtMem does its indexing during ingest.

## Answers

| Both correct | AtMem only | LEDGE only | Neither | Exact McNemar p, two-sided |
|---:|---:|---:|---:|---:|
| 34 | 8 | 2 | 6 | 0.11 |

| Question type | N | AtMem | LEDGE |
|---|---:|---:|---:|
| Multiple sessions | 10 | 8 | 8 |
| Temporal reasoning | 10 | 7 | 4 |
| Knowledge updates | 9 | 8 | 8 |
| User statements | 8 | 8 | 8 |
| Assistant statements | 7 | 7 | 7 |
| Preferences | 6 | 4 | 1 |

## How it was run

- **Search results:** our AtMem run ([atmem-off](../atmem-embeddings-off-on/atmem-off)) and TACTICO's published LEDGE run ([ledge-3.5-passive-bge](../tactico-ledge35/ledge-3.5-passive-bge)), both unmodified. AtMem's rankings are identical in TACTICO's own run.
- **Reader:** `google/gemini-helium` via OpenRouter, Google AI Studio only, temperature 0, low reasoning effort, at most 16,000 bytes of evidence per question.
- **Completion:** 100 of 100 answers, none cut off. One HTTP 429 rate limit, continued with `--resume`. 311,123 tokens in, 22,256 out, $0.634.
- **Marking:** blind, by an AI model, Claude, working for the AtMem team, following [PROTOCOL.md](../../PROTOCOL.md). IDs were hidden and the key was used only after the marks were saved. It had already marked other answers to the same questions, including TACTICO's two blind files.
- **One run, planned in advance** and reported whatever it showed.

```sh
python relay.py helium-pair results/atmem-embeddings-off-on/atmem-off results/tactico-ledge35/ledge-3.5-passive-bge runs/atmem-ledge-openrouter --full --backend openrouter
```

## Check it

Mark [blind-review.json](blind-review.json) first, then compare with our [marked.json](marked.json). The key is not published yet, so the blind file stays fair.

TACTICO also ran this matchup with the Antigravity CLI reader and holds that key. We will add their score when we have it.

SHA-256:

- Blind file `331f5f72b0bc8bfb3aa2f1fbeaca1717556430c3bc135e2e36ddd05528885ceb`
- Marked file `12ea4f14616aba61140a3d2815d4c6f8ef897bc5d20eba76985f3b619dc3135a`
