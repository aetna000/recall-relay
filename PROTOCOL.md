# Recall Relay 50 · protocol v1

## Freeze the comparison

Use the same Git revision and operating conditions. Each team runs both adapters, records model digests, costs, system versions and deviations, and exchanges per-question results before modifying the settings. Publish failures as well as successes. Public cases can be memorised. Do not tune against this list or call it unseen.

**Selection.** Use the [cleaned LongMemEval-S dataset](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned/tree/98d7416c24c778c2fee6e6f3006e7a073259d48f). The runner verifies the full SHA-256 digest. Exclude the 30 abstention IDs ending in `_abs` because retrieval requires an evidence target. Within each of the six types sort by SHA-256 of UTF-8 `recall-relay-50-v1:<question_id>`, then take the fixed [quotas](README.md#pilot-questions). This emphasises coverage rather than estimating the full dataset distribution. A future held-out round should include an independently chosen abstention test.

**Input.** The same raw user and assistant turns, dates and roles are available to both adapters. Original session names can reveal evidence through an `answer_` prefix. Replace them with position-based aliases. Never pass answer annotations, question IDs, question types or the reference answer to retrieval. The adapter sees the query in the envelope and agrees to withhold it from ingestion. Run only trusted adapters.

**Profiles.** The AtMem adapter submits turn text as verbatim notes using `infer=False`, keeping source IDs as metadata. Both roles are indexed as text. Ranking uses the question, without injecting date or speaker labels into the search string. The adapter returns the highest-ranked occurrence of each ID and uses the stored metadata for duplicate text. BM25 tokenises both roles with Unicode word matching. The two profiles are not replicas of earlier vendor results. Multi-turn tool searches belong in a separately preregistered track.

## Retrieval scoring

Take at most 10 turns. Collapse repeated sessions in first-seen order without fetching extra turns. For target sessions {B,C}, a turn ranking from sessions [A,A,B,C] becomes [A,B,C]. Hit@1 = 0, Hit@5 = 1, All@5 = 1 and reciprocal rank = 0.5.

- **Primary:** Hit@1, the proportion with at least one gold session first.
- **Hit@5:** at least one target in the first five distinct sessions.
- **All@5:** every target in those five. Cases requiring more than five sessions necessarily score zero.
- **MRR@10:** mean reciprocal rank of the first target. No hit scores zero.
- A matching session may contain irrelevant turns. Use the answer track to measure actual answer quality.

Score each question equally. Inspect the paired outcomes, including both systems' misses. The comparator verifies the runner, dataset, manifest, order, completeness and single version per run, then recomputes scores from returned IDs. These integrity checks cannot independently verify another party's implementation. A timeout or invalid result invalidates the run. Retain partial files and restart in a fresh folder. Document retries. Timings include adapter-reported ingestion and search plus runner-measured total wall time including process startup. Compare latency only on the same machine under matched load.

## Answer review

Use [the Google Gemini Helium guide](HELIUM.md) for the paired Antigravity CLI answer round. The following Ollama workflow is also available for a local reader. Below, substitute the exact same tagged reader on both sides. This example uses a small model for plumbing checks. Select the study reader together.

```sh
ollama pull qwen2.5:1.5b
python relay.py read runs/atmem --model qwen2.5:1.5b
python relay.py read runs/bm25 --model qwen2.5:1.5b
python relay.py blind runs/atmem runs/bm25 runs/review
# Give only runs/review/review.json to reviewers. Fill in both booleans per row.
python relay.py grade runs/review
```

Use `--smoke` on every command when working with two-case runs. Each output is created once. The same code works with a partner directory in place of BM25. The reader gets one prompt, no tools, ranked excerpts with session, date and role headers, at most 16,000 UTF-8 source bytes including headers, plus the question, question date and common instruction. Final excerpt may be truncated on a valid character boundary. Temperature 0, seed 42, 24,576-token context request, 256 output tokens. Save the model digest, source size, token counts and stop reason. Confirm the runtime honours requested context limits and review truncations before publishing.

Keep `key.private.json` with a neutral coordinator. Randomise A/B independently per case. Two reviewers should grade independently against the reference, with the same rule for both answers. Accept equivalent units and paraphrases. Require every essential fact, correct temporal ordering and no contradictory claims. For preferences, require the stated constraint to shape the recommendation. Mark unsupported abstentions or truncated incomplete answers false. Resolve differences before unblinding. Set `A_correct` and `B_correct` to JSON booleans. Grade reports counts in input directory order. This is a proposed human rubric, separate from official LongMemEval grading.
