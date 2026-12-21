"""Host handoff tests. No network, live assistant, or production changes."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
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

    def test_legacy_run_is_inert(self):
        with patch("sys.argv", ["weekly_codex.py", "run"]), \
                patch.object(driver.subprocess, "run") as popen, redirect_stdout(io.StringIO()) as report:
            driver.main()
            popen.assert_not_called()
            self.assertIn("未啟動", report.getvalue())

    def make_job(self, root, folder, *, active=True, day="MO", cwd=None):
        path = root / folder / "automation.toml"
        path.parent.mkdir()
        state = "ACTIVE" if active else "PAUSED"
        path.write_text(f'''name = "{driver.JOB}"
status = "{state}"
kind = "cron"
execution_environment = "local"
cwds = [{json.dumps((cwd or root).as_posix())}]
rrule = "FREQ=WEEKLY;BYDAY={day};BYHOUR=9;BYMINUTE=0"
''', encoding="utf-8")

    def test_one_active(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_job(root, 'first', active=False)
            with self.assertRaises(RuntimeError):
                driver.check_schedule(root, root)
            self.make_job(root, 'second')
            self.assertEqual(driver.check_schedule(root, root)["status"], "ACTIVE")
            self.make_job(root, 'duplicate')
            with self.assertRaises(RuntimeError):
                driver.check_schedule(root, root)

    def test_wrong_host(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(RuntimeError, "主機"):
            root = Path(tmp)
            self.make_job(root, 'job', cwd=root / 'copy')
            driver.check_schedule(root, root)

    def test_wrong_day(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(RuntimeError, "時間"):
            root = Path(tmp)
            self.make_job(root, 'job', day="TU")
            driver.check_schedule(root, root)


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
