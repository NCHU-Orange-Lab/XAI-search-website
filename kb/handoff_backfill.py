"""Move a QA-complete parallel backfill batch into the publication queue."""

import argparse
from pathlib import Path
import shutil
import tempfile

from release_backfill import prepare
from run_backfill import RESULTS, exclusive, load, require, save


RESULT_FILES = (
    "decisions.jsonl", "formal_rows.json", "candidates.jsonl",
    "reviewed_other.jsonl", "issues.json", "HANDOFF.md", "progress.json",
)


def handoff(source, destination_root):
    batch = source.name
    require(batch in load(RESULTS / "backfill_batches.json"), f"Unknown batch {batch}")
    destination = destination_root / batch
    with exclusive(destination_root / "run.lock"):
        with tempfile.TemporaryDirectory(dir=destination_root, prefix="handoff-") as temporary:
            staging = Path(temporary) / batch
            staging.mkdir()
            for name in RESULT_FILES:
                shutil.copyfile(source / name, staging / name)
            prepare(staging, Path(temporary))
            if destination.exists():
                require(all((destination / name).read_bytes() == (staging / name).read_bytes()
                            for name in RESULT_FILES), f"Different results already exist for {batch}")
            else:
                staging.rename(destination)

        lines = ["# 全量覆核規則疑義", ""]
        for path in sorted(destination_root.glob("b*/issues.json")):
            lines.extend(f"- {path.parent.name} / {item['id']} — {item['issue']}" for item in load(path))
        save(destination_root / "RULE_ISSUES.md", "\n".join(lines) + "\n")
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, default=RESULTS / "backfill")
    args = parser.parse_args()
    print(handoff(args.source, args.out))


if __name__ == "__main__":
    main()
