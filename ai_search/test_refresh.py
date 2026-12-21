"""Exercise weekly index changes against a small in-memory database."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import search


class Refresh(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        root = patch.object(search, "ROOT", self.root)
        root.start()
        self.addCleanup(root.stop)
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript(search.SCHEMA)

    def refresh(self):
        output = io.StringIO()
        with self.db, redirect_stdout(output):
            self.assertEqual(search.refresh(self.db), 0)
        return json.loads(output.getvalue().splitlines()[-1])

    def plan(self):
        return [row[3] for row in self.db.execute(
            "EXPLAIN QUERY PLAN DELETE FROM files WHERE path=? OR parent=?", ("a", "a")
        )]

    def test_fresh_and_existing_index(self):
        self.assertFalse(any("SCAN files" in op for op in self.plan()))
        self.db.execute("DROP INDEX files_parent")
        self.refresh()
        self.assertTrue(any("files_parent" in op for op in self.plan()))
        self.assertFalse(any("SCAN files" in op for op in self.plan()))
        self.assertEqual(self.refresh(), {"new_chunks": 0})

    def test_changed_and_missing_archive(self):
        archive = self.root / "papers.zip"
        with ZipFile(archive, "w") as handle:
            handle.writestr("old.txt", "old entry")
        (self.root / "keep.txt").write_bytes(b"old entry")
        self.assertEqual(self.refresh()["new"], 2)
        self.db.execute("UPDATE files SET scope='history' WHERE path='papers.zip'")
        self.db.commit()
        with ZipFile(archive, "w") as handle:
            handle.writestr("new.txt", "updated entry")
        self.assertEqual(self.refresh()["changed"], 1)
        self.assertEqual(list(self.db.execute("SELECT path FROM files ORDER BY path")),
                         [("keep.txt",), ("papers.zip",), ("papers.zip!new.txt",)])
        self.assertEqual(self.db.execute("SELECT scope FROM files WHERE path='papers.zip'").fetchone()[0],
                         "history")
        archive.unlink()
        self.assertEqual(self.refresh()["missing"], 1)
        self.assertEqual(list(self.db.execute("SELECT path FROM files")), [("keep.txt",)])
        self.db.execute("INSERT INTO words(words, rank) VALUES ('integrity-check', 1)")

    def test_rollback(self):
        self.db.execute("DROP INDEX files_parent")
        (self.root / "a.txt").write_bytes(b"review")
        with patch.object(search, "add_source_notes", side_effect=RuntimeError("interrupted")):
            with self.assertRaisesRegex(RuntimeError, "interrupted"):
                self.refresh()
        self.assertEqual(self.db.execute("SELECT count(*) FROM files").fetchone()[0], 0)
        self.assertFalse(self.db.execute("SELECT 1 FROM sqlite_master WHERE name='files_parent'").fetchone())
        self.assertEqual(self.refresh()["new"], 1)


if __name__ == "__main__":
    unittest.main()
