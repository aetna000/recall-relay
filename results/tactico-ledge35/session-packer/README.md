# LEDGE 3.5 Passive with Native `session_packer` (Standard v1) · 26 December 2026

Stock LEDGE 3.5 passive retrieval (`r3_two_hop_retrieve` + native `pack_diverse_sessions` via `assemble_l33_packet(..., variant="l35_passive")`, commit `e7126ea`, zero tuning on the 50 LongMemEval-S pilot questions).

## Why This Re-Run Exists
Our initial PR #4 submission used the 10-turn `relay.py` interface and bypassed `session_packer` to keep strict best-first turn ordering, which averaged only 2.98 unique sessions per question and encoded passages inside `search_ms` (12.6 s). Under Standard v1 (`leaderboard.py`), `pack(items)` supports arbitrary original turns up to 16,000 UTF-8 bytes, so LEDGE 3.5 can run its stock `session_packer` and batch-index passage embeddings during `save_seconds` (isolated per case, zero disk cache).

## Summary
- **Engine & version**: `LEDGE` `3.5-passive-session-packer@e7126ea` (maker: Tactico, `memory: original`, `llm: none`, `save_usd: 0`)
- **Embeddings**: Local `BAAI/bge-small-en-v1.5` uint8 ONNX (`onnxruntime==1.23.2`, fresh per-case encoder, zero cross-case cache)
- **Hardware & concurrency**: Windows 11 `x86_64`, CPU ONNX, 1 worker
- **Timings (medians across 50 questions)**:
  - `save_seconds`: **10.28 s** (includes isolated per-case BGE batch indexing)
  - `search_seconds`: **0.57 s** (22x faster than the earlier 12.6 s run)
  - Mean unique sessions packed within 16,000 B: **4.60** (up from 2.98)
- **Files**:
  - `search.jsonl`: Standard v1 search output validated by `leaderboard.check_search()` (ready for `python leaderboard.py answer results/tactico-ledge35/session-packer/search.jsonl results/leaderboard/entries/ledge-3-5-session-packer` if an OpenRouter run is preferred for strict `leaderboard.py check` parity).
  - `answers-agy.json` & `entry-agy.json`: 50/50 answers generated via the repo's `agy_reader.py` (`gemini-helium-low`, `relay-v1` prompt, 16,000 B cap, all tools denied, `$0.00` OpenRouter spend). Provisional strict self-check (by AI): **38/50 (76%)** (Knowledge updates 9/9, Assistant facts 7/7, User facts 7/8, Multiple sessions 8/10, Temporal reasoning 4/10, Preferences 3/6).
