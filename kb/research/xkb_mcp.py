"""MCP server (stdio) exposing the xkb query tool. Standard library only.

    python -X utf8 -B kb/research/xkb_mcp.py

Speaks JSON-RPC 2.0, one message per line on stdin/stdout (the MCP stdio transport). Each tool maps to one xkb
sub-command; the arguments are the same as the command-line options. Read-only: it only reads xai_kb.sqlite3.
"""
import io
import json
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import xkb  # noqa: E402

S = {"type": "string"}
I = {"type": "integer"}
B = {"type": "boolean"}
LS = {"type": "array", "items": {"type": "string"}}
WHERE = {**LS, "description": "欄位條件，每項一個 'FIELD=VALUE'；'FIELD=A|B' 為任一，'FIELD!=A' 為排除；'R=read.07' 同時比對 R1 與 R1b。值可寫代碼、名稱或唯一的片段。全部條件都要符合。"}
TEXT = {**LS, "description": "文字條件；每項以空白分開的每個詞都要出現（不分大小寫的子字串，詞內 A|B 為任一）。題名與 loop 名稱是英文，P1–P3 與 E 是繁體中文。"}
FMT = {"type": "string", "enum": ["md", "json"], "description": "輸出格式，預設 md"}

# name -> (sub-command, description, properties, required, positional argument names)
TOOLS = {
    "xkb_info": ("info", "知識庫的版本、來源建置與筆數。", {}, [], []),
    "xkb_fields": ("fields", "列出標註欄位；給 field 則列出該欄位全部的值、筆數（full=true 附定義）；給 search 則在欄位名、值、名稱與定義中找一個詞（不知道代碼時先用這個）。",
                   {"field": {**S, "description": "欄位名，例如 R1、U2、G1"}, "search": {**S, "description": "要找的詞，例如 probe、steering"},
                    "full": {**B, "description": "附上代碼的完整定義"}}, [], ["field"]),
    "xkb_find": ("find", "依欄位與文字篩選正式收錄的 loop（論文中的一個「讀數→controller→介入」設定）。回傳筆數與清單。by=paper 時一篇論文一列，適合列 related work。"
                         "benchmark、指標與數字在 E、P3 的文字裡，用 show=['E','P3'] 取得。",
                 {"where": WHERE, "text": TEXT, "phrase": {**LS, "description": "須原樣出現的整段文字"}, "year": {**S, "description": "2025 或 2024..2026"},
                  "min_cit": {**I, "description": "引用數下限"}, "by": {"type": "string", "enum": ["loop", "paper"]},
                  "sort": {"type": "string", "enum": ["cit", "year", "id"]}, "show": {**LS, "description": "額外輸出的欄位或文字，例如 E、P3、V2、U3"},
                  "clip": {**I, "description": "文字欄位超過這麼多字時截短，例如 400"},
                  "limit": {**I, "description": "預設 10；結果的「符合 N，列出 M」若 M<N 請加大"}, "offset": I,
                  "full": {**B, "description": "輸出全部欄位與 P1–P3、E"}}, [], []),
    "xkb_cross": ("cross", "兩個欄位的交叉統計（各種組合的 loop 數）。empty=true 只列出稀少的組合，並標出整個知識庫都是 0 的組合（多半是分類標準不允許，不是研究缺口）。",
                  {"field_a": S, "field_b": S, "where": WHERE, "text": TEXT, "phrase": {**LS, "description": "須原樣出現的整段文字"},
                   "year": S, "min_cit": I, "empty": B,
                   "max": {**I, "description": "empty 時，loop 數不超過此值才列出（預設 0）"},
                   "min_margin": {**I, "description": "empty 時，兩個值各自至少要有這麼多 loop（預設 30）"},
                   "all_values": B, "limit": I}, ["field_a", "field_b"], ["field_a", "field_b"]),
    "xkb_similar": ("similar", "找標註欄位最接近的 loop，並列出相同與不同的欄位。給 loop（既有 loop ID）或給 where（用欄位描述一個研究設計）。分數只代表欄位重合，不代表方法相近。",
                    {"loop": {**S, "description": "既有的 loop ID"}, "where": {**LS, "description": "以 'FIELD=VALUE' 描述目標設計；單值欄位寫 A|B 表示任一皆可"},
                     "restrict": {**LS, "description": "限制比較池，語法同 find 的 where"}, "text": TEXT, "year": S, "min_cit": I,
                     "same_paper": B, "limit": I}, [], []),
    "xkb_semantic": ("semantic", "用一兩句自然語言（中文或英文）描述一個研究想法或做法，找語意最接近的正式 loop 與候選論文。不必知道欄位代碼。"
                                 "回傳依相似度排序的清單；分數只供排序，即使沒有真正相關的紀錄也會回傳最接近的幾筆，須讀內容判斷。可加 where 限制 loop 的範圍。",
                     {"query": {**S, "description": "一兩句話描述要找的研究"}, "in": {"type": "string", "enum": ["loops", "candidates", "all"], "description": "預設 all"},
                      "where": WHERE, "year": S, "min_cit": I, "by": {"type": "string", "enum": ["loop", "paper"], "description": "預設 paper：每篇只列最相近的一個 loop"},
                      "decision": {**S, "description": "候選清單的判定：candidate（預設）、excluded、reference、withdrawn、any"},
                      "clip": {**I, "description": "文字欄位截短長度，預設 300"}, "limit": {**I, "description": "預設 8"}, "offset": I}, ["query"], ["query"]),
    "xkb_paper": ("paper", "一篇論文的卡片：現行狀態（formal 正式收錄／candidate-list:<判定>）、全部 loop 的欄位與摘要、候選紀錄、歷史排除紀錄。",
                  {"id": {**S, "description": "arXiv ID、loop ID、網址、DOI，或題名的一部分"}, "full": B,
                   "brief": {**B, "description": "每個 loop 只列主要欄位與 P1–P3（輸出較短）"}}, ["id"], ["id"]),
    "xkb_components": ("components", "從候選清單（未構成完整 loop 的論文）找可重用元件，以及要構成完整 loop 還缺哪些連結（R、pi、U、M、E、scope、source）。"
                                     "元件欄位是繁體中文；英文關鍵詞請用 paper_text。",
                       {"input": LS, "output": LS, "model": LS, "timing": LS, "text": {**LS, "description": "比對元件的全部文字"},
                        "paper_text": {**LS, "description": "比對論文題名、中英文摘要、可重用元件、缺口與研究目的"},
                        "missing": {**S, "description": "元件欠缺的連結代號，逗號分隔（只比對以代號記錄的元件）"}, "only_missing": B,
                        "paper_missing": {**S, "description": "整篇論文欠缺的連結代號，逗號分隔（每篇都有代號，涵蓋較完整）"},
                        "decision": {**S, "description": "candidate（預設）、excluded、reference、withdrawn、any"}, "limit": I, "offset": I}, [], []),
    "xkb_candidates": ("candidates", "查候選清單的論文：可重用元件摘要、缺口、提供的元件角色與尚缺的連結。",
                       {"text": TEXT, "phrase": {**LS, "description": "須原樣出現的整段文字"},
                        "missing": {**S, "description": "整篇尚缺的連結代號，逗號分隔：R,pi,U,M,E,scope,source"},
                        "role": {**S, "description": "論文提供的元件角色，逗號分隔：R,pi,U,M,E,V"},
                        "target": {**S, "description": "與正式分類對照時用到的代碼，例如 read.10"},
                        "decision": S, "limit": I, "offset": I, "full": B}, [], []),
}
INSTRUCTIONS = ("XAI survey 知識庫（2024–2026，interpretability readout 經 controller 驅動 intervention 的論文）。"
                "使用者討論研究想法、找相近做法、找研究切入點、選 benchmark、寫 related work 或提到某篇論文時，主動查詢。"
                "用自然語言描述想法找相近研究時用 xkb_semantic；不知道欄位代碼時先呼叫 xkb_fields（search）。回報時附論文 ID、連結與資料版本；0 筆不等於沒人做過；"
                "不下新穎性結論；跨篇組合的構想標為待驗證；數字引用前回原文核對。")


