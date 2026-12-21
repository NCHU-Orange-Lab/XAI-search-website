"""Host handoff tests. No network, live assistant, or production changes."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import weekly_codex as driver
import weekly_release as release


class Handoff(unittest.TestCase):
    def test_receipt_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ai_search").mkdir()
            config = root / "ai_search/search.py"
            config.write_text('PUBLISHED = "kb/results/../../outside/production/"', encoding="utf8")
            with self.assertRaisesRegex(RuntimeError, "PUBLISHED"):
                driver.check_release(root)
            config.write_text('PUBLISHED = "kb/results/site_test/production/"', encoding="utf8")
            site = root / "kb/results/site_test/production"
            site.mkdir(parents=True)
            with self.assertRaisesRegex(RuntimeError, "回執"):
                driver.check_release(root)
            (site.parent/"pages_receipt.json").write_text(json.dumps(
                {"commit":"1"*40,"verified_assets":{"index.html":"0"*64}}), encoding="utf8")
            (site/"index.html").write_text("changed", encoding="utf8")
            with self.assertRaisesRegex(RuntimeError, "回執不符"):
                driver.check_release(root)

    def test_no_recursion(self):
        for key in (driver.MARKER, "CODEX_THREAD_ID"):
            with patch.dict(os.environ, {key: "existing"}, clear=True), \
                    self.assertRaisesRegex(RuntimeError, "Codex 對話"):
                driver.execute("unused")

    def test_lock_releases(self):
        with driver.single_run(), self.assertRaises(RuntimeError), driver.single_run():
            self.fail("second run entered")
        with driver.single_run():
            pass

    def fake(self, status, code=0):
        def run(args, **kw):
            self.assertEqual(args[-1], "-")
            self.assertIn("--no-subagents", args)
            self.assertEqual(kw["input"].decode("utf8"), driver.PROMPT)
            self.assertEqual(kw["env"][driver.MARKER], "1")
            if status:
                Path(args[args.index("--output-last-message")+1]).write_text(status, encoding="utf-8")
            return subprocess.CompletedProcess(args, code)
        out = io.StringIO()
        with patch.dict(os.environ, {driver.MARKER:"", "CODEX_THREAD_ID":""}), \
                patch.object(driver.subprocess, "run", side_effect=run) as fake, redirect_stdout(out):
            driver.execute("mock")
            fake.assert_called_once()
        return out.getvalue()

    def test_complete(self):
        self.assertIn("已核對", self.fake("已核對\nXAI2_WEEKLY_DONE"))

    def test_incomplete(self):
        for status, code in [("XAI2_WEEKLY_DONE", 1), (None, 0), ("", 0),
                             ("XAI2_WEEKLY_INCOMPLETE", 0), ("no marker", 0)]:
            with self.subTest(status=status, code=code), self.assertRaises(RuntimeError):
                self.fake(status, code)


class Gates(unittest.TestCase):
    def test_pending(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(ValueError, "裁定"):
            release.check_rulings(Path(tmp), [dict(id="a", issues=["q"], status="rule_pending", rows=[])])

    def test_missing_or_misplaced_rulings(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "RULINGS.md"
            rec = dict(id="2612.12345", issues=["q"], status="candidate", rows=[])
            for text in ["", "## 2612.123456\nx", "## 2612.12345\n\n## other\nx"]:
                path.write_text(text, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "RULINGS"):
                    release.check_rulings(Path(tmp), [rec])
            path.write_text("# 本週\n\n## 2612.12345\n原文、條文及個案紀錄\n", encoding="utf-8")
            release.check_rulings(Path(tmp), [rec])

    def test_grades(self):
        with tempfile.TemporaryDirectory() as tmp:
            row = dict(id="x1")
            rec = dict(id="1", issues=[], status="formal", rows=[row])
            for val in [None, "", "Z", "A", "B", "C"]:
                if val is not None:
                    row["grade"] = val
                if val in ("A", "B", "C"):
                    release.check_rulings(Path(tmp), [rec])
                else:
                    with self.assertRaisesRegex(ValueError, "grade"):
                        release.check_rulings(Path(tmp), [rec])


if __name__ == "__main__":
    unittest.main()
