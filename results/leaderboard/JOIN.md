# Add your memory system

Anyone can join: a company, an open-source project, or a user of either. You run your system, and we mark the answers without seeing names. It costs about $0.45 in Gemini calls, plus whatever AI your system uses.

## 1. Get the conversations

```sh
git clone https://github.com/aetna000/recall-relay.git
cd recall-relay
python3 leaderboard.py export runs/questions.jsonl
```

This downloads about 265 MB the first time. The file has 50 lines, one per question:

```json
{"id": "6c49646a", "question": "...", "date": "2023/05/30 (Tue) 10:00", "turns": [{"id": "s000t000", "session": "s000", "date": "2023/05/01 (Mon) 09:12", "role": "user", "text": "..."}]}
```

## 2. Save and search with your system

For each line, start with an empty memory, save all the `turns`, then search once with the `question`. Write one line per question to `runs/search.jsonl`, best result first:

```json
{"id": "6c49646a", "items": [{"text": "what your system returned", "session": "s000", "date": "2023/05/01 (Mon) 09:12"}]}
```

Only `text` is required. Also time each question: how long until everything is saved and ready to search, and how long the search takes. The reader sees the first 16,000 bytes.

**Check your dates.** These conversations are from the past. If your system assumes everything happened today, it will lose points. Give it each turn's own `date` when saving, and the question's `date` when searching.

## 3. Get the answers

The same Gemini Helium reader answers for every system. You need an [OpenRouter](https://openrouter.ai) key.

```sh
export OPENROUTER_API_KEY=...
python3 leaderboard.py answer runs/search.jsonl results/leaderboard/entries/your-system
```

If it stops, run it again and it carries on.

## 4. Fill in `entry.json`

| Field | What to write |
|---|---|
| `name` | the name for the graph, up to 20 characters |
| `version` | the exact version you ran |
| `memory` | `ai` if a model writes the memories, `original` if you keep the messages |
| `save_usd` | what the AI calls cost to save all 50 histories, or 0 |
| `read_usd` | already filled in |
| `save_seconds` | median time to save one history, until it is ready to search |
| `search_seconds` | median time for one search |
| `contact` | your GitHub name |
| `how_to_run` | computer, settings and commands, or a link, so someone else can repeat it |

Say in `how_to_run` if you have tuned your system on LongMemEval.

## 5. Open a pull request

```sh
python3 leaderboard.py check
```

Then open a pull request with your folder, which holds `entry.json` and `answers.json`. Attach `search.jsonl` or link to it, so we can check the answers against it. Please leave API keys and private data out.

## What happens next

1. We mix your answers with another system's, hide the names, and mark them using [the scoring rules](../../PROTOCOL.md). We say who or what did the marking.
2. We add your marks for every question to your folder, and you can challenge any of them in the pull request.
3. Your system goes on the graph, whatever the score.

One entry per system and version. To update yours, open a new pull request. The AtMem team runs this leaderboard and has its own system on it, so all marks for new entries are public.

## For maintainers

```sh
python leaderboard.py packet runs/marking results/leaderboard/entries/one results/leaderboard/entries/two
# set every "correct" value in runs/marking/to-mark.json, without opening the key
python leaderboard.py score runs/marking results/leaderboard/entries/one --marked-by "who or what"
python results/leaderboard/chart.py
```
