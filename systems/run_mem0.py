"""Mem0 (mem0ai 2.2.1, open source). GPT-6 Luna writes the memories."""

import datetime as real
import os
import tempfile
import time

from common import BASE_URL, LLM, iso, key, run, sessions

EMBEDDER = os.environ.get("RELAY_EMBEDDER", "openai/text-embedding-3-small")
DIMENSIONS = int(os.environ.get("RELAY_DIMENSIONS", "1536"))
NOW = [None]


class Clock(real.datetime):
    """The open source version dates memories with today. This gives it the conversation's date."""

    @classmethod
    def now(cls, tz=None):
        if NOW[0] is None:
            return real.datetime.now(tz)
        return NOW[0].replace(tzinfo=real.timezone.utc).astimezone(tz) if tz else NOW[0]


def set_clock(date):
    NOW[0] = Clock.strptime(iso(date), "%Y-%m-%dT%H:%M:00Z")


def one(case):
    folder = tempfile.mkdtemp(prefix="relay-mem0-")
    os.environ.update(MEM0_TELEMETRY="False", MEM0_DIR=folder, OPENROUTER_API_KEY=key(),
                      OPENROUTER_API_BASE=BASE_URL)
    import mem0.configs.prompts
    import mem0.memory.main
    import openai.resources.chat.completions.completions as chat
    import openai.resources.embeddings as embeddings

    for module in (mem0.memory.main, mem0.configs.prompts):
        module.datetime = Clock
    usage = {"usd": 0.0, "calls": 0}
    for cls in (chat.Completions, embeddings.Embeddings):
        def counted(self, *args, _create=cls.create, **kwargs):
            reply = _create(self, *args, **kwargs)
            usage["calls"] += 1
            usage["usd"] += getattr(reply.usage, "cost", 0) or 0
            return reply
        cls.create = counted

    memory = mem0.memory.main.Memory.from_config({
        "llm": {"provider": "openai", "config": {"model": LLM, "is_reasoning_model": True}},
        "embedder": {"provider": "openai", "config": {
            "model": EMBEDDER, "openai_base_url": BASE_URL, "api_key": key()}},
        "vector_store": {"provider": "qdrant", "config": {
            "path": f"{folder}/qdrant", "collection_name": "relay",
            "embedding_model_dims": DIMENSIONS}},
        "history_db_path": f"{folder}/history.db",
    })
    start = time.perf_counter()
    count = 0
    for s in sessions(case):
        set_clock(s["date"])
        messages = [dict(m) for m in s["messages"]]
        messages[0]["content"] = f"[Conversation date: {s['date']}]\n" + messages[0]["content"]
        added = memory.add(messages, user_id="pilot", metadata={"session": s["session"], "date": s["date"]})
        count += len(added["results"])
    set_clock(case["date"])
    ready = time.perf_counter()
    found = memory.search(case["question"], filters={"user_id": "pilot"}, top_k=100)["results"]
    done = time.perf_counter()
    items = [{"text": x["memory"], "session": (x.get("metadata") or {}).get("session"),
              "date": (x.get("metadata") or {}).get("date")} for x in found]
    return items, ready - start, done - ready, {"memories": count, **usage}


if __name__ == "__main__":
    run(one, __doc__, workers=4)
