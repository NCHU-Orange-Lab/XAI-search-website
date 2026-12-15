"""Write precomputed query results into <site>/kb/api/ for assistants that can only read public URLs.

    python -X utf8 -B kb/research/build_web.py --site kb/results/site_.../production

Called by xai/v6/integrate_v6.py after the catalogue is built. Everything is computed from that site's own data
files through build_kb.py and xkb.py, so the numbers match the command-line tool for the same build.

Files (flat, lower-case names):
    guide.md              how to use these files, and the reporting rules
    index.json            fields, values, counts, and the list of files
    cross-<a>-<b>.json    cross table of two fields (all loops)
    by-<field>-<value>.json   the most cited loops with that value (up to TOP), with the total
"""
import argparse
import io
import json
import re
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_kb  # noqa: E402
import xkb  # noqa: E402

TOP = 100
LIST_FIELDS = ["R1", "U2", "G1", "mech", "behavior", "views", "pi1", "M2"]
PAIRS = [("R1", "U2"), ("R1", "pi1"), ("R1", "U1"), ("R1", "G1"), ("R1", "V1"), ("R1", "behavior"), ("R1", "modality"),
         ("pi1", "U2"), ("pi3", "U1"), ("U1", "U2"), ("U2", "G1"), ("U2", "behavior"), ("G1", "V1"), ("mech", "G1")]


sys.path.insert(0, str(HERE.parent))
from build_catalog import paper_key as card_key  # noqa: E402  (the id the site's paper cards are filed under)
from urllib.parse import quote  # noqa: E402


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "empty"


WEB_NOTES = ["A count of 0 describes this knowledge base only; some combinations cannot occur under the classification standard.",
             "A loop with several values in a multi-valued field is counted in several cells."]


