"""Claude-side replacement for the Codex reader sessions of kb/run_backfill.py.

prep  <batch>          write numbered source + metadata for papers lacking a valid checkpoint;
                       prints JSON {batch, todo:[ids], dir}
check <batch> <id>     validate native/reader/outputs/<id>.json exactly as run_backfill does
status <batch>         list ids still lacking a valid checkpoint

The reviewer writes kb/results/backfill_parallel/<b>/<b>/native/reader/outputs/<id>.json,
which run_backfill.py accepts as a native checkpoint (no Codex call).
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "kb"))
import run_backfill as rb  # main() is guarded

PAR = ROOT / "kb/results/backfill_parallel"


def items_for(batch):
    batches = rb.load(rb.RESULTS / "backfill_batches.json")
    ids = batches[batch] if isinstance(batches, dict) else next(b["ids"] for b in batches if b["batch"] == batch)
    books = {p["id"]: p for p in rb.load(rb.RESULTS / "baseline/candidates.json")}
    out = {}
    for pid in ids:
        paper = books[pid]
        path, url = rb.get_source(paper, True)
        raw = path.read_bytes() if path else b""
        lines = raw.decode("utf-8-sig", "replace").splitlines()
        if rb.ARXIV.fullmatch(pid) and url.endswith(pid):
            ver = rb.re.search(rb.re.escape(pid) + r"(v\d+)\b", "\n".join(lines[:60]))
            if ver:
                url += ver[1]
        source = dict(source_url=url, source_path=path.relative_to(ROOT).as_posix() if path else None,
                      source_sha256=rb.digest(raw) if path else None)
        source["source_version"] = (url if rb.re.search(r"v\d+$", url) else
                                    ("sha256:" + source["source_sha256"] if path else None))
        out[pid] = (paper, lines, source)
    return out


def bdir(batch):
    return PAR / batch / batch


def valid_existing(batch, pid, item):
    d = bdir(batch)
    paths = [d / "native/reader/outputs" / f"{pid}.json", *sorted(d.glob(f"sessions/*/reader/outputs/{pid}.json"))]
    for p in paths:
        if p.exists():
            try:
                rec = rb.load(p)
                if rec.get("source_sha256") != item[2]["source_sha256"]:
                    continue
                rb.validate(rec, *item)
                return True
            except Exception:
                continue
    return False


def prep(batch):
    items = items_for(batch)
    todo = [pid for pid, it in items.items() if not valid_existing(batch, pid, it)]
    base = bdir(batch) / "claude_inputs"
    for pid in todo:
        paper, lines, source = items[pid]
        d = base / pid
        d.mkdir(parents=True, exist_ok=True)
        (d / "paper.txt").write_text("".join(f"{i} | {l}\n" for i, l in enumerate(lines, 1)), encoding="utf-8")
        stub = {k: paper.get(k) for k in ("id", "title", "year", "link")}
        if (".backfill-notice" in Path(source.get("source_path") or "").name or
                any(x in str(paper.get(k, "")).lower() for x in ("retract", "withdraw") for k in ("status", "category"))):
            stub["withdrawal_alert"] = True
        meta = dict(bibliography=stub, prior_record={k: paper.get(k) for k in ("status", "category", "reason")},
                    source={k: v for k, v in source.items() if k != "source_path"},
                    n_lines=len(lines), output=str((bdir(batch) / "native/reader/outputs" / f"{pid}.json").relative_to(ROOT)).replace("\\", "/"))
        if not lines:
            meta["source_note"] = "本次未取得全文；標 needs_evidence，missing 含 source、引文留空。"
        (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    (bdir(batch) / "native/reader/outputs").mkdir(parents=True, exist_ok=True)
    (base / "CONTRACT.txt").parent.mkdir(parents=True, exist_ok=True)
    (base / "CONTRACT.txt").write_text(rb.CONTRACT, encoding="utf-8")
    print(json.dumps(dict(batch=batch, todo=todo, dir=str(base.relative_to(ROOT)).replace("\\", "/")), ensure_ascii=False))


def check(batch, pid):
    item = items_for(batch)[pid]
    p = bdir(batch) / "native/reader/outputs" / f"{pid}.json"
    try:
        rec = rb.load(p)
        for k in ("source_path", "source_sha256", "source_url", "source_version"):
            rec.pop(k, None)
        rec = rb.validate(rec, *item)
        rb.dump(p, rec)  # store with program-supplied source fields, as runner expects
        print("OK", pid, rec["status"])
    except Exception as exc:
        print("FAIL", pid, f"{type(exc).__name__}: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "prep":
        prep(sys.argv[2])
    elif cmd == "check":
        check(sys.argv[2], sys.argv[3])
    elif cmd == "status":
        items = items_for(sys.argv[2])
        print(json.dumps([p for p, it in items.items() if not valid_existing(sys.argv[2], p, it)]))
