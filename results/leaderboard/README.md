# AI memory leaderboard

**[Submit your system](JOIN.md)** · [Rules](../../PROTOCOL.md) · [Exact settings](../../systems/README.md) · [Data](https://huggingface.co/datasets/atmem/recall-relay-leaderboard) · [Challenge a mark](https://github.com/aetna000/recall-relay/issues/new?template=2-challenge.yml)

Standard v1 · 50 questions · updated 30 December 2026

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="scores-dark.svg">
  <img src="scores-light.svg" alt="One graph of correct answers, time to save and AI cost for each system. The same numbers are in the table below.">
</picture>

**How to read it:** higher means more correct answers, further left means faster saving, and a smaller bubble means a lower AI cost. The best result in each category is underlined.

<!-- leaderboard:start -->
| Rank | System | Correct | Time to save | Time to search | AI cost | How it remembers |
|:---:|---|---:|---:|---:|---:|---|
| 1 | **Mem0** 2.2.1 | **44/50** (88%) | 8.4 min | 1.3 s | $3.00 | AI writes memories |
| 2 | **LEDGE** 3.7 | **43/50** (86%) | 0.14 s\* | 5.5 s\* | $0.42 | Original messages |
| 3 | **AtMem** 2.9.5 | **42/50** (84%) | 1.1 s | 0.12 s | $0.33 | Original messages |
| 3 | **Supermemory** local 0.0.9 | **42/50** (84%) | 2.8 min | 0.68 s | about $6.20 | AI writes memories |
| 5 | **Hindsight** 1.4.1 | **38/50** (76%) | 17 min | 3.6 s | about $12.50 | AI writes memories |
<!-- leaderboard:end -->

Time to save is for one history of about 48 conversations. AI cost covers all 50 questions.

\*LEDGE was timed by TACTICO on their Windows computer. The others ran on our Mac, so compare those times with care. LEDGE does most of its work during the search, so look at both times: 5.6 s together, against 1.2 s for AtMem.

## Cost and search in detail

| 50 questions | Mem0 | LEDGE | AtMem | Supermemory | Hindsight |
|---|---:|---:|---:|---:|---:|
| AI cost to save 2,391 conversations | $2.58 | $0 | $0 | about $5.80 | about $12.10 |
| AI cost to answer | $0.42 | $0.42 | $0.33 | $0.40 | $0.42 |
| First result right | 46 | 45 | 43 | 45 | 46 |
| A right one in the top five | 49 | 49 | 49 | 46 | 48 |
| All right ones in the top five | 46 | 46 | 44 | 44 | 42 |

The last three rows count questions where the search returned the right conversations. Hindsight's AI-written summaries do not name their conversation, so its search rows may be slightly low.

**Is the gap real?** With 50 questions, none of these gaps is clear of chance. Exact two-sided McNemar test:

| | Mem0 | LEDGE 3.7 | Supermemory | Hindsight |
|---|---:|---:|---:|---:|
| AtMem 2.9.5 against | p = 0.69 | p = 1 | p = 1 | p = 0.34 |
| LEDGE 3.7 against | p = 1 | | p = 1 | p = 0.23 |

## By type of question

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="types-dark.svg">
  <img src="types-light.svg" alt="Correct answers by question type. The same numbers are in the table below.">
</picture>

| Type | N | Mem0 | LEDGE | AtMem | Supermemory | Hindsight |
|---|---:|---:|---:|---:|---:|---:|
| Multiple sessions | 10 | 8 | 8 | 8 | 9 | 6 |
| Temporal reasoning | 10 | 10 | 8 | 7 | 8 | 9 |
| Knowledge updates | 9 | 9 | 9 | 8 | 8 | 8 |
| User facts | 8 | 7 | 8 | 8 | 7 | 7 |
| Assistant facts | 7 | 6 | 5 | 7 | 6 | 4 |
| Preferences | 6 | 4 | 5 | 4 | 4 | 4 |

## How these five were run

Versions, models and every changed setting are in [Exact settings](../../systems/README.md).

| System | Version | What it returns |
|---|---|---|
| Mem0 | mem0ai 2.2.1, free version | memories written by GPT-6 Luna |
| AtMem | 2.9.5, [search by meaning off](#atmems-two-settings), AI features off | original messages |
| Supermemory | local server 0.0.9 | memories written by GPT-6 Luna, and original text |
| Hindsight | hindsight-all 1.4.1 | facts and summaries written by GPT-6 Luna, and original text |
| LEDGE | 3.7 (Momentum), commit `d06bd0b`, with BGE embeddings, TACTICO's own run | original messages |

- **Marking:** blind, by an AI model, Claude, which also ran the test for the AtMem team, following [PROTOCOL.md](../../PROTOCOL.md). The marks were saved before the key was used. The first round had AtMem, Supermemory, the first Mem0 run and LEDGE's earlier version. The second round had AtMem, Supermemory, Hindsight and the final Mem0 run. LEDGE 3.5's packer version was marked in a third round, mixed with Mem0, Supermemory and Hindsight answers. Every repeated answer got the same mark each time.
- **Marking, fourth round:** LEDGE 3.7 and AtMem 2.9.5 with search by meaning on and off. The answers with it off are the ones published for 2.9.3. Two AI models from different families, GPT-6.3 Astra and Claude, marked them separately and agreed on 148 of 150. Claude settled the other two before the names were shown. The answers with it off scored 42, as they did before. With GPT-6.3 Astra's marks alone, LEDGE has 43, and AtMem has 41 with it off and 37 with it on.
- **Costs:** what OpenRouter charged. Mem0's was recorded directly. Hindsight's is scaled up from 27 measured questions, and Supermemory's is what remained of the shared bill. Computer time is not included.
- **Times:** medians over the 50 questions, until everything was saved and ready to search. Mem0, AtMem, Supermemory and Hindsight ran on the same Mac (Apple M2). AtMem ran alone, one question at a time. The other three ran several questions at once and partly side by side, and wait for an online model, so they could be faster on their own.
- **How they saved:** Mem0 took one conversation at a time, Hindsight eight at a time, and Supermemory all together. Hindsight had stored its facts after about 2 minutes and spent the rest writing summaries.
- **Earlier use of these public questions:** AtMem used some of them in earlier tests. TACTICO says LongMemEval was used in developing LEDGE, with no tuning on these 50 questions. We do not know about the other systems.

## Two date fixes

These conversations are from the past, and two systems assumed they were happening today.

| System | Problem | Fix | Before | After |
|---|---|---|---:|---:|
| Mem0 | the free version dates every memory with today's date | set its clock to each conversation's date and ran all 50 again | 37 | 44 |
| Supermemory | "lately" and "past two months" are counted from today, which emptied two searches | repeated those two, counting from the question's date | 41 | 42 |

The Mem0 rerun was decided after its first score was known, with the rule that the new score would replace the old one whatever it was.

## AtMem's two settings

AtMem can search by words alone, or by meaning as well, which is its default. We ran 2.9.5 both ways and report both. The entry keeps the setting of the 2.9.3 entry, a choice we made after seeing both scores.

| AtMem 2.9.5 | Correct | Key messages found | Time to save | Time to search |
|---|---:|---:|---:|---:|
| [Search by meaning off](../atmem-2.9.5/meaning-off) (this entry) | 42 | 68 of 84 | 1.06 s | 0.12 s |
| [Search by meaning on](../atmem-2.9.5/meaning-on) (default) | 38 | 67 of 84 | 51 s | 0.54 s |

- **Same answers as 2.9.3:** with it off, 2.9.5 ranks all 50 questions exactly as 2.9.3 did. The reader's prompts are identical, so the entry uses the answers it gave then.
- **Is the gap real?** It could be chance (p = 0.29), and both settings found about the same number of key messages. [The same test on 2.9.3](../atmem-embeddings-off-on/README.md) also gave 42 against 38.
- **With it on:** AtMem embeds up to 500 messages by itself. Ten of the 50 histories are longer, and the test script embedded those. The Mac was in use during that run, so its times may be high.

## LEDGE's versions

TACTICO has sent three runs, and the newest one is on the board.

| | Correct | Time to save | Time to search |
|---|---:|---:|---:|
| [3.5, first run](../atmem-vs-ledge/README.md) | 36 | 0.35 s | 12.6 s |
| [3.5 with session packer](entries/ledge-3-5-session-packer) | 37 | 10.3 s | 0.57 s |
| [3.7](entries/ledge-3-7) | 43 | 0.14 s | 5.5 s |

The first run was timed on a Linux computer and the others on Windows. LEDGE 3.7 makes most of its embeddings during the search, so its search time includes them. TACTICO also marked the session packer answers from a different reader setup and got a provisional 38.

## Close calls

- "32 or 33" was marked wrong where the answer is 33. Accepting it would give Mem0 45 and Hindsight 39.
- "A Pilsner" was marked wrong where the answer is "Pilsner or Lager". Accepting it would give Hindsight one more.
- **One mark was changed after the names were known.** LEDGE 3.5 answered "about 9 to 10 months" where the answer is 9 months. It was first marked wrong, which gave LEDGE 3.5 36. TACTICO's own score made us look again, and we now accept it, because the user had said "about 9 months". The other four systems answered 9 months, so no other score changed.
- LEDGE 3.5 named two model vehicles, without saying which is current, where the answer is the Ford F-150. That was marked wrong. Accepting it would give LEDGE 3.5 38.

## Data

Search results, answers and marks for Mem0, Supermemory and Hindsight are on [Hugging Face](https://huggingface.co/datasets/atmem/recall-relay-leaderboard). Answers and marks for [LEDGE 3.7](entries/ledge-3-7), [AtMem 2.9.5](entries/atmem-2-9-5) and [LEDGE 3.5](entries/ledge-3-5-session-packer) are in their entries. LEDGE 3.5's [search results](../tactico-ledge35/session-packer/search.jsonl) are here too. LEDGE 3.7's are held by TACTICO, SHA-256 `01e7f7b265d9264eea36592b1d9e9c0463c52aeca5e222d44cbca4565602d733`. AtMem 2.9.3's answers and the first LEDGE run's are in [their blind file](../atmem-vs-ledge/README.md), without names.

Marked files, SHA-256:

- First round `ca45dc6bc4a8c33d362547c5e4468cdb13f10fb32f989998a6bbb7f935c47039`
- Second round `5c8e935487470f91df88d8eaa73022b3cf991381c02ba9289bc0b8b6d641e9cc`
- Third round `a910cfcebff217cee927ffdf3b840fff0b45ec434156dae80a8c49bce6288470`
- Fourth round `d890364d50d8afe78479925b452a3861b5b263db0bfbe84df34d8a5afaf8b683`

The numbers behind the charts and tables are in [scores.json](scores.json). New entries go in [entries/](entries), with their answers and marks.