MAX_CHARS = 60000
SUPPORTED = ("2025-06-18", "2025-03-26", "2024-11-05")


def coerce(key, value, spec):
    """Accept the loose typing clients send ("true", 2.0, "10"); raise ValueError naming the parameter otherwise."""
    kind = spec.get("type")
    if kind == "boolean":
        if isinstance(value, bool):
            return value
        if isinstance(value, str) and value.lower() in ("true", "false"):
            return value.lower() == "true"
        raise ValueError(f"參數 {key} 應為 true 或 false")
    if kind == "integer":
        if isinstance(value, bool):
            raise ValueError(f"參數 {key} 應為整數")
        if isinstance(value, int):
            return value
        if isinstance(value, float) and value.is_integer():
            return int(value)
        if isinstance(value, str) and value.strip().lstrip("-").isdigit():
            return int(value.strip())
        raise ValueError(f"參數 {key} 應為整數")
    if kind == "array":
        value = value if isinstance(value, list) else [value]
        if not all(isinstance(x, (str, int, float)) and not isinstance(x, bool) for x in value):
            raise ValueError(f"參數 {key} 應為字串陣列")
        return [str(x) for x in value]
    if isinstance(value, (dict, list, bool)):
        raise ValueError(f"參數 {key} 應為字串")
    return str(value)


