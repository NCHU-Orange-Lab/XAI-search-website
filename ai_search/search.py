"""Build, query, verify and refresh the local XAI2 corpus. Run with Python 3.11+."""

import argparse
from collections import Counter
import csv
from hashlib import sha256
from html.parser import HTMLParser
import io
import json
from pathlib import Path, PurePosixPath
import re
import sqlite3
import tarfile
from tempfile import NamedTemporaryFile
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATABASE = HERE / "corpus.sqlite3"
PUBLISHED = "kb/results/site_20261222_022302/production/"
EMAIL = re.compile(r"(?<![\w.+%\-])[\w.+%\-]{1,256}@[\w.\-]{1,255}\.[A-Za-z]{2,63}")
SECRET = re.compile(
    r"(?im)^[^\n]*(?:authorization\s*[:=]|(?:api[_-]?key|access[_-]?token|password|cookie|client[_-]?secret)"
    r"\s*[\"']?\s*[:=]\s*[\"']?\s*[^\s\"']{8,})[^\n]*$"
    r"|\b(?:sk-(?:proj-)?[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9_]{20,})\b"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"
)
ARXIV = re.compile(r"(?<!\d)(\d{4}\.\d{4,5})(?!\d)")
PAPER_REFERENCE = re.compile(r'(?:arxiv\.org/(?:abs|pdf)/|"paper(?:_id)?"\s*:\s*")(\d{4}\.\d{4,5})(?!\d)')
CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
RULE_FILES = {
    "XAI2_爭議與裁定判決書_2026-12-13.md", "JUDGMENT_2026-12-14.md",
    "AGENTS.md", "design_v6_2026-11-23.md", "CODE_V6.md", "RULEPACK_V6.md",
    "RULE_DECISIONS_R24.md", "codebook.py", "derive.py", "check_batch.py",
    "DRAFT5_RULES.md", "build_rulepack.py",
}
SCOPES = ("published", "rules", "progress", "review", "papers", "source", "history", "runtime")
# Refresh deletes a path together with its archive members. Without an index
# on parent, even a brand new path incurs a scan of the entire files table.
PARENT_INDEX = "CREATE INDEX IF NOT EXISTS files_parent ON files(parent) WHERE parent IS NOT NULL"
SCHEMA = """
CREATE TABLE files (
    path TEXT PRIMARY KEY, sha256 TEXT NOT NULL, bytes INTEGER NOT NULL,
    scope TEXT NOT NULL, parent TEXT, format TEXT NOT NULL
) WITHOUT ROWID;
CREATE INDEX files_sha ON files(sha256);
CREATE INDEX files_scope ON files(scope, sha256);
CREATE TABLE content (
    sha256 TEXT PRIMARY KEY, status TEXT NOT NULL, note TEXT
) WITHOUT ROWID;
CREATE TABLE chunks (
    id INTEGER PRIMARY KEY, sha256 TEXT NOT NULL, locator TEXT NOT NULL,
    record_id TEXT, paper_id TEXT, text TEXT NOT NULL
);
CREATE INDEX chunks_sha ON chunks(sha256);
CREATE INDEX chunks_record ON chunks(record_id);
CREATE INDEX chunks_paper ON chunks(paper_id);
CREATE VIRTUAL TABLE words USING fts5(text, content='chunks', content_rowid='id', tokenize='trigram');
""" + PARENT_INDEX + ";"


def fingerprint(path):
    with path.open("rb") as stream:
        return sha256_stream(stream)


def sha256_stream(stream):
    digest = sha256()
    size = 0
    while block := stream.read(1024 * 1024):
        digest.update(block)
        size += len(block)
    return digest.hexdigest(), size


def physical_files():
    for path in ROOT.iterdir():
        if path == HERE or path.name == ".secrets":  # API keys stay out of the index
            continue
        if path.is_file():
            yield path
        elif path.is_dir():
            yield from (item for item in path.rglob("*") if item.is_file())


