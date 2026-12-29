# Run the paired answer pilot with Google Gemini Helium

Use Python 3.12 from the repository root and install AtMem with `python -m pip install -r requirements.txt`. Install the Google Antigravity CLI, run `agy login`, and confirm `agy models` lists `gemini-helium-low`.

The default reader is Google's **Gemini Helium (Low)** via Antigravity CLI. Retrieval runs locally and the reader sends the public benchmark excerpts and question to Google. Requests use your signed-in Antigravity account's quota. Each request starts a fresh conversation in an empty temporary directory. The runner sets restrictive tool permissions, verifies the reported CLI model and rejects tool or unsupported steps. The CLI adds its own instructions and does not expose the same sampling settings as OpenRouter. Both sides receive the same benchmark prompt and up to 16,000 bytes of retrieved evidence.

- Antigravity CLI headless documentation at https://antigravity.google/docs/cli/headless/
- Google model documentation at https://docs.cloud.google.com/gemini/platform/models/guides/gemini-helium

## Start with two questions

```sh
python relay.py helium-check
python relay.py run adapters/atmem_local.py runs/atmem-two --smoke
python relay.py run adapters/lexical.py runs/bm25-two --smoke
python relay.py helium-pair runs/atmem-two runs/bm25-two runs/helium-two --smoke
```

The check makes one synthetic model request. The paired command makes four. BM25 is a way to test the workflow before LEDGE is connected. For the collaboration, create a matched LEDGE run and pass it as the second directory.

```sh
# Set LEDGE_RELAY_CMD to your wrapper as described in PARTNER.md first.
python relay.py run adapters/ledge.py runs/ledge-two --smoke
python relay.py compare runs/atmem-two runs/ledge-two --smoke
python relay.py helium-pair runs/atmem-two runs/ledge-two runs/helium-ledge-two --smoke
```

Share only `review/review.json` with graders. Keep the surrounding directory and `review/key.private.json` with the run coordinator. Once both answers have a boolean verdict per question, run `python relay.py grade runs/helium-ledge-two/review --smoke`. Grades are reported in input order. First is AtMem in the example. If an answer request fails, repeat the same paired command with `--resume` to keep completed answers and retry the missing ones. The runner checks the reader and both retrieval files before resuming.

## Run all 50 pilot questions

```sh
python relay.py run adapters/atmem_local.py runs/atmem-50
python relay.py run adapters/ledge.py runs/ledge-50
python relay.py compare runs/atmem-50 runs/ledge-50
python relay.py helium-pair runs/atmem-50 runs/ledge-50 runs/helium-50 --full
python relay.py grade runs/helium-50/review
```

The comparison requires the same runner revision and question IDs. `--full` sends 100 model requests, two per question. Grade after completing the blind review. The two-case run checks setup. The 50-case run checks integration and gives both teams examples to review.

## Compare AtMem with embeddings off and on

Three AtMem adapters are available:

| Adapter | Embeddings | Use it for |
|---|---|---|
| `atmem_local.py` | off | repeating the published "embeddings off" runs |
| `atmem_nomic.py` | on, built separately through Ollama | repeating the published Nomic run |
| `atmem_semantic.py` | on, AtMem's default | testing AtMem 2.9.5 as people normally use it |

AtMem embeds up to 500 records by itself. `atmem_semantic.py` also embeds larger histories, and stops with an error if a search used words only.

Run both profiles on the same 50 questions to measure what changes with learned embeddings. AtMem's no-embedding adapter disables automatic vectors. The Nomic adapter explicitly builds a local Ollama index in a fresh store for every question. The full index build can take a while.

```sh
# Start Ollama locally first.
ollama pull nomic-embed-text
python smoke.py adapters/atmem_nomic.py
python relay.py run adapters/atmem_local.py runs/atmem-off-50
python relay.py run adapters/atmem_nomic.py runs/atmem-nomic-50
python relay.py compare runs/atmem-off-50 runs/atmem-nomic-50
python relay.py helium-pair runs/atmem-off-50 runs/atmem-nomic-50 runs/atmem-embedding-pair --full
python relay.py grade runs/atmem-embedding-pair/review
```

The paired command uses AGY for both profiles and makes 100 reader requests. Grade after completing the blind review. Input order is embeddings off first and Nomic on second. Record the Ollama version and Nomic model digest alongside the scores. See `ollama list` for the installed model and the local `/api/tags` endpoint for its full digest.

For a two-question trial, add `--smoke` to both retrieval runs, the comparison and grading, and use `--smoke` in place of `--full` for the paired reader. Use fresh output directories. If an AGY call times out or emits an error, resume the paired command with `--resume`.

When running with LEDGE, record its retrieval profile and agree on which settings to compare before grading. Keep the two AtMem profiles named separately in reports. An AtMem embedding comparison and an AtMem–LEDGE engine comparison answer different questions.

## Reproduce an OpenRouter run

Use `--backend openrouter` on both `helium-check` and `helium-pair` and set `OPENROUTER_API_KEY` in your shell. This selects `google/gemini-helium` via Google AI Studio, with no provider fallback, temperature 0, low reasoning effort, and a 1,024-token completion ceiling including reasoning. OpenRouter requests use credits. Run both systems with the same backend because the provider and CLI context differ. Keep answer files and pairing keys local.

## Choose the confirmatory sample together

For a published comparison, agree on the primary metric, reader settings, and a minimum effect worth detecting before opening the next cohort. For example, if the systems disagree on about 25% of paired answer verdicts, roughly 200 fresh questions gives around 80% power for a 10 percentage point difference at a two-sided 5% significance level. A five-point effect under the same assumptions takes roughly 800. These are planning estimates. Use the AtMem–LEDGE pilot to estimate disagreement and pick the sample size together.

Report the paired difference and its confidence interval, the number each system alone got right, and the number both missed. Exclude these public pilot IDs from the next cohort. Check both teams' prior exposure to candidate cases. If including abstention questions, agree on how to score them before running. The repository currently runs the frozen 50-question pilot.
