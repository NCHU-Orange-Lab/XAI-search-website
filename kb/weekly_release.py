"""Weekly-intake counterpart of the QA and dry-run parts of kb/run_backfill.py and kb/release_backfill.py.

finish <batch>   batch QA over kb/results/weekly/<batch>/outputs/*.json (same checks as run_backfill.run_batch),
                 writes decisions.jsonl, candidates.jsonl, reviewed_other.jsonl, formal_rows.json, progress.json, issues.json
abstracts <batch>  list the non-formal papers whose abstract needs a zh-TW translation (abstracts_todo.json);
                 the translations are written to abstracts_zh.jsonl
trial  <batch>   prepare final.jsonl / accepted_rows.json, stage a trial merge in a temporary directory,
                 build the site from the staged data, check every decision is projected, run publish_pages dry run.
                 Nothing under xai/data, handoff/checks/r26_site or kb/results/*.jsonl is modified.
apply  <batch>   same checks, then merge into the survey data, append kb/results/weekly_books.json and add the
                 translations file. Requires successful QA. Site build and publish stay separate steps.
"""
import json, re, shutil, sys, tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "kb"))
import run_backfill as rb
import merge_review_batch as merge
import release_backfill as rel
import weekly_review as wr
from candidate_facets import filter_terms


def check_rulings(folder, records):
    """A question may remain in the audit log, but not as a pending decision."""
    path = folder / "RULINGS.md"
    log = path.read_text(encoding="utf-8-sig") if path.is_file() else ""
    for rec in records:
        pid = rec["id"]
        rb.require(rec["status"] != "rule_pending", f"{pid}: 由 Codex 完成裁定後再繼續")
        if rec["issues"]:
            section = re.search(rf"^##[ \t]+{re.escape(pid)}[ \t]*$\n(.*?)(?=^##[ \t]+|\Z)",
                                log, re.M | re.S)
            rb.require(section and section[1].strip(), f"{pid}: RULINGS.md 缺少本篇裁定")
        wr.check_grades(rec)


def finish(batch):
    folder = wr.bdir(batch)
    items = wr.items_for(batch)
    records = []
    for pid, item in items.items():
        rec = rb.load(folder / "outputs" / f"{pid}.json")
        rb.require(rec.get("source_sha256") == item[2]["source_sha256"], f"{pid}: 判定對應的原文版本已變")
        records.append(wr.validate_weekly(rec, item))
    check_rulings(folder, records)
    rows = [row for r in records for row in r["rows"]]
    rb.check_rows(rows)
    filter_terms([{"id": r["id"], "decision": r["status"], "review": r} for r in records if r["status"] != "formal"])
    rb.write_lines(folder / "decisions.jsonl", records)
    rb.write_lines(folder / "candidates.jsonl", (r for r in records if r["status"] == "candidate"))
    rb.write_lines(folder / "reviewed_other.jsonl", (r for r in records if r["status"] not in ("formal", "candidate")))
    rb.dump(folder / "formal_rows.json", rows)
    counts = dict(Counter(r["status"] for r in records))
    rb.dump(folder / "progress.json", dict(batch=batch, complete=True, processed=len(records), total=len(items),
                                           next_id=None, counts=counts, error=""))
    rb.dump(folder / "issues.json", [{"id": r["id"], "issue": s} for r in records for s in r["issues"]])
    print(json.dumps(dict(batch=batch, counts=counts, formal_rows=len(rows),
                          issues=sum(len(r["issues"]) for r in records)), ensure_ascii=False))


def prepare(batch, output):
    folder = wr.bdir(batch)
    books = {p["id"]: p for p in rb.load(folder / "batch.json")}
    progress = rb.load(folder / "progress.json")
    rb.require(progress["complete"] is True and not progress["error"], "批次 QA 尚未完成")
    decisions = merge.load_lines(folder / "decisions.jsonl")
    rb.require([r["id"] for r in decisions] == list(books), "判定與批次清單不一致")
    check_rulings(folder, decisions)
    accepted = []
    for rec in decisions:
        paper_rows = rec.pop("rows")
        rb.require((rec["status"] == "formal") == bool(paper_rows), "Decision and formal rows disagree")
        rec["row_ids"] = [row["id"] for row in paper_rows]
        if paper_rows:
            rec["status"] = "included"
        for record in [rec, *paper_rows]:
            if not record.get("source_path"):
                rb.require(record.get("status") == "needs_evidence" and not record.get("evidence"),
                           f"Missing source for {rec['id']}")
                continue
            path = (ROOT / record["source_path"]).resolve()
            rb.require(path.is_relative_to((ROOT / "handoff/fulltext_cache").resolve())
                       and merge.digest(path) == record["source_sha256"], f"Stale evidence for {rec['id']}")
            version = re.search(r"(\d{4}\.\d{4,5}v\d+)(?:$|[?#])", record.get("source_url") or "")
            record.setdefault("source_version", version[1] if version else "sha256:" + record["source_sha256"])
        for row in paper_rows:
            row["paper_id"] = rec["id"]
            for field in ("link", "title", "year"):  # weekly papers are not in baseline/candidates.json
                if not row.get(field):
                    row[field] = books[rec["id"]][field]
            accepted.append(row)
    output.mkdir(parents=True, exist_ok=True)
    rb.write_lines(output / "final.jsonl", decisions)
    rb.dump(output / "accepted_rows.json", accepted)


