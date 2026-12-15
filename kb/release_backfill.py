"""Stage a settled review batch. With --apply, merge and verify its GitHub Pages release."""
import argparse
from collections import Counter
from contextlib import ExitStack
import errno
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
from urllib.parse import quote

import merge_review_batch as merge
from publish_pages import ORIGIN
from run_backfill import ROOT, RESULTS, RUN_PYTHON, check_rows, dump, exclusive, load, require, save, write_lines

TRANSLATIONS = ROOT / "handoff/checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_220/release_preview/translations"


def prepare(batch, output):
    expected = load(RESULTS / "backfill_batches.json")[batch.name]
    progress = load(batch / "progress.json")
    require(progress["batch"] == batch.name and progress["complete"] is True and not progress["error"],
            "Review batch has not completed QA")
    decisions = merge.load_lines(batch / "decisions.jsonl")
    require([r["id"] for r in decisions] == expected and len(set(expected)) == len(expected)
            and progress["processed"] == progress["total"] == len(expected)
            and progress["counts"] == Counter(r["status"] for r in decisions), "Batch record or count mismatch")
    rows = load(batch / "formal_rows.json")
    require(rows == [row for r in decisions for row in r["rows"]], "Formal rows differ from reviewed records")
    check_rows(rows)
    accepted = []
    for rec in decisions:
        paper_rows = rec.pop("rows")
        require((rec["status"] == "formal") == bool(paper_rows), "Decision and formal rows disagree")
        rec["row_ids"] = [row["id"] for row in paper_rows]
        if paper_rows:
            rec["status"] = "included"
        for record in [rec, *paper_rows]:
            if not record.get("source_path"):
                require(record.get("status") == "needs_evidence" and not record.get("evidence"),
                        f"Missing source for {rec['id']}")
                continue
            path = (ROOT / record["source_path"]).resolve()
            require(path.is_relative_to((ROOT / "handoff/fulltext_cache").resolve())
                    and merge.digest(path) == record["source_sha256"], f"Stale evidence for {rec['id']}")
            version = re.search(r"(\d{4}\.\d{4,5}v\d+)(?:$|[?#])", record.get("source_url") or "")
            record.setdefault("source_version", version[1] if version else "sha256:" + record["source_sha256"])
        for row in paper_rows:
            row["paper_id"] = rec["id"]
            accepted.append(row)
    write_lines(output / "final.jsonl", decisions)
    dump(output / "accepted_rows.json", accepted)


def run(script, *args):
    subprocess.run([*RUN_PYTHON, str(ROOT / script), *map(str, args)], check=True, cwd=ROOT)


def validate_receipt(path):
    r = load(path)
    require(r.get("url") == ORIGIN and re.fullmatch(r"[a-f0-9]{40}", r.get("commit", ""))
            and {"index.html", "kb/manifest.json", "data/loops.json"} <= r.get("verified_assets", {}).keys()
            and all(re.fullmatch(r"[a-f0-9]{64}", h) for h in r["verified_assets"].values()),
            f"Not a verified GitHub Pages receipt: {path}")
    return r["commit"]


def build(stage, site):
    source = Path(merge.LOOPS[1])
    for name in ("citations.json", "venue_rank.json"):
        shutil.copyfile(ROOT / source.parent / name, stage / source.parent / name)
    run("xai/v6/integrate_v6.py", "--data", stage / source, "--exc", stage / merge.EXCLUDED,
        "--candidate-results", stage / "kb/results", "--candidate-translations", TRANSLATIONS, "--out", site)


def check_projection(output, site):
    for decision in merge.load_lines(output / "final.jsonl"):
        pid = decision["id"]
        page = load(site / "kb/papers" / (quote(pid, safe=".-_") + ".json"))
        if decision["status"] == "included":
            published = {r["id"]: r for r in page.get("loops", [])}
            require(set(decision["row_ids"]) <= published.keys(), f"Missing published loop: {pid}")
            for rid in decision["row_ids"]:
                require(published[rid].get("evidence") and published[rid].get("source_sha256"),
                        f"Published loop has no supporting source: {rid}")
        else:
            expected = merge.public_evidence({k:decision[k] for k in merge.PUBLIC if k in decision})
            require(page.get("review") == expected, f"Published decision differs from reviewed input: {pid}")


