import json
import unittest
from subprocess import CompletedProcess
from unittest.mock import patch

import agy_reader


class AntigravityHelium(unittest.TestCase):
    def reply(self, step_type="checkpoint", model=agy_reader.MODEL):
        events = [
            {"event": "init", "init": {"model": model}},
            {
                "event": "step_update",
                "step_update": {"step_type": step_type, "state": "DONE"},
            },
            {
                "event": "step_update",
                "step_update": {"step_type": "agent_response", "state": "DONE"},
            },
            {
                "event": "result",
                "result": {"status": "SUCCESS", "num_turns": 1, "response": "Purple"},
            },
        ]
        return CompletedProcess([], 0, "\n".join(map(json.dumps, events)), "")

    def test_uses_cli_model_and_one_prompt(self):
        with patch.object(
            agy_reader.subprocess, "run", return_value=self.reply()
        ) as call:
            self.assertEqual(
                agy_reader.answer("What colour?", "/bin/agy")["answer"], "Purple"
            )
        self.assertIn("gemini-helium-low", call.call_args.args[0])
        self.assertEqual(
            json.loads(call.call_args.kwargs["input"])["message"]["content"],
            "What colour?",
        )

    def test_records_intermediate_error_when_final_answer_succeeds(self):
        with patch.object(
            agy_reader.subprocess,
            "run",
            return_value=self.reply(step_type="error_message"),
        ):
            answer = agy_reader.answer("What colour?", "/bin/agy")
        self.assertEqual(answer["cli_error_steps"], 1)

    def test_rejects_tool_steps_and_other_models(self):
        for response, error in (
            (self.reply(step_type="tool"), "unsupported step"),
            (self.reply(model="other"), "requested model"),
        ):
            with patch.object(agy_reader.subprocess, "run", return_value=response):
                with self.assertRaisesRegex(ValueError, error):
                    agy_reader.answer("What colour?", "/bin/agy")


class ResumePair(unittest.TestCase):
    def test_keeps_completed_answers_and_requires_same_inputs(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from types import SimpleNamespace

        import relay
        from smoke import ROW

        class Reader:
            PROFILE = {"backend": "fake"}

            def __init__(self):
                self.calls = 0

            def answer(self, prompt, access):
                self.calls += 1
                if self.calls == 2:
                    raise RuntimeError("simulated timeout")
                return {"model": "fake", "profile": self.PROFILE, "answer": "purple"}

        reader = Reader()
        with TemporaryDirectory() as folder:
            first, second, output = (
                Path(folder) / n for n in ("first", "second", "out")
            )
            for d in (first, second):
                d.mkdir()
                (d / "run.json").write_text(json.dumps({"runner_sha": "same"}))
                (d / "results.jsonl").write_text("input")
            args = SimpleNamespace(
                first=first,
                second=second,
                out=output,
                backend="agy",
                smoke=True,
                full=False,
                resume=False,
            )
            hits = [{"id": ROW["question_id"], "ranked": ["s000t000"]}]
            with (
                patch.object(relay, "checked", return_value=hits),
                patch.object(relay, "helium_reader", return_value=(reader, None)),
            ):
                with self.assertRaisesRegex(RuntimeError, "simulated timeout"):
                    relay.helium_pair(args, [ROW])
                args.resume = True
                source = first / "results.jsonl"
                source.write_text("different")
                with self.assertRaisesRegex(ValueError, "same reader and retrieval"):
                    relay.helium_pair(args, [ROW])
                source.write_text("input")
                relay.helium_pair(args, [ROW])
            self.assertEqual(reader.calls, 3)
            self.assertTrue((output / "review" / "review.json").is_file())
