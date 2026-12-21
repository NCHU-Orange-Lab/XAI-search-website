"""Weekly-intake counterpart of kb/claude_review.py: same inputs, contract and validation, but the papers come
from kb/results/discovery.sqlite3 (kb/discover.py) instead of the backfill manifest, so the backfill manifests
and their fingerprints are not touched.

make   <batch> <id> [<id> ...]   create kb/results/weekly/<batch>/batch.json from discovery records
prep   <batch>                   fetch/locate full text (arXiv requests are serial, >=3 s apart) and write
                                 claude_inputs/<id>/{paper.txt,meta.json}; prints JSON {batch, todo, dir}
check  <batch> <id>              validate outputs/<id>.json exactly as run_backfill.validate does
status <batch>                   list ids still lacking a valid output

The reviewer writes kb/results/weekly/<batch>/outputs/<id>.json.
"""
import json, re, sqlite3, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "kb"))
import run_backfill as rb  # main() is guarded

WEEKLY = ROOT / "kb/results/weekly"


def bdir(batch):
    return WEEKLY / batch


def make(batch, ids):
    db = sqlite3.connect(f"file:{(ROOT / 'kb/results/discovery.sqlite3').as_posix()}?mode=ro", uri=True)
    books = []
    for pid in ids:
        row = db.execute("select id,payload from works where source='arxiv' and id like ?", (f"%/abs/{pid}v%",)).fetchone()
        if not row:
            raise SystemExit(f"{pid} 不在 discovery.sqlite3")
        p = json.loads(row[1])
        terms = [t for (t,) in db.execute("select term from matches where source='arxiv' and id=?", (row[0],))]
        books.append(dict(id=pid, title=p["title"], abstract=p.get("abstract") or "", year="20" + pid[:2],
                          status="new", source="每週檢索 arXiv", reason="", category="",
                          link="https://arxiv.org/abs/" + pid, queries=terms, discovery_id=row[0]))
    d = bdir(batch)
    if (d / "batch.json").exists():
        raise SystemExit("batch.json 已存在，改用新的批次名稱")
    d.mkdir(parents=True)
    rb.dump(d / "batch.json", books)
    print(json.dumps(dict(batch=batch, ids=ids), ensure_ascii=False))


def items_for(batch, local=True):
    out = {}
    for paper in rb.load(bdir(batch) / "batch.json"):
        pid = paper["id"]
        path, url = rb.get_source(paper, local)
        raw = path.read_bytes() if path else b""
        lines = raw.decode("utf-8-sig", "replace").splitlines()
        if rb.ARXIV.fullmatch(pid) and url.endswith(pid):
            ver = re.search(re.escape(pid) + r"(v\d+)\b", "\n".join(lines[:60]))
            if ver:
                url += ver[1]
        source = dict(source_url=url, source_path=path.relative_to(ROOT).as_posix() if path else None,
                      source_sha256=rb.digest(raw) if path else None)
        source["source_version"] = (url if re.search(r"v\d+$", url) else
                                    ("sha256:" + source["source_sha256"] if path else None))
        out[pid] = (paper, lines, source)
    return out


def validate_weekly(rec, item):
    rec = rb.validate(rec, *item)
    check_grades(rec)
    return rec


def check_grades(rec):
    for row in rec["rows"]:
        rb.require(row.get("grade") in ("A", "B", "C"), f"{row['id']}: 正式列缺少有效 grade")


def valid_existing(batch, pid, item):
    p = bdir(batch) / "outputs" / f"{pid}.json"
    if not p.exists():
        return False
    try:
        rec = rb.load(p)
        if rec.get("source_sha256") != item[2]["source_sha256"]:
            return False
        validate_weekly(rec, item)
        return True
    except Exception:
        return False


def prep(batch):
    items = items_for(batch, local=False)
    todo = [pid for pid, it in items.items() if not valid_existing(batch, pid, it)]
    base = bdir(batch) / "claude_inputs"
    for pid in todo:
        paper, lines, source = items[pid]
        d = base / pid
        d.mkdir(parents=True, exist_ok=True)
        (d / "paper.txt").write_text("".join(f"{i} | {l}\n" for i, l in enumerate(lines, 1)), encoding="utf-8")
        meta = dict(bibliography={k: paper.get(k) for k in ("id", "title", "year", "link")},
                    prior_record=dict(status=None, category=None, reason=None, note="每週檢索的新論文，沒有舊紀錄"),
                    discovery_terms=paper.get("queries"),
                    source={k: v for k, v in source.items() if k != "source_path"},
                    n_lines=len(lines),
                    output=(bdir(batch) / "outputs" / f"{pid}.json").relative_to(ROOT).as_posix())
        if not lines:
            meta["source_note"] = "本次未取得全文；標 needs_evidence，missing 含 source、引文留空。"
        (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    (bdir(batch) / "outputs").mkdir(parents=True, exist_ok=True)
    base.mkdir(parents=True, exist_ok=True)
    (base / "CONTRACT.txt").write_text(rb.CONTRACT + """
本週由 Codex 自行判定所有疑義並記於 RULINGS.md。rule_pending 僅供暫存。
每列須有依原文判定的 grade（A、B 或 C）。其他規定同上。
""", encoding="utf-8")
    print(json.dumps(dict(batch=batch, todo=todo, dir=base.relative_to(ROOT).as_posix(),
                          no_fulltext=[p for p in todo if not items[p][1]]), ensure_ascii=False))


def check(batch, pid):
    item = items_for(batch)[pid]
    p = bdir(batch) / "outputs" / f"{pid}.json"
    try:
        rec = rb.load(p)
        for k in ("source_path", "source_sha256", "source_url", "source_version"):
            rec.pop(k, None)
        rec = validate_weekly(rec, item)
        rb.dump(p, rec)
        print("OK", pid, rec["status"])
    except Exception as exc:
        print("FAIL", pid, f"{type(exc).__name__}: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "make":
        make(sys.argv[2], sys.argv[3:])
    elif cmd == "prep":
        prep(sys.argv[2])
    elif cmd == "check":
        check(sys.argv[2], sys.argv[3])
    elif cmd == "status":
        items = items_for(sys.argv[2])
        print(json.dumps([p for p, it in items.items() if not valid_existing(sys.argv[2], p, it)]))
