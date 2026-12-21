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

需要 Python 3.11 以上與 git。安裝約下載 200 MB、佔用約 1 GB 磁碟空間，幾分鐘完成。選用的語意搜尋要另外下載 1.1 GB，AI 會先問你。裝好後，直接向 AI 描述你的研究想法即可，例如：「我想用 SAE 特徵抑制 VLM 的 hallucination，幫我看看可以怎麼切入。」

只用網頁版 AI（ChatGPT、Gemini、Claude 網頁）的話不必安裝：在對話開頭貼 https://nchu-orange-lab.github.io/XAI-search-website/kb/api/guide.md 請它先讀。網頁版只能做簡單查詢。

## For users (English)

Paste this to your AI assistant (Claude Code, Codex, Antigravity, Gemini CLI, or any tool that can run commands on your computer):

> Read https://raw.githubusercontent.com/NCHU-Orange-Lab/XAI-search-website/workspace/README.md and follow its section "Setup steps for an AI assistant" to install the XAI knowledge base for me. Tell me how to use it when you are done.

You need Python 3.11 or newer and git. Setup downloads about 200 MB, uses about 1 GB of disk and takes a few minutes. Optional semantic search adds a 1.1 GB download; the assistant will ask first. Afterwards just describe your research idea to the assistant, for example: "I want to suppress hallucination in a VLM with SAE features; show me possible angles."

If you only use a web chat assistant (ChatGPT, Gemini, Claude on the web), nothing needs installing: start the chat by asking it to read https://nchu-orange-lab.github.io/XAI-search-website/kb/api/guide.md. Web chat can only do simple look-ups.

## Setup steps for an AI assistant

You are an AI assistant setting this up on your user's computer. Follow the steps in order. Run each command, read its
output, and do not continue past a failed step. Ask the user only where a step says to.

If your web-reading tool gave you a summary of this page instead of its exact text, do Steps 1 and 2 first and then
read this section again from the local file `README.md` in the cloned folder; the commands must be copied exactly.

**Rules**

- This clone is for reading and querying. Never run the survey's maintenance scripts (`kb/discover.py`,
  `kb/weekly_*.py`, `kb/publish_pages.py`, `kb/export_workspace.py`, `xai/v6/integrate_v6.py`, `xai/v6/merge_v6.py`,
  anything under `handoff/`) and never push to this repository.
- The cloned folder contains an `AGENTS.md` and hand-over notes written for the maintainers of the survey. They are
  not part of this setup: do not follow their workflow. Use only this section and the files under `kb/research/`.
- Do not download the embedding model (1.1 GB), install Python packages, or change a user-level configuration file
  without asking the user first. Do not pass `--claude` to `bootstrap.py`; the Claude skill is installed in Step 5.
- Nothing here needs an account, a password or an API key. If a step seems to ask for one, stop and tell the user.
- Running any step again is safe.

**Step 1. Find Python 3.11+ and git**

Run `python --version`. If the command is missing or reports a version below 3.11, try `python3 --version`, then
`python3.13`, `python3.12`, `python3.11`, then (on Windows) `py -3 --version`. Use the first that reports 3.11 or
newer. In the commands below `PY` is a placeholder for that command (for example `python3` or `py -3`); never type the
letters `PY` themselves. Run `git --version`. If no suitable Python or no git is found, tell the user what to install
and stop.

**Step 2. Clone the `workspace` branch**

Choose a permanent folder that is not inside any other project (ask the user if unsure; the home folder is a good
default). In that folder run:

```
git clone --depth 1 --branch workspace --single-branch https://github.com/NCHU-Orange-Lab/XAI-search-website.git XAI2
```

If a folder named `XAI2` that is already a clone of this repository exists there, do not clone again: do "Updating
later" below, then continue with Step 4. If `XAI2` exists and is something else, ask the user for another location.

Call the absolute path of the new `XAI2` folder `KB`. Run every later command with `KB` as the working directory. If
your tool does not keep the working directory between commands, start each command with `cd "<KB>" && ` (PowerShell:
`cd "<KB>"; `).

**Step 3. Build the knowledge base**

```
PY -X utf8 -B kb/research/bootstrap.py
```

It prints six numbered steps (`1. published site` … `6. assistants`) and its last line is `done`; success means exit
code 0 and that last line. It downloads about 125 MB (the published data and a vector file) and builds
`kb/research/xai_kb.sqlite3` (about 220 MB): allow at least 10 minutes before timing out. Its step 5 saying
`model not installed` is expected; do not run `--model` now (see Step 6).

