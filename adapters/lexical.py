"""Small, dependency-free BM25 example. Copy this interface for another system."""

import json
import math
import re
import sys
import time
from collections import Counter


def tokens(text):
    return re.findall(r"\w+", text.casefold())


def run(case):
    start = time.perf_counter()
    docs = [Counter(tokens(r["text"])) for r in case["turns"]]
    df = Counter(w for d in docs for w in d)
    n = len(docs)
    avg = max(1, sum(sum(d.values()) for d in docs) / n)
    ready = time.perf_counter()
    query = set(tokens(case["question"]))
    scores = []
    for row, d in zip(case["turns"], docs):
        length = sum(d.values())
        score = sum(
            math.log(1 + (n - df[w] + 0.5) / (df[w] + 0.5))
            * d[w]
            * 2.2
            / (d[w] + 1.2 * (0.25 + 0.75 * length / avg))
            for w in sorted(query)
            if w in d
        )
        if score:
            scores.append((score, row["id"]))
    ranked = [tid for _, tid in sorted(scores, key=lambda x: -x[0])[:10]]
    return {
        "version": "bm25-1",
        "ranked": ranked,
        "ingest_ms": round((ready - start) * 1000, 2),
        "search_ms": round((time.perf_counter() - ready) * 1000, 2),
    }


if __name__ == "__main__":
    print(json.dumps(run(json.load(sys.stdin))))
