"""Stage and apply a reviewed batch to the current survey and its public projections."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "xai/v6"))
import derive

LOOPS = ("xai/data/loops_v6.json", "handoff/checks/r26_site/loops_v6.json")
EXCLUDED = "xai/data/excluded_v6.json"
REVIEWS = ("kb/results/candidates.jsonl", "kb/results/needs_review.jsonl", "kb/results/reviewed_other.jsonl")
PUBLIC = ("id", "status", "component", "components", "gap", "missing", "mapping", "roles",
          "evidence", "reason", "source_url", "source_sha256", "source_version", "research_purpose",
          "proposals", "withdrawal_url", "bibliography", "history")


def public_evidence(record):
    if "evidence" in record:
        record["evidence"] = [{key: value for key, value in item.items() if key != "source_path"}
                              for item in record["evidence"]]
    return record


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def load_lines(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def project(batch):
    decisions = load_lines(batch / "final.jsonl")
    ids = {rec["id"] for rec in decisions}
    if len(ids) != len(decisions) or not ids:
        raise ValueError("Empty or duplicated paper IDs")
    raw = json.loads((batch / "accepted_rows.json").read_text(encoding="utf-8-sig"))
    accepted = raw["rows"] if isinstance(raw, dict) else raw
    included = {rec["id"] for rec in decisions if rec["status"] == "included"}
    rows = {}
    for raw_row in accepted:
        row = public_evidence(dict(raw_row))
        row.pop("source_path", None)
        key = row["id"]
        if key in rows or row.get("exclude") != "none":
            raise ValueError(f"Invalid included row {key}")
        row["derived"] = derive.derive(row)
        errors = derive.validate(row) + derive.strict_checks(row, row["derived"])
        if errors:
            raise ValueError((key, errors))
        rows[key] = row
    bibliography = None
    for rec in decisions:
        keys = rec.get("row_ids", [])
        if len(set(keys)) != len(keys) or (keys and rec["id"] not in included):
            raise ValueError(f"Invalid loop references for {rec['id']}")
        for key in keys:
            row = rows[key]
            if row.get("paper_id", rec["id"]) != rec["id"]:
                raise ValueError(f"Wrong paper_id for {key}")
            if not all(row.get(field) for field in ("link", "title", "year")):
                if bibliography is None:
                    baseline = ROOT / "kb/results/baseline/candidates.json"
                    bibliography = {p["id"]: p for p in json.loads(baseline.read_text(encoding="utf-8"))}
                paper = bibliography.get(rec["id"], {})
                for field in ("link", "title", "year"):
                    if not row.get(field):
                        row[field] = paper.get(field) or (rec.get("source_url") if field == "link" else None)
                    if not row[field]:
                        raise ValueError(f"{key}: missing bibliography field {field}")
            if not row.get("name"):
                row["name"] = row["title"]
            arxiv = re.search(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})", row["link"])
            if (not re.fullmatch("x" + re.escape(rec["id"]) + r"(?:-s[1-9][0-9]*)?", key)
                    or (arxiv and arxiv[1] != rec["id"])):
                raise ValueError((key, rec["id"]))
    if {key for rec in decisions if rec["id"] in included for key in rec["row_ids"]} != rows.keys():
        raise ValueError("Formal decisions and loop IDs disagree")
    if any(not r.get("row_ids") for r in decisions if r["id"] in included):
        raise ValueError("Missing formal rows")
    reviews = {name: {} for name in REVIEWS}
    for rec in decisions:
        status = rec["status"]
        if status == "included":
            continue
        if status not in {"candidate", "needs_review", "needs_evidence", "rule_pending", "withdrawn", "excluded", "reference"}:
            raise ValueError(f"Unsupported decision {status}")
        dest = REVIEWS[0] if status == "candidate" else REVIEWS[1] if status == "needs_review" else REVIEWS[2]
        reviews[dest][rec["id"]] = public_evidence({k:rec[k] for k in PUBLIC if k in rec})
    return ids, included, rows, reviews


def revise(name, current, expected, replacement, ids):
    """Keep unrelated records in place. Require an exact, unique old projection."""
    result = []
    seen = set()
    for row in current:
        key = row["id"]
        if name in LOOPS:
            owner = re.sub(r"-s[1-9][0-9]*$", "", key[1:]) if key.startswith("x") else None
            relevant = owner in ids or row.get("paper_id") in ids or key in replacement or key in expected
        else:
            relevant = key in ids
        if not relevant:
            result.append(row)
            continue
        if key in seen or expected.get(key) != row:
            raise ValueError(f"Unexpected, duplicated or changed record in {name}: {key}")
        seen.add(key)
        if key in replacement:
            result.append(replacement[key])
    if missing := expected.keys() - seen:
        raise ValueError(f"Missing records in {name}: {sorted(missing)}")
    result.extend(value for key, value in replacement.items() if key not in seen)
    return result


def stage(batch, directory, supersedes=None):
    before = {name: digest(ROOT / name) for name in (*LOOPS, EXCLUDED, *REVIEWS)}
    ids, included, rows, reviews = project(batch)
    if supersedes is not None:
        prior_ids, prior_included, prior_rows, prior_reviews = project(supersedes)
        if ids != prior_ids:
            raise ValueError("Revision must contain exactly the original paper IDs")
    changes = {}
    for name in LOOPS:
        old = json.loads((ROOT / name).read_text(encoding="utf-8"))
        if supersedes is not None:
            changes[name] = revise(name, old, prior_rows, rows, ids)
        else:
            if set(rows).intersection(r["id"] for r in old):
                raise ValueError("Loop ID already published; check batch receipt")
            changes[name] = old + list(rows.values())
    old = json.loads((ROOT / EXCLUDED).read_text(encoding="utf-8"))
    if supersedes is not None and any(r["id"] in prior_included for r in old):
        raise ValueError("Previously included paper also appears in excluded records")
    changes[EXCLUDED] = [r for r in old if r["id"] not in included]
    for name in REVIEWS:
        src = ROOT / name
        old = load_lines(src) if src.exists() else []
        if supersedes is not None:
            changes[name] = revise(name, old, prior_reviews[name], reviews[name], ids)
        else:
            changes[name] = [r for r in old if r["id"] not in ids] + list(reviews[name].values())
    files = {}
    for name, data in changes.items():
        dest = directory / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if name.endswith(".jsonl"):
            value = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in data)
        else:
            value = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        dest.write_text(value, encoding="utf-8", newline="\n")
        files[name] = {"before": before[name], "after": digest(dest)}
    if any(digest(ROOT / name) != value for name, value in before.items()):
        raise ValueError("Source changed during staging")
    return files


def revision_inputs(batch, supersedes):
    return {role: {name: digest(path / name) for name in ("final.jsonl", "accepted_rows.json")}
            for role, path in (("previous", supersedes), ("revision", batch))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", type=Path)
    parser.add_argument("--dest", type=Path, required=True)
    parser.add_argument("--supersedes", type=Path, help="Previously published release directory")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if args.dest.resolve() == ROOT:
        parser.error("--dest must be a separate staging directory")
    journal = args.dest / "merge_manifest.json"
    revision = args.dest / "revision_inputs.json"
    inputs = revision_inputs(args.batch, args.supersedes) if args.supersedes else None
    if not args.apply:
        if journal.exists() or revision.exists():
            raise SystemExit("Staged batch exists; inspect its manifest")
        files = stage(args.batch, args.dest, args.supersedes)
        if inputs:
            if inputs != revision_inputs(args.batch, args.supersedes):
                raise ValueError("Release changed during staging")
            revision.write_text(json.dumps(inputs, indent=2), encoding="utf-8")
        temporary = journal.with_suffix(".tmp")
        temporary.write_text(json.dumps(files, indent=2), encoding="utf-8")
        temporary.replace(journal)
        return
    if revision.exists() != bool(inputs) or (inputs and json.loads(revision.read_text(encoding="utf-8")) != inputs):
        raise ValueError("Revision inputs or --supersedes changed since staging")
    files = json.loads(journal.read_text(encoding="utf-8"))
    if set(files) != set((*LOOPS, EXCLUDED, *REVIEWS)):
        raise ValueError("Unexpected merge destinations")
    for name, hashes in files.items():
        if (set(hashes) != {"before", "after"} or not hashes["after"]
                or digest(ROOT / name) not in hashes.values() or digest(args.dest / name) != hashes["after"]):
            raise ValueError(f"Source changed since staging: {name}")
    for name, hashes in files.items():
        dest = ROOT / name
        if digest(dest) != hashes["after"]:
            temp = dest.with_suffix(dest.suffix + ".batch-tmp")
            temp.write_bytes((args.dest / name).read_bytes())
            if digest(temp) != hashes["after"] or digest(dest) != hashes["before"]:
                raise ValueError(f"Source changed during apply: {name}")
            temp.replace(dest)


if __name__ == "__main__":
    main()
