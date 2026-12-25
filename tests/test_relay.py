import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import relay
from smoke import ROW


class Pilot(unittest.TestCase):
    def setUp(self):
        self.case, self.gold = relay.case_for(ROW)
        self.hit = "s000t000"
        self.miss = "s001t000"

    def test_public_cohort(self):
        data = json.loads(relay.PILOT.read_text())
        self.assertEqual(len({r["id"] for r in data}), 50)
        self.assertEqual(
            relay.collections.Counter(r["category"] for r in data), relay.QUOTA
        )
        self.assertFalse(any(r["id"].endswith("_abs") for r in data))

    def test_labels_do_not_reach_adapter(self):
        self.assertEqual(set(self.case), {"question", "date", "turns"})
        self.assertNotIn("answer_", json.dumps(self.case))
        self.assertEqual(
            set(self.case["turns"][0]), {"id", "session", "text", "date", "role"}
        )

    def test_scoring(self):
        self.assertEqual(
            relay.score(self.case, self.gold, []), dict.fromkeys(relay.FIELDS, 0)
        )
        self.assertEqual(
            relay.score(self.case, self.gold, [self.miss, self.hit]),
            dict(hit1=0, hit5=1, all5=1, mrr10=0.5),
        )
        self.assertEqual(
            relay.score(self.case, {"s000", "s001"}, [self.hit])["all5"], 0
        )

    def test_repeated_sessions(self):
        self.case["turns"].append(dict(self.case["turns"][1], id="again"))
        self.assertEqual(
            relay.score(self.case, self.gold, [self.miss, "again", self.hit])["mrr10"],
            0.5,
        )

    def test_invalid(self):
        for bad in [["oops"], [self.hit] * 2, list(range(11)), None]:
            with self.assertRaises(ValueError):
                relay.score(self.case, self.gold, bad)

    def test_byte_cap(self):
        self.case["turns"][0]["text"] = "🍓" * 20000
        src = relay.pack(self.case, [self.hit])
        self.assertLessEqual(len(src.encode()), 16000)
        self.assertGreater(len(src.encode()), 15995)

    def test_bridge(self):
        argv = [sys.executable, "adapters/lexical.py"]
        with patch.dict(os.environ, LEDGE_RELAY_CMD=json.dumps(argv)):
            self.assertEqual(
                relay.execute([sys.executable, "adapters/ledge.py"], ROW)["ranked"],
                [self.hit],
            )

    def test_blind_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            dirs = [Path(folder) / x for x in ["a", "b"]]
            for i, d in enumerate(dirs):
                relay.run(
                    SimpleNamespace(
                        out=d,
                        python=sys.executable,
                        adapter="adapters/lexical.py",
                        jobs=1,
                    ),
                    [ROW],
                )
                (d / "answers.jsonl").write_text(
                    json.dumps(dict(id="demo", model="test", answer=str(i)))
                )
            dest = Path(folder) / "review"
            relay.blind(SimpleNamespace(directories=dirs, out=dest), [ROW])
            with self.assertRaises(ValueError):
                relay.grade(dest, [ROW])
            f = dest / "review.json"
            row = json.loads(f.read_text())[0]
            for k in ["A", "B"]:
                row[k + "_correct"] = row[k] == "0"
            f.write_text(json.dumps([row]))
            with contextlib.redirect_stdout(io.StringIO()) as log:
                relay.grade(dest, [ROW])
            self.assertIn("first 1/1, second 0/1", log.getvalue())
            (dirs[0] / "results.jsonl").write_text("")
            with self.assertRaises(ValueError):
                relay.checked(dirs[0], [ROW])
