"""Export the work layer of this workspace to a folder that can be pushed to GitHub (branch `workspace`).

    python -X utf8 -B kb/export_workspace.py --out <FOLDER> [--dry-run]

The work layer is what another machine needs to use and maintain the project: instructions, rules, hand-over notes,
tools, the current data and the files the site build reads (kb/export_build_inputs.json). History snapshots, old site
builds, the full-text cache, review inputs that hold paper full text, search and vector indexes (with the temporary
files of a database being written), models and the key file are left out. Text files are copied with local user
paths (this machine's user name and the names listed in .secrets/other_user_names.txt), the owner's e-mail address and
the terms in .secrets/redact_terms.txt replaced by placeholders; the originals in the workspace are not changed. The
folder is mirrored: files no longer selected are deleted from it (its .git folder is kept). The export stops with an
error if a personal marker or a key remains.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 95_000_000          # GitHub refuses files of 100 MB or more
TEXT = {".py", ".js", ".mjs", ".json", ".jsonl", ".md", ".txt", ".html", ".htm", ".toml", ".yml", ".yaml", ".csv", ".tsv", ".sh", ".cmd",
        ".ps1", ".cfg", ".ini", ".xml", ".css", ""}
SKIP_NAMES = {"__pycache__", ".git", ".secrets", ".wrangler", "models", "site_cache"}
SKIP_FILES = {"ai_search/corpus.sqlite3", "kb/research/xai_kb.sqlite3", "kb/research/xai_kb_vectors.npz", "kb/research/projects.json"}
# whole folders (relative to the workspace) that belong to the work layer
FOLDERS = [".agents", "ai_search", "kb/rules", "kb/claude_examples", "kb/research", "kb/results/baseline", "kb/results/weekly",
           "xai/v6", "xai/data", "handoff/round20_tools", "handoff/round24_tools", "handoff/round25_tools", "handoff/round26_rejudge",
           "handoff/checks/r26_site/rankings"]
# single files and the top-level files of these folders
TOP_LEVEL_OF = ["handoff", "kb", "xai", "handoff/checks/r26_site", "handoff/checks/r25_agree"]
FILES = ["AGENTS.md", "kb/results/candidates.jsonl", "kb/results/reviewed_other.jsonl", "kb/results/needs_review.jsonl",
         "kb/results/weekly_books.json", "kb/results/discovery.sqlite3", "kb/results/manifest.json", "kb/results/openalex_1215_new.json",
         "kb/results/weekly_1215_new_ids.json", "handoff/checks/r23_code/CODE_V6.md", "handoff/checks/r24_read/RULE_DECISIONS_R24.md"]
# review inputs hold the full text of third-party papers
EXCLUDE = [re.compile(r"^kb/results/weekly/[^/]+/claude_inputs/"), re.compile(r"\.(pyc|tmp|part|bak)$"), re.compile(r"\.partial\.npz$"),
           re.compile(r"\.(tar\.gz|tgz|zip|tar|7z|gz)$"),                         # archives carry owner names in their headers
           re.compile(r"^handoff/checks/r26_site/rankings/.*\.csv$"),             # third-party ranking tables (CORE, SCImago)
           # files of a database that is being written: SQLite side files (journal, WAL, shared memory) hold pages of
           # the database, and ai_search/search.py build writes the new index as ai_search/.build-*.sqlite3
           re.compile(r"\.(sqlite3?|db)-(journal|wal|shm)$"), re.compile(r"^ai_search/\.build-")]


def user_names():
    """Windows account names to replace: this machine's, plus the other machines' listed one per line in
    .secrets/other_user_names.txt (kept on the work machine only; never exported). The workspace was moved
    between machines, so its files can hold another machine's user paths."""
    names = [os.environ.get("USERNAME") or Path.home().name]
    extra = ROOT / ".secrets" / "other_user_names.txt"
    if extra.is_file():
        names += [x.strip() for x in extra.read_text(encoding="utf-8-sig").splitlines() if x.strip() and not x.lstrip().startswith("#")]
    return list(dict.fromkeys(names))


