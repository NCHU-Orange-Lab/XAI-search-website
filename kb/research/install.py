"""Install the knowledge base instructions into a research project, or into a tool's user-level settings.

    python -X utf8 -B kb/research/install.py project <DIR> [--tools claude,codex,gemini] [--no-mcp]
    python -X utf8 -B kb/research/install.py remove <DIR>
    python -X utf8 -B kb/research/install.py claude-user          # global Claude skill: every Claude Code project
    python -X utf8 -B kb/research/install.py show                 # print the rendered guide
    python -X utf8 -B kb/research/install.py mcp-config           # print the MCP settings for each tool

`project` writes the guide between markers into AGENTS.md (Codex, Antigravity and other tools that read it),
CLAUDE.md (Claude Code) and GEMINI.md (Gemini CLI), keeping everything else in those files, and adds the MCP server
to .mcp.json (Claude Code). Running it again replaces the block with the current guide, so run it again after each
rebuild of the knowledge base (the block states the counts and the site build). Text outside the block is never
changed; `remove` restores the files. It never edits another tool's user-level configuration; `mcp-config` prints
what to add there.
"""
import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEGIN, END = "<!-- xai-kb:begin -->", "<!-- xai-kb:end -->"
FILES = {"codex": "AGENTS.md", "claude": "CLAUDE.md", "gemini": "GEMINI.md"}
def interpreter():
    """The command that starts the Python running this script: a short name when it resolves to it, else its full path."""
    import shutil
    for name in ("python", "python3"):
        found = shutil.which(name)
        try:
            if found and Path(found).resolve() == Path(sys.executable).resolve():
                return name
        except OSError:
            pass
    return Path(sys.executable).as_posix()


PY = interpreter()
_Q = f'"{PY}"' if " " in PY or "/" in PY else PY
XKB = f'{_Q} -X utf8 -B "{(HERE / "xkb.py").as_posix()}"'
WATCH = f'{_Q} -X utf8 -B "{(HERE / "watch.py").as_posix()}"'
MCP = {"command": PY, "args": ["-X", "utf8", "-B", (HERE / "xkb_mcp.py").as_posix()]}


def guide():
    db = sqlite3.connect((HERE / "xai_kb.sqlite3").resolve().as_uri() + "?mode=ro", uri=True)
    m = dict(db.execute("SELECT key, value FROM meta").fetchall())
    text = (HERE / "GUIDE.md").read_text(encoding="utf-8")
    for k, v in {"N_PAPERS": f"{int(m['n_papers']):,}", "N_LOOPS": f"{int(m['n_loops']):,}", "N_CANDIDATES": f"{int(m['n_candidates']):,}",
                 "SITE_BUILD": m["site_build"], "COMMIT": m["published_commit"][:8], "CODEBOOK": m["codebook_version"],
                 "SITE_URL": m["site_url"], "XKB": XKB, "WATCH": WATCH}.items():
        text = text.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{\w+\}\}", text)
    if left:
        sys.exit(f"GUIDE.md has unknown placeholders: {left}")
    return text.strip()


BLOCK = re.compile(r"^" + re.escape(BEGIN) + r"\r?\n.*?^" + re.escape(END) + r"(?=\r?$)", re.S | re.M)


class Stop(Exception):
    pass


def read(path):
    try:
        with open(path, encoding="utf-8", newline="") as f:      # newline="" keeps CRLF / LF exactly as they are
            return f.read()
    except UnicodeDecodeError:
        raise Stop(f"{path} is not UTF-8 text; nothing was changed")


def plan_block(path, remove=False):
    """Return (new text or None to delete the file, message) without writing. The user's own text is never altered."""
    old = read(path) if path.exists() else ""
    hits = list(BLOCK.finditer(old))
    stray = old.count(BEGIN) != len(hits) or old.count(END) != len(hits)
    if len(hits) > 1 or stray:
        raise Stop(f"{path} contains the markers {BEGIN} / {END} in a way that is not one complete block; "
                   "fix or delete those lines by hand. Nothing was changed.")
    nl = "\r\n" if "\r\n" in old else "\n"
    body = (BEGIN + "\n" + guide() + "\n" + END).replace("\n", nl)
    if remove:
        if not hits:
            return old, None
        before, after = old[:hits[0].start()], old[hits[0].end():]
        if after.startswith(nl):
            after = after[len(nl):]
        if before.endswith(nl * 2):                      # the blank line install put before the block
            before = before[:-len(nl)]
        new = before + after
        return (None, "file removed (it held only the block)") if not new.strip() else (new, "block removed")
    if hits:
        return old[:hits[0].start()] + body + old[hits[0].end():], "updated"
    if not old:
        return body + nl, "created"
    sep = "" if old.endswith(nl * 2) else (nl if old.endswith(nl) else nl * 2)
    return old + sep + body + nl, "added to"


