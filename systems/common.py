"""Shared settings and file handling for the system scripts."""

import argparse
import json
import os
import re
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

# The leaderboard standard. The variables exist only for free local trials.
LLM = os.environ.get("RELAY_LLM", "openai/gpt-6-luna")
BASE_URL = os.environ.get("RELAY_BASE_URL", "https://openrouter.ai/api/v1")


def key():
    value = os.environ.get("OPENROUTER_API_KEY")
    if not value:
        raise SystemExit("Set OPENROUTER_API_KEY")
    return value


def when(date):
    """'2023/05/30 (Tue) 22:17' as a datetime."""
    return datetime(*map(int, re.match(r"(\d+)/(\d+)/(\d+) \(\w+\) (\d+):(\d+)", date).groups()))


def iso(date):
    return when(date).strftime("%Y-%m-%dT%H:%M:00Z")


def sessions(case):
    """Turns grouped into conversations, oldest first."""
    found = {}
    for t in case["turns"]:
        s = found.setdefault(t["session"], {"session": t["session"], "date": t["date"], "messages": []})
        s["messages"].append({"role": t["role"], "content": t["text"]})
    return sorted(found.values(), key=lambda s: iso(s["date"]))


def text(session):
    return "\n".join(f"{m['role']}: {m['content']}" for m in session["messages"])


def run(one, description, workers=1, threads=False):
    """Run one(case) -> (items, save seconds, search seconds, notes) for every question."""
    p = argparse.ArgumentParser(description=description)
    p.add_argument("questions", type=Path, help="file from: leaderboard.py export")
    p.add_argument("out", type=Path, help="folder for results; search.jsonl is written there")
    p.add_argument("--workers", type=int, default=workers)
    p.add_argument("--limit", type=int, help="only the first N questions")
    a = p.parse_args()
    cases = [json.loads(line) for line in a.questions.open()][: a.limit]
    parts = a.out / "parts"
    parts.mkdir(parents=True, exist_ok=True)
    todo = [c for c in cases if not (parts / f"{c['id']}.json").exists()]
    pool = ThreadPoolExecutor(a.workers) if threads else ProcessPoolExecutor(a.workers, max_tasks_per_child=1)
    with pool:
        futures = {c["id"]: pool.submit(one, c) for c in todo}
        failed = []
        for qid, future in futures.items():
            try:
                items, save, search, notes = future.result()
            except Exception as exc:
                failed.append(qid)
                print(qid, "FAILED", type(exc).__name__, str(exc)[:200], flush=True)
                continue
            part = {"id": qid, "items": items, "save_seconds": round(save, 2),
                    "search_seconds": round(search, 3), **notes}
            (parts / f"{qid}.json").write_text(json.dumps(part, ensure_ascii=False))
            print(qid, len(items), "results, saved in", part["save_seconds"], "s", notes, flush=True)
    if failed:
        raise SystemExit(f"{len(failed)} failed. Run the same command again to retry them.")
    lines = [(parts / f"{c['id']}.json").read_text() for c in cases]
    (a.out / "search.jsonl").write_text("\n".join(lines) + "\n")
    print("Wrote", a.out / "search.jsonl")
