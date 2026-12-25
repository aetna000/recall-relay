# TACTICO LEDGE 3.5 × AtMem 2.9.3 Reproduction & Pilot Record · 25 December 2026

Follows [RESULTS_TEMPLATE.md](../../RESULTS_TEMPLATE.md). Full audit package (including blinded `review/review.json` packets and Issue #3 notes) is also published at [tacticodotsi/recall-relay-ledge35-pilot](https://github.com/tacticodotsi/recall-relay-ledge35-pilot).

## Run Metadata
- **Team & date**: TACTICO, 25 December 2026
- **Source commit & runner SHA**: `dfee8a6`, `runner_sha=3c36bcbafbdc8c668fca42ea4d34ee262ffb25f3ac97c9951d0ae5513d0e45a8`
- **Adapters & engine versions**:
  - `atmem-local`: `adapters/atmem_local.py` (`e101e145...`), AtMem `2.9.3`, automatic vectors disabled
  - `ledge-3.5-passive-bge`: `adapters/ledge.py` (`f0916210...`) -> private LEDGE 3.5 wrapper (`ledge-3.5-passive-bge@e7126ea`, `r3_two_hop_retrieve(variant="l35_passive", enable_two_hop=True)`)
  - `ledge-3.5-passive-lexical`: `adapters/ledge.py` (`f0916210...`) -> private LEDGE 3.5 wrapper (`ledge-3.5-passive-lexical@e7126ea`, `encoder=None` no-embedding ablation)
- **Dataset & manifest digests**:
  - Dataset SHA-256: `d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442`
  - Manifest SHA-256: `99c2361e1337914f18dc20d1b9b6cb518cbc374edafdf70dd88fe531bd556aa1`
- **Hardware & runtime**: Linux `x86_64`, 8 vCPU, 16 GB RAM, CPU only, Python `3.12.3`, `jobs=1` (single worker per engine)
- **Embeddings**:
  - `atmem-local` & `ledge-3.5-passive-lexical`: **none**
  - `ledge-3.5-passive-bge`: local `BAAI/bge-small-en-v1.5` uint8 ONNX (`onnxruntime==1.23.2`, no cross-case disk cache); `model_uint8.onnx` SHA-256 `6ec7329d42bc829e909a02d02b044da5271a70af8245417dc31f7ad07a56799c`, `tokenizer.json` SHA-256 `d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66`
- **Ingestion policy & provenance**: Fresh isolated process per case; every turn ingested in order preserving `id`, `session`, `date`, `role`, and `text` with zero access to the question during ingest. LEDGE 3.5 exposes original source turn IDs natively (`RetrievalPassage.source_id`, best-first) with no string matching.
- **Completion**: 50 attempted, 50 completed, 0 retried, 0 failed, 0 excluded across all three retrieval runs.

## Paired Metrics

### 1. AtMem 2.9.3 (no embeddings) vs LEDGE 3.5 Passive (BGE-small uint8 ONNX)

| Run | N | Hit@1 | Hit@5 | All@5 | MRR@10 | Median ingest / search ms |
|---|---:|---:|---:|---:|---:|---:|
| `atmem-local` (`2.9.3`) | 50 | 0.860 | 0.980 | 0.880 | 0.917 | 2913.7 / 133.5 |
| `ledge-3.5-passive-bge` (`ledge-3.5-passive-bge@e7126ea`) | 50 | 0.860 | 0.920 | 0.800 | 0.887 | 349.0 / 12621.5 |

Paired Hit@1 counts (`atmem-local` vs `ledge-3.5-passive-bge`):
- **Both (40)**
- **First only (3)**: `e56a43b9`, `gpt4_0a05b494`, `1d4e3b97`
- **Second only (3)**: `gpt4_65aabe59`, `gpt4_4929293b`, `0edc2aef`
- **Neither (4)**: `gpt4_59149c78`, `0bc8ad92`, `d6233ab6`, `fca70973`

### 2. AtMem 2.9.3 (no embeddings) vs LEDGE 3.5 Passive (Lexical-only, no embeddings)

| Run | N | Hit@1 | Hit@5 | All@5 | MRR@10 | Median ingest / search ms |
|---|---:|---:|---:|---:|---:|---:|
| `atmem-local` (`2.9.3`) | 50 | 0.860 | 0.980 | 0.880 | 0.917 | 2913.7 / 133.5 |
| `ledge-3.5-passive-lexical` (`ledge-3.5-passive-lexical@e7126ea`) | 50 | 0.840 | 0.960 | 0.800 | 0.887 | 1.5 / 283.6 |

Paired Hit@1 counts (`atmem-local` vs `ledge-3.5-passive-lexical`):
- **Both (40)**
- **First only (3)**: `gpt4_0a05b494`, `603deb26`, `6b7dfb22`
- **Second only (2)**: `0bc8ad92`, `gpt4_4929293b`
- **Neither (5)**: `gpt4_65aabe59`, `gpt4_59149c78`, `d6233ab6`, `0edc2aef`, `fca70973`

## Paired Reader & Costs
- **Reader**: Google Antigravity CLI (`agy`), `gemini-helium-low`, `relay-v1` prompt, 16,000-byte source cap, all tools denied (`helium-pair --full`, 50/50 pairs completed for both pairs with 0 errors).
- **Paid API cost**: `$0.00` (AGY account quota only; no OpenRouter calls).
- **Blind review packets**: Published separately at [tacticodotsi/recall-relay-ledge35-pilot](https://github.com/tacticodotsi/recall-relay-ledge35-pilot) (`runs/helium-bge-50/review/review.json` and `runs/helium-lexical-50/review/review.json`). `key.private.json` and unblinded `answers.jsonl` remain withheld locally until blind grading is reconciled.

## Reproduction & Cleanup
Recalculate comparisons from the repository root:

```sh
python relay.py compare results/tactico-ledge35/atmem-local results/tactico-ledge35/ledge-3.5-passive-bge
python relay.py compare results/tactico-ledge35/atmem-local results/tactico-ledge35/ledge-3.5-passive-lexical
```

For permitted operators with LEDGE 3.5 access:

```sh
export MOMENTUM_ASSETS_DIR=/path/to/bge-small-en-v1.5-assets
export LEDGE_RELAY_CMD='["/path/to/ledge-venv/bin/python","/path/to/recall_relay_wrapper.py","--profile","bge"]'
python smoke.py adapters/ledge.py
python relay.py run adapters/ledge.py runs/ledge-bge-50
```

Cleanup: each LEDGE wrapper invocation uses only in-memory per-case state (no persistent DB or disk cache), so removing `runs/` cleans all generated artifacts.

## Limitations & Notes
- Exploratory 50-question public pilot; no superiority claim is made.
- Embedding (`ledge-3.5-passive-bge`) and no-embedding (`atmem-local`, `ledge-3.5-passive-lexical`) profiles are reported separately per `PROTOCOL.md`.
- `ledge-3.5-passive-bge` encodes passages on CPU inside `search_ms` with no cross-case cache, increasing search latency relative to pre-indexed setups.
