import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import leaderboard as lb


class Leaderboard(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def entry(self, slug, text="yes", **changes):
        folder = self.root / slug
        folder.mkdir()
        lb.write(folder / "entry.json", {
            "name": slug.title(), "version": "1", "memory": "ai",
            "llm": "openai/gpt-6-luna", "embeddings": "none", "hardware": "laptop",
            "reader": lb.helium.PROFILE, "save_usd": 1,
            "read_usd": 0.4, "save_seconds": 2, "search_seconds": 0.1, "contact": "@x", "how_to_run": "see link", **changes})
        lb.write(folder / "answers.json", [{"id": q["id"], "answer": text} for q in lb.questions()])
        return folder

    def rows(self):
        return [{"question_id": q["id"], "question": q["question"], "answer": "yes",
                 "question_type": q["category"]} for q in lb.questions()]

    def test_check_rejects_bad_entries(self):
        lb.check(self.entry("good"))
        for n, bad in enumerate(({"name": "<b>x</b>"}, {"memory": "magic"}, {"save_usd": None}, {"save_seconds": None}, {"save_seconds": 0}, {"llm": "other/model"}, {"llm": "none"},
                                 {"reader": {}}, {"hardware": ""},
                                 {"save_usd": float("nan")}, {"how_to_run": ""})):
            with self.assertRaises(ValueError):
                lb.check(self.entry(f"bad{n}", **bad))
        with self.assertRaises(ValueError):
            lb.check(self.entry("blank", text=" "))

    def test_search_needs_every_question(self):
        good = [{"id": q["id"], "items": [{"text": "a"}]} for q in lb.questions()]
        lb.check_search(good)
        with self.assertRaises(ValueError):
            lb.check_search(good[:-1])

    def test_pack_stops_at_limit(self):
        text = lb.pack([{"text": "é" * 9000, "session": None, "date": "d"}, {"text": "x"}])
        self.assertLessEqual(len(text.encode()), 16000)
        self.assertTrue(text.startswith("[d | memory] "))

    def test_marks_return_to_the_right_system(self):
        a, b = self.entry("alpha", "yes"), self.entry("beta", "no")
        board = self.root / "board"
        board.mkdir()
        lb.write(board / "scores.json", {"systems": []})
        (board / "page.md").write_text("top\n" + "\n".join(lb.MARKS) + "\nend\n")
        with patch.object(lb, "rows", self.rows), patch.object(lb, "BOARD", board), \
                patch.object(lb, "PAGES", (board / "page.md",)):
            lb.packet([a, b], self.root / "m")
            path = self.root / "m/to-mark.json"
            items = json.loads(path.read_text())
            self.assertNotIn("alpha", path.read_text())
            with self.assertRaises(ValueError):
                lb.score(self.root / "m", a, "test")
            for i in items:
                i["correct"] = {k: v == "yes" for k, v in i["answers"].items()}
            lb.write(path, items)
            lb.score(self.root / "m", a, "test")
            lb.score(self.root / "m", b, "test")
        systems = json.loads((board / "scores.json").read_text())["systems"]
        self.assertEqual([(s["name"], s["correct"]) for s in systems], [("Alpha", 50), ("Beta", 0)])
        self.assertEqual(systems[0]["by_type"], [6, 7, 8, 9, 10, 10])
        page = (board / "page.md").read_text()
        self.assertIn("| 1 | **Alpha** 1 | **50/50** (100%)", page)
        self.assertTrue(page.startswith("top\n") and page.endswith("\nend\n"))


if __name__ == "__main__":
    unittest.main()