BOOKS = ROOT / "kb/results/weekly_books.json"


def pending_abstracts(batch):
    """Non-formal papers of the batch that have an abstract: each needs a zh-TW translation before the site builds."""
    books = {p["id"]: p for p in rb.load(wr.bdir(batch) / "batch.json")}
    formal = {r["id"] for r in merge.load_lines(wr.bdir(batch) / "decisions.jsonl") if r["status"] == "formal"}
    return {pid: p["abstract"] for pid, p in books.items() if pid not in formal and p["abstract"].strip()}


def abstracts(batch):
    """Write abstracts_todo.json; translations go to abstracts_zh.jsonl as lines {"id":..., "abstract_zh":...}
    (Traditional Chinese, technical terms in English, every number of the abstract kept verbatim)."""
    todo = pending_abstracts(batch)
    rb.dump(wr.bdir(batch) / "abstracts_todo.json", todo)
    print(json.dumps(dict(batch=batch, todo=list(todo), write_to=(wr.bdir(batch) / "abstracts_zh.jsonl").relative_to(ROOT).as_posix()),
                     ensure_ascii=False))


def stage_side_files(batch, stage, translations):
    """Bibliography list and abstract translations as they will be after this batch is applied."""
    books = rb.load(BOOKS) if BOOKS.exists() else []
    known = {p["id"] for p in books}
    new = [p for p in rb.load(wr.bdir(batch) / "batch.json") if p["id"] not in known]
    rb.dump(stage / "kb/results/weekly_books.json", books + new)
    shutil.copytree(rel.TRANSLATIONS, translations)
    todo = pending_abstracts(batch)
    lines = merge.load_lines(wr.bdir(batch) / "abstracts_zh.jsonl") if todo else []
    rb.require({l["id"] for l in lines} == set(todo) and len(lines) == len(todo), "摘要翻譯與待譯清單不一致")
    if lines:
        rb.write_lines(translations / f"candidate_abstracts_zh_weekly_{batch}.jsonl", lines)
    return books + new, lines


def build_and_check(batch, output, stage, site, translations):
    source = Path(merge.LOOPS[1])
    for name in ("citations.json", "venue_rank.json"):
        shutil.copyfile(ROOT / source.parent / name, stage / source.parent / name)
    rel.run("xai/v6/integrate_v6.py", "--data", stage / source, "--exc", stage / merge.EXCLUDED,
            "--candidate-results", stage / "kb/results", "--candidate-translations", translations, "--out", site)
    rel.check_projection(output, site)
    rel.run("kb/publish_pages.py", "--site", site)


def trial(batch):
    output = wr.bdir(batch) / "release"
    rb.require(not (output / "applied.json").exists(), "本批已正式合併")
    prepare(batch, output)
    with tempfile.TemporaryDirectory(prefix="xai-weekly-trial-") as tmp:
        stage = Path(tmp) / "staging"
        rel.run("kb/merge_review_batch.py", output, "--dest", stage)
        stage_side_files(batch, stage, Path(tmp) / "translations")
        build_and_check(batch, output, stage, Path(tmp) / "site", Path(tmp) / "translations")
    print(f"{batch}: dry run passed", flush=True)


def apply(batch):
    """Merge the batch into the survey data, register bibliography and translations. Run only after `trial` passes
    under the standing weekly authorization. Building and publishing the site is a separate step."""
    output = wr.bdir(batch) / "release"
    rb.require(not (output / "applied.json").exists(), "本批已正式合併")
    prepare(batch, output)
    stage = output / "staging"
    rb.require(not stage.exists(), "已有未完成的 staging，先檢查 merge_manifest.json")
    rel.run("kb/merge_review_batch.py", output, "--dest", stage)
    with tempfile.TemporaryDirectory(prefix="xai-weekly-apply-") as tmp:
        books, lines = stage_side_files(batch, stage, Path(tmp) / "translations")
        build_and_check(batch, output, stage, Path(tmp) / "site", Path(tmp) / "translations")
    rel.run("kb/merge_review_batch.py", output, "--dest", stage, "--apply")
    rb.dump(BOOKS, books)
    if lines:
        rb.write_lines(rel.TRANSLATIONS / f"candidate_abstracts_zh_weekly_{batch}.jsonl", lines)
    rb.dump(output / "applied.json", dict(batch=batch, books=len(books), translations=len(lines)))
    print(f"{batch}: applied", flush=True)


if __name__ == "__main__":
    {"finish": finish, "abstracts": abstracts, "trial": trial, "apply": apply}[sys.argv[1]](sys.argv[2])
