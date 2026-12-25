"""Supermemory local server 0.0.9 (SDK 5.0.1). Start the server first, see systems/README.md."""

import os
import time
import uuid

from common import iso, run, sessions, text

SERVER = os.environ.get("SUPERMEMORY_URL", "http://localhost:6767")


def one(case):
    from supermemory import Supermemory

    client = Supermemory(api_key=os.environ["SUPERMEMORY_LOCAL_KEY"], base_url=SERVER)
    space = "relay_" + uuid.uuid4().hex[:12]
    history = sessions(case)
    start = time.perf_counter()
    client.documents.batch_add(space, dreaming="instant", task_type="memory", documents=[
        {"id": s["session"], "date": iso(s["date"]), "content": text(s),
         "metadata": {"session": s["session"], "date": s["date"]}} for s in history])
    left = {s["session"] for s in history}
    while left:
        if time.perf_counter() - start > 1500:
            raise TimeoutError(f"{len(left)} conversations not saved")
        time.sleep(5)
        for sid in list(left):
            status = str(client.documents.get(space, sid).system.status)
            if "failed" in status:
                raise RuntimeError(f"{sid} was not saved")
            if "done" in status:
                left.discard(sid)

    # "done" comes before the memories exist. Wait until nothing has changed for 60 seconds.
    def state():
        spaces = client.namespaces.list(limit=100).namespaces
        count = next(s.memory_count or 0 for s in spaces if s.namespace == space)
        return count, [str(client.documents.get(space, s["session"]).system.dreaming_status) for s in history]

    last, changed = state(), time.perf_counter()
    while True:
        time.sleep(10)
        now = state()
        if now != last:
            last, changed = now, time.perf_counter()
        quiet = time.perf_counter() - changed
        if quiet > (60 if last[0] else 300):
            break
        if time.perf_counter() - start > 2400:
            raise TimeoutError("memories still changing")
    begin = time.perf_counter()
    found = client.search(space, query=case["question"], limit=100).results
    done = time.perf_counter()
    items = []
    for x in (r.model_dump(mode="json") for r in found):
        meta = x.get("metadata") or {}
        items.append({"text": x.get("memory") or x.get("chunk"), "kind": "memory" if x.get("memory") else "chunk",
                      "session": meta.get("session"), "date": meta.get("date")})
    return items, changed - start, done - begin, {"memories": last[0], "namespace": space}


if __name__ == "__main__":
    run(one, __doc__, workers=3)