def scope_for(path):
    parts = PurePosixPath(path.split("!", 1)[0]).parts
    name = parts[-1]
    if any(part in {".git", ".wrangler", ".playwright-cli", "__pycache__"} for part in parts):
        return "runtime"
    if path.startswith(PUBLISHED + "data/parts/"):
        return "runtime"  # Transport copies of the indexed datasets.
    if path.startswith(PUBLISHED):
        return "published"
    if path.startswith(("kb/results/judgment_1213/production/", "kb/results/chrome_1214/production/")):
        return "history"
    if ".bak" in name or any(part.startswith(("backup", "archive", "build", "cloudflare-preview", "github_candidate_release", "site_candidate_release")) for part in parts[:-1]):
        return "history"
    if path.startswith("kb/rules/") and (name in {"README.md", "intake.md", "candidates.md"} or name.startswith("RULINGS_") and name.endswith(".md")):
        return "rules"
    if name in RULE_FILES or path.startswith("handoff/round24_tools/briefs/"):
        return "rules"
    if name.startswith(("HANDOFF", "WORK_STATUS")):
        return "progress"
    if path.startswith("handoff/fulltext_cache/"):
        return "papers"
    if path.startswith("handoff/checks/"):
        return "review"
    return "source"


def private_path(path):
    parts = PurePosixPath(path.replace("!", "/")).parts
    return any(part in {".git", ".wrangler"} for part in parts) or any(
        part.startswith(".env") or part.lower() in {"credentials.json", "secrets.json", ".npmrc"}
        for part in parts
    )


def clean(text):
    if "@" in text:
        text = EMAIL.sub("[email redacted]", text)
    lowered = text.lower()
    if any(seed in lowered for seed in ("authorization", "api", "token", "password", "cookie", "secret", "sk-", "ghp_", "gho_", "ghu_", "ghs_", "ghr_", "private key")):
        text = SECRET.sub("[redacted]", text)
    return text.replace("\x00", " ")


def split_text(text, width=3000, overlap=160):
    for start in range(0, len(text), width - overlap):
        yield text[start:start + width]
        if start + width >= len(text):
            break


def lines(text):
    start, size, pending = 1, 0, []
    for number, line in enumerate(text.splitlines(), 1):
        if pending and len(line) <= 2900 and size + len(line) > 2900:
            yield f"L{start}-{number - 1}", "\n".join(pending), None
            start, size, pending = number - 1, len(pending[-1]) + 1, [pending[-1]]
        if len(line) > 2900:
            if pending:
                yield f"L{start}-{number - 1}", "\n".join(pending), None
            yield f"L{number}", line, None
            start, size, pending = number + 1, 0, []
        else:
            pending.append(line)
            size += len(line) + 1
    if pending:
        yield f"L{start}-{start + len(pending) - 1}", "\n".join(pending), None


