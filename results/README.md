# Results

| Run | What it shows |
|---|---|
| **[AI memory leaderboard](leaderboard/README.md)** | Mem0 44, AtMem 42, Supermemory 42, Hindsight 38, LEDGE 36 correct out of 50 |
| [AtMem vs LEDGE 3.5](atmem-vs-ledge/README.md) | 42 against 36, question types and blind files |
| [AtMem with embeddings off and on](atmem-embeddings-off-on/README.md) | 42 against 38, in both runs |
| [TACTICO's LEDGE 3.5 record](tactico-ledge35/README.md) | LEDGE's search results, and AtMem's repeated on another computer |
| [LEDGE 3.5 with session packer](tactico-ledge35/session-packer/README.md) | TACTICO's newer run: 0.57 s to search and 10.28 s to save. Not on the leaderboard yet, because its answers came from a different reader setup |
| [LEDGE answers marked by AtMem](ledge-answers-marked-by-atmem/README.md) | our marks for TACTICO's blind files |

# First paired run · 25 December 2026

One public 50-question cohort, Python 3.12.2, macOS, x86_64 interpreter, three workers per engine. AtMem 2.9.3 used a fresh SQLite database per question with automatic vectors disabled. BM25 used the in-memory example. Neither used a reader, embeddings or paid API. Concurrent CPU and disk load varied. Medians are descriptive only.

| Run | N | Hit@1 | Hit@5 | All@5 | MRR@10 | Median ingest / search ms |
|---|---:|---:|---:|---:|---:|---:|
| atmem-local (2.9.3) | 50 | 0.860 | 0.980 | 0.880 | 0.917 | 1011.1 / 90.5 |
| bm25 (bm25-1) | 50 | 0.820 | 0.940 | 0.800 | 0.869 | 25.2 / 2.5 |

Paired Hit@1 counts (first vs second)

- Both (40) 6c49646a 4adc0475 ba358f49 7405e8b1 f35224e0 21d02d0d e56a43b9 aae3761f 720133ac b5ef892d gpt4_7ddcf75f gpt4_7ca326fa gpt4_d6585ce8 gpt4_0a05b494 gpt4_2487a7cb b46e15ee db467c8c cc5ded98 a1eacc2a 603deb26 e66b632c eace081b e61a7584 3f1e9474 6f9b354f af8d2e46 ec81a493 a06e4cfe caf9ead2 853b0a1d f8c5f88b 8752c811 65240037 16c90bf4 a40e080f 58470ed2 8cf51dda 7a8d0b71 1d4e3b97 1da05512

- First only (3) c4ea545c 3ba21379 6b7dfb22

- Second only (1) 0bc8ad92

- Neither (6) gpt4_65aabe59 gpt4_59149c78 gpt4_4929293b d6233ab6 0edc2aef fca70973

## Four useful cases to review

The answer key identifies sessions. A session hit alone does not prove that the reader received the right sentence. Inspect the retrieved turns locally before diagnosing any miss.

- `0bc8ad92` How many months have passed since I last visited a museum with a friend?
- `c4ea545c` Do I go to the gym more frequently than I did previously?
- `3ba21379` What type of vehicle model am I currently working on?
- `6b7dfb22` I've been feeling a bit stuck with my paintings lately. Do you have any ideas on how I can find new inspiration?

This small difference of two questions is exploratory. Earlier integration runs used the same published cases. Treat them as development data.

Recalculate from the repository root with `python relay.py compare results/atmem-local results/bm25`. Raw rankings and timing metadata are in [atmem-local](atmem-local/) and [bm25](bm25/).
