# Exact settings

How each system on the [leaderboard](../results/leaderboard/README.md) was run. Anything not listed was left at its default.

## The same for every system

| | Value |
|---|---|
| Dataset | [`xiaowu0162/longmemeval-cleaned`](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned), revision `98d7416c24c778c2fee6e6f3006e7a073259d48f`, `longmemeval_s_cleaned.json` |
| Dataset SHA-256 | `d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442` |
| Questions | the 50 in [`pilot/questions.json`](../pilot/questions.json) |
| Reader | `google/gemini-helium` through OpenRouter, provider `google-ai-studio`, no fallback |
| Reader settings | temperature 0, reasoning effort `low`, `max_tokens` 1024, no tools ([`helium.py`](../helium.py)) |
| Prompt | `relay-v1` ([`answer_prompt` in `relay.py`](../relay.py)) |
| Evidence | first 16,000 UTF-8 bytes of the results, in the system's own order |

## Each system

| | Mem0 | Supermemory | Hindsight | AtMem | LEDGE |
|---|---|---|---|---|---|
| **Version** | `mem0ai` 2.2.1, open source | local server 0.0.9, SDK 5.0.1 | `hindsight-all` 1.4.1 | `atmem` 2.9.5 | 3.7 (Momentum), commit `d06bd0b` |
| **Model that writes memories** | `openai/gpt-6-luna` | `openai/gpt-6-luna` | `openai/gpt-6-luna` | none | none |
| **Embeddings** | `openai/text-embedding-3-small`, 1,536 dimensions | `baai/bge-base-en-v1.5`, 768 dimensions | `BAAI/bge-small-en-v1.5`, 384 dimensions, run locally | none | `BAAI/bge-small-en-v1.5`, uint8 ONNX, run locally |
| **Reranker** | none | default | `hindsight-ai/hs-rerank-1`, run locally | none | none listed |
| **Store** | Qdrant, on disk | built in | built-in PostgreSQL | SQLite | SQLite |
| **Saved as** | one conversation at a time | all conversations in one batch | batches of 8 conversations | one message at a time | not stated, most embeddings made during the search |
| **Dates given** | its clock is set to each conversation's date | `date` on each document | `timestamp` on each item, and the question's date when searching | in the results only | `date` on each message |
| **Results asked for** | 100 | 100 | default, with original text included | 10 messages | messages and excerpts, best conversation first |
| **Questions at once** | 4 | several | 4 | 1 | 1 |
| **Computer** | Mac, Apple M2 | Mac, Apple M2 | Mac, Apple M2 | Mac, Apple M2 | Windows, x86_64 |
| **Script** | [`run_mem0.py`](run_mem0.py) | [`run_supermemory.py`](run_supermemory.py) | [`run_hindsight.py`](run_hindsight.py) | [`run_atmem.py`](run_atmem.py) | TACTICO's own |

All models written with a slash, except the ones run locally, were called through OpenRouter.

### Changes we made

- **Mem0:** the open source version dates every memory with today. The script gives it a clock set to each conversation's date. Without that it scored 37 instead of 44. The date is also written at the top of each conversation.
- **Supermemory, long texts:** the embedding model stops at 512 tokens. Texts over that were trimmed at the end, by a small proxy between the server and OpenRouter.
- **Supermemory, two searches:** its search counts "lately" and "past two months" from today, which emptied two searches (`gpt4_d6585ce8` and `6b7dfb22`). We repeated them without those words, using its own date filter counted from the question's date. Without that it scored 41 instead of 42.
- **AtMem** returns whole messages, so its evidence was often shorter than the limit: 13,646 bytes on average, and 15,664 for LEDGE, which also returns excerpts.
- **AtMem, search by meaning:** off (`auto_vectors=False`). It is on by default.

## Run them

First export the questions:

```sh
python3 leaderboard.py export runs/questions.jsonl
```

Each script writes `search.jsonl` with the times included. If a run stops, the same command carries on. Use a separate environment for each system, and add `--limit 1` to try one question first.

### AtMem (free, a few minutes)

```sh
pip install atmem==2.9.5
python systems/run_atmem.py runs/questions.jsonl runs/atmem
```

With search by meaning on (under an hour):

```sh
ollama pull nomic-embed-text
python relay.py run adapters/atmem_semantic.py runs/atmem-meaning-on
```

### Mem0 (about $2.60, about 2 hours)

```sh
pip install mem0ai==2.2.1 openai qdrant-client
export OPENROUTER_API_KEY=...
python systems/run_mem0.py runs/questions.jsonl runs/mem0
```

### Hindsight (about $12, 3 to 4 hours)

```sh
pip install hindsight-all==1.4.1
export OPENROUTER_API_KEY=...
python systems/run_hindsight.py runs/questions.jsonl runs/hindsight
```

### Supermemory (about $6, about 2 hours)

Install the [Supermemory local server](https://supermemory.ai/docs) 0.0.9 and start it with these settings:

```sh
export OPENAI_BASE_URL=https://openrouter.ai/api/v1
export OPENAI_API_KEY=...                       # your OpenRouter key
export OPENAI_MODEL=openai/gpt-6-luna
export SUPERMEMORY_EMBEDDING_PROVIDER=openai-compatible
export SUPERMEMORY_EMBEDDING_BASE_URL=https://openrouter.ai/api/v1
export SUPERMEMORY_EMBEDDING_MODEL=baai/bge-base-en-v1.5
export SUPERMEMORY_EMBEDDING_DIMENSIONS=768
export SUPERMEMORY_INGEST_CONCURRENCY=16
export SUPERMEMORY_DATA_DIR=./runs/supermemory-data
supermemory-server
```

Then, in another terminal:

```sh
pip install supermemory==5.0.1
export SUPERMEMORY_LOCAL_KEY=$(cat runs/supermemory-data/api-key)
python systems/run_supermemory.py runs/questions.jsonl runs/supermemory
```

These commands go straight to OpenRouter, so any text over 512 tokens will be refused and the script will report that question as failed. Trim long texts as described above.

## About these scripts

They are tidied versions of the ones used for the published scores, with the same calls and settings. The AtMem script returns the same results as the published run on all 50 questions. The other three were tested on small examples after tidying, not rerun in full. AI-written memories also vary a little from run to run.
