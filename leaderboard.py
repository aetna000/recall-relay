"""Add a memory system to the Recall Relay leaderboard. See results/leaderboard/JOIN.md."""

import argparse
import hashlib
import json
import random
import re
import statistics
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import helium
import relay

BOARD = Path(__file__).parent / "results/leaderboard"
PILOT = Path(__file__).parent / "pilot/questions.json"
PAGES = (Path(__file__).parent / "README.md", BOARD / "README.md")
MARKS = ("<!-- leaderboard:start -->", "<!-- leaderboard:end -->")
# The one model allowed for writing or searching memories, so systems are compared and not models.
LLMS = ("openai/gpt-6-luna", "none")
TYPES = [
    ("single-session-preference", "Preferences"),
    ("single-session-assistant", "Assistant facts"),
    ("single-session-user", "User facts"),
    ("knowledge-update", "Knowledge updates"),
    ("multi-session", "Multiple sessions"),
    ("temporal-reasoning", "Temporal reasoning"),
]
NUMBERS = ("save_usd", "read_usd", "save_seconds", "search_seconds")
TEXTS = ("version", "embeddings", "hardware", "contact", "how_to_run")
FIELDS = {"name", "memory", "llm", "reader", *TEXTS, *NUMBERS}
LETTERS = "ABCDEFGH"


def jsonl(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line]


def write(path, data):
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")


def questions():
    return json.loads(PILOT.read_text())


def rows():
    return relay.prepare()


def export(out):
    """Conversations and questions to feed a memory system. No answers inside."""
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("x") as f:
        for row in rows():
            case, _ = relay.case_for(row)
            line = {"id": row["question_id"], **case}
            f.write(json.dumps(line, ensure_ascii=False) + "\n")


def pack(items):
    out = b""
    for item in items:
        labels = [item.get("session"), item.get("date"), item.get("kind") or "memory"]
        head = " | ".join(str(x) for x in labels if x)
        entry = f"[{head}] {item['text']}\n"
        out += entry.encode()[: 16000 - len(out)]
        if len(out) >= 16000:
            break
    return out.decode(errors="ignore")


def check_search(search):
    want = [q["id"] for q in questions()]
    if sorted(s["id"] for s in search) != sorted(want):
        raise ValueError("Search results need each of the 50 question ids once")
    for s in search:
        if not isinstance(s.get("items"), list):
            raise ValueError(f"{s['id']}: items must be a list")
        if any(not isinstance(i.get("text"), str) for i in s["items"]):
            raise ValueError(f"{s['id']}: every item needs text")


def median(search, field):
    values = [s.get(field) for s in search]
    return round(statistics.median(values), 2) if all(type(v) in (int, float) for v in values) else None


def ask(prompt, key):
    for attempt in range(6):
        try:
            return helium.answer(prompt, key)
        except (RuntimeError, OSError):
            if attempt == 5:
                raise
            time.sleep(min(60, 5 * 2**attempt))


def answer(search_path, folder, workers=4):
    """Let the shared reader answer from the search results. Finished answers are kept."""
    search = jsonl(search_path)
    check_search(search)
    key = helium.credential()
    found = {s["id"]: s["items"] for s in search}
    parts = folder / "parts"
    parts.mkdir(parents=True, exist_ok=True)

    def one(row):
        qid = row["question_id"]
        part = parts / f"{qid}.json"
        if not part.exists():
            case, _ = relay.case_for(row)
            result = ask(relay.answer_prompt(case, pack(found[qid])), key)
            write(part, {"id": qid, "answer": result["answer"], "stop": result["stop"],
                         "usd": result["usage"].get("cost", 0)})
        return json.loads(part.read_text())

    with ThreadPoolExecutor(workers) as pool:
        done = list(pool.map(one, rows()))
    write(folder / "answers.json", [{"id": d["id"], "answer": d["answer"]} for d in done])
    if not (folder / "entry.json").exists():
        write(folder / "entry.json", {
            "name": "", "version": "", "memory": "ai or original",
            "llm": "openai/gpt-6-luna or none", "embeddings": "model, or none",
            "hardware": "", "reader": helium.PROFILE, "save_usd": None,
            "read_usd": round(sum(d["usd"] for d in done), 2), "save_seconds": median(search, "save_seconds"),
            "search_seconds": median(search, "search_seconds"), "contact": "@github-name",
            "how_to_run": "",
        })
    for part in parts.iterdir():
        part.unlink()
    parts.rmdir()
    cut = [d["id"] for d in done if d["stop"] != "stop"]
    print(f"50 answers saved in {folder}.", f"Cut off: {cut}" if cut else "None cut off.")
    print("Now fill in entry.json.")


