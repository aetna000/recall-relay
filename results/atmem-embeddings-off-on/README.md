# AtMem with embeddings off and on · 25 December 2026

Does a learned embedding model improve AtMem on the 50 pilot questions? Same engine, same questions, same reader. Only the embeddings change.

**We found no sign that it does.** The search scores are nearly equal. With embeddings off, slightly more answers were correct, but the difference is small enough to be chance.

> **Answer scores are provisional.** One AI model graded them blind. No person has graded them yet. The search scores are computed by the runner and are not affected.

## Results

### Search

| Run | N | Hit@1 | Hit@5 | All@5 | MRR@10 | Median ingest / search ms |
|---|---:|---:|---:|---:|---:|---:|
| Embeddings off | 50 | 43 (0.860) | 49 (0.980) | 44 (0.880) | 0.917 | 748.9 / 88.3 |
| Nomic on | 50 | 44 (0.880) | 48 (0.960) | 42 (0.840) | 0.917 | 26791.2 / 237.7 |

Paired Hit@1: both 42, off only 1 (`gpt4_2487a7cb`), Nomic only 2 (`0bc8ad92`, `fca70973`), neither 5 (`gpt4_65aabe59`, `gpt4_59149c78`, `gpt4_4929293b`, `d6233ab6`, `0edc2aef`).

All 50 cases took about 1 minute with embeddings off and 22 minutes with Nomic, one worker each, on a laptop with other work running.

### Answers from Gemini Helium, low reasoning (provisional)

The reader answered everything twice, to see how much the score moves by itself.

| | Run 1 | Run 2 |
|---|---:|---:|
| **Embeddings off** | **42/50 (84%)** | **42/50 (84%)** |
| **Nomic on** | **38/50 (76%)** | **38/50 (76%)** |
| Both correct | 36 | 36 |
| Off only | 6 | 6 |
| Nomic only | 2 | 2 |
| Neither | 6 | 6 |
| Exact McNemar p, two-sided | 0.29 | 0.29 |

Nomic minus off is −8 percentage points, with an approximate 95% interval from −19 to +3. The two runs reuse the same 50 questions and must not be added up to 100. Between the runs, the verdict changed on no "off" answer and on two Nomic answers.

| Question type | N | Off, run 1 / 2 | Nomic, run 1 / 2 |
|---|---:|---:|---:|
| Multiple sessions | 10 | 8 / 8 | 7 / 7 |
| Temporal reasoning | 10 | 7 / 7 | 5 / 6 |
| Knowledge updates | 9 | 8 / 8 | 9 / 9 |
| User statements | 8 | 8 / 8 | 8 / 7 |
| Assistant statements | 7 | 7 / 7 | 7 / 7 |
| Preferences | 6 | 4 / 4 | 2 / 2 |

These groups are too small to compare on their own.

## Reproduction record

| | |
|---|---|
| Team | AtMem. This is our own engine on both sides |
| Source commit | `dfee8a6bcf4076f730923c0c0e7319ef25e3cec1`, unmodified |
| Runner SHA-256 | `3c36bcbafbdc8c668fca42ea4d34ee262ffb25f3ac97c9951d0ae5513d0e45a8` |
| Engine | AtMem 2.9.3, a fresh database per question |
| Adapters | `atmem_local.py` (automatic vectors disabled) and `atmem_nomic.py` |
| Dataset, manifest | The pinned revision in [PROTOCOL.md](../../PROTOCOL.md). Digests are in each `run.json` |
| Embeddings | `nomic-embed-text:latest`, digest `0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f`, Ollama 0.40.2, local |
| Machine | Apple M2, 16 GB, macOS 26.5.2, Python 3.12.2 (x86_64 build), one worker |
| Reader | `google/gemini-helium` via OpenRouter, Google AI Studio only, no fallback, temperature 0, low reasoning effort, 1,024-token limit |
| Reader input | At most 16,000 bytes of retrieved evidence per question |
| Attempted, completed, excluded | 50 of 50 searches per side. 100 of 100 answers in each reader run. None excluded |
| Retries | Only HTTP 429 rate limits. Run 1 stopped five times and run 2 once, each continued with `--resume`. All 200 answers ended normally, none were cut off |
| Tokens per reader run | 328,871 in. 23,814 out in run 1 and 23,652 in run 2 |
| Reader cost | $0.672 for run 1 and $0.671 for run 2 |

