# XAI survey knowledge base

A searchable knowledge base of 2024–2026 papers in which an interpretability readout drives a controller that
intervenes on a model (activation steering, SAE feature steering, probes as monitors or training signals, attention-based
cache eviction, localized unlearning and editing, concept-bottleneck intervention, and similar work). Once it is set up,
your AI assistant looks things up in it by itself while you discuss research: closest prior work, sparse combinations,
benchmarks used by neighbouring papers, related-work lists.

Website: https://nchu-orange-lab.github.io/XAI-search-website/

## 給使用者（中文）

把下面這句話貼給你的 AI 助理（Claude Code、Codex、Antigravity、Gemini CLI 等能在你電腦上執行指令的工具）：

> 請讀 https://raw.githubusercontent.com/NCHU-Orange-Lab/XAI-search-website/workspace/README.md ，照其中「Setup steps for an AI assistant」一節幫我安裝 XAI 知識庫，裝好後告訴我怎麼用。

需要 Python 3.11 以上與 git。安裝約下載 200 MB，幾分鐘完成。裝好後，直接向 AI 描述你的研究想法即可，例如：
「我想用 SAE 特徵抑制 VLM 的 hallucination，幫我看看可以怎麼切入。」

只用網頁版 AI（ChatGPT、Gemini、Claude 網頁）的話不必安裝：在對話開頭貼 https://nchu-orange-lab.github.io/XAI-search-website/kb/api/guide.md 請它先讀。網頁版只能做簡單查詢。

## For users (English)

Paste this to your AI assistant (Claude Code, Codex, Antigravity, Gemini CLI, or any tool that can run commands on your
computer):

> Read https://raw.githubusercontent.com/NCHU-Orange-Lab/XAI-search-website/workspace/README.md and follow the section "Setup steps for an AI
> assistant" to install the XAI knowledge base for me. Tell me how to use it when you are done.

You need Python 3.11 or newer and git. Setup downloads about 200 MB and takes a few minutes. Afterwards just describe
your research idea to the assistant.

If you only use a web chat assistant, nothing needs installing: start the chat by asking it to read
https://nchu-orange-lab.github.io/XAI-search-website/kb/api/guide.md. Web chat can only do simple look-ups.

## Setup steps for an AI assistant

You are an AI assistant setting this up on your user's computer. Follow the steps in order. Run each command, read its
output, and do not continue past a failed step. Ask the user only where a step says to.

**Rules**

- This clone is for reading and querying. Never run the survey's intake, merge, release or publish scripts
  (`kb/discover.py`, `kb/weekly_*.py`, `kb/publish_pages.py`, `xai/v6/merge_v6.py`) and never push to this repository.
- Do not download the embedding model (1.11 GB) or change a user-level configuration file without asking the user first.
- Nothing here needs an account, a password or an API key. If a step seems to ask for one, stop and tell the user.

**Step 1. Find Python 3.11+ and git**

Run `python --version`. If the command is missing or reports a version below 3.11, try `python3 --version`, then (on
Windows) `py -3 --version`. Use the first command that reports 3.11 or newer; it is written as `PY` below. Run
`git --version`. If no suitable Python or no git is found, tell the user what to install and stop.

**Step 2. Clone the `workspace` branch**

Choose a permanent folder that is not inside any other project (ask the user if unsure; the home folder is a good
default). In that folder run:

```
git clone --branch workspace --single-branch https://github.com/NCHU-Orange-Lab/XAI-search-website.git XAI2
```

All later commands are run from inside the new `XAI2` folder. Call its absolute path `KB`.

**Step 3. Build the knowledge base**

```
PY -X utf8 -B kb/research/bootstrap.py
```

It prints six numbered steps and ends with the line `done`. It downloads the published data from the project website,
builds `kb/research/xai_kb.sqlite3` (about 220 MB) and downloads the vector file. If it stops with
`cannot read ... index.json`, the machine has no access to the website: tell the user and stop.

**Step 4. Check that queries work**

```
PY -X utf8 -B kb/research/xkb.py info
PY -X utf8 -B kb/research/xkb.py find -w R=read.07 -w behavior=hallucination --limit 2 --format md
```