def plan_mcp(path, remove=False, force=False):
    if not path.exists():
        return (None, None) if remove else (json.dumps({"mcpServers": {"xai-kb": MCP}}, ensure_ascii=False, indent=2) + "\n", "created")
    try:
        text = path.read_text(encoding="utf-8-sig")
        cfg = json.loads(text)
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise Stop(f"{path} is not valid JSON ({e}); fix it or use --no-mcp. Nothing was changed.")
    if not isinstance(cfg, dict) or not isinstance(cfg.get("mcpServers", {}), dict):
        raise Stop(f"{path}: expected an object with an object 'mcpServers'; fix it or use --no-mcp. Nothing was changed.")
    servers = cfg.get("mcpServers", {})
    if remove:
        if "xai-kb" not in servers:
            return text, None
        if servers["xai-kb"] != MCP and not force:
            return text, "left as it is: the xai-kb entry was edited by hand (use --force to remove it)"
        del servers["xai-kb"]
        if not servers:
            del cfg["mcpServers"]
        if not cfg:
            return None, "file removed (it held only the xai-kb entry)"
        return json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", "xai-kb entry removed"
    if servers.get("xai-kb") == MCP:
        return text, "already set"
    if "xai-kb" in servers and not force:
        return text, "left as it is: an xai-kb entry with other settings exists (use --force to replace it)"
    cfg.setdefault("mcpServers", {})["xai-kb"] = MCP
    return json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", "xai-kb entry added"


def apply(changes):
    for path, (new, msg) in changes:
        if msg is None:
            continue
        if new is None:
            path.unlink()
        elif not msg.startswith(("left as it is", "already")):
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(new)
        print(f"{path.name}: {msg}")


def main():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("project")
    p.add_argument("dir")
    p.add_argument("--tools", default="claude,codex,gemini")
    p.add_argument("--no-mcp", action="store_true")
    p.add_argument("--force", action="store_true", help="replace an xai-kb entry in .mcp.json that has other settings")
    p = sub.add_parser("remove")
    p.add_argument("dir")
    p.add_argument("--force", action="store_true", help="also remove an xai-kb entry in .mcp.json that was edited by hand")
    sub.add_parser("claude-user")
    sub.add_parser("show")
    sub.add_parser("mcp-config")
    a = ap.parse_args()
    if a.cmd == "show":
        print(guide())
    elif a.cmd in ("project", "remove"):
        d = Path(a.dir).resolve()
        if not d.is_dir():
            sys.exit(f"{d} is not a folder")
        try:
            if a.cmd == "project":
                tools = list(dict.fromkeys(t.strip().lower() for t in a.tools.split(",") if t.strip()))
                bad = [t for t in tools if t not in FILES]
                if bad or not tools:
                    sys.exit(f"--tools: choose one or more of {sorted(FILES)}" + (f"; unknown: {bad}" if bad else ""))
                changes = [(d / FILES[t], plan_block(d / FILES[t])) for t in tools]      # plan everything first, then write
                if "claude" in tools and not a.no_mcp:
                    changes.append((d / ".mcp.json", plan_mcp(d / ".mcp.json", force=a.force)))
            else:
                changes = [(d / f, plan_block(d / f, remove=True)) for f in FILES.values()]
                changes.append((d / ".mcp.json", plan_mcp(d / ".mcp.json", remove=True, force=a.force)))
                if all(m is None for _, (_, m) in changes):
                    print("nothing to remove")
        except Stop as e:
            sys.exit(str(e))
        apply(changes)
    elif a.cmd == "claude-user":
        d = Path.home() / ".claude" / "skills" / "xai-kb"
        d.mkdir(parents=True, exist_ok=True)
        head = ("---\nname: xai-kb\ndescription: 查詢 XAI survey 知識庫（interpretability readout 經 controller 驅動 intervention 的 2024–2026 論文）。"
                "使用者討論研究想法、找相近做法或研究切入點、設計 steering／probe／SAE／unlearning 等讀數驅動的介入方法、選 benchmark、"
                "寫 related work，或提到這個領域的某篇論文時使用。\n---\n")
        (d / "SKILL.md").write_text(head + guide() + "\n", encoding="utf-8", newline="\n")
        print(f"{d / 'SKILL.md'}: written")
    elif a.cmd == "mcp-config":
        args = ", ".join(json.dumps(x) for x in MCP["args"])
        print("JSON block / JSON 設定：Claude Code（專案的 .mcp.json）、Gemini CLI（~/.gemini/settings.json）、Antigravity（其 mcp_config.json，"
              "位置見該工具的設定說明）。把 \"xai-kb\" 這一項併入檔案中既有的 \"mcpServers\"；檔案不存在時才整段新建，不要覆蓋既有內容。\n")
        print(json.dumps({"mcpServers": {"xai-kb": MCP}}, ensure_ascii=False, indent=2))
        print("\nTOML block / TOML 設定：Codex（~/.codex/config.toml），加在檔案結尾：\n")
        print(f'[mcp_servers.xai_kb]\ncommand = {json.dumps(PY)}\nargs = [{args}]')
        print("\n沒有接 MCP 也能用：照說明以命令列呼叫 xkb.py 即可。")


if __name__ == "__main__":
    main()