def run(db, *argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = xkb.main(list(argv) + ["--db", str(db)])
    if code:
        raise RuntimeError(f"xkb {argv}: {buf.getvalue()[:300]}")
    out = json.loads(buf.getvalue())
    out.pop("command", None)
    return out


GUIDE = """# XAI survey knowledge base: precomputed query results

Base URL: {base}api/

These files are for assistants that can only read public URLs. They hold results computed from the published
survey data (site build {build}; classification standard {codebook}). Read `index.json` first.

## What the knowledge base is

A survey of 2024-2026 papers in which an interpretability readout (R) is passed to a controller (pi) that drives an
intervention (U) on model state (M), its training, input or output. {n_papers} papers with {n_loops} coded "loops"
(one readout -> controller -> intervention setting of a paper) are formally included. {n_candidates} further records
are in the candidate list (checked papers that do not form a complete loop).

## Files

- `index.json`: every field with its values, the number of loops and papers per value, and the file list.
- `cross-<a>-<b>.json`: the number of loops for every combination of two fields. Available pairs are listed in
  `index.json` under `cross_tables`.
- `by-<field>-<value>.json`: for one value of a field, the total number of loops and papers and the {top} most cited
  loops, each with its key fields and a method summary (P2, in Traditional Chinese). Available files are listed in
  `index.json` under `value_lists`.
- Paper cards: `{base}papers/<card>.json`, where `<card>` is the `card` value of a row in a `by-...` file (the
  arXiv id for most papers; null when a paper has no card). A card lists the loops of the paper with their coding and
  summaries; for a candidate-list paper (id = arXiv id) it holds the review record with reusable components.
- Full data: `{site}data/loops.json` (large) and the search pages `{site}index.html`, `{site}candidates.html`.

## Limits of these files

Only single-field lists and two-field tables are precomputed. A query with three or more conditions, text search,
or "closest designs" needs the command-line tool `xkb.py` (or the full `loops.json`). The value lists stop at
{top} loops; `total` gives the real count.

## Reporting rules

1. State only what the files show, and name the paper (title, arXiv id or loop id, link) and the site build.
2. P1-P3 and E are annotators' summaries. Check numbers against the paper before citing them.
3. A count of 0 describes this knowledge base only. It does not show that no such work exists, and some
   combinations cannot occur under the classification standard. Say "0 of the {n_loops} included loops are coded
   this way", not "nobody has done this".
4. Do not draw novelty conclusions. Report the closest included work and which fields are the same or different.
5. An idea that combines parts of several papers is an inference: label it "to be verified".
6. R1 counts the primary readout only; R1b is the secondary readout. closed = True means closure level pi3 = L2.
"""


def build(site, top=TOP):
    site = Path(site)
    out = site / "kb" / "api"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.iterdir():
        old.unlink()
    manifest = json.loads((site / "kb" / "manifest.json").read_text(encoding="utf-8"))
    base = manifest["base_url"]
    assert base.endswith("kb/"), base
    site_url = base[:-len("kb/")]
    cards = {r["id"]: quote(card_key(r), safe=".-_") for r in json.loads((site / "data" / "loops.json").read_text(encoding="utf-8"))}
    cards = {k: (v if (site / "kb" / "papers" / (v + ".json")).exists() else None) for k, v in cards.items()}
    written = set()
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "kb.sqlite3"
        build_kb.build(site, db, quiet=True)
        info = run(db, "info")["meta"]
        src = {"site_build": info["site_build"], "codebook_version": info["codebook_version"], "site_url": site_url}

        def write(name, obj):
            if name in written:
                raise RuntimeError(f"two values map to the same file name {name}")
            written.add(name)
            text = obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
            (out / name).write_text(text, encoding="utf-8", newline="\n")

        fields = []
        for f in run(db, "fields")["results"]:
            vals = run(db, "fields", f["field"])["results"]
            f = {k: v for k, v in f.items() if k not in ("n_values", "defined_in")}
            fields.append({**f, "values": vals})
        value_lists, cross_tables = [], []
        for f in LIST_FIELDS:
            for v in next(x for x in fields if x["field"] == f)["values"]:
                if not v["loops"]:
                    continue
                r = run(db, "find", "-w", f"{f}={v['value']}", "--limit", str(top))
                name = f"by-{slug(f)}-{slug(v['value'])}.json"
                for row in r["results"]:
                    row["card"] = cards.get(row["loop_id"])
                write(name, {"source": src, "field": f, "value": v["value"], "name": v.get("name"), "total": r["total"],
                             "shown": r["shown"], "sorted_by": "citations (descending)", "results": r["results"]})
                value_lists.append({"field": f, "value": v["value"], "name": v.get("name"), "loops": v["loops"], "file": name})
        for a, b in PAIRS:
            r = run(db, "cross", a, b)
            name = f"cross-{slug(a)}-{slug(b)}.json"
            write(name, {"source": src, **{k: r[k] for k in ("field_a", "field_b", "total_loops", "margin_a", "margin_b", "matrix")}, "notes": WEB_NOTES,
                         **({"value_names": r["value_names"]} if "value_names" in r else {})})
            cross_tables.append({"field_a": a, "field_b": b, "file": name})
        write("index.json", {"source": src, "guide": "guide.md", "counts": {k: int(info[k]) for k in ("n_loops", "n_papers", "n_candidates", "n_components")},
                             "paper_card_pattern": base + "papers/{card}.json", "fields": fields, "value_lists": value_lists, "cross_tables": cross_tables})
        write("guide.md", GUIDE.format(base=base, site=site_url, build=info["site_build"], codebook=info["codebook_version"], top=top,
                                       n_papers=f"{int(info['n_papers']):,}", n_loops=f"{int(info['n_loops']):,}",
                                       n_candidates=f"{int(info['n_candidates']):,}"))
    files = list(out.iterdir())
    return f"{len(files)} files, {sum(p.stat().st_size for p in files) / 1e6:.1f} MB"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", required=True)
    print(build(Path(ap.parse_args().site).resolve()))