class Markup(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_starttag(self, tag, attrs):
        vals = [f"{key}={value}" for key, value in attrs if key in {"href", "id", "alt", "title", "name", "content", "src"} and value]
        if vals:
            self.parts.append((self.getpos()[0], " ".join(vals)))

    def handle_data(self, data):
        if data.strip():
            self.parts.append((self.getpos()[0], data))

    def handle_comment(self, data):
        if data.strip():
            self.parts.append((self.getpos()[0], data))

    def segments(self):
        pending, size, start, end = [], 0, 1, 1
        for number, value in self.parts:
            if pending and size + len(value) > 2900:
                yield f"HTML L{start}-{end}", " ".join(pending), None
                pending, size = [], 0
            if not pending:
                start = number
            pending.append(value)
            size += len(value) + 1
            end = number + value.count("\n")
        if pending:
            yield f"HTML L{start}-{end}", " ".join(pending), None


def json_id(value):
    if isinstance(value, dict):
        for key in ("id", "issue_id", "loop_id", "row_id", "former_loop_id", "paper_id", "paper"):
            if isinstance(value.get(key), str):
                return value[key]
    return None


def json_records(value, pointer="", inherited=None):
    record_id = json_id(value) or inherited
    if isinstance(value, list):
        for i, item in enumerate(value):
            yield from json_records(item, f"{pointer}/{i}", record_id)
        return
    if isinstance(value, dict) and not record_id:
        fields = {key: item for key, item in value.items() if isinstance(item, (dict, list)) and len(item) >= 10}
        if fields:
            remainder = {key: item for key, item in value.items() if key not in fields}
            if remainder:
                yield pointer or "$", json.dumps(remainder, ensure_ascii=False), None
            for key, item in fields.items():
                prefix = pointer + "/" + key.replace("~", "~0").replace("/", "~1")
                if isinstance(item, list):
                    yield from json_records(item, prefix)
                else:
                    for child, entry in item.items():
                        child_pointer = prefix + "/" + child.replace("~", "~0").replace("/", "~1")
                        yield child_pointer, json.dumps(entry, ensure_ascii=False), json_id(entry) or child
            return
    yield pointer or "$", json.dumps(value, ensure_ascii=False), record_id


def content_text(data, allow_text_controls=False):
    for encoding in ("utf-8-sig", "utf-16", "cp950", "cp1252"):
        if encoding == "utf-16" and not data.startswith((b"\xff\xfe", b"\xfe\xff")):
            continue
        try:
            text = data.decode(encoding)
        except UnicodeDecodeError:
            continue
        sample = text[:4096]
        if not CONTROL.search(sample):
            return text
        if allow_text_controls and len(CONTROL.findall(text)) <= max(1, len(text) // 100):
            return CONTROL.sub(" ", text)
    return None


def spreadsheet(data):
    from openpyxl import load_workbook

    book = load_workbook(io.BytesIO(data), read_only=True)
    try:
        for sheet in book:
            for row_no, row in enumerate(sheet.iter_rows(values_only=True), 1):
                if any(item is not None for item in row):
                    yield f"{sheet.title}!{row_no}", "\t".join("" if item is None else str(item) for item in row), None
    finally:
        book.close()


def pdf_pages(data):
    try:
        from pypdfium2 import PdfDocument
    except ImportError:
        from pypdf import PdfReader

        document = PdfReader(io.BytesIO(data), strict=False)
        pages = document.pages
        read_page = lambda page: page.extract_text()
        close_page = lambda page: None
        close_document = lambda: None
    else:
        document = PdfDocument(data)
        pages = document
        read_page = pdfium_text
        close_page = lambda page: page.close()
        close_document = document.close
    empty = []
    try:
        for i, page in enumerate(pages, 1):
            try:
                value = read_page(page) or ""
            except Exception:
                value = ""
            finally:
                close_page(page)
            if value.strip():
                yield f"PDF p.{i}", value, None
            else:
                empty.append(i)
    finally:
        close_document()
    if empty:
        yield None, "Pages with no extracted text: " + ",".join(map(str, empty)), None


def pdfium_text(page):
    text_page = page.get_textpage()
    try:
        return text_page.get_text_bounded()
    finally:
        text_page.close()


def extract(path, data):
    ext = PurePosixPath(path).suffix.lower()
    if ext == ".pdf" or data.startswith(b"%PDF-"):
        if b"%PDF-" not in data[:1024]:
            if data.startswith((b"\xff\xfe%\x00P\x00D\x00F", b"\xfe\xff\x00%\x00P\x00D\x00F")):
                yield None, "PDF was transcoded as UTF-16. Check companion HTML/TXT copies", None
            elif data.lstrip().lower().startswith((b"<!doctype html", b"<html")):
                yield None, "File contains an HTML response. No PDF document embedded", None
            else:
                yield None, "No PDF header found", None
            return
        yield from pdf_pages(data)
        return
    if ext == ".xlsx":
        yield from spreadsheet(data)
        return
    if ext in {".png", ".pyc", ".idx", ".pack", ".rev"}:
        yield None, "Binary original retained", None
        return
    text = content_text(data, allow_text_controls=ext == ".txt")
    if text is None:
        yield None, "Binary or unsupported text encoding", None
        return
    if ext == ".json" or (not ext and text.lstrip().startswith(("{", "["))):
        try:
            value = json.loads(text)
        except ValueError:
            yield None, "Invalid JSON. Indexed decoded lines", None
        else:
            yield from json_records(value)
            return
    if ext == ".jsonl":
        for number, line in enumerate(text.splitlines(), 1):
            if line.strip():
                try:
                    value = json.loads(line)
                    yield f"L{number}", json.dumps(value, ensure_ascii=False), json_id(value)
                except ValueError:
                    yield f"L{number}", line, None
                    yield None, f"Invalid JSONL line {number}. Indexed decoded line", None
        return
    if ext in {".html", ".xml", ".svg"} or text.lstrip().lower().startswith("<!doctype html"):
        parser = Markup()
        parser.feed(text)
        parser.close()
        yield from parser.segments()
        return
    if ext in {".csv", ".tsv"}:
        delimiter = "\t" if ext == ".tsv" else ";" if text.partition("\n")[0].count(";") > text.partition("\n")[0].count(",") else ","
        table = csv.reader(io.StringIO(text), delimiter=delimiter)
        header = next(table, [])
        if header:
            yield "Row 1", "\t".join(header), None
        for i, row in enumerate(table, 2):
            yield f"Row {i}", "\t".join(f"{key}={value}" for key, value in zip(header, row)) if len(header) == len(row) else "\t".join(row), None
        return
    yield from lines(text)


class Builder:
    def __init__(self, db):
        self.db = db
        self.seen = set()
        self.count = 0

    def add(self, path, data, parent=None, fingerprint_only=None):
        digest, size = fingerprint_only or (sha256(data).hexdigest(), len(data))
        fmt = PurePosixPath(path).suffix.lower() or "(none)"
        self.db.execute("INSERT INTO files VALUES (?, ?, ?, ?, ?, ?)", (path, digest, size, scope_for(path), parent, fmt))
        if fingerprint_only or private_path(path):
            self.db.execute("INSERT OR IGNORE INTO content VALUES (?, 'metadata', ?)", (digest, "Repository or local configuration metadata only"))
            return
        is_archive = path.lower().endswith((".zip", ".tar.gz", ".tgz"))
        if is_archive:
            self.archive(path, data, digest)
            return
        if digest in self.seen:
            return
        self.seen.add(digest)
        notes, number = [], 0
        try:
            for locator, value, record_id in extract(path, data):
                if locator is None:
                    notes.append(value)
                    continue
                value = clean(value).strip()
                if not value:
                    continue
                match = ARXIV.search(record_id or "") or ARXIV.search(path)
                if not match and record_id:
                    match = PAPER_REFERENCE.search(value)
                paper_id = match.group(1) if match else None
                for i, part in enumerate(split_text(value), 1):
                    where = locator if i == 1 else f"{locator} (part {i})"
                    self.db.execute("INSERT INTO chunks(sha256, locator, record_id, paper_id, text) VALUES (?, ?, ?, ?, ?)", (digest, where, clean(record_id) if record_id else None, paper_id, part))
                    number += 1
        except Exception as error:
            notes.append(f"Extraction stopped: {type(error).__name__}")
        status = ("partial" if notes else "indexed") if number else ("metadata" if notes else "empty")
        self.db.execute("INSERT OR REPLACE INTO content VALUES (?, ?, ?)", (digest, status, "; ".join(notes) or None))

    def archive(self, path, raw, digest):
        failures = []
        try:
            with (ZipFile(io.BytesIO(raw)) if path.lower().endswith(".zip") else tarfile.open(fileobj=io.BytesIO(raw), mode="r:*")) as archive:
                zipped = isinstance(archive, ZipFile)
                members = archive.infolist() if zipped else archive
                for i, info in enumerate(members, 1):
                    if (zipped and info.is_dir()) or (not zipped and not info.isfile()):
                        continue
                    name = info.filename if zipped else info.name
                    member_path = f"{path}!{name}"
                    if self.db.execute("SELECT 1 FROM files WHERE path=?", (member_path,)).fetchone():
                        member_path = f"{path}!#{i}/{name}"
                    try:
                        with (archive.open(info) if zipped else archive.extractfile(info)) as member:
                            self.add(member_path, member.read(), parent=path)
                    except Exception as error:
                        failures.append(f"member {i}: {type(error).__name__}")
        except Exception as error:
            failures.append(type(error).__name__)
        self.db.execute("INSERT OR REPLACE INTO content VALUES (?, ?, ?)", (digest, "partial" if failures else "archive", "; ".join(failures) or None))


def add_source_notes(db, paths=None):
    """Attach the manual descriptions whose source bytes match. `paths` (refresh) limits this to the files just indexed
    and skips a description that is already attached to the same bytes."""
    notes = json.loads((HERE / "source_notes.json").read_text(encoding="utf-8"))
    added = []
    for note in notes:
        if paths is not None and note["path"] not in paths:
            continue
        stored = db.execute("SELECT sha256 FROM files WHERE path=?", (note["path"],)).fetchone()
        if stored is None or stored[0] != note["sha256"]:
            continue
        digest = stored[0]
        if paths is not None and db.execute("SELECT 1 FROM chunks WHERE sha256=? AND locator=? AND text=?",
                                            (digest, note["locator"], clean(note["text"]))).fetchone():
            continue
        entry = db.execute("INSERT INTO chunks(sha256, locator, paper_id, text) VALUES (?, ?, ?, ?)",
                           (digest, note["locator"], note["paper_id"], clean(note["text"])))
        added.append(entry.lastrowid)
        db.execute("""UPDATE content SET status=CASE WHEN status='metadata' THEN 'annotated' ELSE status END,
                      note=coalesce(note || '; ', '') || 'Manual description linked to verified source bytes'
                      WHERE sha256=? AND coalesce(note, '') NOT LIKE '%Manual description%'""", (digest,))
    return added


def build(destination):
    with NamedTemporaryFile(dir=destination.parent, prefix=".build-", suffix=".sqlite3", delete=False) as temp:
        staging = Path(temp.name)
    try:
        with sqlite3.connect(staging) as db:
            db.execute("PRAGMA synchronous=OFF")
            db.execute("PRAGMA cache_size=-65536")
            db.executescript(SCHEMA)
            builder = Builder(db)
            for count, file in enumerate(sorted(physical_files()), 1):
                path = file.relative_to(ROOT).as_posix()
                if private_path(path):
                    builder.add(path, None, fingerprint_only=fingerprint(file))
                else:
                    builder.add(path, file.read_bytes())
                if count % 1000 == 0:
                    db.commit()
                    print(f"Read {count:,} files", flush=True)
            print(f"Read {count:,} files. Building text index", flush=True)
            add_source_notes(db)
            db.execute("INSERT INTO words(words) VALUES ('rebuild')")
            db.execute("INSERT INTO words(words, rank) VALUES ('integrity-check', 1)")
            check = db.execute("PRAGMA quick_check").fetchone()[0]
            if check != "ok":
                raise ValueError(check)
        db.close()
        staging.replace(destination)
    finally:
        staging.unlink(missing_ok=True)


def dump(items):
    for item in items:
        print(json.dumps(dict(item), ensure_ascii=False))


def source_selection(scope):
    if scope:
        return "f.scope = ?", [scope]
    return "1", []


def query(db, args):
    terms = args.terms
    if not terms and not args.id:
        raise ValueError("Provide search text or --id")
    long = [term for term in terms if len(term) >= 3]
    short = [term for term in terms if len(term) < 3]
    tests, params = [], []
    if long:
        tests.append("words MATCH ?")
        params.append(" AND ".join('"' + term.replace('"', '""') + '"' for term in long))
    for term in short:
        tests.append("instr(lower(c.text), lower(?)) > 0")
        params.append(term)
    if args.id:
        tests.append("(c.record_id = ? OR c.paper_id = ?)")
        params.extend([args.id, args.id])
    where, filters = source_selection(args.scope)
    if args.path:
        where += " AND instr(lower(f.path), lower(?)) > 0"
        filters.append(args.path)
    scope_order = "CASE f.scope " + " ".join(f"WHEN '{scope}' THEN {i}" for i, scope in enumerate(SCOPES)) + " ELSE 99 END"
    selection = f"SELECT path FROM files f WHERE f.sha256=c.sha256 AND {where} ORDER BY {scope_order}, length(f.path), f.path LIMIT 1"
    body = "words JOIN chunks c ON c.id=words.rowid" if long else "chunks c"
    rank = "bm25(words)" if long else "0.0"
    stmt = f"""
        SELECT ({selection}) AS path, c.locator, c.record_id, c.paper_id, c.sha256, c.text, {rank} AS score
        FROM {body} WHERE {' AND '.join(tests)}
          AND EXISTS (SELECT 1 FROM files f WHERE f.sha256=c.sha256 AND {where})
        ORDER BY score, path, c.id LIMIT ?
    """
    dump(db.execute(stmt, [*filters, *params, *filters, args.limit]))


def inventory(db, args):
    where, params = source_selection(args.scope)
    if args.contains:
        where += " AND instr(lower(f.path), lower(?)) > 0"
        params.append(args.contains)
    if args.gaps:
        where += " AND c.status IN ('partial','metadata')"
    if args.sha256:
        where += " AND f.sha256 = ?"
        params.append(args.sha256)
    dump(db.execute(f"""
        SELECT f.*, c.status, c.note FROM files f JOIN content c USING (sha256)
        WHERE {where} ORDER BY f.path LIMIT ?
    """, [*params, args.limit]))


def verify(db):
    expected = {row[0]: (row[1], row[2]) for row in db.execute("SELECT path, sha256, bytes FROM files WHERE parent IS NULL")}
    result = Counter()
    for file in physical_files():
        path = file.relative_to(ROOT).as_posix()
        before = expected.pop(path, None)
        if before is None:
            result["new"] += 1
            print(f"New: {path}")
        elif before != fingerprint(file):
            result["changed"] += 1
            print(f"Changed: {path}")
        else:
            result["equal"] += 1
    for path in sorted(expected):
        print(f"Missing: {path}")
        result["missing"] += 1
    print(json.dumps(result))
    return int(bool(result["new"] or result["changed"] or result["missing"]))


def refresh(db):
    """Bring the index up to date without a full build, in one transaction: every file that `verify` would report as
    new or changed is indexed again (a zip with its members) and every missing one is dropped. Bytes already in the
    index are not split again. A changed file keeps the scope it had, since update_judgment_index.py sets the
    published, history and rules scopes; a new file gets scope_for(). Old chunks stay in the database, but no file
    refers to them any more, so queries do not return them."""
    db.execute("PRAGMA cache_size=-131072")
    db.execute("BEGIN IMMEDIATE")
    db.execute(PARENT_INDEX)  # Upgrade existing local indexes in the same transaction.
    stored = {row[0]: (row[1], row[2], row[3]) for row in db.execute("SELECT path, sha256, bytes, scope FROM files WHERE parent IS NULL")}
    builder = Builder(db)
    last = db.execute("SELECT coalesce(max(id), 0) FROM chunks").fetchone()[0]
    result, touched = Counter(), set()
    for file in physical_files():
        path = file.relative_to(ROOT).as_posix()
        before = stored.pop(path, None)
        now = fingerprint(file)
        if before is not None and before[:2] == now:
            result["equal"] += 1
            continue
        result["changed" if before else "new"] += 1
        print(f"{'Changed' if before else 'New'}: {path}", flush=True)
        db.execute("DELETE FROM files WHERE path=? OR parent=?", (path, path))
        if private_path(path):
            builder.add(path, None, fingerprint_only=now)
        else:
            data = file.read_bytes()
            digest = sha256(data).hexdigest()
            if db.execute("SELECT 1 FROM chunks WHERE sha256=? LIMIT 1", (digest,)).fetchone() or db.execute(
                    "SELECT 1 FROM content WHERE sha256=? AND status='empty'", (digest,)).fetchone():
                builder.seen.add(digest)
            builder.add(path, data)
        if before is not None:
            db.execute("UPDATE files SET scope=? WHERE path=?", (before[2], path))
        touched.add(path)
    for path in sorted(stored):
        print(f"Missing: {path}", flush=True)
        db.execute("DELETE FROM files WHERE path=? OR parent=?", (path, path))
        result["missing"] += 1
    add_source_notes(db, touched)
    db.execute("INSERT INTO words(rowid, text) SELECT id, text FROM chunks WHERE id>?", (last,))
    result["new_chunks"] = db.execute("SELECT count(*) FROM chunks WHERE id>?", (last,)).fetchone()[0]
    db.commit()
    print(json.dumps(result))
    return 0


def stats(db):
    dump(db.execute("""
        SELECT f.scope, c.status, count(*) AS files, sum(f.parent IS NOT NULL) AS members
        FROM files f JOIN content c USING (sha256) GROUP BY f.scope, c.status ORDER BY 1, 2
    """))
    dump(db.execute("SELECT count(*) AS chunks, count(DISTINCT sha256) AS indexed_contents FROM chunks"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DATABASE)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build")
    commands.add_parser("verify")
    commands.add_parser("refresh")
    commands.add_parser("stats")
    search = commands.add_parser("query")
    search.add_argument("terms", nargs="*")
    search.add_argument("--id")
    search.add_argument("--scope", choices=SCOPES)
    search.add_argument("--path", help="Limit to source paths containing this string")
    search.add_argument("--limit", type=int, default=10)
    listing = commands.add_parser("files")
    listing.add_argument("--scope", choices=SCOPES)
    listing.add_argument("--contains")
    listing.add_argument("--sha256", help="List all source paths with the same bytes")
    listing.add_argument("--gaps", action="store_true")
    listing.add_argument("--limit", type=int, default=100)
    args = parser.parse_args()
    database = args.db.resolve()
    if args.command == "build":
        if database.parent != HERE:
            parser.error("Generated indexes must be stored in ai_search/")
        if database == Path(__file__).resolve() or database.suffix != ".sqlite3":
            parser.error("Choose an index filename ending in .sqlite3")
        build(database)
        return 0
    if args.command == "refresh":
        with sqlite3.connect(database.as_uri() + "?mode=rw", uri=True, timeout=60) as db:
            return refresh(db)
    with sqlite3.connect(database.as_uri() + "?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        if args.command == "verify":
            return verify(db)
        {"query": query, "files": inventory, "stats": lambda db, _: stats(db)}[args.command](db, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