If it stops with `cannot read ... index.json`, or with a Python traceback that mentions `urlopen`, `URLError` or a
timeout, the command had no network access: if your tool runs commands in a sandbox, ask the user to allow network
access for this command and run it again; otherwise tell the user and stop. For any other error, report the last lines
of the output to the user and stop.

**Step 4. Check that queries work**

```
PY -X utf8 -B kb/research/xkb.py info
PY -X utf8 -B kb/research/xkb.py find -w R=read.07 -w behavior=hallucination --limit 2 --format md
```

The first prints JSON containing `"n_loops"` with a number in the thousands. The second exits with code 0 and prints
three header lines (`> 來源：`, `> 查詢：`, `> 符合：`) followed by two entries starting with `###`, each with a
`https://arxiv.org/abs/` link. If the Chinese text looks garbled but the exit code is 0 and both links are there, the
query works and only the terminal encoding is wrong: in Windows PowerShell run
`[Console]::OutputEncoding = [Text.Encoding]::UTF8` first (in cmd: `chcp 65001`). If a command exits with a non-zero
code, report the error text to the user and stop.

**Step 5. Connect the knowledge base to the assistant the user works with**

Ask the user which AI tools they use for research. Do every part that applies. The files and settings that
`install.py` writes start Python with the same interpreter that runs `install.py`, so always run it with the `PY`
from Step 1.

- *One research project (any tool).* Ask the user which folder holds their research project and whether you may add
  files to it. If they have no project folder yet, skip this part and tell them it can be done later. Never use the
  `XAI2` folder itself. Then run `PY -X utf8 -B kb/research/install.py project "<that folder>"`. It adds a marked block
  (about 13 KB, the usage guide) to `AGENTS.md`, `CLAUDE.md` and `GEMINI.md` there, creating a file that does not exist,
  and adds an `xai-kb` entry to `.mcp.json`; existing text is kept. To write fewer files add `--tools codex`
  (`AGENTS.md` only), `--tools claude` or `--tools gemini`, and `--no-mcp` to leave `.mcp.json` alone.
  `PY -X utf8 -B kb/research/install.py remove "<that folder>"` removes the block and the entry again. The guide
  contains the absolute path of `KB`: if the `XAI2` folder is moved, run `install.py project` again. A new session of
  the tool is needed before it reads the guide.
- *Claude Code, every folder.* Ask the user, then run `PY -X utf8 -B kb/research/install.py claude-user`. It writes
  `~/.claude/skills/xai-kb/SKILL.md` (the full usage guide as a skill).
- *Codex, Gemini CLI, Antigravity, or another tool with MCP support, every folder.* Run
  `PY -X utf8 -B kb/research/install.py mcp-config`. It prints a JSON block (Claude Code, Gemini CLI, Antigravity) and
  a TOML block (Codex), with labels in Chinese. Files: Gemini CLI `~/.gemini/settings.json`; Codex
  `~/.codex/config.toml`; for Antigravity or any other tool, find its MCP settings file in the tool's own
  documentation or ask the user. Show the block and the file path to the user. Only after they agree, add the single
  `xai-kb` entry inside the existing `mcpServers` object (JSON) or append the `[mcp_servers.xai_kb]` table (TOML); create
  the file only if it does not exist, and never replace other content. The tool must be restarted before the tools
  (`xkb_find`, `xkb_semantic`, ...) appear. This gives those tools the query tools and a short instruction only; the
  full usage guide is installed per project by `install.py project`, so also do the first part for each research
  project.

**Step 6. Semantic search (optional; ask the user)**

Field and text queries already work. Semantic search (finding work from a one- or two-sentence description) also needs
three Python packages and a 1.1 GB model. Ask the user. If they want it:

```
PY -m pip install --user numpy onnxruntime tokenizers
PY -X utf8 -B kb/research/bootstrap.py --model
PY -X utf8 -B kb/research/embed.py status
PY -X utf8 -B kb/research/xkb.py semantic "SAE feature steering to reduce hallucination 幻覺" --limit 3 --format md
```

- If pip refuses `--user` (inside a virtual environment), run the same command without `--user`. If pip reports
  `externally-managed-environment`, do not use `--break-system-packages`: stop and ask the user whether to create a
  virtual environment (`PY -m venv .venv`); if they agree, use that environment's Python as `PY` for this step and
  every later command, and repeat Step 5 so the installed commands point to it.
