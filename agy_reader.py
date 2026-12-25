"""One fresh Antigravity CLI conversation per benchmark question."""

import json
import os
import shutil
import subprocess
import tempfile

MODEL = "gemini-helium-low"
PROVIDER = "Google Antigravity CLI"
DENIED = [
    f"{action}(*)"
    for action in (
        "read_file",
        "write_file",
        "read_url",
        "execute_url",
        "download_url",
        "command",
        "mcp",
    )
]
PROFILE = {
    "backend": "agy",
    "model": MODEL,
    "permission_denials": DENIED,
    "prompt": "relay-v1",
    "source_bytes": 16000,
}


def executable():
    path = shutil.which("agy")
    if not path:
        raise ValueError("Install Antigravity CLI and add agy to PATH")
    return path


def answer(prompt, path):
    message = {"event": "user", "message": {"content": prompt}}
    command = [
        path,
        "--model",
        MODEL,
        "--disable-slash-commands",
        "--settings",
        json.dumps({"permissions": {"deny": DENIED}}),
        "--input-format",
        "stream-json",
        "--output-format",
        "stream-json",
    ]
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("OPENROUTER_API_KEY", "OPEN_ROUTER")
    }
    with tempfile.TemporaryDirectory(prefix="recall-relay-") as directory:
        try:
            proc = subprocess.run(
                command,
                cwd=directory,
                env=env,
                input=json.dumps(message) + "\n",
                capture_output=True,
                text=True,
                timeout=120,
            )
            if proc.returncode:
                raise RuntimeError(
                    f"Antigravity CLI returned exit status {proc.returncode}"
                )
            stdout = proc.stdout
        except subprocess.TimeoutExpired as exc:
            stdout = (exc.output or b"").decode("utf-8", errors="replace")
            if not any('"event":"result"' in line for line in stdout.splitlines()):
                raise RuntimeError(
                    "Antigravity CLI timed out before returning a result. Resume to retry."
                ) from None
    events = [json.loads(line) for line in stdout.splitlines() if line.strip()]
    if any(event["event"] not in {"init", "step_update", "result"} for event in events):
        raise ValueError("Antigravity CLI returned unexpected events")
    steps = [
        event["step_update"] for event in events if event["event"] == "step_update"
    ]
    if any(
        step.get("tool_name")
        or step.get("tool_info")
        or step["step_type"]
        not in {"user_input", "agent_response", "checkpoint", "error_message"}
        for step in steps
    ):
        kinds = sorted({step["step_type"] for step in steps})
        raise ValueError(f"Antigravity attempted a tool or unsupported step: {kinds}")
    if (
        sum(
            step["step_type"] == "agent_response" and step["state"] == "DONE"
            for step in steps
        )
        != 1
    ):
        raise ValueError("Expected exactly one completed answer step")
    inits = [event["init"] for event in events if event["event"] == "init"]
    if len(inits) != 1 or inits[0].get("model") != MODEL:
        raise ValueError("Antigravity did not confirm the requested model")
    results = [event["result"] for event in events if event["event"] == "result"]
    if len(results) != 1 or results[0].get("status") != "SUCCESS":
        raise ValueError(
            "Antigravity did not complete the turn. Check sign-in and quota."
        )
    result = results[0]
    content = result.get("response")
    if (
        not isinstance(content, str)
        or not content.strip()
        or result.get("num_turns") != 1
    ):
        raise ValueError("Expected one nonempty Antigravity answer")
    return {
        "model": MODEL,
        "profile": PROFILE,
        "answer": content,
        "provider": PROVIDER,
        "usage": result.get("usage", {}),
        "request_id": result.get("conversation_id"),
        "cli_error_steps": sum(s["step_type"] == "error_message" for s in steps),
    }
