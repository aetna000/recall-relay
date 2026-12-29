"""AtMem with search by meaning, its default. Use this to test AtMem as people use it.

atmem_local.py turns vectors off on purpose, for the published "embeddings off"
runs. This adapter leaves them on. AtMem picks the model: Ollama's
nomic-embed-text if you have it, otherwise its built-in copy of the same model,
which needs one download first: atmem semantic download
"""

import json
import sys
import tempfile
import time
from importlib.metadata import version
from pathlib import Path

from atmem import Memory
from atmem.semantic import SemanticIndex, default_index_path
from atmem.semantic.defaults import choose_default, create_default_embedder

LEARNED = {"ollama", "onnx"}


def finish_index(path):
    """AtMem embeds up to 500 records by itself. Embed larger histories here."""
    index = SemanticIndex(default_index_path(path))
    try:
        epoch = index.active_epoch("pilot")
        if not epoch or epoch["provider"] not in LEARNED:
            db = Memory(path)
            try:
                index.build(db, "pilot", create_default_embedder(choose_default()))
            finally:
                db.close()
            epoch = index.active_epoch("pilot")
        # Never report a word-only search as a search by meaning.
        if not epoch or epoch["provider"] not in LEARNED or epoch["dirty"]:
            raise RuntimeError("No embedding model indexed this history")
    finally:
        index.close()


def run(case):
    with tempfile.TemporaryDirectory() as folder:
        path = str(Path(folder) / "relay.db")
        ids = {}
        start = time.perf_counter()
        db = Memory(path)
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
        finally:
            db.close()  # New records are embedded when the store closes.
        finish_index(path)
        ready = time.perf_counter()
        db = Memory(path)
        try:
            hits = db.search(case["question"], user_id="pilot", limit=10)["results"]
            done = time.perf_counter()
            provider = db._semantic_similarities("pilot", case["question"])[1]
        finally:
            db.close()
        if provider not in LEARNED:
            raise RuntimeError(f"Search used {provider or 'words only'}")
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


if __name__ == "__main__":
    print(json.dumps(run(json.load(sys.stdin))))
