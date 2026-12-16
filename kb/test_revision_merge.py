"""Exercise the revision CLI on isolated copies, never apply to the workspace."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch

if __package__:
    from . import merge_review_batch as merge
else:
    import merge_review_batch as merge


def write(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = ("".join(json.dumps(row) + "\n" for row in rows)
            if path.suffix == ".jsonl" else json.dumps(rows))
    path.write_text(data, encoding="utf-8")


class RevisionTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.old = self.root / "old"
        self.new = self.root / "new"
        self.dest = self.root / "stage"
        src = merge.ROOT / "kb/results/backfill/b001/release"
        self.old.mkdir()
        for name in ("final.jsonl", "accepted_rows.json"):
            if (src / name).is_file():
                shutil.copyfile(src / name, self.old / name)
            else:   # kb/results/backfill was packed into backfill.zip on 2026-12-16 (handoff/ARCHIVE_INDEX.md)
                with zipfile.ZipFile(merge.ROOT / "kb/results/backfill.zip") as archive:
                    (self.old / name).write_bytes(archive.read("backfill/b001/release/" + name))
        _, _, rows, reviews = merge.project(self.old)
        self.rows = list(rows.values())
        self.candidates = list(reviews[merge.REVIEWS[0]].values())
        self.assertTrue(self.candidates and self.rows)
        for name in merge.LOOPS:
            write(self.root / name, [{"id": "unrelated"}] + self.rows)
        for name, records in reviews.items():
            write(self.root / name, list(records.values()))
        write(self.root / merge.EXCLUDED, [])
        self.decisions = merge.load_lines(self.old / "final.jsonl")
        self.accepted = json.loads((self.old / "accepted_rows.json").read_text(encoding="utf-8"))
        self.accepted[0]["notes"] = "test revision"
        self.pid = self.candidates[0]["id"]
        next(r for r in self.decisions if r["id"] == self.pid)["status"] = "rule_pending"
        write(self.new / "final.jsonl", self.decisions)
        write(self.new / "accepted_rows.json", self.accepted)
        root_patch = patch.object(merge, "ROOT", self.root)
        root_patch.start()
        self.addCleanup(root_patch.stop)

    def cli(self, *extra):
        argv = ["merge", str(self.new), "--dest", str(self.dest),
                "--supersedes", str(self.old), *extra]
        with patch.object(sys, "argv", argv):
            merge.main()

    def test_revision_and_resumable_apply(self):
        self.cli()
        self.cli("--apply")
        self.cli("--apply")
        for name in merge.LOOPS:
            data = json.loads((self.root / name).read_text(encoding="utf-8"))
            self.assertEqual(data[0], {"id": "unrelated"})
            self.assertEqual(data[1]["notes"], "test revision")
            self.assertEqual(data[2:], self.rows[1:])
        for name in merge.REVIEWS:
            matches = [r for r in merge.load_lines(self.root / name) if r["id"] == self.pid]
            self.assertEqual(len(matches), int(name == merge.REVIEWS[2]))

    def test_normal_merge_rejects_duplicate(self):
        with self.assertRaisesRegex(ValueError, "already published"):
            merge.stage(self.new, self.dest)

    def test_demote_paper_with_multiple_loops(self):
        paper = next(r for r in self.decisions if len(r.get("row_ids", [])) > 1)
        removed = set(paper["row_ids"])
        paper.update(status="candidate", row_ids=[])
        write(self.new / "final.jsonl", self.decisions)
        write(self.new / "accepted_rows.json", [r for r in self.accepted if r["id"] not in removed])
        self.cli()
        for name in merge.LOOPS:
            data = json.loads((self.dest / name).read_text(encoding="utf-8"))
            self.assertEqual({r["id"] for r in data}, {"unrelated"} | ({r["id"] for r in self.rows} - removed))
        self.assertIn(paper["id"], {r["id"] for r in merge.load_lines(self.dest / merge.REVIEWS[0])})

    def test_unexpected_loop_for_reviewed_paper(self):
        write(self.root / merge.LOOPS[1], self.rows + [{"id": "x" + self.pid + "-s3"}])
        with self.assertRaisesRegex(ValueError, "Unexpected"):
            self.cli()

    def test_changed_batch_ids(self):
        write(self.new / "final.jsonl", self.decisions + [{"id": "other", "status": "candidate"}])
        with self.assertRaisesRegex(ValueError, "original paper IDs"):
            self.cli()

    def test_changed_master_or_review(self):
        cases = [(name, self.rows) for name in merge.LOOPS] + [(merge.REVIEWS[0], self.candidates)]
        for name, items in cases:
            for bad in (items[1:], items + items[:1], [dict(items[0], reason="changed")] + items[1:]):
                with self.subTest(name=name, size=len(bad)):
                    write(self.root / name, bad)
                    with self.assertRaisesRegex(ValueError, name):
                        self.cli()
                    write(self.root / name, items)

    def test_apply_rechecks_inputs_and_all_sources(self):
        self.cli()
        initial = merge.digest(self.root / merge.LOOPS[0])
        write(self.new / "final.jsonl", [])
        with self.assertRaisesRegex(ValueError, "Revision inputs"):
            self.cli("--apply")
        write(self.new / "final.jsonl", self.decisions)
        write(self.root / merge.REVIEWS[-1], [])
        with self.assertRaisesRegex(ValueError, "Source changed"):
            self.cli("--apply")
        self.assertEqual(merge.digest(self.root / merge.LOOPS[0]), initial)


if __name__ == "__main__":
    unittest.main()
