"""Check the final quotes of papers flagged during backfill PDF extraction.

Run with python -X utf8 -B kb/check_backfill_pdf.py kb/results/backfill/b188
Uses PyMuPDF and the archived originals, never fetches or writes sources.
"""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
HANDOFF = ROOT / "handoff/HANDOFF_KB_2026-12-05.md"
TEMP = Path(os.environ["TEMP"])
ARCHIVE = TEMP / "xai-backfill-pdf-originals"
EARLY = TEMP / "xai-b005-pdf-audit"
PID = r"\d{4}\.\d{5}"
SHA = r"([0-9a-f]{60,64})\b"


def pdf_manifest():
    # Early archived originals without a recorded digest (b008/009/012/014).
    manifest = dict.fromkeys(("2405.03144", "2405.13816", "2405.14860",
                              "2406.11633", "2406.13128", "2407.10052"))

    def add(pid, digest):
        if manifest.get(pid) and manifest[pid] != digest:
            raise ValueError(f"{pid}: conflicting PDF digests")
        manifest[pid] = digest

    for line in HANDOFF.read_text("utf8").splitlines():
        if "SHA-256" not in line:
            continue
        # Never use SHA values of decisions, checkpoints or withdrawal notices.
        line = line.replace(chr(96), "")
        for pid, digest in re.findall(
            rf"({PID})(?: 原 PDF 終稿引文。原 PDF|\.pdf，| )\s*SHA-256 {SHA}", line
        ):
            add(pid, digest)
        if "PDF" not in line:
            continue
        if "SHA-256 依序為" in line and "判定檔 SHA-256 依序為" not in line:
            before, after = line.split("SHA-256 依序為", 1)
            digests = re.findall(SHA, after)
            ids = re.findall(PID, before)
            for pid, digest in zip(ids[-len(digests):], digests, strict=True):
                add(pid, digest)
        for match in re.finditer(r"(?:原 PDF |已保存，|pdf-originals，)SHA-256 " + SHA, line):
            ids = re.findall(PID, line[:match.start()])
            if ids:
                add(ids[-1], match[1])
    # The b033 handoff omitted four hex digits. Re-extracting this PDF with
    # run_backfill.expanded reproduced the entire pinned 130605-character source.
    if manifest.get("2502.18522") == "97ab6acaf18ab3c904a00f6c7f9d9a94537b8db08a701fe9fb5ada67ffea":
        manifest["2502.18522"] = "97ab6acaf18ab3c904a00f6c7f9d9c8d9a94537b8db08a701fe9fb5ada67ffea"
    return manifest


def quotes(value):
    if isinstance(value, dict):
        for key, child in value.items():
            if key == "quote":
                if not isinstance(child, str) or not child.strip():
                    raise ValueError("invalid quote")
                yield child
            else:
                yield from quotes(child)
    elif isinstance(value, list):
        for child in value:
            yield from quotes(child)


def normalized(text):
    return "".join(unicodedata.normalize("NFKC", text).split())


def check_pdf(path, decision, expected, result):
    data = path.read_bytes()
    result["sha256"] = sha256(data).hexdigest()
    if expected and expected != result["sha256"]:
        raise ValueError(f"PDF SHA-256 mismatch, recorded {expected}")
    excerpts = sorted(set(quotes(decision)))
    if not excerpts:
        raise ValueError("no quotes")
    result["quotes"] = len(excerpts)
    import pymupdf
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        if not doc.is_pdf:
            raise ValueError("invalid PDF")
        pages = [normalized(p.get_text(sort=s)) for p in doc for s in (False, True)]
    missing = [q for q in excerpts if not any(normalized(q) in page for page in pages)]
    # A visual audit is tied to one immutable PDF, page render and exact quote.
    reviews = ROOT / "kb/results/resume_20261212/pdf/visual.json"
    for review in json.loads(reviews.read_bytes()) if reviews.exists() else []:
        if (review["id"] == decision["id"] and review["sha256"] == result["sha256"]
                and review["quote"] in missing):
            preview = reviews.parent / review["render"]
            if sha256(preview.read_bytes()).hexdigest() != review["render_sha256"]:
                raise ValueError("page render changed after visual review")
            result.setdefault("visual", []).append(review)
            missing.remove(review["quote"])
    result["matched"] = len(excerpts) - len(missing)
    if missing:
        result["unmatched"] = missing
        raise ValueError("unmatched quotes")


def audit(folder):
    batches = json.loads((ROOT / "kb/results/backfill_batches.json").read_bytes())
    ids = batches[folder.name]
    records = [json.loads(line) for line in (folder / "decisions.jsonl").read_text("utf-8-sig").splitlines()]
    decisions = {row["id"]: row for row in records}
    if len(records) != len(ids) or set(decisions) != set(ids):
        raise ValueError("decisions.jsonl IDs do not match the complete batch")
    manifest = pdf_manifest()
    results = []
    for pid in ids:
        path = (EARLY if folder.name == "b005" else ARCHIVE) / f"{pid}.pdf"
        if pid not in manifest and not path.is_file():
            continue
        result = {"id": pid, "has_recorded_sha256": bool(manifest.get(pid))}
        results.append(result)
        try:
            check_pdf(path, decisions[pid], manifest.get(pid), result)
        except Exception as exc:
            result["error"] = str(exc)
    return dict(batch=folder.name, decisions=len(records), pdfs=len(results),
                quotes=sum(r.get("quotes", 0) for r in results),
                matched=sum(r.get("matched", 0) for r in results),
                ok=all("error" not in r for r in results), results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    sys.path.append(str(EARLY))  # legacy PyMuPDF installation
    try:
        report = audit(args.folder.resolve())
    except Exception as exc:
        report = {"ok": False, "error": str(exc)}
    print(json.dumps(report, ensure_ascii=False))
    sys.exit(0 if report["ok"] else 1)
