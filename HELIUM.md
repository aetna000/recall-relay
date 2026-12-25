# Run the paired answer pilot with Google Gemini Helium

Use Python 3.12 and run these commands from the repository root. Install AtMem with `python -m pip install -r requirements.txt`. The dataset downloads on first use. Retrieval runs locally. The answer step sends public LongMemEval excerpts and questions to OpenRouter and Google AI Studio. Set `OPENROUTER_API_KEY` in your shell using your own key. Keep credentials out of the repository and run artifacts.

The API model is Google’s **Gemini Helium**, `google/gemini-helium` on OpenRouter. The command fixes the Google AI Studio route, disables provider fallback, and checks the returned model and provider. Both sides use the same prompt, 16,000-byte evidence cap, temperature 0, low reasoning effort, and 1,024-token completion ceiling including reasoning. The reader receives no tools or answer key. The hosted model ID may be updated by the provider. Run the pair in one session and retain the timestamps and request IDs.

- Google documentation at https://docs.cloud.google.com/gemini/platform/models/guides/gemini-helium
- OpenRouter model at https://openrouter.ai/google/gemini-helium

## Start with two questions

```sh
python relay.py helium-check
python relay.py run adapters/atmem_local.py runs/atmem-two --smoke
python relay.py run adapters/lexical.py runs/bm25-two --smoke
python relay.py helium-pair runs/atmem-two runs/bm25-two runs/helium-two --smoke
```

The check makes one synthetic API call. The paired command makes four. BM25 is a way to test the workflow before LEDGE is connected. For the collaboration, create a matched LEDGE run and pass it as the second directory.

```sh
# Set LEDGE_RELAY_CMD to your wrapper as described in PARTNER.md first.
python relay.py run adapters/ledge.py runs/ledge-two --smoke
python relay.py compare runs/atmem-two runs/ledge-two --smoke
python relay.py helium-pair runs/atmem-two runs/ledge-two runs/helium-ledge-two --smoke
```

Share only `review/review.json` with graders. Keep the surrounding directory and `review/key.private.json` with the run coordinator. Once both answers have a boolean verdict per question, run `python relay.py grade runs/helium-ledge-two/review --smoke`. Grades are reported in input order. First is AtMem in the example. If a run fails, keep the partial output for diagnosis and retry with a new output directory.

## Run all 50 pilot questions

```sh
python relay.py run adapters/atmem_local.py runs/atmem-50
python relay.py run adapters/ledge.py runs/ledge-50
python relay.py compare runs/atmem-50 runs/ledge-50
python relay.py helium-pair runs/atmem-50 runs/ledge-50 runs/helium-50 --full
python relay.py grade runs/helium-50/review
```

The comparison requires the same runner revision and question IDs. `--full` sends 100 paid requests, two per question. Grade after completing the blind review. The two-case run checks setup. The 50-case run checks integration and gives both teams examples to review.

## Choose the confirmatory sample together

For a published comparison, agree on the primary metric, reader settings, and a minimum effect worth detecting before opening the next cohort. For example, if the systems disagree on about 25% of paired answer verdicts, roughly 200 fresh questions gives around 80% power for a 10 percentage point difference at a two-sided 5% significance level. A five-point effect under the same assumptions takes roughly 800. These are planning estimates. Use the AtMem–LEDGE pilot to estimate disagreement and pick the sample size together.

Report the paired difference and its confidence interval, the number each system alone got right, and the number both missed. Exclude these public pilot IDs from the next cohort. Check both teams' prior exposure to candidate cases. If including abstention questions, agree on how to score them before running. The repository currently runs the frozen 50-question pilot.
