"""Set up the research knowledge base on a machine that has only a clone of the `workspace` branch.

    python -X utf8 -B kb/research/bootstrap.py                 # data, database, vector file; prints what is left to do
    python -X utf8 -B kb/research/bootstrap.py --model         # also download the embedding model (1.11 GB) for semantic search
    python -X utf8 -B kb/research/bootstrap.py --claude        # also install the instructions as a global Claude skill

Run it again at any time to update to the latest published data. Standard library only. It downloads from the
project's own site and release page and, with --model, from huggingface.co; it never uploads anything.

Steps: (1) read the published site build name; (2) download the seven data files into
kb/research/site_cache/<build>/production/data/; (3) build kb/research/xai_kb.sqlite3; (4) download the vector file
that matches the build, if one has been released; (5) report what semantic search still needs; (6) print how to
connect each assistant.
"""
import argparse
import importlib.util
import json
import shutil
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
SITE = "https://nchu-orange-lab.github.io/XAI-search-website/"
REPO = "NCHU-Orange-Lab/XAI-search-website"
VECTORS_URL = f"https://github.com/{REPO}/releases/download/kb-vectors/xai_kb_vectors.npz"
MODEL_URL = "https://huggingface.co/intfloat/multilingual-e5-base/resolve/main/onnx/"
MODEL_FILES = ["tokenizer.json", "config.json", "special_tokens_map.json", "tokenizer_config.json", "model.onnx"]
DATA = ["loops.json", "candidates.json", "excluded.json", "excluded_loops.json", "citations.json", "venue_rank.json", "candidate_abstracts_zh.json"]
UA = {"User-Agent": "xai-kb-bootstrap/1.0"}


def fetch(url, dest=None, quiet=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        if dest is None:
            return r.read()
        tmp = Path(str(dest) + ".part")
        total, done = int(r.headers.get("Content-Length") or 0), 0
        with open(tmp, "wb") as f:
            while True:
                block = r.read(1 << 20)
                if not block:
                    break
                f.write(block)
                done += len(block)
                if not quiet and total > 50_000_000 and done % (100 << 20) < (1 << 20):
                    print(f"    {done / 1e6:.0f} / {total / 1e6:.0f} MB", flush=True)
        tmp.replace(dest)
        return done


def main():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", action="store_true", help="download the embedding model (1.11 GB) from huggingface.co")
    ap.add_argument("--claude", action="store_true", help="install the guide as a global Claude skill (~/.claude/skills/xai-kb)")
    ap.add_argument("--site", default=SITE)
    a = ap.parse_args()
    a.site = a.site.rstrip("/") + "/"
    if sys.version_info < (3, 11):
        sys.exit("Python 3.11 or newer is needed")
    if not (HERE.parents[1] / "xai/v6/codebook.py").is_file():
        sys.exit("xai/v6/codebook.py is missing: run this from a full clone of the workspace branch")

    print("1. published site")
    try:
        index = json.loads(fetch(a.site + "kb/api/index.json"))
    except (urllib.error.URLError, json.JSONDecodeError) as e:
        sys.exit(f"cannot read {a.site}kb/api/index.json: {e}\n"
                 + ("the existing knowledge base file was left unchanged and can still be used" if (HERE / "xai_kb.sqlite3").exists() else ""))
    build = index["source"]["site_build"]
    print(f"   site build {build}: {index['counts']['n_loops']} loops, {index['counts']['n_candidates']} candidate records")
    commit = ""
    try:
        commit = json.loads(fetch(f"https://api.github.com/repos/{REPO}/commits/main"))["sha"]
    except Exception:
        print("   (could not read the commit id from api.github.com; continuing without it)")

    print("2. data files")
    site_dir = HERE / "site_cache" / build / "production"
    (site_dir / "data").mkdir(parents=True, exist_ok=True)
    for name in DATA:
        dest = site_dir / "data" / name
        if dest.exists() and dest.stat().st_size > 0:
            print(f"   {name}: already here")
            continue
        n = fetch(a.site + "data/" + name, dest, quiet=True)
        json.loads(dest.read_text(encoding="utf-8"))            # must be valid JSON
        print(f"   {name}: {n / 1e6:.1f} MB")
    (site_dir.parent / "pages_receipt.json").write_text(json.dumps({"commit": commit, "url": a.site}) + "\n", encoding="utf-8")
    for old in (HERE / "site_cache").iterdir():
        if old.is_dir() and old.name != build:
            shutil.rmtree(old, ignore_errors=True)

    print("3. knowledge base file")
    import build_kb
    build_kb.build(site_dir, HERE / "xai_kb.sqlite3")
    import xkb
    db = xkb.connect(None)
    n = db.execute("SELECT count(*) FROM loops").fetchone()[0]
    db.close()
    if n != index["counts"]["n_loops"]:
        sys.exit(f"the database has {n} loops but the site reports {index['counts']['n_loops']}")

    print("4. vector file (only needed for semantic search)")
    vec = HERE / "xai_kb_vectors.npz"
    try:
        size = fetch(VECTORS_URL, vec)
        print(f"   downloaded {size / 1e6:.1f} MB")
    except urllib.error.HTTPError as e:
        print(f"   not available for download ({e.code}); semantic search needs `embed.py build` (about an hour on CPU) once the model is installed")
    except urllib.error.URLError as e:
        print(f"   could not be downloaded ({e.reason})")

    print("5. semantic search")
    missing = [m for m in ("numpy", "onnxruntime", "tokenizers") if importlib.util.find_spec(m) is None]
    if missing:
        print(f"   packages missing: python -m pip install --user {' '.join(missing)}")
    model_dir = HERE / "models" / "multilingual-e5-base"
    have_model = all((model_dir / f).is_file() for f in ("model.onnx", "tokenizer.json"))
    if a.model and not have_model:
        model_dir.mkdir(parents=True, exist_ok=True)
        for f in MODEL_FILES:
            if not (model_dir / f).is_file():
                print(f"   downloading {f} from huggingface.co")
                fetch(MODEL_URL + f, model_dir / f)
        have_model = True
    if not have_model:
        print("   model not installed: run again with --model (downloads 1.11 GB from huggingface.co/intfloat/multilingual-e5-base)")
    if not missing and have_model and vec.is_file():
        import embed
        z = embed.load(vec)
        db = xkb.connect(None)
        have = set(z["hashes"].tolist())
        new = sum(1 for _, _, t in embed.records(db) if embed.digest(t) not in have)
        db.close()
        print(f"   ready; {new} records have no vector yet" + (" (run `python -X utf8 -B kb/research/embed.py build` to add them)" if new else ""))
    print("   every other command (find, cross, similar, paper, components, candidates, fields) works without these")

    print("6. assistants")
    if a.claude:
        import subprocess
        subprocess.run([sys.executable, "-X", "utf8", "-B", str(HERE / "install.py"), "claude-user"], check=True)
    else:
        print(f"   Claude Code, every folder:   python -X utf8 -B \"{HERE / 'install.py'}\" claude-user")
    print(f"   one research project:        python -X utf8 -B \"{HERE / 'install.py'}\" project <folder>")
    print(f"   MCP settings for each tool:  python -X utf8 -B \"{HERE / 'install.py'}\" mcp-config")
    print(f"   try it:                      python -X utf8 -B \"{HERE / 'xkb.py'}\" info")
    print("done")


if __name__ == "__main__":
    main()
