"""Build the standalone search page from the survey's archived screening records."""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kb"))
from candidate_facets import apply_reviews, filter_terms


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_translations(directory, expected, *, require_complete=True, retired=()):
    translations = {}
    for path in sorted(Path(directory).glob("candidate_abstracts_zh_*.jsonl")):
        for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            if not line.strip():
                continue
            item = json.loads(line)
            paper_id, translation = item["id"], item["abstract_zh"].strip()
            if paper_id in retired and paper_id not in expected:
                continue
            if paper_id in translations:
                raise ValueError(f"{path}:{line_number}: duplicate abstract {paper_id}")
            if paper_id not in expected or not re.search(r"[㐀-鿿]", translation):
                raise ValueError(f"{path}:{line_number}: invalid translated abstract {paper_id}")
            translations[paper_id] = translation
    missing = expected - translations.keys()
    if require_complete and missing:
        raise ValueError(f"Only {len(translations):,}/{len(expected):,} candidate abstracts translated; "
                         f"missing examples: {', '.join(sorted(missing)[:5])}")
    return translations


def validate_translation_numbers(papers, translations):
    number = re.compile(r"\d+(?:[.,]\d+)*")
    mismatches = []
    for paper in papers:
        paper_id = paper["id"]
        if paper_id in translations:
            missing = set(number.findall(paper["abstract"])) - set(number.findall(translations[paper_id]))
            if missing:
                mismatches.append((paper_id, sorted(missing)))
    if mismatches:
        raise ValueError(f"{len(mismatches)} translated abstracts are missing numeric tokens: {mismatches[:5]}")


def build_candidate_search(root, output, loops, excluded, translations_dir=None, review_dir=None) -> int:
    root, output = Path(root), Path(output)
    r20 = read_json(root / "handoff/round20_tools/search/results.json")
    r24 = root / "handoff/checks/r24_search"
    results = read_json(r24 / "results.json")
    kept20 = {paper["id"] for paper in read_json(root / "xai/data/r20_screen.json")}
    kept24 = {paper["id"] for paper in read_json(r24 / "screen_kept.json")}
    uncertain = {paper["id"] for paper in read_json(r24 / "screen_batches/s123.json")}
    included = {
        match.group(1)
        for row in loops
        if (match := re.search(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})", row.get("link", "")))
    }
    included.update(row["paper_id"] for row in loops if row.get("paper_id"))
    meta = {paper["id"]: paper for paper in r20 + results}
    supplements = read_json(root / "handoff/checks/r26_site/candidate_abstracts_supplement.json")
    candidates = {}

    def add(paper_id, status, source, reason="", title="", category=""):
        paper = meta.get(paper_id, {})
        link = f"https://arxiv.org/abs/{paper_id}" if re.fullmatch(r"\d{4}\.\d{4,5}", paper_id) else ""
        candidates[paper_id] = {
            "id": paper_id, "title": paper.get("title") or title or "",
            "abstract": paper.get("abstract") or supplements.get(paper_id, ""),
            "year": paper.get("published", "")[:4] or (f"20{paper_id[:2]}" if link else ""),
            "status": status, "source": source, "reason": reason or "",
            "category": category or "", "link": link, "queries": paper.get("q", []),
        }

    for paper in r20:
        if paper["status"] == "new" and paper["id"] not in kept20 | included:
            add(paper["id"], "screen20", "第 20 輪")
    for paper in results:
        paper_id = paper["id"]
        if paper["status"] == "new" and paper_id not in kept24 | included:
            add(paper_id, "uncertain" if paper_id in uncertain else "screen24", "第 24 輪")
        elif paper["status"] == "withdrawn" and paper_id not in included:
            add(paper_id, "withdrawn", "第 24 輪", paper.get("comment"))
    rows_dir = root / "handoff/checks/r24_read/rows"
    finals_dir = rows_dir.parent / "final"
    for paper_id in kept24 - included:
        path = rows_dir / f"{paper_id}.json"
        if path.is_file() and not (finals_dir / path.name).is_file():
            row = read_json(path)
            if row.get("verdict") == "exclude":
                add(paper_id, "recorded", "第 24 輪", row.get("reason"), category=row.get("exclusion_category"))
    for paper in excluded:
        if paper["id"] in included:
            continue
        add(paper["id"], "excluded", "正式排除名單", paper.get("reason"), paper.get("title"), paper.get("category"))
    # Weekly intake (kb/weekly_review.py): bibliography of newly discovered papers. A staged copy next to the
    # staged review files (trial merge) takes precedence over the published list.
    weekly = (Path(review_dir) if review_dir else root / "kb/results") / "weekly_books.json"
    if not weekly.is_file():
        weekly = root / "kb/results/weekly_books.json"
    if weekly.is_file():
        for paper in read_json(weekly):
            if paper["id"] in included or paper["id"] in candidates:
                continue
            meta[paper["id"]] = {"title": paper["title"], "abstract": paper.get("abstract", ""),
                                 "published": str(paper.get("year") or ""), "q": paper.get("queries", [])}
            add(paper["id"], "weekly", "每週檢索")

    rows = sorted(candidates.values(), key=lambda paper: (paper["year"], paper["id"]), reverse=True)
    apply_reviews(rows, Path(review_dir) if review_dir else root / "kb/results")
    terms = filter_terms(rows)
    translations = None
    if translations_dir:
        expected = {paper["id"] for paper in rows if paper["abstract"].strip()}
        translations = read_translations(translations_dir, expected, retired=included)
        validate_translation_numbers(rows, translations)
        (output / "data/candidate_abstracts_zh.json").write_text(
            json.dumps(translations, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
        )
    (output / "data/candidates.json").write_text(
        json.dumps(rows, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    source = Path(__file__).with_name("candidate_search.html")
    html = source.read_text(encoding="utf-8")
    if __package__:
        from .json_parts import write_parts
    else:
        from json_parts import write_parts
    loader = source.with_name("json_loader.js").read_text(encoding="utf-8")
    html = html.replace("/* survey JSON loader */", loader)
    for name in ["candidates.json"] + (["candidate_abstracts_zh.json"] if translations else []):
        html = html.replace(f'["data/{name}"]', json.dumps(write_parts(output / "data", name)))
    vocabulary = json.dumps(terms, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    html = html.replace("/* candidate filter vocabulary */ {}", vocabulary)
    if translations:
        html = html.replace('data-abstract-translations="off"', 'data-abstract-translations="on"')
    (output / "candidates.html").write_text(html, encoding="utf-8", newline="\n")
    print(f"candidate search: {len(rows):,} papers")
    return len(rows)