def extra_terms():
    """Other private terms (e.g. a machine's IP address) from .secrets/redact_terms.txt, one per line as
    `<PLACEHOLDER> term` (work machine only; never exported). Returns (placeholder, pattern source) pairs;
    the pattern does not match inside a longer word or number (10.0.0.1 does not match 10.0.0.15)."""
    path, terms = ROOT / ".secrets" / "redact_terms.txt", []
    if path.is_file():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if line.strip() and not line.lstrip().startswith("#"):
                placeholder, term = line.strip().split(None, 1)
                terms.append((placeholder, r"(?<![\w.])" + re.escape(term.strip()) + r"(?!\w)"))
    return terms


def redactions(owner_email):
    drive = r"(?:[A-Za-z]:[\\/]+|/[A-Za-z]/|[A-Za-z]--)"
    sep = r"(?:[\\/]+|-)"
    rules = []
    for name in user_names():
        user = re.escape(name)
        rules += [
            (re.compile(drive + r"Users" + sep + user + sep + r"Desktop" + sep + r"XAI2(?![A-Za-z0-9_])", re.I), "<WORKSPACE>"),
            (re.compile(drive + r"Users" + sep + user + sep + r"Desktop" + sep + r"XAI(?![A-Za-z0-9_])", re.I), "<OLD_WORKSPACE>"),
            (re.compile(drive + r"Users" + sep + user + r"(?![A-Za-z0-9_])", re.I), "<HOME>"),
            (re.compile(r"(?<![A-Za-z0-9_])" + user + r"(?![A-Za-z0-9_])", re.I), "<user>"),
        ]
    rules += [(re.compile(src, re.I), placeholder) for placeholder, src in extra_terms()]
    if owner_email:
        rules.append((re.compile(re.escape(owner_email), re.I), "<owner-email>"))
        rules.append((re.compile(r"(?<![A-Za-z0-9_])" + re.escape(owner_email.split("@")[0]) + r"(?![A-Za-z0-9_])", re.I), "<owner>"))
    return rules


LEAKS = {
    "github token": re.compile(rb"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"),
    "api key": re.compile(rb"\bsk-(?:ant-|proj-)?[A-Za-z0-9_\-]{32,}|\bhf_[A-Za-z0-9]{30,}|\bAIza[0-9A-Za-z_\-]{35}"),
    "private key": re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "api_key in url": re.compile(rb"[?&]api_key=[A-Za-z0-9]{15,}"),
}


def selected():
    inputs = json.loads((ROOT / "kb/export_build_inputs.json").read_text(encoding="utf-8"))
    out = set()

    def walk(folder):
        base = ROOT / folder
        if not base.is_dir():
            return
        for dp, dn, fn in os.walk(base):
            dn[:] = [d for d in dn if d not in SKIP_NAMES]
            for f in fn:
                out.add((Path(dp) / f).relative_to(ROOT).as_posix())
    for f in FOLDERS + inputs["folders"]:
        walk(f)
    for f in TOP_LEVEL_OF:
        base = ROOT / f
        out |= {p.relative_to(ROOT).as_posix() for p in base.iterdir() if p.is_file()} if base.is_dir() else set()
    out |= {f for f in FILES + inputs["files"] if (ROOT / f).is_file()}
    return sorted(f for f in out if f not in SKIP_FILES and not any(rx.search(f) for rx in EXCLUDE)
                  and not any(part in SKIP_NAMES for part in f.split("/")))


README = """
## About this branch

This branch holds the working files of the XAI survey project: instructions for assistants (`AGENTS.md`), rules,
hand-over notes, tools, the current data and the inputs of the site build. The published site is on the `main` branch.

It is an export. Local user paths and the owner's e-mail address were replaced by `<WORKSPACE>`, `<OLD_WORKSPACE>`,
`<HOME>`, `<user>` and `<owner-email>`. History snapshots, old site builds, the paper full-text cache, search and
vector indexes, models and keys are not included.

A clone is a reader: query the knowledge base and do research with it, but change the survey data only on the main
machine, which runs the weekly intake and writes this branch. Details of the tools are in `kb/research/README.md`.

## What works on a clone

| Works on a clone | Main machine only (inputs are not in this branch) |
|---|---|
| `kb/research/` (query tool, MCP server, installer, project profiles) | weekly intake and release (`kb/discover.py`, `kb/weekly_*.py`) |
| the site build `xai/v6/integrate_v6.py` (its inputs are listed in `kb/export_build_inputs.json`) | publishing (`kb/publish_pages.py`), citation and venue-rank updates |
| `xai/v6/codebook.py`, `derive.py`, `check_batch.py` | back-fill, resume and judgment scripts, round 24/25 batch tools, `ai_search` over paper full text |

Notes for readers of the hand-over notes and briefs: `<WORKSPACE>` means the folder you cloned into. Links to
`kb/results/<old runs>`, `handoff/archive/`, `handoff/fulltext_cache/`, old site builds and most of `handoff/checks/`
lead to files kept only on the main machine. The CORE and SCImago ranking tables used for venue ranks are not
redistributed here (portal.core.edu.au/conf-ranks, scimagojr.com). Because paths were replaced during export,
`handoff/round24_tools/build_rulepack.py --check` reports STALE on a clone; the rule pack of the main machine is the
reference. `ai_search/search.py` needs its index built first (`ai_search/search.py build`) and has no paper full text
on a clone; use `kb/research/xkb.py` for the published data.

Exported from site build {build} on {date}.
"""


