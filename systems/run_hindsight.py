"""Hindsight (hindsight-all 1.4.1). GPT-6 Luna writes the facts and summaries."""

import json
import os
import time
import urllib.request

from common import BASE_URL, LLM, iso, key, run, sessions, text

SERVER = []


def one(case):
    from hindsight import HindsightClient

    url = SERVER[0].url
    client = HindsightClient(base_url=url, timeout=1800)
    bank = f"relay-{case['id']}-{int(time.time())}"
    history = sessions(case)
    dates = {s["session"]: s["date"] for s in history}
    docs = [{"content": text(s), "timestamp": iso(s["date"]), "document_id": s["session"],
             "metadata": {"session": s["session"], "date": s["date"]}} for s in history]
    start = time.perf_counter()
    for i in range(0, len(docs), 8):
        client.retain_batch(bank, docs[i : i + 8])
    stored = time.perf_counter()
    quiet = 0
    while quiet < 3:  # wait until every summary is written
        if time.perf_counter() - stored > 7200:
            raise TimeoutError("summaries not finished")
        with urllib.request.urlopen(f"{url}/v1/default/banks/{bank}/stats", timeout=60) as reply:
            stats = json.load(reply)
        busy = stats.get("pending_operations") or stats.get("pending_consolidation")
        quiet = 0 if busy else quiet + 1
        if quiet < 3:
            time.sleep(6)
    if stats.get("failed_operations") or stats.get("failed_consolidation"):
        raise RuntimeError("some conversations were not saved")
    ready = time.perf_counter()
    found = client.recall(bank, case["question"], query_timestamp=iso(case["date"]), include_chunks=True)
    done = time.perf_counter()
    items = []
    for x in found.results:
        sid = getattr(x, "document_id", None) or (getattr(x, "metadata", None) or {}).get("session")
        items.append({"text": x.text, "kind": x.type, "session": sid, "date": dates.get(sid)})
    for name, x in (found.chunks or {}).items():
        sid = next((s for s in dates if s in str(name)), None)
        items.append({"text": x.text, "kind": "chunk", "session": sid, "date": dates.get(sid)})
    return items, ready - start, done - ready, {"facts_stored_seconds": round(stored - start, 1)}


if __name__ == "__main__":
    os.environ.update(HINDSIGHT_API_LLM_PROVIDER="openrouter", HINDSIGHT_API_LLM_MODEL=LLM,
                      HINDSIGHT_API_LLM_API_KEY=key(), HINDSIGHT_API_LLM_BASE_URL=BASE_URL)
    from hindsight import HindsightServer

    server = HindsightServer(llm_provider="openrouter", llm_model=LLM, llm_api_key=key(), llm_base_url=BASE_URL)
    server.start(timeout=900)
    SERVER.append(server)
    try:
        run(one, __doc__, workers=4, threads=True)
    finally:
        server.stop()
