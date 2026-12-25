# Recall Relay

**50 questions. Two memory systems. Each team runs both.**

[**Leaderboard**](results/leaderboard/README.md) · [**Add your system**](results/leaderboard/JOIN.md) · [Browse the questions](pilot/QUESTIONS.md) · [Connect an engine](PARTNER.md) · [Scoring rules](PROTOCOL.md) · [Example results](results/README.md) · [Open work](https://github.com/aetna000/recall-relay/issues)

<a href="results/leaderboard/README.md"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/leaderboard/scores-dark.svg">
  <img src="results/leaderboard/scores-light.svg" alt="Correct answers out of 50: Mem0 44, AtMem 42, Supermemory 42, Hindsight 38, LEDGE 36, with the time to save and AI cost of each.">
</picture></a>

A user asks which device they installed first, the smart thermostat or the mesh network. Did the agent find the relevant conversations? Given those conversations, did it answer correctly? Recall Relay measures these separately.

This is an open pilot initiated by [AtMem](https://github.com/aetna000/atmem). TACTICO ran LEDGE 3.5 and shared its search results. The other systems were run by the AtMem team, and their makers have not endorsed the results.

## Try it in 30 seconds

Python 3.10 or newer. The first two commands after cloning use only the standard library. They exercise a tiny bicycle example and the tests without downloading conversation histories.

```sh
git clone https://github.com/aetna000/recall-relay.git
cd recall-relay
python3 smoke.py
python3 -m unittest discover -s tests
```

## Run the pilot locally

Use a fresh virtual environment. Windows users can run `.venv\\Scripts\\activate` in Command Prompt instead of the activation line.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python relay.py prepare
python relay.py run adapters/atmem_local.py runs/atmem
python relay.py run adapters/lexical.py runs/bm25
python relay.py compare runs/atmem runs/bm25
```

The first dataset command downloads about 265 MiB from Hugging Face and verifies the file. Allow several GB of free RAM. No paid API or model is required for these runs. To try two cases first, add `--smoke` to both runs and the comparison. Pick new output directories for fresh runs. For strict timing comparisons leave the default of one worker.

**Using your own engine?** Start with [the partner guide](PARTNER.md). Your program receives a single JSON object and returns up to ten ordered turn IDs with version and timings. The runner handles the questions, labels, scores and paired report.

### Local embeddings comparison

```sh
ollama pull nomic-embed-text
python smoke.py adapters/atmem_nomic.py
python relay.py run adapters/atmem_nomic.py runs/nomic
python relay.py compare runs/atmem runs/nomic
```

Run Ollama locally before using this profile. Record the actual model digest and Ollama version alongside the run. This profile explicitly builds the index. Follow [the two-profile guide](HELIUM.md#compare-atmem-with-embeddings-off-and-on) to run both 50-question scenarios with the same AGY reader.

### Paired answer evaluation with Google Gemini Helium

Once two complete runs exist, follow [the Gemini Helium guide](HELIUM.md). A single paired command uses the same Antigravity CLI reader and settings on both sides and creates a blind review packet.

## Pilot questions

| Type | Count | What the task tests |
|---|---:|---|
| Multiple sessions | 10 | Combining separate pieces of evidence |
| Temporal reasoning | 10 | Ordering events and calculating durations |
| Knowledge updates | 9 | Recognising when a later fact replaces an older one |
| User statements | 8 | Retrieving something the user said |
| Assistant statements | 7 | Recovering an earlier answer |
| Preferences | 6 | Applying a previously stated preference |
| **Total** | **50** | **One fixed public development cohort** |

## First local check

AtMem 2.9.3 without embeddings ranked a relevant session first on **43/50** questions. The included BM25 example did so on **41/50**. They both succeeded on 40. Start with [the four disagreements](results/README.md) before drawing conclusions. This small public sample is for integration and diagnosis. It does not establish superiority or measure answer accuracy.

## Contribute

Fork the repo or claim a task in [Issues](https://github.com/aetna000/recall-relay/issues). We welcome adapter implementations, independent reproductions, and critiques of the protocol. See [CONTRIBUTING](CONTRIBUTING.md). If this saves you time, please star [Recall Relay](https://github.com/aetna000/recall-relay) and [AtMem](https://github.com/aetna000/atmem).

## Credits and terms

Original harness, adapters and documentation © 2026 AtMem.Ai contributors, [Apache-2.0](LICENSE). Questions are from [LongMemEval](https://github.com/xiaowu0162/LongMemEval) by Di Wu et al., [cleaned dataset](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned), [MIT](pilot/LICENSE-LongMemEval). Please cite [the LongMemEval paper](https://arxiv.org/abs/2410.10813) in research using this pilot. Third-party engines and models retain their own terms.
