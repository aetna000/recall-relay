# Connect an engine for a paired comparison

This guide is for the paired track, which compares two systems that return original messages. **To get on the leaderboard, use [the submission guide](results/leaderboard/JOIN.md) instead.**

## Connect LEDGE

TACTICO connected LEDGE 3.5 this way, and [its results](results/tactico-ledge35/README.md) are published. The wrapper returns the ids of the original messages. Do not guess them by matching text.

1. Fork the repository, create a feature branch and run `python3 smoke.py`.
2. Run the transport check below. It uses BM25 as a test double. Its output must say `bm25-1`.
3. Replace the command with your local executable. The wrapper can live outside the repo, use any language and keep your implementation private.
4. Open a draft PR with the wrapper or reproducible invocation, version, profile, and a two-case smoke run. Agree on settings before running all 50.

```sh
export LEDGE_RELAY_CMD='["python3","adapters/lexical.py"]'
python3 smoke.py adapters/ledge.py

# Replace this example path with your own wrapper, not a stock CLI command.
export LEDGE_RELAY_CMD='["/absolute/path/to/your-wrapper"]'
python3 smoke.py adapters/ledge.py
python3 relay.py run adapters/ledge.py runs/ledge-two --smoke
python3 relay.py run adapters/atmem_local.py runs/atmem-two --smoke
python3 relay.py compare runs/atmem-two runs/ledge-two --smoke
```

`atmem_local.py` turns AtMem's embeddings off on purpose, to repeat the published "embeddings off" runs. **To test AtMem as people normally use it, or to copy an adapter into your own study, use `atmem_semantic.py`.** It needs AtMem 2.9.5 and either Ollama's `nomic-embed-text` or `atmem semantic download`.

The second engine needs AtMem installed as in the README. For an independent Python environment use `--python /path/to/venv/bin/python` with any Python adapter. For the full run drop `--smoke` and use new output paths. The bridge uses an argument array without shell evaluation. Review all executable code before running a fork. This is a cooperative local experiment, with no sandbox for untrusted code.

## Run the paired reader

Once LEDGE returns source turn IDs, use [Google Gemini Helium](HELIUM.md) to produce and blind both sets of answers with one command. The two-question run makes four model requests. For AtMem, the [embeddings off and Nomic on scenarios](HELIUM.md#compare-atmem-with-embeddings-off-and-on) are both available.

## Exact interface

One new process per case. Read one JSON document from stdin through EOF. Log to stderr only. Example input from the toy case, abbreviated to one turn:

```json
{"question":"What colour is my bicycle?","date":"2024/04/03 (Wed) 12:00","turns":[{"id":"s000t000","session":"s000","date":"2024/04/01 (Mon) 12:00","role":"user","text":"My bicycle is bright purple."}]}
```

Return a single JSON document on stdout and exit successfully. Times below illustrate the schema.

```json
{"version":"example-1.0","ranked":["s000t000"],"ingest_ms":12.4,"search_ms":2.6}
```

- Create a fresh namespace and ingest every turn in order. Keep source IDs and role metadata. Do not use the question when building memory.
- Time ingestion through index readiness, then one passive search. Report milliseconds as finite nonnegative numbers. No warm-up or question-specific tuning.
- Return zero to ten unique source turn IDs, best first. Empty results are valid misses. Failures must exit nonzero. The caller has a ten-minute timeout per case.
- Dispose of the store. Keep query and answer data out of service logs where possible.
- Use an isolated installation with external memory and account history disconnected. Do not pass personal API keys in the command array.

## What we can build together

| Owner proposed | Deliverable |
|---|---|
| AtMem | Maintain shared loader, checks, AtMem profiles and scoring. Reproduce the partner run. |
| TACTICO | Own LEDGE wrapper and propose the closest passive configuration, evidence mapping and independent AtMem reproduction. |
| Both | Review four disagreement examples, choose reader and judge rules, then freeze a fresh cohort before inspecting scores. |

TACTICO's [published methodology](https://tacticoai.com/en/research/ledge-3-5-memory-system) distinguishes one-turn passive retrieval from active tool use. We borrow the 16,000-byte source ceiling for the optional reader. This pilot has its own cohort and scoring. Active tool use, DolphinBench execution and poisoning containment are future proposals.