def check(folder):
    entry = json.loads((folder / "entry.json").read_text())
    if not FIELDS <= set(entry):
        raise ValueError(f"{folder.name}: missing {sorted(FIELDS - set(entry))}")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", folder.name):
        raise ValueError(f"{folder.name}: use lowercase letters, digits and dashes")
    if not re.fullmatch(r"[\w .+-]{2,20}", str(entry["name"])):
        raise ValueError(f"{folder.name}: name must be 2 to 20 plain characters")
    if entry["memory"] not in ("ai", "original"):
        raise ValueError(f"{folder.name}: memory must be ai or original")
    for field in NUMBERS:
        value = entry[field]
        if type(value) not in (int, float) or not 0 <= value < 100000:
            raise ValueError(f"{folder.name}: {field} must be a number, 0 or more")
    if not entry["save_seconds"]:
        raise ValueError(f"{folder.name}: save_seconds must be more than 0")
    if entry["llm"] not in LLMS:
        raise ValueError(f"{folder.name}: llm must be one of {', '.join(LLMS)}")
    if entry["memory"] == "ai" and entry["llm"] == "none":
        raise ValueError(f"{folder.name}: name the llm that writes the memories")
    if entry["reader"] != helium.PROFILE:
        raise ValueError(f"{folder.name}: answers must come from the shared reader")
    empty = [f for f in TEXTS if not isinstance(entry[f], str) or not entry[f].strip()]
    if empty:
        raise ValueError(f"{folder.name}: fill in {', '.join(empty)}")
    answers = json.loads((folder / "answers.json").read_text())
    if [a["id"] for a in answers] != [q["id"] for q in questions()]:
        raise ValueError(f"{folder.name}: answers.json needs all 50 questions in order")
    if any(not isinstance(a["answer"], str) or not a["answer"].strip() for a in answers):
        raise ValueError(f"{folder.name}: empty answer")
    return entry, answers


def packet(folders, out):
    """Maintainers: mix one or more entries into a nameless file to mark."""
    if not 1 <= len(folders) <= len(LETTERS):
        raise ValueError(f"Mark 1 to {len(LETTERS)} entries at a time")
    entries = {f.name: {a["id"]: a["answer"] for a in check(f)[1]} for f in folders}
    rng = random.SystemRandom()
    data = rows()
    rng.shuffle(data)
    items, key = [], []
    for row in data:
        names = list(entries)
        rng.shuffle(names)
        qid = row["question_id"]
        key.append({"id": qid, "order": names})
        items.append({
            "question": row["question"], "reference": str(row["answer"]),
            "answers": {LETTERS[i]: entries[n][qid] for i, n in enumerate(names)},
            "correct": {LETTERS[i]: None for i in range(len(names))},
        })
    out.mkdir(parents=True)
    write(out / "key.private.json", key)
    write(out / "to-mark.json", items)