def to_argv(name, args):
    cmd, _, props, required, positional = TOOLS[name]
    if not isinstance(args, dict):
        raise ValueError("arguments 應為物件")
    for r in required:
        if args.get(r) in (None, ""):
            raise ValueError(f"缺少必要參數 {r}")
    unknown = [k for k in args if k not in props and k != "format"]
    if unknown:
        raise ValueError(f"不認得的參數 {unknown}；可用參數：{sorted(props)}")
    fmt = args.get("format") or "md"
    if fmt not in ("md", "json"):
        raise ValueError("參數 format 應為 md 或 json")
    options, tail = [], []
    for k, raw in args.items():
        if k == "format" or raw is None or raw == "" or raw == []:
            continue
        v = coerce(k, raw, props[k])
        flag = "--" + k.replace("_", "-")
        if k in positional:
            continue
        if v is False:
            continue
        if v is True:
            options.append(flag)
        elif k == "show":
            options.append(f"{flag}={','.join(v)}")
        elif isinstance(v, list):
            options += [f"{flag}={x}" for x in v]       # the '=' form keeps values that start with '-' from being read as options
        else:
            options.append(f"{flag}={v}")
    for p in positional:
        if args.get(p) not in (None, ""):
            tail.append(coerce(p, args[p], props[p]))
    return [cmd, *options, f"--format={fmt}", *(["--", *tail] if tail else [])]


def call(name, args):
    if not isinstance(name, str) or name not in TOOLS:
        return True, f"沒有工具 {name}；可用：{sorted(TOOLS)}"
    try:
        argv = to_argv(name, args if args is not None else {})
    except ValueError as e:
        return True, str(e)
    buf, err = io.StringIO(), io.StringIO()
    try:
        with redirect_stdout(buf), redirect_stderr(err):
            code = xkb.main(argv)
    except SystemExit:           # argparse rejected the arguments
        msg = err.getvalue().strip().splitlines()
        return True, "參數錯誤：" + (msg[-1] if msg else "請對照工具的參數說明")
    except Exception as e:       # never let one bad call end the server
        return True, f"查詢失敗：{type(e).__name__}: {e}"
    text = buf.getvalue()
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS] + f"\n\n> 註：輸出共 {len(text)} 字，已在 {MAX_CHARS} 字處截斷。請減少 limit、加條件，或用 offset 分批取得。"
    return code not in (0, 3), text      # 3 = a valid query for something the knowledge base does not hold


class Invalid(Exception):
    pass


def handle(msg):
    mid, method, params = msg.get("id"), msg.get("method"), msg.get("params")
    params = params if isinstance(params, dict) else {}
    if method == "initialize":
        asked = params.get("protocolVersion")
        return {"protocolVersion": asked if asked in SUPPORTED else SUPPORTED[0], "capabilities": {"tools": {}},
                "serverInfo": {"name": "xai-kb", "version": "1.1.0"}, "instructions": INSTRUCTIONS}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [{"name": n, "description": d, "inputSchema": {"type": "object", "properties": {**p, "format": FMT}, "required": r},
                           "annotations": {"readOnlyHint": True}} for n, (_, d, p, r, _) in TOOLS.items()]}
    if method == "tools/call":
        if not isinstance(params.get("name"), str) or not isinstance(params.get("arguments", {}), (dict, type(None))):
            raise Invalid("tools/call needs a string name and an object arguments")
        err, text = call(params["name"], params.get("arguments"))
        return {"content": [{"type": "text", "text": text}], "isError": err}
    raise LookupError(str(method))


def reply(msg):
    """Return the response object for one decoded message, or None when no response is due."""
    if not isinstance(msg, dict):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}
    if "method" not in msg:                     # a response to something we never asked: ignore
        return None
    mid = msg.get("id")
    notification = "id" not in msg
    try:
        with redirect_stdout(sys.stderr):       # stray prints must not corrupt the protocol stream
            result = handle(msg)
        return None if notification else {"jsonrpc": "2.0", "id": mid, "result": result}
    except LookupError as e:
        return None if notification else {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {e}"}}
    except Invalid as e:
        return None if notification else {"jsonrpc": "2.0", "id": mid, "error": {"code": -32602, "message": str(e)}}
    except Exception as e:
        return None if notification else {"jsonrpc": "2.0", "id": mid, "error": {"code": -32603, "message": f"{type(e).__name__}: {e}"}}


def main():
    stdin = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8", errors="replace")
    out = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="backslashreplace", newline="\n")
    for line in stdin:
        line = line.strip().lstrip("\ufeff")
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        else:
            resp = reply(msg)
        if resp is None:
            continue
        try:
            out.write(json.dumps(resp, ensure_ascii=True) + "\n")
            out.flush()
        except Exception as e:                  # one bad response must not end the loop
            print(f"xkb_mcp: could not write a response: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