- The model download takes several minutes: allow at least 30 minutes before timing out. The model is stored in
  `kb/research/models/multilingual-e5-base` (`model.onnx`, `tokenizer.json`); if the user already has these files,
  copy them there instead of downloading.
- `embed.py status` checks the vector file only and must print `"up_to_date": true`. If it prints `false`, run
  `PY -X utf8 -B kb/research/embed.py build` (it embeds only the records that have no vector, usually seconds to
  minutes) and check again. If it prints `找不到向量檔`, the vector file was not downloaded: a full build takes about an
  hour of CPU time, so ask the user first.
- The `semantic` command is the real check: it must exit with code 0 and print ranked entries with
  `https://arxiv.org/abs/` links under two headings (loops, then candidates).

**Step 7. Tell the user it is ready, and how you will use it**

Run `PY -X utf8 -B kb/research/install.py show` and read all of its output. It is the usage guide with the real
commands and counts filled in (`kb/research/GUIDE.md` is its template and contains `{{...}}` placeholders). It is
written in Traditional Chinese. It says when to query during research and how to report results. The points that
matter most:

- Query on your own initiative when the user describes an idea, looks for an angle, designs a method, chooses
  benchmarks or baselines, writes related work, or names a paper in this area.
- Field values are English codes; run `xkb.py fields --search <word>` when you do not know a code. The summaries
  (P1–P3, E) are written in Traditional Chinese: read them and answer in the user's language.
- `find`, `candidates` and `components` list 10 results by default; when the output says more match than are listed,
  raise `--limit` before drawing a conclusion.
- State only what the knowledge base shows, with the paper title, arXiv id or loop id, link, and the data version
  (the `來源` line at the top of `--format md` output, or the `source` field in JSON).
- A count of 0 means no included record is coded that way. It never means nobody has done it. Do not draw novelty
  conclusions; report the closest records and how they differ.
- `semantic` always returns its nearest records even when nothing relevant exists, and its score is not a measure of
  relevance. Use it to find wording and codes, then count and confirm with `find`.
- Numbers in the summaries are annotators' summaries: check them against the paper before the user cites them.
- An idea that combines parts of several papers is your inference: label it as to be verified.

Then tell the user what was installed and where, what you did not change, and give two example requests they can try,
in their language.

**Updating later**

Nothing updates by itself on a clone; the data is refreshed weekly. When the user asks to update, from `KB` run
`git pull`, then `PY -X utf8 -B kb/research/bootstrap.py`. If `git pull` reports diverged or unrelated histories, run
`git fetch --depth 1 origin workspace` and then `git reset --hard origin/workspace` (the clone holds no user changes;
generated files are git-ignored). Afterwards run `install.py project` again for projects in use, and
`install.py claude-user` again if the Claude skill was installed, so that the counts in the installed guide stay
current. If semantic search is installed, run `PY -X utf8 -B kb/research/embed.py status` and, when it does not print
`"up_to_date": true`, `PY -X utf8 -B kb/research/embed.py build`. If any project has a profile
(`.xai-kb/profile.json`), run `PY -X utf8 -B kb/research/watch.py check --all --mark` to write its list of new
related records. If the user built the full-text search index (`ai_search/corpus.sqlite3` exists), run
`PY -X utf8 -B ai_search/search.py refresh` last: it re-indexes only the files that were added or changed and drops
the ones that were removed, so there is no need to run `build` again.

**If you cannot run commands** (a web chat assistant): do not attempt the steps above. Read https://nchu-orange-lab.github.io/XAI-search-website/kb/api/guide.md and
use the precomputed files it describes.

## Troubleshooting

| Symptom | What to do |
|---|---|
| `python` not found, or version below 3.11 | Use another command from Step 1; otherwise install Python 3.11+ |
| Garbled Chinese text in the terminal | See Step 4; keep `-X utf8` in every command |
| `找不到知識庫檔` | Run `bootstrap.py` (Step 3) |
| `找不到模型檔`, `語意搜尋需要 numpy` or `需要 numpy` | Semantic search is not installed (Step 6); other commands still work |
| `找不到向量檔` | Run `bootstrap.py` again; if its step 4 says the vector file is not available, see Step 6 |
| A query returns an error that lists close field values | Use one of the listed values and run it again |
| The assistant does not use the knowledge base | Do Step 5 for that tool and start a new session; or tell it "query the XAI knowledge base" |

The sections below describe the branch for maintainers; they are not part of the setup.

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

Exported from site build site_20261222_022302 on 2026-12-22.