def score(marking, folder, marked_by):
    """Maintainers: save one entry's marks and add it to scores.json."""
    entry, _ = check(folder)
    raw = (marking / "to-mark.json").read_bytes()
    marks = {}
    for item, k in zip(json.loads(raw), json.loads((marking / "key.private.json").read_text()), strict=True):
        value = item["correct"][LETTERS[k["order"].index(folder.name)]]
        if type(value) is not bool:
            raise ValueError("Every mark must be true or false")
        marks[k["id"]] = value
    kinds = {q["id"]: q["category"] for q in questions()}
    write(folder / "marks.json", {"marked_by": marked_by, "sha256": hashlib.sha256(raw).hexdigest(),
                                  "correct": {q["id"]: marks[q["id"]] for q in questions()}})
    board = json.loads((BOARD / "scores.json").read_text())
    system = {k: entry[k] for k in ("name", "version", "memory", "llm", "embeddings", *NUMBERS)}
    system["other_computer"] = True  # entries are timed by whoever sends them
    system["correct"] = sum(marks.values())
    system["by_type"] = [sum(marks[q] for q in marks if kinds[q] == t) for t, _ in TYPES]
    board["systems"] = [s for s in board["systems"] if s["name"] != entry["name"]] + [system]
    board["systems"].sort(key=lambda s: -s["correct"])
    write(BOARD / "scores.json", board)
    render()
    print(f"{entry['name']}: {system['correct']} of 50. Now run python results/leaderboard/chart.py")


def clock(v):
    if v < 10:
        return f"{v:.2g} s"
    if v < 60:
        return f"{v:.1f} s"
    return f"{v / 60:.1f} min" if v < 600 else f"{v / 60:.0f} min"


def table():
    systems = json.loads((BOARD / "scores.json").read_text())["systems"]
    lines = ["| Rank | System | Correct | Time to save | Time to search | AI cost | How it remembers |",
             "|:---:|---|---:|---:|---:|---:|---|"]
    for s in systems:
        rank = 1 + sum(o["correct"] > s["correct"] for o in systems)
        star = "\\*" if s.get("other_computer") else ""
        usd = s["save_usd"] + s["read_usd"]
        cost = f"about ${usd:.1f}0" if s.get("estimated") else f"${usd:.2f}"
        kind = "AI writes memories" if s["memory"] == "ai" else "Original messages"
        lines.append(f"| {rank} | **{s['name']}** {s['version']} | **{s['correct']}/50** ({2 * s['correct']}%) | "
                     f"{clock(s['save_seconds'])}{star} | {clock(s['search_seconds'])}{star} | {cost} | {kind} |")
    return "\n".join(lines)


def with_table(page):
    text = page.read_text()
    start, end = (text.index(m) for m in MARKS)
    return text[: start + len(MARKS[0])] + "\n" + table() + "\n" + text[end:]


def render():
    for page in PAGES:
        page.write_text(with_table(page))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    a = sub.add_parser("export", help="write the conversations and questions")
    a.add_argument("out", type=Path)
    a = sub.add_parser("answer", help="answer from your search results (paid, about $0.45)")
    a.add_argument("search", type=Path)
    a.add_argument("folder", type=Path)
    a = sub.add_parser("check", help="check entries, all of them by default")
    a.add_argument("folders", type=Path, nargs="*")
    sub.add_parser("render", help="maintainers: rewrite the tables from scores.json")
    a = sub.add_parser("packet", help="maintainers: make a nameless marking file")
    a.add_argument("out", type=Path)
    a.add_argument("folders", type=Path, nargs="+")
    a = sub.add_parser("score", help="maintainers: add a marked entry to the scores")
    a.add_argument("marking", type=Path)
    a.add_argument("folder", type=Path)
    a.add_argument("--marked-by", required=True)
    args = p.parse_args()
    if args.action == "export":
        export(args.out)
    elif args.action == "answer":
        answer(args.search, args.folder)
    elif args.action == "check":
        folders = args.folders or sorted(d for d in (BOARD / "entries").glob("*") if d.is_dir())
        for folder in folders:
            check(folder)
            print("ok", folder.name)
        if any(page.read_text() != with_table(page) for page in PAGES):
            raise ValueError("The tables do not match scores.json. Run: python leaderboard.py render")
        print(f"{len(folders)} entries checked, tables match scores.json")
    elif args.action == "render":
        render()
    elif args.action == "packet":
        packet(args.folders, args.out)
    else:
        score(args.marking, args.folder, args.marked_by)


if __name__ == "__main__":
    main()