### Commands

```sh
ollama pull nomic-embed-text
python relay.py run adapters/atmem_local.py runs/atmem-off-50
python relay.py run adapters/atmem_nomic.py runs/atmem-nomic-50
python relay.py compare runs/atmem-off-50 runs/atmem-nomic-50
python relay.py helium-check --backend openrouter
python relay.py helium-pair runs/atmem-off-50 runs/atmem-nomic-50 runs/atmem-embedding-pair-openrouter --full --backend openrouter
python relay.py helium-pair runs/atmem-off-50 runs/atmem-nomic-50 runs/atmem-embedding-pair-openrouter-repeat --full --backend openrouter
```

After a rate limit, the same `helium-pair` command was repeated with `--resume`. Check the search table without running anything:

```sh
python relay.py compare results/atmem-embeddings-off-on/atmem-off results/atmem-embeddings-off-on/atmem-nomic
```

## How the answers were graded

- The grader was an AI model, Claude, which also operated the runs for the AtMem team. It saw the question, the reference and answers A and B in random order. IDs were hidden and the pairing key was opened only after the verdicts were saved.
- It followed the rules in [PROTOCOL.md](../../PROTOCOL.md): every essential fact is required, and an unsupported "unknown" is wrong.
- Four preference questions were judgement calls. Without them, run 1 is 39 to 36 for embeddings off.
- It was not fully independent. It had seen some search results by question before grading, and it knew the run 1 totals when it graded run 2.

SHA-256 of the saved verdict files, which stay private:

- Run 1 `b625152d15d04cb96e261f9b01054951c17d9858ae72e56b83692209aab7c71a`
- Run 2 `b575cc9d6ef590090ed557e1cb9982f581485476abbc41305ee6246b4f80efb0`

### Grade it yourself

[blind-review-run-1.json](blind-review-run-1.json) holds the 50 questions, the reference answers and both run 1 answers as A and B in random order. It does not say which side is which. Set `A_correct` and `B_correct` to `true` or `false` in your own copy, using the rules in [PROTOCOL.md](../../PROTOCOL.md), and please don't post your grades until both reviewers have finished.

[blind-review-run-2.json](blind-review-run-2.json) is the same for run 2. Please grade run 1 first. Run 2 is optional.

SHA-256 of the ungraded files:

- Run 1 `344630defb3413a472e169e3512be282a7467e69fbf2b174adee7f5476dd3bcf`
- Run 2 `15040a1d467ed36899746ecf71db854f3e336636335087f2a6ed24e798d9bc0a`

## Deviations and earlier runs

- **Antigravity CLI run, incomplete.** We planned to use the default reader, `gemini-helium-low` via `agy`. It stopped at 34 of 50 questions per side when the account quota ran out. We have not graded it. We plan to finish it after the quota resets and to report it here whatever it shows. We then switched to the repository's OpenRouter backend for complete runs on both sides. Answers from the two backends are not mixed.
- **Earlier private run.** Before these runs, a single provisional review of separate OpenRouter runs on the same questions gave 38/50 for off and 36/50 for Nomic. Its search totals for Hit@1 and Hit@5 were the same as above.
- **Run 2 was added after we had seen the run 1 scores.** We decided before it started that both would be reported.

## Limits

- 50 public questions that we also use for development. This is a pilot and does not show that embeddings never help.
- One embedding model, one reader and one AtMem version.
- Timings come from one laptop under varying load.
- Two people should grade the blind packets independently before the answer scores are quoted as final. The packets are [run 1](blind-review-run-1.json) and [run 2](blind-review-run-2.json). The pairing keys stay private until the human grades are in.
