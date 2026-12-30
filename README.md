<div align="center">

# Recall Relay

**The open leaderboard for AI memory systems**

Same conversations. Same 50 questions. Same reader. Answers marked blind.

[![Checks](https://github.com/aetna000/recall-relay/actions/workflows/checks.yml/badge.svg)](https://github.com/aetna000/recall-relay/actions/workflows/checks.yml)
[![Standard](https://img.shields.io/badge/standard-v1-257de0)](PROTOCOL.md)
[![Data on Hugging Face](https://img.shields.io/badge/data-Hugging%20Face-f2a600)](https://huggingface.co/datasets/atmem/recall-relay-leaderboard)
[![License](https://img.shields.io/badge/license-Apache--2.0-008a17)](LICENSE)
[![Submissions open](https://img.shields.io/badge/submissions-open-f47230)](results/leaderboard/JOIN.md)

[**Leaderboard**](results/leaderboard/README.md) · [**Submit a system**](results/leaderboard/JOIN.md) · [**Rules**](PROTOCOL.md) · [**Exact settings**](systems/README.md) · [**Questions**](pilot/QUESTIONS.md)

</div>

<a href="results/leaderboard/README.md"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/leaderboard/scores-dark.svg">
  <img src="results/leaderboard/scores-light.svg" alt="One graph of correct answers, time to save and AI cost for each memory system. The same numbers are in the table below.">
</picture></a>

**How to read it:** higher means more correct answers, further left means faster saving, and a smaller bubble means a lower AI cost.

## Leaderboard

<!-- leaderboard:start -->
| Rank | System | Correct | Time to save | Time to search | AI cost | How it remembers |
|:---:|---|---:|---:|---:|---:|---|
| 1 | **Mem0** 2.2.1 | **44/50** (88%) | 8.4 min | 1.3 s | $3.00 | AI writes memories |
| 2 | **LEDGE** 3.7 | **43/50** (86%) | 0.14 s\* | 5.5 s\* | $0.42 | Original messages |
| 3 | **AtMem** 2.9.5 | **42/50** (84%) | 1.1 s | 0.12 s | $0.33 | Original messages |
| 3 | **Supermemory** local 0.0.9 | **42/50** (84%) | 2.8 min | 0.68 s | about $6.20 | AI writes memories |
| 5 | **Hindsight** 1.4.1 | **38/50** (76%) | 17 min | 3.6 s | about $12.50 | AI writes memories |
<!-- leaderboard:end -->

Time to save is for one history of about 48 conversations. AI cost covers all 50 questions. \*LEDGE ran on another computer.

[Results by question type, search accuracy and method →](results/leaderboard/README.md)

## What it measures

An AI agent talked to someone for weeks. Now that person asks: *"Which device did I set up first, the smart thermostat or the mesh network?"* Can the memory system find the right conversations, and does that lead to the right answer?

| | Measure | How |
|---|---|---|
| **Accuracy** | correct answers out of 50 | the same model answers from what each system found, and the answers are marked without names |
| **Speed** | time to save, time to search | until everything is saved and ready to search |
| **Cost** | AI cost in USD | saving all 50 histories, plus answering |

## How it works

```mermaid
flowchart LR
    A["50 histories<br/>2,391 conversations"] --> B["Your memory system<br/>saves and searches"]
    B --> C["First 16,000 bytes<br/>of its results"]
    C --> D["Gemini Helium<br/>answers"]
    D --> E["Names hidden,<br/>answers marked"]
    E --> F["Leaderboard"]
```

## The standard

Everything except the memory system stays the same.

| | Standard v1 |
|---|---|
| **Questions** | 50 fixed questions from LongMemEval-S, checked by SHA-256 |
| **Model that writes memories** | `openai/gpt-6-luna` through OpenRouter, or no model |
| **Model that answers** | `google/gemini-helium` through OpenRouter, served by Google AI Studio only |
| **Reader settings** | temperature 0, low reasoning, at most 1,024 tokens, no tools |
| **Evidence** | the first 16,000 bytes your system returns |
| **Marking** | blind, with one written rule for every system |

[Full rules](PROTOCOL.md) · [Versions and settings of every system](systems/README.md)

## Submit your system

You need Python 3.10 or newer, an [OpenRouter](https://openrouter.ai) key, and about $0.45 for the answers.

```sh
git clone https://github.com/aetna000/recall-relay.git
cd recall-relay
python3 leaderboard.py export runs/questions.jsonl          # 1. get the conversations
# 2. save and search them with your system, and write runs/search.jsonl
python3 leaderboard.py answer runs/search.jsonl results/leaderboard/entries/your-system   # 3. get the answers
python3 leaderboard.py check                                # 4. fill in entry.json, then check it
```

Then open a pull request. We mark your answers blind and add your system **whatever the score**.

**[Read the submission guide →](results/leaderboard/JOIN.md)**

## Run a system yourself

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install atmem==2.9.5
python systems/run_atmem.py runs/questions.jsonl runs/atmem
```

This one is free and takes a few minutes. [`systems/`](systems/README.md) has the scripts and settings for Mem0, Supermemory and Hindsight too.

## What's in this repo

| Path | What it is |
|---|---|
| [`results/leaderboard/`](results/leaderboard/README.md) | the leaderboard, charts, entries and submission guide |
| [`systems/`](systems/README.md) | how each system was run, with versions and settings |
| [`leaderboard.py`](leaderboard.py) | the submission tool |
| [`PROTOCOL.md`](PROTOCOL.md) | the rules |
| [`pilot/`](pilot/QUESTIONS.md) | the 50 questions |
| [`results/`](results/README.md) | all other published runs |
| [`relay.py`](relay.py), [`adapters/`](adapters), [`PARTNER.md`](PARTNER.md), [`HELIUM.md`](HELIUM.md) | the paired track, for comparing two systems in detail |

## Good to know

- **Who runs this:** the team behind [AtMem](https://github.com/aetna000/atmem), which is on the board. That is why answers are marked blind, new marks are published, and [anyone can challenge one](https://github.com/aetna000/recall-relay/issues/new?template=2-challenge.yml).
- **Who does the marking:** AI models, working for the AtMem team. Claude marked Mem0, Supermemory and Hindsight, and also ran those tests. Claude and GPT-6.3 Astra each marked LEDGE 3.7 and AtMem 2.9.5.
- **AtMem's setting:** search by meaning is off, the same as in its earlier entry. [Results for both settings](results/leaderboard/README.md#atmems-two-settings).
- **Close scores:** with 50 questions, a gap of two or three can be chance.
- **Public questions:** any system may have been tuned on them. AtMem used some in earlier tests.
- **Endorsement:** TACTICO ran LEDGE and shared its search results. The makers of the other systems have not endorsed their results.

## Contribute

You can submit a system, repeat a run, challenge a mark or improve the tools. Start with [CONTRIBUTING](CONTRIBUTING.md), and please follow the [code of conduct](CODE_OF_CONDUCT.md). For security problems, see [SECURITY](SECURITY.md).

## Cite

Please cite the [LongMemEval paper](https://arxiv.org/abs/2410.10813), which the questions come from. To cite this leaderboard, use [CITATION.cff](CITATION.cff) or **Cite this repository** on GitHub.

## License

Code and documentation are © 2026 AtMem.Ai contributors, under [Apache-2.0](LICENSE). The questions are from [LongMemEval](https://github.com/xiaowu0162/LongMemEval) by Di Wu et al., under [MIT](pilot/LICENSE-LongMemEval). Each memory system and model keeps its own terms.