The first prints `n_loops` (several thousand). The second prints a line starting with `> 符合：` followed by two
entries. If either fails, report the error text to the user and stop.

**Step 5. Connect the knowledge base to the assistant the user works with**

Do the part that matches the tool you are. If the user also uses other tools, do those parts too.

- *Any tool, one research project* (always safe, changes only that project folder). Ask the user which folder holds
  their research project, then run `PY -X utf8 -B kb/research/install.py project "<that folder>"`. It writes the usage
  guide between markers into `AGENTS.md`, `CLAUDE.md` and `GEMINI.md` there and adds an MCP entry to `.mcp.json`; text
  already in those files is kept. `install.py remove "<that folder>"` undoes it.
- *Claude Code, every folder.* Ask the user, then run `PY -X utf8 -B kb/research/install.py claude-user`. It writes
  `~/.claude/skills/xai-kb/SKILL.md`.
- *Codex, Gemini CLI, Antigravity, or another tool with MCP support, every folder.* Run
  `PY -X utf8 -B kb/research/install.py mcp-config`. It prints the settings block for each tool and names the file it
  belongs in. Show the block to the user and add it to that file only after they agree. The tool must be restarted
  before the new tools (`xkb_find`, `xkb_semantic`, ...) appear.

**Step 6. Semantic search (optional; ask the user)**

Field and text queries already work. Semantic search (finding work from a one- or two-sentence description) also needs
three Python packages and a 1.11 GB model. If the user wants it:

```
PY -m pip install --user numpy onnxruntime tokenizers
PY -X utf8 -B kb/research/bootstrap.py --model
PY -X utf8 -B kb/research/embed.py status
PY -X utf8 -B kb/research/xkb.py semantic "SAE feature steering to reduce hallucination 幻覺" --limit 3 --format md
```

`embed.py status` must print `"up_to_date": true`. If it reports records without a vector, run
`PY -X utf8 -B kb/research/embed.py build` (it only embeds the missing records).

**Step 7. Tell the user it is ready, and how you will use it**

Read `kb/research/GUIDE.md` (the same text `install.py` writes into project files). It says when to query during
research and how to report results. The points that matter most:

- Query on your own initiative when the user describes an idea, looks for an angle, designs a method, chooses
  benchmarks or baselines, writes related work, or names a paper in this area.
- Field values are English codes; run `xkb.py fields --search <word>` when you do not know a code. The summaries
  (P1–P3, E) are written in Traditional Chinese: read them and answer in the user's language.
- State only what the knowledge base shows, with the paper title, arXiv id or loop id, link, and the data version
  printed on the first line of every output.
- A count of 0 means no included record is coded that way. It never means nobody has done it. Do not draw novelty
  conclusions; report the closest records and how they differ.
- Numbers in the summaries are annotators' summaries: check them against the paper before the user cites them.
- An idea that combines parts of several papers is your inference: label it as to be verified.

Then give the user two example requests they can try, in their language.

**Updating later**

From `KB`: `git pull`, then `PY -X utf8 -B kb/research/bootstrap.py` again. The data is refreshed weekly. After
updating, run `install.py project` again for projects in use, so that the counts in the installed guide stay current.

**If you cannot run commands** (a web chat assistant): do not attempt the steps above. Read https://nchu-orange-lab.github.io/XAI-search-website/kb/api/guide.md and
use the precomputed files it describes.

## Troubleshooting

| Symptom | What to do |
|---|---|
| `python` not found, or version below 3.11 | Use `python3` or `py -3`; otherwise install Python 3.11+ |
| Garbled Chinese text in the terminal | Keep `-X utf8` in every command; add `--format md` |
| `找不到知識庫檔` | Run `bootstrap.py` (Step 3) |
| `找不到模型檔` or `語意搜尋需要 numpy` | Semantic search is not installed (Step 6); other commands still work |
| A query returns an error with suggestions | Follow the suggestion in the message (it names close field values) |
| The assistant does not use the knowledge base | Run Step 5 for that tool and restart it; or tell it "query the XAI knowledge base" |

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

Exported from site build site_20261216_015950 on 2026-12-16. 740 files.
