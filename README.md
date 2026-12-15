# XAI survey workspace (work layer)

This branch holds the working files of the XAI survey project: instructions for assistants (`AGENTS.md`), rules,
hand-over notes, tools, the current data and the inputs of the site build. The published site is on the `main` branch:
https://nchu-orange-lab.github.io/XAI-search-website/

It is an export. Local user paths and the owner's e-mail address were replaced by `<WORKSPACE>`, `<OLD_WORKSPACE>`,
`<HOME>`, `<user>` and `<owner-email>`. History snapshots, old site builds, the paper full-text cache, search and
vector indexes, models and keys are not included.

## Use the knowledge base on another machine

```
git clone --branch workspace --single-branch https://github.com/NCHU-Orange-Lab/XAI-search-website.git XAI2
cd XAI2
python -X utf8 -B kb/research/bootstrap.py
```

`bootstrap.py` downloads the published data, builds `kb/research/xai_kb.sqlite3`, fetches the vector file and tells you
how to enable semantic search and how to install the instructions for Claude, Codex and other tools. See
`kb/research/README.md`.

This machine is a reader: query the knowledge base and do research here, but change the survey data only on the
main machine, which runs the weekly intake and writes this branch. To update: `git pull`, then run `bootstrap.py` again.

Needs Python 3.11 or newer and git. Semantic search also needs numpy, onnxruntime and tokenizers and an embedding
model (`bootstrap.py --model`); every other query works without them.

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

Exported from site build site_20261216_015950 on 2026-12-16. 739 files.
