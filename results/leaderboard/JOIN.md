# Submit a memory system

Anyone can submit: the makers of a system, or anyone who uses it. You run the system, and we mark the answers without seeing names. Your system goes on the board whatever the score.

**What you need:** Python 3.10 or newer, an [OpenRouter](https://openrouter.ai) key, and about $0.45 for the answers. Your system's own AI use costs extra. For the systems we ran, that was between $0 and about $12.

## The standard settings

These are the same for everyone, so the board compares memory systems and not models.

| | Use this |
|---|---|
| Model for anything your system does with AI | `openai/gpt-6-luna` through OpenRouter |
| Model that writes the answers | `google/gemini-helium`, which `leaderboard.py` sets up for you |
| Embeddings and reranker | your choice, stated in your entry |
| Questions | all 50, with one version and one set of settings |
| Results | up to 16,000 bytes are read, best first |

If your system can't use GPT-6 Luna, [ask first](https://github.com/aetna000/recall-relay/issues/new?template=1-system.yml). The [exact settings](../../systems/README.md) of the systems already on the board are a good example to copy.

## 1. Get the conversations

```sh
git clone https://github.com/aetna000/recall-relay.git
cd recall-relay
python3 leaderboard.py export runs/questions.jsonl
```

The first time, this downloads about 265 MB. You get one line per question:

```json
{"id": "6c49646a", "question": "...", "date": "2023/05/30 (Tue) 22:17", "turns": [{"id": "s000t000", "session": "s000", "date": "2023/05/20 (Sat) 08:34", "role": "user", "text": "..."}]}
```

## 2. Save and search

For each line:

1. Start with an empty memory.
2. Save all the `turns`. Don't let your system see the `question` yet.
3. Wait until everything is ready to search, and stop the clock.
4. Search once with the `question`, and time that too.

Write one line per question to `runs/search.jsonl`, best result first:

```json
{"id": "6c49646a", "save_seconds": 41.2, "search_seconds": 0.35, "items": [{"text": "what your system returned", "session": "s000", "date": "2023/05/20 (Sat) 08:34"}]}
```

Each item needs `text`. Add `session` and `date` if you have them, because the reader sees them too.

**Check your dates.** These conversations are from the past. If your system assumes everything happened today, it will lose points. Mem0 went from 37 to 44 when we fixed this. Give each turn's `date` when saving, and the question's `date` when searching.

You can start from one of our scripts in [`systems/`](../../systems). They handle the files, the timing and restarts for you.

## 3. Get the answers

```sh
export OPENROUTER_API_KEY=...
python3 leaderboard.py answer runs/search.jsonl results/leaderboard/entries/your-system
```

This makes 50 calls. If it stops, run it again and it carries on. Don't edit the answers.

## 4. Fill in `entry.json`

| Field | What to write |
|---|---|
| `name` | the name for the graph, 2 to 20 characters |
| `version` | the exact version |
| `memory` | `ai` if a model writes the memories, `original` if you keep the messages |
| `llm` | `openai/gpt-6-luna`, or `none` |
| `embeddings` | the embedding model, or `none` |
| `hardware` | the computer, such as `Mac, Apple M2, 16 GB` |
| `save_usd` | the AI cost of saving all 50 histories, or 0 |
| `contact` | your GitHub name |
| `how_to_run` | settings and commands, or a link, so someone else can repeat it |
| `reader`, `read_usd`, `save_seconds`, `search_seconds` | filled in for you. The times are medians |

In `how_to_run`, also say whether you make the system, how many questions ran at once, and whether it was tuned on LongMemEval.

Then check it:

```sh
python3 leaderboard.py check
```

## 5. Open a pull request

Include your folder with `entry.json` and `answers.json`, and attach or link to `search.jsonl`. Leave out API keys and private data.

## What happens next

1. **We check it.** The answers have to match your search results, and the settings have to match the standard.
2. **We mark it.** Your answers are mixed with another system's, the names are hidden, and [one written rule](../../PROTOCOL.md#marking) applies to all of them. We say who or what did the marking.
3. **We publish the marks.** Every mark goes in your folder. If you disagree with one, [challenge it](https://github.com/aetna000/recall-relay/issues/new?template=2-challenge.yml).
4. **You're on the board.** The graph and tables are updated.

To update an entry, open a new pull request with the new version.

## For maintainers

```sh
python leaderboard.py packet runs/marking results/leaderboard/entries/one results/leaderboard/entries/two
# Set every "correct" value in runs/marking/to-mark.json. Don't open the key.
python leaderboard.py score runs/marking results/leaderboard/entries/one --marked-by "who or what"
pip install matplotlib
python results/leaderboard/chart.py
python leaderboard.py check
```