CLONE_NOTE = """> **這份檔案是匯出複本。** 你若是在 `workspace` 分支的複本（不是主機）上工作：只查詢知識庫與協助研究
> （`kb/research/`，先執行 `python -X utf8 -B kb/research/bootstrap.py`），不要執行收錄、合併、建置後的發布或任何會改動
> survey 資料的流程，那些只在主機上做。這個分支不含論文全文快取（`handoff/fulltext_cache/`）、舊建置、歷史快照、
> 搜尋索引、金鑰與第三方分級表；下文提到這些路徑時，表示它們只存在主機。文中的 `<WORKSPACE>` 指你複製下來的資料夾。
> 詳見根目錄 `README.md`。

"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--owner-email", default=os.environ.get("XAI_OWNER_EMAIL", ""), help="address to replace (or set XAI_OWNER_EMAIL); never stored")
    ap.add_argument("--date", required=True, help="export date to print in the README, e.g. 2026-12-16")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    local = ROOT / ".secrets" / "owner_email.txt"            # kept on the main machine only; never exported
    if not a.owner_email and local.is_file():
        a.owner_email = local.read_text(encoding="utf-8-sig").strip()
    out = Path(a.out).resolve()
    if ROOT == out or ROOT in out.parents:
        sys.exit("--out must be outside the workspace")
    if "@" not in a.owner_email:
        sys.exit("give the owner's e-mail address with --owner-email or XAI_OWNER_EMAIL so that it can be replaced and checked")
    rules = redactions(a.owner_email)
    files = selected()
    too_big = [f for f in files if (ROOT / f).stat().st_size > MAX_BYTES]
    if too_big:
        sys.exit(f"files over {MAX_BYTES} bytes cannot go to GitHub: {too_big}")
    total = sum((ROOT / f).stat().st_size for f in files)
    print(f"selected {len(files)} files, {total / 1e6:.1f} MB")
    if a.dry_run:
        by = {}
        for f in files:
            k = "/".join(f.split("/")[:2])
            by[k] = by.get(k, 0) + (ROOT / f).stat().st_size
        for k, v in sorted(by.items(), key=lambda x: -x[1])[:30]:
            print(f"  {v / 1e6:9.1f} MB  {k}")
        return
    out.mkdir(parents=True, exist_ok=True)
    redacted, counts = [], {}
    for f in files:
        src, dst = ROOT / f, out / f
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.suffix.lower() in TEXT:
            raw = src.read_bytes()
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                shutil.copy2(src, dst)
                continue
            new = text
            for rx, repl in rules:
                new, n = rx.subn(repl, new)
                if n:
                    counts[repl] = counts.get(repl, 0) + n
            if new != text:
                redacted.append(f)
            data = new.encode("utf-8")
            if not dst.exists() or dst.read_bytes() != data:
                dst.write_bytes(data)
        elif not dst.exists() or dst.stat().st_size != src.stat().st_size or dst.stat().st_mtime < src.stat().st_mtime:
            shutil.copy2(src, dst)
    keep = set(files) | {"README.md", ".gitignore", ".gitattributes", "EXPORT_MANIFEST.json"}
    removed = 0
    for dp, dn, fn in os.walk(out):
        dn[:] = [d for d in dn if d != ".git"]
        for f in fn:
            rel = (Path(dp) / f).relative_to(out).as_posix()
            if rel not in keep:
                (Path(dp) / f).unlink()
                removed += 1
    db = ROOT / "kb/research/xai_kb.sqlite3"
    build = site = ""
    if db.exists():
        import sqlite3
        m = dict(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True).execute("SELECT key, value FROM meta").fetchall())
        build, site = m.get("site_build", ""), m.get("site_url", "")
    repo = "NCHU-Orange-Lab/XAI-search-website"
    quick = (ROOT / "kb/research/QUICKSTART.md").read_text(encoding="utf-8").replace("{site}", site).replace("{repo}", repo)
    (out / "README.md").write_text(quick.rstrip() + "\n" + README.format(site=site, repo=repo, build=build, date=a.date, n=len(files)),
                                   encoding="utf-8", newline="\n")
    (out / ".gitignore").write_text("__pycache__/\n*.pyc\n.secrets/\n.wrangler/\n.xai-kb/\n.claude/\nai_search/*.sqlite3*\nai_search/.build-*\n"
                                    "kb/research/xai_kb.sqlite3\nkb/research/xai_kb_vectors.npz\nkb/research/*.partial.npz\nkb/research/*.tmp\n"
                                    "kb/research/*.tmp.npz\nkb/research/*.part\nkb/research/models/\nkb/research/site_cache/\n"
                                    "kb/research/projects.json\nkb/results/site_*/\nxai/build_v6/\n_build/\n", encoding="utf-8", newline="\n")
    (out / ".gitattributes").write_text("* -text\n", encoding="utf-8", newline="\n")       # every clone gets the committed bytes
    agents = out / "AGENTS.md"
    if agents.exists():
        agents.write_text(CLONE_NOTE + agents.read_text(encoding="utf-8"), encoding="utf-8", newline="")
    (out / "EXPORT_MANIFEST.json").write_text(json.dumps({"site_build": build, "date": a.date, "files": len(files), "bytes": total,
                                                          "redacted_files": len(redacted), "replacements": counts}, ensure_ascii=False, indent=1) + "\n",
                                              encoding="utf-8", newline="\n")
    # leak check over everything that will be published
    markers = {f"user name {i + 1}": re.compile(rb"(?<![A-Za-z0-9_])" + re.escape(name.encode()) + rb"(?![A-Za-z0-9_])", re.I)
               for i, name in enumerate(user_names())}       # numbered, so that a leak report does not print the name itself
    markers |= {f"term {placeholder}": re.compile(src.encode(), re.I) for placeholder, src in extra_terms()}
    markers |= {"authorization header": re.compile(rb"(?i)authorization['\"]?\s*[:=]\s*['\"]?(?:bearer|basic)\s+[A-Za-z0-9_\-\.=]{16,}"),
               "jwt": re.compile(rb"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}")}
    markers["owner e-mail"] = re.compile(re.escape(a.owner_email.encode()), re.I)
    markers["owner handle"] = re.compile(rb"(?<![A-Za-z0-9_])" + re.escape(a.owner_email.split("@")[0].encode()) + rb"(?![A-Za-z0-9_])", re.I)
    keys = []
    kf = ROOT / ".secrets" / "openalex_keys.txt"
    if kf.exists():
        keys = [x.strip().encode() for x in kf.read_text(encoding="utf-8-sig").splitlines() if x.strip() and not x.startswith("#")]
    leaks = []
    for dp, dn, fn in os.walk(out):
        dn[:] = [d for d in dn if d != ".git"]
        for f in fn:
            raw = (Path(dp) / f).read_bytes()
            rel = (Path(dp) / f).relative_to(out).as_posix()
            if raw[:2] == b"\x1f\x8b" or raw[:4] == b"PK\x03\x04":            # compressed data hides its content from a byte search
                leaks.append(("compressed file (cannot be checked)", rel))
                continue
            for name, rx in {**LEAKS, **markers}.items():
                if rx.search(raw):
                    leaks.append((name, rel))
            if any(k in raw for k in keys):
                leaks.append(("OpenAlex key", rel))
    print(f"exported to {out}: {len(files)} files, {total / 1e6:.1f} MB; {len(redacted)} files had replacements {counts}; {removed} stale files removed")
    if leaks:
        for name, rel in leaks[:40]:
            print("LEAK", name, rel)
        sys.exit(f"{len(leaks)} possible leaks; do not publish this folder")
    print("leak check: clean")


if __name__ == "__main__":
    main()
