# AI memory leaderboard

**[Submit your system](JOIN.md)** · [Rules](../../PROTOCOL.md) · [Exact settings](../../systems/README.md) · [Data](https://huggingface.co/datasets/atmem/recall-relay-leaderboard) · [Challenge a mark](https://github.com/aetna000/recall-relay/issues/new?template=2-challenge.yml)

Standard v1 · 50 questions · updated 26 December 2026

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="scores-dark.svg">
  <img src="scores-light.svg" alt="One graph of correct answers, time to save and AI cost for each system. The same numbers are in the table below.">
</picture>

**How to read it:** higher means more correct answers, further left means faster saving, and a smaller bubble means a lower AI cost.

<!-- leaderboard:start -->
| Rank | System | Correct | Time to save | Time to search | AI cost | How it remembers |
|:---:|---|---:|---:|---:|---:|---|
| 1 | **Mem0** 2.2.1 | **44/50** (88%) | 8.4 min | 1.3 s | $3.00 | AI writes memories |
| 2 | **AtMem** 2.9.3 | **42/50** (84%) | 0.75 s | 0.09 s | $0.33 | Original messages |
| 2 | **Supermemory** local 0.0.9 | **42/50** (84%) | 2.8 min | 0.68 s | about $6.20 | AI writes memories |
| 4 | **Hindsight** 1.4.1 | **38/50** (76%) | 17 min | 3.6 s | about $12.50 | AI writes memories |
| 5 | **LEDGE** 3.5 packer | **37/50** (74%) | 10.3 s\* | 0.57 s\* | $0.36 | Original messages |
<!-- leaderboard:end -->

Time to save is for one history of about 48 conversations. AI cost covers all 50 questions.

\*LEDGE was timed by TACTICO on [their Windows computer](../tactico-ledge35/session-packer/README.md). The others ran on our Mac, so compare those times with care.

## Cost and search in detail

| 50 questions | Mem0 | AtMem | Supermemory | Hindsight | LEDGE |
|---|---:|---:|---:|---:|---:|
| AI cost to save 2,391 conversations | $2.58 | $0 | about $5.80 | about $12.10 | $0 |
| AI cost to answer | $0.42 | $0.33 | $0.40 | $0.42 | $0.36 |
| First result right | 46 | 43 | 45 | 46 | 33 |
| A right one in the top five | 49 | 49 | 46 | 48 | 48 |
| All right ones in the top five | 46 | 44 | 44 | 42 | 40 |

The last three rows count questions where the search returned the right conversations. Hindsight's AI-written summaries do not name their conversation, so its search rows may be slightly low. LEDGE's session packer spreads its results over more conversations, which changes the order: the first result is right less often, and the top five more often.

**Is the gap real?** AtMem against each system, exact two-sided McNemar test: Mem0 p = 0.69, Supermemory p = 1, Hindsight p = 0.34, LEDGE p = 0.18.

## By type of question

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="types-dark.svg">
  <img src="types-light.svg" alt="Correct answers by question type. The same numbers are in the table below.">
</picture>

| Type | N | Mem0 | AtMem | Supermemory | Hindsight | LEDGE |
|---|---:|---:|---:|---:|---:|---:|
| Multiple sessions | 10 | 8 | 8 | 9 | 6 | 8 |
| Temporal reasoning | 10 | 10 | 7 | 8 | 9 | 4 |
| Knowledge updates | 9 | 9 | 8 | 8 | 8 | 8 |
| User facts | 8 | 7 | 8 | 7 | 7 | 7 |
| Assistant facts | 7 | 6 | 7 | 6 | 4 | 7 |
| Preferences | 6 | 4 | 4 | 4 | 4 | 3 |

## How these five were run

Versions, models and every changed setting are in [Exact settings](../../systems/README.md).

| System | Version | What it returns |
|---|---|---|
| Mem0 | mem0ai 2.2.1, free version | memories written by GPT-6 Luna |
| AtMem | 2.9.3, embeddings and AI features off | original messages |
| Supermemory | local server 0.0.9 | memories written by GPT-6 Luna, and original text |
| Hindsight | hindsight-all 1.4.1 | facts and summaries written by GPT-6 Luna, and original text |
| LEDGE | 3.5 with session packer and BGE embeddings, [TACTICO's own run](../tactico-ledge35/session-packer/README.md) | original messages |

- **Marking:** blind, by an AI model, Claude, which also ran the test for the AtMem team, following [PROTOCOL.md](../../PROTOCOL.md). The marks were saved before the key was used. The first round had AtMem, Supermemory, the first Mem0 run and LEDGE's earlier version. The second round had AtMem, Supermemory, Hindsight and the final Mem0 run. LEDGE's new version was marked in a third round, mixed with Mem0, Supermemory and Hindsight answers. Every repeated answer got the same mark each time.
- **Costs:** what OpenRouter charged. Mem0's was recorded directly. Hindsight's is scaled up from 27 measured questions, and Supermemory's is what remained of the shared bill. Computer time is not included.
- **Times:** medians over the 50 questions, until everything was saved and ready to search. Mem0, AtMem, Supermemory and Hindsight ran on the same Mac (Apple M2). AtMem ran alone, one question at a time. The other three ran several questions at once and partly side by side, and wait for an online model, so they could be faster on their own.
- **How they saved:** Mem0 took one conversation at a time, Hindsight eight at a time, and Supermemory all together. Hindsight had stored its facts after about 2 minutes and spent the rest writing summaries.
- **AtMem was developed with some of these public questions in earlier tests.** We do not know whether the other systems were.

## Two date fixes

These conversations are from the past, and two systems assumed they were happening today.

| System | Problem | Fix | Before | After |
|---|---|---|---:|---:|
| Mem0 | the free version dates every memory with today's date | set its clock to each conversation's date and ran all 50 again | 37 | 44 |
| Supermemory | "lately" and "past two months" are counted from today, which emptied two searches | repeated those two, counting from the question's date | 41 | 42 |

The Mem0 rerun was decided after its first score was known, with the rule that the new score would replace the old one whatever it was.

## LEDGE's two versions

TACTICO sent a newer run with LEDGE's session packer, and it replaces the first one here. The new one gets five more questions right and four others wrong.

| | Correct | Time to save | Time to search |
|---|---:|---:|---:|
| [First run](../atmem-vs-ledge/README.md) | 36 | 0.35 s | 12.6 s |
| [With session packer](entries/ledge-3-5-session-packer) | 37 | 10.3 s | 0.57 s |

The first run was timed on a Linux computer and the new one on Windows. TACTICO also marked the new version's answers from a different reader setup and got a provisional 38.

## Close calls

- "32 or 33" was marked wrong where the answer is 33. Accepting it would give Mem0 45 and Hindsight 39.
- "A Pilsner" was marked wrong where the answer is "Pilsner or Lager". Accepting it would give Hindsight one more.
- **One mark was changed after the names were known.** LEDGE answered "about 9 to 10 months" where the answer is 9 months. It was first marked wrong, which gave LEDGE 36. TACTICO's own score made us look again, and we now accept it, because the user had said "about 9 months". The other four systems answered 9 months, so no other score changed.
- LEDGE named two model vehicles, without saying which is current, where the answer is the Ford F-150. That was marked wrong. Accepting it would give LEDGE 38.

## Data

Search results, answers and marks for Mem0, Supermemory and Hindsight are on [Hugging Face](https://huggingface.co/datasets/atmem/recall-relay-leaderboard). LEDGE's are in [its entry](entries/ledge-3-5-session-packer), with [its search results](../tactico-ledge35/session-packer/search.jsonl). AtMem's answers and the first LEDGE run's are in [their blind file](../atmem-vs-ledge/README.md), without names.

Marked files, SHA-256:

- First round `ca45dc6bc4a8c33d362547c5e4468cdb13f10fb32f989998a6bbb7f935c47039`
- Second round `5c8e935487470f91df88d8eaa73022b3cf991381c02ba9289bc0b8b6d641e9cc`
- Third round `a910cfcebff217cee927ffdf3b840fff0b45ec434156dae80a8c49bce6288470`

The numbers behind the charts and tables are in [scores.json](scores.json). New entries go in [entries/](entries), with their answers and marks.
