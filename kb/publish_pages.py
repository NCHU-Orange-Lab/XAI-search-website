"""Validate a static XAI build, optionally push it and verify GitHub Pages."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import hashlib
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

if __package__:
    from .build_catalog import paper_key
    from .merge_review_batch import PUBLIC
else:
    from build_catalog import paper_key
    from merge_review_batch import PUBLIC

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "xai/v6") not in sys.path:
    sys.path.insert(0, str(ROOT / "xai/v6"))
from json_parts import DATASETS as PART_DATASETS, PART, verify_parts

REPO = "NCHU-Orange-Lab/XAI-search-website"
ORIGIN = "https://nchu-orange-lab.github.io/XAI-search-website/"
DATA = set("loops candidates candidate_abstracts_zh citations excluded excluded_loops prelim venue_rank".split())
DATA = {name + ".json" for name in DATA}
TOP = {"index.html", "candidates.html", ".nojekyll", "404.html", "README.md"}
STATIC = {"index.html", "manifest.json", "candidate_filters.json", "intake.md", "candidates.md", "loops.md", "sitemap.xml"}
RETAIN = {".nojekyll", "404.html"}
PAPER = re.compile(r"kb/papers/([A-Za-z0-9_%.\-]+)\.(html|json)\Z")
PRIVATE = re.compile(rb"""(?ix)
  (?:(?<![a-z0-9_])(?!(?<=\$)[a-z]:\\+(?:mathcal|mathbb|mathbf|mathrm|left|right|to)\b)[a-z]:[/\\]+
     |/(?:home|Users)/[\w.\-]+/|(?<![\w/])/(?:tmp|mnt|private/var)/|file:///)
  |(?:kb[/\\]+results[/\\]+(?:pilot|formal15)|[\w.-]+[/\\](?:codex_logs|\.codex)[/\\])
  |"(?:judge_applied|rejudge_applied|verifier_notes|reader_notes|rule_questions|judge_decisions)"\s*:
  |(?<![\w.-])[a-z0-9._%+\-]+@[a-z0-9.-]+\.[a-z]{2,}\b
  |-----BEGIN\x20(?:RSA\x20|OPENSSH\x20)?PRIVATE\x20KEY-----
  |\b(?:ghp_|github_pat_)[a-z0-9_]{25,}
""")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def allowed(name):
    if name in TOP or name in {"data/" + f for f in DATA} or name in {"kb/" + f for f in STATIC}:
        return True
    if re.fullmatch(r"kb/api/[a-z0-9][a-z0-9_.\-]*\.(?:json|md)", name):   # precomputed query results (kb/research/build_web.py)
        return True
    return bool(PART.fullmatch(name) or PAPER.fullmatch(name) or
                re.fullmatch(r"kb/(?:class-[A-Za-z0-9_%.\-]+|[0-9a-f]{8}-[1-9][0-9]*)\.html", name))


def git(checkout, *args, env=None, data=None):
    return subprocess.run(["git", "-C", str(checkout), *args], check=True, stdout=subprocess.PIPE,
                          input=data, env=env).stdout


def public_files(site):
    # DirEntry supplies reparse attributes directly from Windows directory enumeration.
    pending = [site]
    while pending:
        folder = pending.pop()
        with os.scandir(folder) as entries:
            for entry in entries:
                info = entry.stat(follow_symlinks=False)
                path = Path(entry.path)
                key = path.relative_to(site).as_posix()
                reparse = getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
                require(not stat.S_ISLNK(info.st_mode) and not reparse, f"Link or reparse point: {key}")
                if stat.S_ISDIR(info.st_mode):
                    require(key in {"data", "data/parts", "kb", "kb/papers", "kb/api"}, f"Unexpected public directory: {key}")
                    pending.append(path)
                else:
                    require(stat.S_ISREG(info.st_mode) and allowed(key), f"Unexpected public file: {key}")
                    yield key, path


@lru_cache(maxsize=20)
def source_lines(pid, url, digest):
    require(url.startswith(("https://", "http://")), f"Missing public source URL: {pid}")
    require(re.fullmatch(r"[A-Za-z0-9_.%-]+", pid) and pid not in (".",".."), f"Unsafe source ID: {pid}")
    cache = ROOT / "handoff/fulltext_cache"
    aliases = {pid}
    arxiv = re.search(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})", url)
    if arxiv:
        aliases.add(arxiv[1])
    for alias in sorted(aliases):
        papers = cache / "papers"
        paths = [papers / (alias + suffix) for suffix in (".txt", ".pdf.txt", ".backfill.txt", ".backfill-notice.txt")]
        paths.extend(sorted(papers.glob(alias + "v*.txt")))
        if re.fullmatch(r"[0-9a-f]{64}", digest):
            paths.append(papers / f"{alias}.backfill-body-{digest}.txt")
        paths.append(cache / "papers_review" / alias / "p.txt")
        for path in paths:
            if path.is_file():
                raw = path.read_bytes()
                if hashlib.sha256(raw).hexdigest() == digest:
                    try:
                        text = raw.decode("utf-8-sig")
                    except UnicodeDecodeError:
                        text = raw.decode("cp1252", errors="replace")
                    return text.splitlines()
    raise ValueError(f"Cannot resolve source checksum for {pid}: {digest}")


def evidence_sample(site, ids):
    for pid in sorted(ids, key=lambda x: hashlib.sha256(x.encode()).hexdigest())[:10]:
        rec = json.loads((site / "kb/papers" / (pid + ".json")).read_bytes())
        records = [rec["review"]] if rec.get("review") else []
        records.extend(row for row in rec.get("loops", []) if row.get("evidence"))
        for review in records:
            if not review.get("evidence"):
                require(review.get("status") in {"needs_evidence", "needs_review", "rule_pending", "withdrawn", "reference", "excluded"},
                        f"Missing evidence: {pid}")
                continue
            for ev in review["evidence"]:
                url = ev.get("source_url") or review.get("source_url") or rec.get("source", "")
                digest = ev.get("source_sha256") or review.get("source_sha256")
                lines = source_lines(pid, url, digest)
                a, b = ev["line_start"], ev["line_end"]
                require(1 <= a <= b <= len(lines), f"Invalid evidence locator: {pid} {a}-{b}")
                norm = lambda text: " ".join(text.split())
                require(norm(ev["quote"]) and norm(ev["quote"]) in norm(" ".join(lines[a-1:b])),
                        f"Quote mismatch: {pid} {a}-{b}")


def inspect_group(files):
    hashes, blobs, json_ids, html_ids, reviewed, statuses = {}, {}, set(), set(), set(), Counter()
    total = 0
    for key, path in files:
        raw = path.read_bytes()
        require(not PRIVATE.search(raw), f"Private data marker in {key}")
        hashes[key] = hashlib.sha256(raw).hexdigest()
        blobs[key] = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        total += len(raw)
        m = PAPER.fullmatch(key)
        if m and m[2] == "json":
            rec = json.loads(raw)
            require(quote(rec["id"], safe=".-_") == m[1], f"Paper ID mismatch: {key}")
            json_ids.add(m[1])
            statuses[rec["status"]] += 1
            if rec.get("review"):
                require(not (rec["review"].keys() - PUBLIC), f"Internal review fields in {key}")
            if rec.get("review") or any(row.get("evidence") for row in rec.get("loops", [])):
                reviewed.add(m[1])
        elif m:
            html_ids.add(m[1])
        if key == ".nojekyll":
            require(not raw.strip(), "Expected empty .nojekyll")
        if key.endswith(".html"):
            require(b"<html" in raw.lower() and b"</html>" in raw.lower(), f"Incomplete HTML: {key}")
    return hashes, blobs, json_ids, html_ids, reviewed, statuses, total


def inspection_groups(site):
    batch = []
    for item in public_files(site):
        if not PAPER.fullmatch(item[0]):
            yield [item]
            continue
        batch.append(item)
        if len(batch) == 96:
            yield batch
            batch = []
    if batch:
        yield batch


def inspect(site):
    subprocess.run([sys.executable, "-X", "utf8", "-B", str(ROOT / "xai/v6/check_build_v6.py"), str(site)], check=True)
    manifest = json.loads((site / "kb/manifest.json").read_bytes())
    require(set(manifest["source_assets"]) == DATA, "Manifest must list all eight data assets")
    require(manifest.get("base_url") == ORIGIN + "kb/", "Catalog points to a different public origin")
    require(b"kb/index.html" in (site / "index.html").read_bytes(), "Home page does not link to the catalog")
    hashes, blobs, json_ids, html_ids, reviewed, statuses = {}, {}, set(), set(), set(), Counter()
    total = 0
    with ProcessPoolExecutor(max_workers=min(6, os.cpu_count() or 1)) as pool:
        for hs, bs, js, ht, seen, counts, nbytes in pool.map(inspect_group, inspection_groups(site)):
            require(not hashes.keys() & hs.keys(), "Duplicate public file path")
            hashes.update(hs)
            blobs.update(bs)
            json_ids.update(js)
            html_ids.update(ht)
            reviewed.update(seen)
            statuses.update(counts)
            total += nbytes
    require(total <= 1_000_000_000, "Site exceeds Pages size limit")
    require(json_ids and json_ids == html_ids and statuses == manifest["counts"], "Catalog count or HTML/JSON pairing mismatch")
    require(set(hashes) >= (TOP - RETAIN) | {"kb/" + p for p in STATIC}, "Missing static entry")
    for p, digest in manifest["source_assets"].items():
        require(hashes["data/" + p] == digest, f"Stale catalog input: {p}")
    pages = [(site / p).read_text(encoding="utf-8") for p in ("index.html", "candidates.html")]
    if any(p.startswith("data/parts/") for p in hashes) or any("data/parts/" in page for page in pages):
        originals = {p: (site / "data" / p).read_bytes() for p in PART_DATASETS}
        verify_parts(originals, hashes, pages)
        del originals
    loops = json.loads((site / "data/loops.json").read_bytes())
    candidates = json.loads((site / "data/candidates.json").read_bytes())
    translations = json.loads((site / "data/candidate_abstracts_zh.json").read_bytes())
    require(len({r["id"] for r in loops}) == len(loops), "Duplicate loop ID")
    require(len({r["id"] for r in candidates}) == len(candidates), "Duplicate candidate ID")
    require(set(translations) == {r["id"] for r in candidates if r.get("abstract", "").strip()}, "Bilingual abstract coverage mismatch")
    expected = {quote(paper_key(row),safe=".-_") for row in loops}
    expected.update(quote(row["id"],safe=".-_") for row in candidates)
    require(expected == json_ids, "Catalog paper IDs do not match the public datasets")
    for row in candidates:
        if row.get("review"):
            require(not (row["review"].keys() - PUBLIC), f"Unapproved review field for {row['id']}")
    evidence_sample(site, reviewed)
    sample = sorted(json_ids, key=lambda x:hashlib.sha256(x.encode()).hexdigest())[:5]
    sample += sorted(reviewed)[:5]
    return hashes, blobs, sample


def web(url):
    with urlopen(Request(url, headers={"User-Agent":"XAI2-Pages-QA","Cache-Control":"no-cache"}), timeout=30) as r:
        return r.read()


def deployed(commit):
    api = "https://api.github.com/repos/" + REPO + "/deployments"
    def request(url):
        try:
            run = subprocess.run(["gh", "api", url], capture_output=True, timeout=40,
                                 env={**os.environ,"GH_PROMPT_DISABLED":"1"})
            if run.returncode == 0:
                return json.loads(run.stdout)
        except (OSError, subprocess.TimeoutExpired):
            pass
        return json.loads(web(url))
    for d in request(api + "?environment=github-pages&sha=" + commit):
        states = request(api + "/" + str(d["id"]) + "/statuses")
        if d["sha"] == commit and states and states[0]["state"] == "success":
            return True
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--site", type=Path, required=True)
    ap.add_argument("--checkout", type=Path, default=Path(tempfile.gettempdir()) / "xai-kb-pages-20261205-formal15")
    action = ap.add_mutually_exclusive_group()
    action.add_argument("--push", action="store_true")
    action.add_argument("--verify-commit", metavar="SHA")
    ap.add_argument("--receipt", type=Path)
    ap.add_argument("--expected-base", help="Only push onto this verified commit or verify an identical retry")
    ap.add_argument("--message", default="Publish verified XAI knowledge base", help="Git commit message for this verified release")
    args = ap.parse_args()
    site, repo = args.site.resolve(strict=True), args.checkout.resolve(strict=True)
    require(site != repo and not site.is_relative_to(repo) and not repo.is_relative_to(site), "Build and checkout must be separate")
    require(Path(git(repo,"rev-parse","--show-toplevel").decode().strip()).resolve() == repo, "Checkout root required")
    require(git(repo,"remote","get-url","--push","origin").decode().strip().removesuffix(".git").lower()
            == ("https://github.com/" + REPO).lower(), "Unexpected push destination")
    receipt = args.receipt.resolve() if args.receipt else None
    require(not receipt or not (receipt.is_relative_to(site) or receipt.is_relative_to(repo)), "Receipt must be outside public directories")
    require(not (args.push or args.verify_commit) or receipt is not None, "Provide --receipt for deployment verification")
    hashes, blobs, samples = inspect(site)
    if not args.push and not args.verify_commit:
        print(f"Dry run passed for {len(hashes)} public files; no commit or push.")
        return
    git(repo, "fetch", "origin", "main")
    base = git(repo,"rev-parse","refs/remotes/origin/main").decode().strip()
    commit = args.verify_commit or base
    require(re.fullmatch("[a-f0-9]{40}",commit), "Full commit SHA required")
    if args.verify_commit:
        require(commit == base, "Requested commit is not origin/main")
    for path in RETAIN:
        if path not in hashes:
            raw = git(repo, "show", base + ":" + path)
            require(not PRIVATE.search(raw), f"Private marker in retained {path}")
            blobs[path] = git(repo,"rev-parse",base+":"+path).decode().strip()
            hashes[path] = hashlib.sha256(raw).hexdigest()
    if args.push:
        tree = stage_tree(repo,site,blobs)
        actual = object_map(repo,tree)
        require(actual == blobs, "Staged tree differs from inspected bytes")
        previous = object_map(repo,base)
        require(all(allowed(p) for p in previous.keys()-actual.keys()), "Unexpected file would be removed from Pages")
        if tree != git(repo,"rev-parse",base+"^{tree}").decode().strip():
            require(not args.expected_base or args.expected_base == base, "Remote changed since last verified release")
            commit = git(repo,"commit-tree",tree,"-p",base,"-m",args.message).decode().strip()
            print("Pushing",commit,flush=True)
            git(repo,"push","origin",commit+":refs/heads/main")
    require(object_map(repo,commit) == blobs, "Commit tree differs from inspected site")
    probes = sorted(p for p in hashes if p in TOP or p.startswith("data/") or p.startswith("kb/") and p[3:] in STATIC)
    probes += [f"kb/papers/{pid}.{ext}" for pid in sorted(set(samples)) for ext in ("json","html")]
    for attempt in range(40):
        try:
            if deployed(commit):
                def verify_asset(path):
                    url = ORIGIN + quote(path, safe="/") + "?release=" + commit
                    return path, hashlib.sha256(web(url)).hexdigest()
                with ThreadPoolExecutor(max_workers=3) as pool:
                    verified = dict(pool.map(verify_asset, probes))
                if all(verified[p] == hashes[p] for p in probes):
                    receipt.parent.mkdir(parents=True,exist_ok=True)
                    data = dict(commit=commit,url=ORIGIN,tree_files=len(blobs),verified_assets=verified)
                    with tempfile.NamedTemporaryFile(dir=receipt.parent,mode="w",encoding="utf-8",delete=False) as f:
                        json.dump(data,f,indent=2)
                    Path(f.name).replace(receipt)
                    print("Verified",commit,"receipt",receipt)
                    return
        except (HTTPError,URLError,TimeoutError) as exc:
            print(f"Pages verification pending: {exc}",flush=True)
        if attempt < 39:
            time.sleep(15)
    raise SystemExit(f"Unverified deployment {commit}; retry --verify-commit {commit} --receipt <path>")


def stage_tree(repo, site, blobs):
    with tempfile.TemporaryDirectory(prefix="xai-public-tree-") as tmp:
        staging = Path(tmp)
        git(staging,"init","--quiet")
        gitdir = staging / ".git"
        env = {**os.environ, "GIT_INDEX_FILE":str(gitdir / "index"), "GIT_DIR":str(gitdir),
               "GIT_WORK_TREE":str(site),"GIT_OBJECT_DIRECTORY":str(repo / ".git/objects")}
        git(site,"-c","core.autocrlf=false","add","--force","--all","--",".",env=env)
        for path in RETAIN:
            git(site,"update-index","--add","--cacheinfo","100644,"+blobs[path]+","+path,env=env)
        tree = git(site,"write-tree",env=env).decode().strip()
    return tree


def object_map(repo, ref):
    result = {}
    for entry in git(repo,"ls-tree","-r","-z",ref).split(b"\0"):
        if not entry:
            continue
        meta,path = entry.split(b"\t",1)
        mode,typ,oid = meta.split()
        require(typ==b"blob" and mode==b"100644","Unsupported Git object or mode")
        result[path.decode("utf-8")] = oid.decode()
    return result


if __name__ == "__main__":
    main()