def release(batch, args):
    output = batch / "release"
    receipt = output / "pages_receipt.json"
    handoff = output / "HANDOFF.md"
    identity = {f: merge.digest(batch / f) for f in ("decisions.jsonl", "formal_rows.json", "progress.json")}
    identity_path = output / "inputs.json"
    if identity_path.exists():
        require(identity == load(identity_path), "Settled inputs changed after release preparation")
    if args.apply:
        validate_receipt(args.first_receipt)
    pending = RESULTS / "backfill_release_pending.json"
    if pending.exists():
        require(load(pending)["batch"] == str(batch), f"Resume the pending batch recorded in {pending}")

    def finish():
        commit = validate_receipt(receipt)
        save(handoff, f"# {batch.name} 發布完成\n\nGitHub Pages 已驗證版本 `{commit}`。\n")
        if pending.exists():
            pending.unlink()
        # Retain the manifest, evidence, release receipt and input identity;
        # the staged full-database snapshots are recoverable and large.
        for name in [*merge.LOOPS, merge.EXCLUDED, *merge.REVIEWS,
                     "handoff/checks/r26_site/citations.json", "handoff/checks/r26_site/venue_rank.json"]:
            (output / "staging" / name).unlink(missing_ok=True)
        print(f"{batch.name}: verified {commit}", flush=True)

    if receipt.exists():
        require(identity_path.exists(), "Missing receipt input identity")
        finish()
        return
    prepare(batch, output)
    dump(identity_path, identity)
    publish_args = ["--checkout", args.checkout] if args.checkout else []
    if args.expected_base:
        publish_args.extend(["--expected-base",args.expected_base])
    revision_args = []
    if args.supersedes:
        previous = args.supersedes.resolve(strict=True)
        require(previous.parent.name == batch.name and output.resolve() != previous, "Wrong previous batch")
        validate_receipt(previous / "pages_receipt.json")
        revision_args = ["--supersedes", previous]
    with tempfile.TemporaryDirectory(prefix="xai-backfill-release-") as tmp:
        stage = output / "staging" if args.apply else Path(tmp) / "staging"
        manifest = stage / "merge_manifest.json"
        if not manifest.exists():
            run("kb/merge_review_batch.py", output, "--dest", stage, *revision_args)
        site = Path(tmp) / "site"
        save(handoff, f"# {batch.name} 試合併\n\n已產生合併清單。下一步為完整建置與公開檔案 QA。\n")
        build(stage, site)
        check_projection(output, site)
        run("kb/publish_pages.py", "--site", site, *publish_args)
        if not args.apply:
            save(handoff, f"# {batch.name} 試合併通過\n\n正式列、候選判定、網站建置和公開檔案均通過 QA。\n")
            print(f"{batch.name}: dry run passed", flush=True)
            return
        dump(pending, {"batch": str(batch), "inputs": identity})
        save(handoff, f"# {batch.name} 待發布驗證\n\n試建 QA 已通過。請以相同參數重跑以續接合併和發布。\n")
        run("kb/merge_review_batch.py", output, "--dest", stage, *revision_args, "--apply")
        run("kb/publish_pages.py", "--site", site, *publish_args, "--push", "--receipt", receipt)
        finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", type=Path)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--first-receipt", type=Path)
    parser.add_argument("--checkout", type=Path)
    parser.add_argument("--supersedes", type=Path)
    parser.add_argument("--expected-base")
    args = parser.parse_args()
    if args.apply and not args.first_receipt:
        parser.error("--apply requires --first-receipt")
    with ExitStack() as locks:
        # A receipt can become visible just before its publisher releases the lock.
        for attempt in range(30):
            try:
                locks.enter_context(exclusive(RESULTS / "backfill_release.lock"))
            except OSError as exc:
                if exc.errno not in (errno.EACCES, errno.EAGAIN) or attempt == 29:
                    raise
                time.sleep(2)
            else:
                break
        batch = args.batch.resolve(strict=True)
        try:
            release(batch, args)
        except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
            if (batch / "release/inputs.json").is_file():
                save(batch / "release/HANDOFF.md",
                     f"# {batch.name} 發布待續\n\n最近的失敗為 {exc}。修復後以原參數續跑。\n")
            raise


if __name__ == "__main__":
    main()
