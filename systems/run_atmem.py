"""AtMem 2.9.3. Original messages, no embeddings, no AI model."""

import tempfile
import time
from pathlib import Path

from atmem import Memory
from common import run


def one(case):
    with tempfile.TemporaryDirectory() as folder:
        db = Memory(str(Path(folder) / "relay.db"), auto_vectors=False)
        try:
            by_id = {t["id"]: t for t in case["turns"]}
            ids = {}
            start = time.perf_counter()
            for t in case["turns"]:
                added = db.add(t["text"], user_id="pilot", infer=False,
                               metadata={"turn": t["id"], "session_id": t["session"]})
                for item in added.get("results", []):
                    ids.setdefault(str(item["id"]), t["id"])
            ready = time.perf_counter()
            hits = db.search(case["question"], user_id="pilot", limit=10)["results"]
            done = time.perf_counter()
        finally:
            db.close()
    ranked = dict.fromkeys((h.get("metadata") or {}).get("turn") or ids[str(h["id"])] for h in hits)
    items = [{"text": t["text"], "session": t["session"], "date": t["date"], "kind": t["role"]}
             for t in (by_id[i] for i in ranked)]
    return items, ready - start, done - ready, {}


if __name__ == "__main__":
    run(one, __doc__)
