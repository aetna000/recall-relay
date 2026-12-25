"""One process per case. Only the standard memory APIs are used."""

import json
import sys
import tempfile
import time
from pathlib import Path
from importlib.metadata import version

from atmem import Memory


def run(case, learned=False):
    with tempfile.TemporaryDirectory() as folder:
        path = str(Path(folder) / "relay.db")
        db = Memory(path, auto_vectors=False)
        ids = {}
        start = time.perf_counter()
        try:
            for row in case["turns"]:
                result = db.add(
                    row["text"],
                    user_id="pilot",
                    infer=False,
                    metadata={"turn": row["id"], "session_id": row["session"]},
                )
                for item in result.get("results", []):
                    ids.setdefault(str(item["id"]), row["id"])
            if learned:
                from atmem.semantic import (
                    SemanticIndex,
                    create_embedder,
                    default_index_path,
                )

                index = SemanticIndex(default_index_path(path), policy=db.policy)
                try:
                    model = create_embedder(
                        "ollama", "nomic-embed-text", endpoint="http://127.0.0.1:11434"
                    )
                    index.build(db, "pilot", model, batch_size=16)
                    if not index.active_epoch("pilot"):
                        raise RuntimeError("Embedding index unavailable")
                finally:
                    index.close()
            ready = time.perf_counter()
            hits = db.search(case["question"], user_id="pilot", limit=10)["results"]
            done = time.perf_counter()
            ranked = []
            for hit in hits:
                tid = (hit.get("metadata") or {}).get("turn") or ids[str(hit["id"])]
                if tid not in ranked:
                    ranked.append(tid)
            return {
                "ranked": ranked,
                "version": version("atmem"),
                "ingest_ms": round(1000 * (ready - start), 2),
                "search_ms": round(1000 * (done - ready), 2),
            }
        finally:
            db.close()


if __name__ == "__main__":
    print(json.dumps(run(json.load(sys.stdin))))
