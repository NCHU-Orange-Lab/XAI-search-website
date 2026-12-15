"""xkb: query the XAI survey research knowledge base (xai_kb.sqlite3, built by build_kb.py).

Standard library only. The database is looked up in this order: --db, the XAI_KB_DB environment variable,
xai_kb.sqlite3 next to this file.

    python -X utf8 xkb.py info
    python -X utf8 xkb.py fields                     # all fields; `fields R1 --full` = values, counts, definitions
    python -X utf8 xkb.py fields --search probe      # find the field / value for a term
    python -X utf8 xkb.py find -w R=read.07 -w U1=inference -w G1=safety -t refusal --limit 10
    python -X utf8 xkb.py find -w closed=True -w U1=training -w rank=A* --by paper
    python -X utf8 xkb.py cross R1 U2 -w G1=safety --empty
    python -X utf8 xkb.py similar --loop x2603.12598
    python -X utf8 xkb.py similar -w R1=read.07 -w "U2=clamp / overwrite" -w G1=safety
    python -X utf8 xkb.py semantic "用 SAE 特徵在生成時抑制 VLM 的 hallucination" -w U1=inference
    python -X utf8 xkb.py paper 2603.12598
    python -X utf8 xkb.py components --paper-text steering --paper-missing pi
    python -X utf8 xkb.py candidates -t "sparse autoencoder" --missing pi

Vocabulary: R = readout (R matches R1 or R1b), pi = controller, U = intervention, M = model state.
Closed loop = closed=True (the same as pi3=L2). Field values are English codes; P1-P3, E and the candidate
component texts are written in Traditional Chinese, paper titles and loop names in English.
Output is JSON (default) or Markdown (--format md). Every answer names the site build and commit it was read from.
Counts are facts about this knowledge base only: 0 means no included loop is coded that way, not that no such
work exists, and some combinations are ruled out by the codebook itself.
"""
import argparse
import difflib
import json
import os
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
SCHEMA_VERSION = "2"

BRIEF = ["R1", "pi1", "pi3", "U1", "U2", "M2", "G1", "modality", "V1"]
LOOP_TEXT = ["P1", "P2", "P3", "E", "E_locator", "boundary", "notes", "source_version", "uncertain"]
SIM_WEIGHTS = {"R1": 3, "U2": 3, "M2": 2, "pi1": 2, "U1": 2, "G1": 2, "mech": 2, "M1": 1, "M3": 1, "R1b": 1, "R2": 1,
               "pi2": 1, "pi3": 1, "U4": 1, "modality": 1, "behavior": 1}
MISSING_CODES = ["R", "pi", "U", "M", "E", "scope", "source"]
ROLE_CODES = ["R", "pi", "U", "M", "E", "V"]
# Hints only (shown in error messages and `fields --search`); never applied silently.
HINTS = {"sae": "R1=read.07", "sparse autoencoder": "R1=read.07", "transcoder": "R1=read.07", "linear probe": "R1=read.05",
         "logistic probe": "R1=read.05", "probe": "R=read.05|read.06（linear／nonlinear probe 都查）", "mlp probe": "R1=read.06",
         "steering vector": "R1=read.04", "diff-of-means": "R1=read.04", "difference in means": "R1=read.04", "caa": "R1=read.04",
         "activation patching": "R1=read.08", "causal tracing": "R1=read.08", "logit lens": "R1=read.09", "attention": "R1=read.10",
         "attribution": "R1=read.01 / read.02 / read.03", "readout": "R1", "controller": "pi1", "intervention": "U2",
         "operator": "U2", "goal": "G1", "closed loop": "closed=True", "closed-loop": "closed=True", "open loop": "closed=False",
         "steering": "U2=add / subtract vector", "jailbreak": "behavior=harmful content / jailbreak", "venue": "rank / venue_kind",
         "deception": "behavior=truthfulness / honesty", "lie": "behavior=truthfulness / honesty", "lying": "behavior=truthfulness / honesty",
         "honesty": "behavior=truthfulness / honesty", "refusal": "behavior=harmful content / jailbreak（另用 -t refusal）",
         "unlearning": "G1=privacy / unlearning", "pruning": "U2=delete / prune", "defense": "G1=safety（含攻擊與分析，須看 U3、F1）"}
ZERO_NOTE = ("0 代表本知識庫沒有收錄這樣標註的 loop，不代表沒有這類研究；部分組合依分類標準（handoff/design_v6_2026-11-23.md）"
             "本來就不會出現。下結論前請放寬條件、改用 R（同時比對 R1 與 R1b），並以 `find -t` 與 `candidates -t` 用文字再查一次。")
STATUS_NOTE = ("現行狀態只有一項（current）：有正式收錄的 loop 為 formal；否則以候選清單的 decision 為準"
               "（candidate 已核候選、excluded 查核後排除、reference 背景參考、withdrawn 撤稿紀錄）。")
HISTORY_NOTE = ("history_list_status、history_category 與「歷史排除紀錄」是回補審查前的篩選紀錄，不是現行判定："
                "screen20／screen24＝第 20／24 輪初篩未保留、uncertain＝第 24 輪初篩狀態待核對、withdrawn＝搜尋階段標為撤稿、"
                "recorded＝初篩後有排除紀錄、excluded＝舊排除名單、weekly＝每週檢索新增。與 decision 不同時以 decision 為準。")
ROLES_NOTE = ("roles 是這篇論文提供的元件或資源的角色：R=解釋讀數、pi=控制決策、U=介入操作、M=模型與作用位置、E=實驗資料與比較、V=驗證方法。"
              "missing 是要構成合格 loop 尚缺的連結，代號為 R、pi、U、M、E、scope、source（scope 與 source 在 kb/rules 沒有條文定義，"
              "個別論文缺什麼以 gap 與 reason 的文字為準）。兩者分開記錄，同一代號可同時出現在 roles 與 missing，"
              "例如論文有內部讀數的診斷元件（roles 含 R），但該讀數未驅動介入（missing 含 R）。")


class UserError(Exception):
    pass


class NotFound(UserError):
    """The query was valid; the knowledge base simply has no such record (exit code 3)."""


# ---------------------------------------------------------------- helpers
def connect(path):
    p = Path(path) if path else Path(os.environ.get("XAI_KB_DB") or HERE / "xai_kb.sqlite3")
    if not p.is_file():
        raise UserError(f"找不到知識庫檔 {p}；請先執行同資料夾的 bootstrap.py（主機上為 build_kb.py），或用 --db 指定，或設定環境變數 XAI_KB_DB。")
    try:
        db = sqlite3.connect(p.resolve().as_uri() + "?mode=ro", uri=True)
        db.row_factory = sqlite3.Row
        ver = db.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()
    except sqlite3.Error as e:
        raise UserError(f"知識庫檔 {p} 無法讀取：{e}；請重新執行 build_kb.py。")
    if not ver or ver[0] != SCHEMA_VERSION:
        raise UserError(f"知識庫檔 {p} 的版本（{ver[0] if ver else '無'}）與查詢工具（{SCHEMA_VERSION}）不符；請重新執行 build_kb.py。")
    db.create_function("pylower", 1, lambda s: (s or "").lower())
    return db


def source(db):
    m = dict(db.execute("SELECT key, value FROM meta").fetchall())
    return {"site_build": m.get("site_build"), "published_commit": m.get("published_commit"), "site_url": m.get("site_url"),
            "codebook_version": m.get("codebook_version")}


def like_param(t):
    return "%" + t.lower().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def text_conds(column, values, phrases=None):
    """AND of whitespace-separated words (A|B inside a word = OR) plus exact phrases, as (sql list, params)."""
    sql, par = [], []
    for t in values or []:
        for w in t.split():
            alts = [x for x in w.split("|") if x]
            if not alts:
                raise UserError("文字條件的詞不可為空，也不可只有 |。")
            sql.append("(" + " OR ".join([f"{column} LIKE ? ESCAPE '\\'"] * len(alts)) + ")")
            par += [like_param(x) for x in alts]
    for ph in phrases or []:
        if not ph.strip():
            raise UserError("--phrase 不可為空。")
        sql.append(f"{column} LIKE ? ESCAPE '\\'")
        par.append(like_param(ph))
    return sql, par


def clip(text, n):
    if not n or n < 0 or not isinstance(text, str) or len(text) <= n:
        return text
    return text[:n] + f"…（已截短，全文 {len(text)} 字；用 paper <ID> 或去掉 --clip 看全文）"


def kinds(db):
    return dict(db.execute("SELECT field, kind FROM fields").fetchall())


def field_values(db, field):
    f = "R1" if field == "R" else field
    obs = [r[0] for r in db.execute("SELECT DISTINCT value FROM loop_facets WHERE field=?", (f,))]
    voc = [r[0] for r in db.execute("SELECT value FROM vocab WHERE field=?", (f,))]
    return list(dict.fromkeys(obs + voc))


def resolve_field(db, name):
    n0 = name.strip().replace("π", "pi")
    if n0.lower() in ("r", "readout"):
        return "R"
    names = [r[0] for r in db.execute("SELECT field FROM fields")]
    for n in names:
        if n.lower() == n0.lower():
            return n
    close = difflib.get_close_matches(n0, names, n=5, cutoff=0.4)
    hint = HINTS.get(n0.lower())
    raise UserError(f"沒有欄位 {name!r}。" + (f"可能是：{hint}。" if hint else "") + f"相近的欄位：{close or names}。用 `fields` 列出全部欄位，"
                    "或 `fields --search <詞>` 找欄位與值。")


def resolve_value(db, field, value, notes):
    vals = field_values(db, field)
    low = {v.lower(): v for v in vals}
    v = value.strip()
    if v.lower() in low:
        return low[v.lower()]
    lf = "R1" if field == "R" else field
    row = db.execute("SELECT code FROM labels WHERE field=? AND lower(name)=?", (lf, v.lower())).fetchone()
    if row and row[0] in vals:
        return row[0]
    sub = [x for x in vals if v.lower() in x.lower()]
    if len(sub) == 1:
        notes.append(f"{field}={value} 解讀為 {field}={sub[0]}（唯一包含這段文字的值）。")
        return sub[0]
    close = sub[:8] or difflib.get_close_matches(v, vals, n=6, cutoff=0.5)
    words = [w for w in re.split(r"\s+", v.lower()) if w]
    by_def = [f"{r[0]} ({r[1]})" for r in db.execute("SELECT code, name, description FROM labels WHERE field=?", (lf,))
              if r[0] in vals and all(re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", (r[1] + " " + (r[2] or "")).lower()) for w in words)][:6]
    hint = f"可能是：{HINTS[v.lower()]}。" if v.lower() in HINTS else ""
    hint += f"相近的值：{close}。" if close else ""
    hint += f"名稱或定義中提到 {value!r} 的代碼：{by_def}。" if by_def else ""
    raise UserError(f"欄位 {field} 沒有值 {value!r}。{hint}用 `fields {lf}` 列出全部值，或 `fields --search <詞>` 跨欄位找。")


def parse_where(db, items, notes):
    out = []
    for it in items or []:
        m = re.match(r"^\s*([^=!]+?)\s*(!=|=)\s*(.+)$", it)
        if not m:
            raise UserError(f"條件 {it!r} 的格式應為 FIELD=VALUE、FIELD=A|B 或 FIELD!=VALUE。")
        f = resolve_field(db, m.group(1))
        try:
            vals = [resolve_value(db, f, v, notes) for v in m.group(3).split("|") if v.strip()]
        except UserError as e:
            raise UserError(str(e) + ("同一欄位的多個值用 | 分隔（任一皆可），例如 pi3=L1|L2。" if "," in m.group(3) else ""))
        if not vals:
            raise UserError(f"條件 {it!r} 沒有給值。")
        out.append((f, m.group(2) == "!=", vals))
    return out


def facet_cond(f, neg, vals):
    q = ",".join("?" * len(vals))
    fs = ("R1", "R1b") if f == "R" else (f,)
    return (f"l.loop_id {'NOT IN' if neg else 'IN'} (SELECT loop_id FROM loop_facets WHERE field IN ({','.join('?' * len(fs))}) AND value IN ({q}))",
            list(fs) + vals)


def loop_filter(db, a, where_attr="where"):
    """Return (conds, desc, notes, where); conds is a list of (label, sql, params, kind) selecting loops l joined with papers p."""
    notes, conds = [], []
    where = parse_where(db, getattr(a, where_attr, None), notes)
    for f, neg, vals in where:
        sql, par = facet_cond(f, neg, vals)
        conds.append((f"{f}{'!=' if neg else '='}{'|'.join(vals)}", sql, par, "where"))
    terms = []
    for t in getattr(a, "text", None) or []:
        terms += [w for w in t.split() if w]
    terms += [("\0" + p) for p in (getattr(a, "phrase", None) or [])]
    for t in terms:
        alts = [t[1:]] if t.startswith("\0") else [x for x in t.split("|") if x]
        if not alts or not all(x.strip() for x in alts):
            raise UserError("-t／--phrase 的詞不可為空，也不可只有 |。")
        conds.append((f"text~{'|'.join(alts)}", "(" + " OR ".join(["l.search_text LIKE ? ESCAPE '\\'"] * len(alts)) + ")", [like_param(x) for x in alts], "text"))
    yr = getattr(a, "year", None)
    if yr:
        m = re.fullmatch(r"(\d{4})(?:\.\.(\d{4}))?", yr)
        if not m:
            raise UserError("--year 的格式為 2025 或 2024..2026。")
        y1, y2 = int(m.group(1)), int(m.group(2) or m.group(1))
        if y1 > y2:
            raise UserError("--year 的起始年不可大於結束年。")
        conds.append((f"--year={yr}", "l.year BETWEEN ? AND ?", [y1, y2], "year"))
    if getattr(a, "min_cit", None) is not None:
        conds.append((f"--min-cit={a.min_cit}", "p.citations >= ?", [a.min_cit], "min_cit"))
    desc = {"where": [c[0] for c in conds if c[3] == "where"],
            "text": [c[0][5:] for c in conds if c[3] == "text"], "year": yr, "min_cit": getattr(a, "min_cit", None)}
    return conds, desc, notes, where


def sql_of(conds):
    return (" AND ".join(c[1] for c in conds) or "1=1"), [p for c in conds for p in c[2]]


BASE = "FROM loops l JOIN papers p ON p.paper_id = l.paper_id"


def count_loops(db, conds):
    w, par = sql_of(conds)
    r = db.execute(f"SELECT count(*), count(DISTINCT l.paper_id) {BASE} WHERE {w}", par).fetchone()
    return r[0], r[1]


def facets_of(db, loop_ids, fields=None):
    out = defaultdict(lambda: defaultdict(list))
    ids = list(loop_ids)
    for i in range(0, len(ids), 400):
        chunk = ids[i:i + 400]
        q = f"SELECT loop_id, field, value FROM loop_facets WHERE loop_id IN ({','.join('?' * len(chunk))})"
        par = list(chunk)
        if fields:
            q += f" AND field IN ({','.join('?' * len(fields))})"
            par += list(fields)
        for lid, f, v in db.execute(q, par):
            out[lid][f].append(v)
    return out


def labelled(db):
    lab = defaultdict(dict)
    for f, c, n in db.execute("SELECT field, code, name FROM labels"):
        lab[f][c] = n
    return lab


def named(lab, field, v):
    return f"{v} ({lab[field][v]})" if v in lab.get(field, {}) else v


def show(lab, kind, field, vals):
    vals = [named(lab, field, v) for v in sorted(vals)]
    return vals if kind.get(field) == "multi" else (vals[0] if vals else "(empty)")


def loop_brief(db, rows, facet_fields=BRIEF, text_fields=("P2",), full=False, details=(), clip_n=0):
    lab, kind = labelled(db), kinds(db)
    fc = facets_of(db, [r["loop_id"] for r in rows], None if full else list(facet_fields) + ["R1b"])
    out = []
    for r in rows:
        f = fc[r["loop_id"]]
        if not full and f.get("R1b") == ["none"] and "R1b" not in facet_fields:
            f.pop("R1b", None)
        d = {"loop_id": r["loop_id"], "paper_id": r["paper_id"], "name": r["name"], "title": r["title"], "year": r["year"],
             "venue": r["venue"], "rank": r["rank"], "citations": r["citations"], "link": r["link"],
             "facets": {k: show(lab, kind, k, v) for k, v in sorted(f.items()) if v != ["(empty)"]}}
        for k in (LOOP_TEXT if full else text_fields):
            v = r[k]
            d[k] = json.loads(v or "[]") if k == "uncertain" else clip(v, clip_n)
        if details:
            raw = json.loads(r["row_json"])
            d["details"] = {k: clip(raw[k] if isinstance(raw.get(k), str) else json.dumps(raw.get(k), ensure_ascii=False), clip_n)
                            for k in details if raw.get(k) not in (None, "", [], {})}
        out.append(d)
    return out


LOOP_SELECT = f"SELECT l.*, p.venue, p.rank, p.citations {BASE} "


def check_page(a):
    if getattr(a, "limit", 1) < 1 or getattr(a, "offset", 0) < 0:
        raise UserError("--limit 必須至少為 1，--offset 不可為負數。")


def codes(arg, allowed, what):
    """Validate a comma list of block codes (R, pi, ...) case-insensitively."""
    out = []
    low = {c.lower(): c for c in allowed}
    alias = {"π": "pi", "controller": "pi", "readout": "R", "intervention": "U"}
    for x in (arg.split(",") if arg else []):
        x = x.strip()
        if not x:
            continue
        x = alias.get(x.lower(), x)
        if x.lower() not in low:
            raise UserError(f"{what} 沒有代號 {x!r}；可用的代號：{', '.join(allowed)}。")
        if low[x.lower()] not in out:
            out.append(low[x.lower()])
    return out


# ---------------------------------------------------------------- commands
def cmd_info(db, a):
    m = dict(db.execute("SELECT key, value FROM meta").fetchall())
    for k in ("citations_meta", "venue_rank_meta", "source_sha256", "target_prefixes"):
        m[k] = json.loads(m[k]) if m.get(k) else None
    return {"meta": m}


def cmd_fields(db, a):
    if a.search:
        t = a.search.lower()
        res = []
        only = None
        if a.field:
            only = resolve_field(db, a.field)
            only = "R1" if only == "R" else only
        for r in db.execute("SELECT field, kind, origin, description FROM fields"):
            if only and r["field"] != only:
                continue
            if t in r["field"].lower() or t in (r["description"] or "").lower():
                res.append({"match": "field", "field": r["field"], "description": r["description"]})
        cnt = {(r[0], r[1]): r[2] for r in db.execute("SELECT field, value, count(DISTINCT loop_id) FROM loop_facets GROUP BY field, value")}
        lab = {(r[0], r[1]): (r[2], r[3]) for r in db.execute("SELECT field, code, name, description FROM labels")}
        for (f, v), n in sorted(cnt.items()):
            if only and f != only:
                continue
            name, desc = lab.get((f, v), ("", ""))
            if t in v.lower() or t in name.lower() or t in (desc or "").lower():
                res.append({"match": "value", "field": f, "value": v, "name": name, "loops": n, "use": f"-w \"{f}={v}\""})
        out = {"query": {"search": a.search, "field": only}, "total": len(res), "results": res, "notes": []}
        if t in HINTS:
            res.insert(0, {"match": "hint", "field": HINTS[t].split("=")[0].split(" ")[0], "value": "", "name": "",
                           "use": f"常對應 {HINTS[t]}（提示，非唯一對應；請以定義為準）"})
            out["total"] = len(res)
        if not res:
            out["notes"].append("欄位值是英文代碼；找不到時請換同義詞，或用 `fields` 看全部欄位。")
        return out
    if not a.field:
        rows = db.execute("SELECT field, kind, origin, description, defined_in FROM fields").fetchall()
        n = dict(db.execute("SELECT field, count(DISTINCT value) FROM loop_facets GROUP BY field").fetchall())
        return {"total": len(rows), "results": [dict(r) | {"n_values": n.get(r["field"], 0)} for r in rows],
                "notes": ["欄位的正式定義以 handoff/design_v6_2026-11-23.md（defined_in 的 § 編號）與 xai/v6/codebook.py 為準；description 是閱讀輔助。",
                          "origin=derived 的欄位由 xai/v6/derive.py 依標註欄位推導；origin=paper 的欄位是整篇論文的屬性。",
                          "另有虛擬欄位 R：-w R=read.07 會同時比對 R1 與 R1b。"]}
    f = resolve_field(db, a.field)
    f = "R1" if f == "R" else f
    info = dict(db.execute("SELECT field, kind, origin, description, defined_in FROM fields WHERE field=?", (f,)).fetchone())
    cnt = {r[0]: (r[1], r[2]) for r in db.execute(
        "SELECT value, count(DISTINCT lf.loop_id), count(DISTINCT l.paper_id) FROM loop_facets lf JOIN loops l ON l.loop_id=lf.loop_id "
        "WHERE field=? GROUP BY value", (f,))}
    order = dict(db.execute("SELECT value, position FROM vocab WHERE field=?", (f,)).fetchall())
    lab = {r[0]: (r[1], r[2]) for r in db.execute("SELECT code, name, description FROM labels WHERE field=?", (f,))}
    vals = sorted(set(cnt) | set(order), key=lambda v: (order.get(v, 10 ** 6), -cnt.get(v, (0, 0))[0], v))
    res = []
    for v in vals:
        d = {"value": v, "loops": cnt.get(v, (0, 0))[0], "papers": cnt.get(v, (0, 0))[1]}
        if v in lab:
            d["name"] = lab[v][0]
            if a.full and lab[v][1]:
                d["definition"] = lab[v][1]
        res.append(d)
    notes = ["kind=multi 的欄位一個 loop 可有多個值，各值的 loops 相加會超過總數。"] if info["kind"] == "multi" else []
    if not lab:
        notes.append(f"這個欄位的各個值沒有收錄逐值定義；定義見設計檔 {info['defined_in']}。")
    return {"field": info, "total": len(res), "results": res, "notes": notes}


def cmd_find(db, a):
    check_page(a)
    conds, desc, notes, where = loop_filter(db, a)
    w, par = sql_of(conds)
    tot = count_loops(db, conds)
    tnames = {t.lower(): t for t in LOOP_TEXT}
    shown = [x.strip() for x in (a.show.split(",") if a.show else []) if x.strip() and x.strip().lower() not in ("name", "title")]
    show_t = [tnames[x.lower()] for x in shown if x.lower() in tnames]
    show_d = [x.replace("π", "pi") for x in shown if x.lower().endswith("_detail") or x.lower() == "detail"]
    try:
        show_f = [resolve_field(db, x) for x in shown if x.lower() not in tnames and x.replace("π", "pi") not in show_d]
    except UserError as e:
        raise UserError(f"{e} --show 可用的文字欄位：{', '.join(LOOP_TEXT)}，以及標註理由 <欄位>_detail（例如 pi1_detail、R1_detail、V1_detail；"
                        "name、title 一律輸出）。")
    wf = [("R1b" if f == "R" else f) for f, _, _ in where]
    if any(f == "rank" for f, _, _ in where):
        wf.append("venue_kind")
    facet_fields = list(dict.fromkeys(BRIEF + wf + [("R1b" if f == "R" else f) for f in show_f]))
    text_fields = list(dict.fromkeys(["P2"] + show_t))
    out = {"query": desc, "total": {"loops": tot[0], "papers": tot[1]}, "sort": a.sort, "by": a.by}
    if a.by == "paper":
        order = {"cit": "p.citations DESC, p.year DESC", "year": "p.year DESC, p.citations DESC", "id": "p.paper_id"}[a.sort]
        rows = db.execute(f"SELECT p.*, count(*) AS n_matching FROM loops l JOIN papers p ON p.paper_id=l.paper_id WHERE {w} "
                          f"GROUP BY p.paper_id ORDER BY {order}, p.paper_id LIMIT ? OFFSET ?", par + [a.limit, a.offset]).fetchall()
        res = []
        for r in rows:
            ls = db.execute(f"SELECT l.loop_id, l.name, l.year {BASE} WHERE l.paper_id=? AND {w} ORDER BY l.loop_id", [r["paper_id"]] + par).fetchall()
            res.append({"paper_id": r["paper_id"], "title": r["title"], "year": r["year"], "venue": r["venue"], "venue_kind": r["venue_kind"],
                        "rank": r["rank"], "citations": r["citations"], "citations_src": r["citations_src"], "link": r["link"],
                        "n_loops_in_paper": r["n_loops"], "matching_loops": [{"loop_id": x[0], "name": x[1], "year": x[2]} for x in ls]})
        out.update({"shown": len(res), "results": res})
        notes.append("--by paper 的 year 是該論文各 loop 中最早的首次公開年；--year 依每個 loop 的年份篩選，見 matching_loops 的 year。")
        if a.show or a.full:
            notes.append("--show 與 --full 只在 --by loop 時有作用。")
    else:
        order = {"cit": "p.citations DESC, l.year DESC", "year": "l.year DESC, p.citations DESC", "id": "l.loop_id"}[a.sort]
        rows = db.execute(f"{LOOP_SELECT} WHERE {w} ORDER BY {order}, l.loop_id LIMIT ? OFFSET ?", par + [a.limit, a.offset]).fetchall()
        out.update({"shown": len(rows), "results": loop_brief(db, rows, facet_fields, text_fields, a.full, show_d, a.clip)})
    # R1-only filters: say how many more loops carry the same code as the second readout
    for f, neg, vals in where:
        if f == "R1" and not neg:
            others = [c for c in conds if c[0] != f"R1={'|'.join(vals)}"]
            q = ",".join("?" * len(vals))
            extra = count_loops(db, others + [("x", f"l.loop_id IN (SELECT loop_id FROM loop_facets WHERE field='R1b' AND value IN ({q})) "
                                                    f"AND l.loop_id NOT IN (SELECT loop_id FROM loop_facets WHERE field='R1' AND value IN ({q}))", vals + vals, "where")])[0]
            if extra:
                notes.append(f"另有 {extra} 個 loop 以 {'|'.join(vals)} 作為第二個讀數（R1b）；改用 -w R={'|'.join(vals)} 可一併列出。")
    n_units = tot[1] if a.by == "paper" else tot[0]
    if out["shown"] + a.offset < n_units:
        notes.append(f"只列出 {out['shown']} 筆，還有 {n_units - out['shown'] - a.offset} 筆未列出；加 --limit {n_units} 或 --offset 看完再下結論。")
    if desc["text"]:
        notes.append("含文字條件：筆數是關鍵詞比對的結果（子字串，縮寫可能比對到其他全名），回報時請寫出查詢詞。")
    if tot[0] == 0:
        notes.append(ZERO_NOTE)
        if len(conds) > 1:
            drop = {c[0]: count_loops(db, [x for x in conds if x is not c])[0] for c in conds}
            notes.append(f"各去掉一個條件後的 loop 數：{json.dumps(drop, ensure_ascii=False)}。")
    if a.by == "loop" and not a.full and not show_t:
        notes.append("benchmark、指標、對照方法與數字只在 E、P3 的文字裡；加 --show E,P3 取得（--clip 400 可截短）。"
                     "G1 是研究目標：G1=safety 同時包含防禦、攻擊與機制分析的 loop，須看 U3、F1 與 P1 逐篇區分。")
    out["notes"] = notes
    return out


def cmd_cross(db, a):
    check_page(a)
    fa, fb = resolve_field(db, a.field_a), resolve_field(db, a.field_b)
    if "R" in (fa, fb):
        raise UserError("cross 不接受虛擬欄位 R；請用 R1 或 R1b。")
    if fa == fb:
        raise UserError("兩個欄位必須不同。")
    conds, desc, notes, _ = loop_filter(db, a)
    w, par = sql_of(conds)
    lab, kind = labelled(db), kinds(db)

    def table(where_sql, params):
        base = f"SELECT l.loop_id, l.paper_id {BASE} WHERE {where_sql}"
        cells = {(r[0], r[1]): (r[2], r[3]) for r in db.execute(
            f"SELECT x.value, y.value, count(DISTINCT b.loop_id), count(DISTINCT b.paper_id) FROM ({base}) b "
            "JOIN loop_facets x ON x.loop_id=b.loop_id AND x.field=? JOIN loop_facets y ON y.loop_id=b.loop_id AND y.field=? "
            "GROUP BY x.value, y.value", params + [fa, fb])}
        margins = [dict(db.execute(f"SELECT x.value, count(DISTINCT b.loop_id) FROM ({base}) b JOIN loop_facets x ON x.loop_id=b.loop_id "
                                   "AND x.field=? GROUP BY x.value", params + [f]).fetchall()) for f in (fa, fb)]
        return cells, margins[0], margins[1], db.execute(f"SELECT count(*) FROM ({base})", params).fetchone()[0]
    cells, ma, mb, total = table(w, par)

    def axis(f, m):
        order = dict(db.execute("SELECT value, position FROM vocab WHERE field=?", (f,)).fetchall())
        vals = set(m) | (set(order) if a.all_values else set())
        return sorted(vals, key=lambda v: (order.get(v, 10 ** 6), -m.get(v, 0), v))
    va, vb = axis(fa, ma), axis(fb, mb)
    names = {"a": {v: lab[fa][v] for v in va if v in lab.get(fa, {})}, "b": {v: lab[fb][v] for v in vb if v in lab.get(fb, {})}}
    out = {"query": desc, "field_a": fa, "field_b": fb, "total_loops": total,
           "margin_a": {v: ma.get(v, 0) for v in va}, "margin_b": {v: mb.get(v, 0) for v in vb}}
    if names["a"] or names["b"]:
        out["value_names"] = names
    notes.append(ZERO_NOTE)
    if a.empty:
        whole = table("1=1", [])[0] if conds else cells
        sparse = [{"a": x, "b": y, "loops": cells.get((x, y), (0, 0))[0], "papers": cells.get((x, y), (0, 0))[1],
                   "margin_a": ma.get(x, 0), "margin_b": mb.get(y, 0), "loops_whole_kb": whole.get((x, y), (0, 0))[0]}
                  for x in va for y in vb
                  if cells.get((x, y), (0, 0))[0] <= a.max and ma.get(x, 0) >= a.min_margin and mb.get(y, 0) >= a.min_margin]
        for c in sparse:
            c["zero_in_whole_kb"] = c["loops_whole_kb"] == 0
        sparse.sort(key=lambda c: (c["zero_in_whole_kb"], c["loops"], -c["margin_a"] * c["margin_b"]))
        out.update({"mode": f"cells with loops <= {a.max}, both margins >= {a.min_margin}", "n_sparse_cells": len(sparse),
                    "shown": len(sparse[:a.limit]), "results": sparse[:a.limit]})
        notes.append("zero_in_whole_kb = true 的組合在整個知識庫都是 0，多半是分類標準定義上不會出現，不是研究缺口；"
                     "loops_whole_kb > 0 的格子才表示這個組合在其他範圍有人做過、在目前範圍沒有。")
        if len(sparse) > a.limit:
            notes.append(f"共 {len(sparse)} 格，只列出前 {a.limit} 格；用 --limit 調整。")
    else:
        out.update({"n_cells": {"all": len(va) * len(vb), "nonzero": len(cells)}, "results": [
            {"a": x, "b": y, "loops": cells[(x, y)][0], "papers": cells[(x, y)][1]} for x in va for y in vb if (x, y) in cells],
            "matrix": {"columns": vb, "rows": [{"a": x, "loops": [cells.get((x, y), (0, 0))[0] for y in vb]} for x in va]}})
        notes.append("results 只列出非 0 的格子；matrix 含 0。")
        if a.max != 0 or a.min_margin != 30:
            notes.append("--max、--min-margin 只在 --empty 時有作用。")
    if "R1" in (fa, fb):
        notes.append("R1 只計主要讀數；以同一類別作為第二個讀數（R1b）的 loop 不在該列。")
    if kind.get(fa) == "multi" or kind.get(fb) == "multi":
        notes.append("含 kind=multi 的欄位：一個 loop 會出現在多個格子，格子相加會超過 total_loops。")
    out["notes"] = notes
    return out


def cmd_similar(db, a):
    check_page(a)
    lab, kind = labelled(db), kinds(db)
    notes = []
    if a.loop and a.where:
        raise UserError("--loop 與 -w 不能同時使用：--loop 以整個 loop 為目標；要限制比較範圍請用 -r FIELD=VALUE。")
    if a.loop:
        row = db.execute("SELECT loop_id, paper_id FROM loops WHERE loop_id=?", (a.loop,)).fetchone()
        if not row:
            cand = [r[0] for r in db.execute("SELECT loop_id FROM loops WHERE paper_id=? OR loop_id LIKE ? ESCAPE '\\'",
                                             (a.loop.lstrip("x"), like_param(a.loop))).fetchall()]
            raise UserError(f"沒有 loop {a.loop!r}。" + (f" 相近的 loop：{cand[:12]}" if cand else " 用 `paper <ID>` 查論文的 loop ID。"))
        fc = facets_of(db, [a.loop], list(SIM_WEIGHTS))[a.loop]
        target = {f: set(v) for f, v in fc.items()}
        weights = {f: w for f, w in SIM_WEIGHTS.items() if f in target}
        skip_paper = None if a.same_paper else row["paper_id"]
        desc, profile = {"loop": a.loop}, False
    else:
        where = parse_where(db, a.where, notes)
        if not where:
            raise UserError("similar 需要 --loop ID，或至少一個 -w FIELD=VALUE 來描述研究設計。")
        if any(neg for _, neg, _ in where):
            raise UserError("similar 的 -w 只接受 FIELD=VALUE（描述目標設計）；要排除請用 -r FIELD!=VALUE。")
        if any(f == "R" for f, _, _ in where):
            raise UserError("similar 的 -w 不接受虛擬欄位 R；請分別指定 R1 或 R1b。")
        target = defaultdict(set)
        for f, _, vals in where:
            target[f] |= set(vals)
        weights = {f: SIM_WEIGHTS.get(f, 1) for f in target}
        skip_paper, profile = None, True
        desc = {"profile": {f: sorted(v) for f, v in target.items()}}
        notes.append("以 -w 描述設計時只比較有指定的欄位。單值欄位寫 A|B 表示任一皆算相同；多值欄位計目標值被涵蓋的比例。")
    ns = argparse.Namespace(where=a.restrict, text=a.text, phrase=None, year=a.year, min_cit=a.min_cit)
    conds, rdesc, n2, _ = loop_filter(db, ns)
    notes += n2
    w, par = sql_of(conds)
    pool = db.execute(f"SELECT l.loop_id, l.paper_id, coalesce(p.citations, -1) {BASE} WHERE {w}", par).fetchall()
    ids = [r[0] for r in pool if r[0] != a.loop and r[1] != skip_paper]
    cit = {r[0]: r[2] for r in pool}
    fc = facets_of(db, ids, list(weights))
    wsum = sum(weights.values())
    scored = []
    for lid in ids:
        s, same, diff = 0.0, [], []
        for f, wt in weights.items():
            cv = set(fc[lid].get(f, []))
            if profile and kind.get(f) != "multi":
                j = 1.0 if target[f] & cv else 0.0
            elif profile:
                j = len(target[f] & cv) / len(target[f])
            else:
                u = target[f] | cv
                j = len(target[f] & cv) / len(u) if u else 0.0
            s += wt * j
            (same if j == 1 else diff).append(f)
        scored.append((round(s / wsum, 3), lid, same, diff))
    scored.sort(key=lambda x: (-x[0], -cit[x[1]], x[1]))
    top = scored[:a.limit]
    rows = {r["loop_id"]: r for r in db.execute(f"{LOOP_SELECT} WHERE l.loop_id IN ({','.join('?' * len(top))})", [t[1] for t in top])} if top else {}
    brief = {b["loop_id"]: b for b in loop_brief(db, [rows[t[1]] for t in top], sorted(set(BRIEF) | set(weights)))}
    res = []
    for s, lid, same, diff in top:
        b = brief[lid]
        b["score"] = s
        b["same_fields"] = same
        b["different_fields"] = {f: {"target": show(lab, kind, f, target[f]) if not profile else [named(lab, f, v) for v in sorted(target[f])],
                                     "this": b["facets"].get(f, "(empty)")} for f in diff}
        res.append(b)
    out = {"query": desc | {"restrict": rdesc}, "target": {f: [named(lab, f, v) for v in sorted(vs)] for f, vs in sorted(target.items())},
           "weights": weights, "pool": len(ids), "shown": len(res), "results": res}
    if scored:
        tied = sum(1 for x in scored if x[0] == scored[0][0])
        out["tied_at_top_score"] = tied
        if tied > a.limit:
            exact = profile and scored[0][0] == 1.0 and not any(kind.get(f) == "multi" and len(v) > 1 for f, v in target.items())
            notes.append(f"最高分 {scored[0][0]} 有 {tied} 個 loop 同分，這裡依引用數列出前 {a.limit} 個；"
                         + ("同分的完整清單請用 find 加相同的 -w 條件。" if exact else f"用 --limit {tied} 可列出全部同分者。"))
    notes.append("score 是加權的欄位重合度，只反映標註欄位是否相同，不代表方法或結果相近；同分者依引用數排序。")
    out["notes"] = notes
    return out


ARXIV = re.compile(r"(?:(?<![\d.])|(?<=arxiv\.))(\d{4}\.\d{4,5})(?:v\d+)?(?!\d)", re.I)


def resolve_paper(db, q):
    """Return (formal paper_id or None, list of ids to try in the candidate / excluded lists)."""
    keys = [q]
    row = db.execute("SELECT paper_id FROM loops WHERE loop_id=?", (q,)).fetchone()
    pid = row[0] if row else None
    if not pid and db.execute("SELECT 1 FROM papers WHERE paper_id=?", (q,)).fetchone():
        pid = q
    if not pid:
        al = re.sub(r"^doi:\s*", "", q.lower()).rstrip("/")
        for cand in (al, re.sub(r"^https?://", "", al), re.sub(r"^https?://(dx\.)?doi\.org/", "", al)):
            r = db.execute("SELECT paper_id FROM paper_alias WHERE alias=?", (cand,)).fetchall()
            if len({x[0] for x in r}) == 1:
                pid = r[0][0]
                break
    m = ARXIV.search(q)
    if m:
        keys.append(m.group(1))
        if not pid and db.execute("SELECT 1 FROM papers WHERE paper_id=?", (m.group(1),)).fetchone():
            pid = m.group(1)
        if not pid:
            r = db.execute("SELECT paper_id FROM paper_alias WHERE alias=?", (m.group(1),)).fetchone()
            pid = r[0] if r else None
    r = db.execute("SELECT DISTINCT id FROM excluded WHERE former_loop_id=?", (q,)).fetchall()
    keys += [x[0] for x in r]
    for x in r:
        if not pid:
            hit = db.execute("SELECT paper_id FROM papers WHERE paper_id=? UNION SELECT paper_id FROM paper_alias WHERE alias=?",
                             (x[0], str(x[0]).lower())).fetchone()
            pid = hit[0] if hit else None
    if pid:
        keys.insert(0, pid)
        keys += [x[0] for x in db.execute("SELECT alias FROM paper_alias WHERE paper_id=?", (pid,)) if ARXIV.fullmatch(x[0])]
    return pid, list(dict.fromkeys(keys))


def cmd_paper(db, a):
    q = a.id.strip()
    if not q:
        raise UserError("請給 arXiv ID、loop ID、網址、DOI 或題名的一部分。")
    pid, keys = resolve_paper(db, q)
    out = {"query": {"id": q}, "paper_id": pid or keys[-1 if len(keys) > 1 else 0], "current": None, "status": []}
    notes = [STATUS_NOTE]
    if pid:
        p = dict(db.execute("SELECT * FROM papers WHERE paper_id=?", (pid,)).fetchone())
        rows = db.execute(f"{LOOP_SELECT} WHERE l.paper_id=? ORDER BY l.loop_id", (pid,)).fetchall()
        out["current"] = "formal"
        out["status"].append("formal")
        out["paper"] = p
        out["loops"] = (loop_brief(db, rows, BRIEF + ["U3", "F1", "pi2", "period"], ("P1", "P2", "P3")) if a.brief
                        else loop_brief(db, rows, full=True))
        if not a.brief:
            for d, r in zip(out["loops"], rows):
                raw = json.loads(r["row_json"])
                d["details"] = {k: raw[k] for k in ("pi3_detail", "pi1_detail", "R1_detail", "U1_detail") if isinstance(raw.get(k), str) and raw[k]}
        for d in out["loops"]:
            for k in ("paper_id", "title", "venue", "rank", "citations", "link"):
                d.pop(k, None)
    q_marks = ",".join("?" * len(keys))
    c = db.execute(f"SELECT * FROM candidates WHERE cand_id IN ({q_marks})", keys).fetchone()
    if c:
        c = dict(c)
        c.pop("search_text")
        for k in ("roles", "missing", "mapping", "proposals"):
            c[k] = json.loads(c[k]) if c[k] else None
        c["history_list_status"] = c.pop("list_status")
        c["history_category"] = c.pop("category")
        if not a.full:
            for k in ("abstract", "mapping", "proposals"):
                c.pop(k, None)
        c["components"] = [dict(r) | {"missing_codes": json.loads(r["missing_codes"])} for r in db.execute(
            "SELECT idx, name, input, output, model, timing, verified, missing_codes, missing_text FROM components WHERE cand_id=? ORDER BY idx", (c["cand_id"],))]
        out["status"].append(f"candidate-list:{c['decision']}")
        out["current"] = out["current"] or f"candidate-list:{c['decision']}"
        out["candidate_record"] = c
        if not pid:
            out["paper_id"] = c["cand_id"]
        notes += [ROLES_NOTE, HISTORY_NOTE]
        if pid:
            notes.append("這篇同時在候選清單有紀錄；現行狀態為 formal，候選清單紀錄是先前審查留下的資料。")
    ex = [dict(r) for r in db.execute(f"SELECT * FROM excluded WHERE id IN ({q_marks})", keys)]
    hist = [e for e in ex if e["kind"] == "paper"]
    exl = [e for e in ex if e["kind"] == "loop"]
    if hist:
        e0 = dict(hist[0])
        e0["former_loop_ids"] = [e["former_loop_id"] for e in hist if e["former_loop_id"]]
        e0.pop("former_loop_id")
        out["status"].append("history:excluded-paper")
        out["history_excluded"] = e0
        if not c:
            notes.append(HISTORY_NOTE)
    if exl:
        out["status"].append(f"excluded-loops:{len(exl)}")
        out["excluded_loops"] = exl
        notes.append("excluded_loops 是這篇論文中個別設定（former_loop_id）未列入正式 loop 的紀錄；paper_status 說明論文本身是否仍有正式收錄的 loop。"
                     "category 為 efficiency threshold (B06) 或 attack / safety removal 者屬歷史排除理由：依 kb/rules/intake.md，"
                     "B06 現行只作標註，攻擊或移除安全機制屬研究目的標記，舊理由僅供定位重查。")
    if not out["status"]:
        lk = like_param(q)
        hits = [dict(r) for r in db.execute("SELECT paper_id AS id, title, 'formal' AS current FROM papers WHERE pylower(title) LIKE ? ESCAPE '\\' LIMIT 15", (lk,))]
        hits += [dict(r) for r in db.execute("SELECT cand_id AS id, title, 'candidate-list:'||decision AS current FROM candidates "
                                             "WHERE pylower(title) LIKE ? ESCAPE '\\' AND cand_id NOT IN (SELECT paper_id FROM papers) LIMIT 15", (lk,))]
        if not hits:
            raise NotFound(f"知識庫裡沒有 {q!r}（查過 loop ID、論文 ID、網址與 DOI、候選清單、排除清單與題名）。"
                           "這只表示本知識庫沒有這筆紀錄，不代表它被判定為不相關；知識庫沒有記錄未收錄的原因。")
        out["status"] = ["not an exact ID; title matches listed"]
        out["title_matches"] = hits
        notes = ["題名含這段文字的紀錄；用其中的 id 再查一次 `paper <id>`。"]
    out["notes"] = notes
    return out


def cmd_components(db, a):
    check_page(a)
    cond, par, notes = ["1=1"], [], []
    for col, terms in (("k.input", a.input), ("k.output", a.output), ("k.model", a.model), ("k.timing", a.timing)):
        for t in terms or []:
            cond.append(f"pylower({col}) LIKE ? ESCAPE '\\'")
            par.append(like_param(t))
    for col, vals in (("k.search_text", a.text), ("c.search_text", a.paper_text)):
        sq, pa = text_conds(col, vals)
        cond += sq
        par += pa
    miss = codes(a.missing, MISSING_CODES, "--missing")
    pmiss = codes(a.paper_missing, MISSING_CODES, "--paper-missing")
    for m in miss:
        cond.append("EXISTS (SELECT 1 FROM comp_missing cm WHERE cm.cand_id=k.cand_id AND cm.idx=k.idx AND cm.value=?)")
        par.append(m)
    if a.only_missing:
        if not miss:
            raise UserError("--only-missing 需要搭配 --missing。")
        cond.append("k.missing_kind='codes' AND (SELECT count(*) FROM comp_missing cm WHERE cm.cand_id=k.cand_id AND cm.idx=k.idx)=?")
        par.append(len(miss))
    for m in pmiss:
        cond.append("EXISTS (SELECT 1 FROM cand_facets f WHERE f.cand_id=c.cand_id AND f.field='missing' AND f.value=?)")
        par.append(m)
    dec = decision_arg(db, a.decision)
    if dec:
        cond.append("c.decision=?")
        par.append(dec)
    w = " AND ".join(cond)
    j = "FROM components k JOIN candidates c ON c.cand_id=k.cand_id"
    tot = db.execute(f"SELECT count(*), count(DISTINCT k.cand_id), sum(k.missing_kind='codes'), sum(k.missing_kind='text'), sum(k.missing_kind='none') {j} WHERE {w}", par).fetchone()
    rows = db.execute(f"SELECT k.cand_id, k.idx, c.title, c.year, c.link, c.decision, k.name, k.input, k.output, k.model, k.timing, k.verified, "
                      f"k.missing_codes, k.missing_text, c.roles AS paper_roles, c.missing AS paper_missing, c.gap AS paper_gap {j} WHERE {w} "
                      "ORDER BY c.year DESC, k.cand_id, k.idx LIMIT ? OFFSET ?", par + [a.limit, a.offset]).fetchall()
    res = []
    for r in rows:
        d = dict(r)
        for k in ("missing_codes", "paper_roles", "paper_missing"):
            d[k] = json.loads(d[k]) if d[k] else []
        res.append(d)
    if miss:
        scope = db.execute("SELECT count(*), sum(missing_kind='codes'), sum(missing_kind='text'), sum(missing_kind='none') FROM components").fetchone()
        notes.append(f"--missing 只比對以代號記錄的元件：全部 {scope[0]} 個元件（不分判定）中 {scope[1]} 個記有欠缺連結的代號，"
                     f"{scope[2]} 個只有一段文字說明（missing_text），{scope[3]} 個未記錄；後兩類不會被 --missing 選到。"
                     "要涵蓋全部元件，請改用 --paper-missing（整篇論文缺的連結，每篇都有代號）或 --text 搜尋文字。")
    if len(res) + a.offset < tot[0]:
        notes.append(f"只列出 {len(res)} 筆，還有 {tot[0] - len(res) - a.offset} 筆未列出；加 --limit 或 --offset，或加條件縮小。")
    if tot[0] == 0:
        notes.append("0 筆可能只是用詞或語言不符：元件欄位以繁體中文撰寫（英文術語只有原文保留時才會命中）。"
                     "請改用 --paper-text（比對題名與中英文摘要）或 `candidates -t`。")
    notes += ["元件的 missing 是審查者記錄的欠缺連結，有兩種寫法：代號陣列（missing_codes：R、pi、U、M、E、scope、source）或一段文字說明（missing_text）。"
              "paper_roles、paper_missing、paper_gap 是整篇論文層級的紀錄。",
              "verified 是該元件已由原文證據驗證的環節，通常附原文定位與原文報告的結果；內容為審查者摘述，引用前須回原文核對。",
              "元件來自候選清單（未構成正式 loop 的論文）。只有 decision=candidate 的元件是已核對的可重用元件；其他判定的元件為暫記。"]
    return {"query": {"input": a.input, "output": a.output, "model": a.model, "timing": a.timing, "text": a.text, "paper_text": a.paper_text,
                      "missing": miss, "only_missing": a.only_missing, "paper_missing": pmiss, "decision": a.decision},
            "total": {"components": tot[0], "papers": tot[1], "with_missing_codes": tot[2] or 0, "with_missing_text": tot[3] or 0,
                      "with_missing_none": tot[4] or 0},
            "shown": len(res), "results": res, "notes": notes}


def decision_arg(db, d):
    if d == "any":
        return None
    known = [r[0] for r in db.execute("SELECT DISTINCT decision FROM candidates")]
    if d not in known:
        raise UserError(f"--decision 沒有 {d!r}；可用：{', '.join(sorted(known))}, any。")
    return d


def cmd_candidates(db, a):
    check_page(a)
    cond, par, notes = ["1=1"], [], []
    sq, pa = text_conds("c.search_text", a.text, a.phrase)
    cond += sq
    par += pa
    for field, vals in (("missing", codes(a.missing, MISSING_CODES, "--missing")), ("role", codes(a.role, ROLE_CODES, "--role"))):
        for v in vals:
            cond.append("EXISTS (SELECT 1 FROM cand_facets f WHERE f.cand_id=c.cand_id AND f.field=? AND f.value=?)")
            par += [field, v]
    targets = []
    for t in (a.target.split(",") if a.target else []):
        t = t.strip()
        m = re.match(r"^([A-Za-z0-9_π]+)\s*[/:=]\s*(.+)$", t)
        prefixes = set(json.loads(dict(db.execute("SELECT key, value FROM meta")).get("target_prefixes") or "[]"))
        strip = bool(m) and m.group(1).replace("π", "pi").lower() in prefixes and t.lower() != "n/a"
        val = (m.group(2) if strip else t).strip().lower().replace("／", "/")
        if not db.execute("SELECT 1 FROM cand_mapping WHERE lower(target_value)=? LIMIT 1", (val,)).fetchone():
            known = [r[0] for r in db.execute("SELECT target_value FROM cand_mapping GROUP BY lower(target_value) ORDER BY count(*) DESC")]
            close = [k for k in known if val in k.lower()][:8] or difflib.get_close_matches(val, known, n=8, cutoff=0.4)
            raise UserError(f"--target 沒有對照代碼 {t!r}。相近的：{close}。最常見的：{known[:12]}。")
        targets.append(val)
        cond.append("EXISTS (SELECT 1 FROM cand_mapping m WHERE m.cand_id=c.cand_id AND lower(m.target_value)=?)")
        par.append(val)
    dec = decision_arg(db, a.decision)
    if dec:
        cond.append("c.decision=?")
        par.append(dec)
    w = " AND ".join(cond)
    tot = db.execute(f"SELECT count(*) FROM candidates c WHERE {w}", par).fetchone()[0]
    rows = db.execute(f"SELECT cand_id, title, year, link, decision, list_status AS history_list_status, category AS history_category, component, gap, "
                      f"research_purpose, roles, missing{', abstract_zh, reason, mapping, proposals' if a.full else ''} FROM candidates c WHERE {w} "
                      "ORDER BY year DESC, cand_id LIMIT ? OFFSET ?", par + [a.limit, a.offset]).fetchall()
    res = []
    for r in rows:
        d = dict(r)
        for k in ("roles", "missing", "mapping", "proposals"):
            if k in d:
                d[k] = json.loads(d[k]) if d[k] else None
        if targets:
            d["matched_mapping"] = [dict(m) for m in db.execute(
                f"SELECT target_raw AS target, relation FROM cand_mapping WHERE cand_id=? AND lower(target_value) IN ({','.join('?' * len(targets))})",
                [d["cand_id"]] + targets)]
        res.append(d)
    dist = dict(db.execute("SELECT decision, count(*) FROM candidates GROUP BY decision").fetchall())
    notes += [f"候選清單各判定的筆數：{dist}。decision=candidate 是已核對、有可重用貢獻但未構成完整 loop 的論文；excluded 是依現行規則查核後排除；"
              "reference 是背景參考；withdrawn 是撤稿紀錄（保留書目並排除於正式統計）。只有 decision=candidate 的 component 是已核對的可重用元件，其餘為暫記。",
              ROLES_NOTE, HISTORY_NOTE]
    if targets:
        notes.append("mapping 是審查者把候選元件與正式分類逐項對照的紀錄，每筆含 target（代號）、relation（定義相符程度）與 reason。"
                     "relation 可為不相符；--target 只表示該代號被拿來對照，是否相符須看 matched_mapping 的 relation。")
    if len(res) + a.offset < tot:
        notes.append(f"只列出 {len(res)} 筆，還有 {tot - len(res) - a.offset} 筆未列出；加 --limit 或 --offset，或加條件縮小。")
    if a.text or a.phrase:
        notes.append("含文字條件：筆數是關鍵詞比對的結果（子字串），回報時請寫出查詢詞，不要寫成『某類論文 N 筆』。")
    if tot == 0:
        notes.append("0 筆只表示候選清單沒有符合的紀錄；-t 比對題名、中英文摘要、可重用元件、缺口與研究目的，請換用詞再試。")
    return {"query": {"text": a.text, "missing": a.missing, "role": a.role, "target": targets, "decision": a.decision},
            "total": tot, "shown": len(res), "results": res, "notes": notes}


# ---------------------------------------------------------------- semantic search
_SEM = {}          # embedder and vectors are kept for the life of the process (the MCP server stays up)
SEM_NOTE = ("排序結合兩項：查詢與每筆紀錄摘述的 embedding 相似度（similarity，multilingual-e5-base，cosine），以及查詢中的詞在該筆紀錄全文"
            "（含 E 與標註理由，不只是列出的欄位）出現的比例（matched_terms 列出命中的詞，只是字面比對，不是相關的證明）。"
            "similarity 的數值全部落在約 0.70–0.90 的窄範圍，且隨查詢的語言與長度整體平移，不同查詢之間不能比較，只供同一次查詢內排序；"
            "它不是相關程度，也不代表方法或結果相同，須讀 P2、E 或元件內容判斷。摘述以中文寫成而保留部分英文術語，"
            "查詢句同時寫中文敘述與英文術語效果較好；摘述只有一兩句的舊紀錄可能排不進前面，請再用 find -w／-t 補查。")
SEM_ALWAYS = "語意搜尋一定會回傳最接近的幾筆，即使知識庫裡沒有真正相關的紀錄；要回報筆數請用 find。"
SEM_LEXICAL_WEIGHT = 5.0       # chosen on test queries with field-defined relevant sets (hits@10: 31 embedding only -> 47; plateau from 5)
SEM_IDF_FLOOR = 50             # a term found in fewer records than this gets no extra weight for being rare
SEM_STOP = set("the a an of to in on for with and or by is are be as at from that this using use used via into model models based method "
               "approach when only which how what does can without not but than rather instead its their our new".split())
SEM_CJK_STOP = "[的在時並用與和或及是把讓來做以之也都就而被對於等中上下個些這那其所如何一了著過要會能可將從到為有無不很更最再只才又還]+"
SEM_NEG = re.compile(r"(不使用|不用|不靠|不需要|不需|不是用|沒有用|而非|而不是|\bwithout\b|\bnot using\b|\brather than\b|\binstead of\b|\bbut not\b)"
                     r"[^，。；,.;、]*", re.I)


def split_negation(q):
    """Return (the query without negated clauses, the negated clauses). Embeddings and term matching do not understand negation."""
    neg = [m.group(0).strip() for m in SEM_NEG.finditer(q)]
    pos = SEM_NEG.sub(" ", q).strip(" ，,；;、")
    return (pos if len(pos) >= 2 else q), (neg if len(pos) >= 2 else [])


def query_terms(q):
    """English words (hyphenated terms split into parts; 2-letter terms only when written in capitals) and Chinese character pairs."""
    import unicodedata
    q = unicodedata.normalize("NFKC", q)
    out = []
    for tok in re.findall(r"[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*", q):
        for part in tok.split("-"):
            low = part.lower()
            if low in SEM_STOP or not part[0].isalpha():
                continue
            if len(part) >= 3 or (len(part) == 2 and part.isupper()):
                out.append(low)
    for run in re.findall(r"[一-鿿]+", q):
        pairs = [p[i:i + 2] for p in re.split(SEM_CJK_STOP, run) for i in range(len(p) - 1)]
        out += pairs or ([run[i:i + 2] for i in range(len(run) - 1)] if len(run) >= 3 else [])   # e.g. 上下文 keeps its pairs
    return list(dict.fromkeys(out))


def term_matcher(t):
    if "一" <= t[0] <= "鿿":
        return lambda text: t in text
    rx = re.compile(r"(?<![a-z0-9])" + re.escape(t) + r"(?:s|es)?(?![a-z0-9])")       # whole word, so 'rag' is not found in 'average'
    return lambda text: rx.search(text) is not None


def hybrid_rank(query, items, sims, texts):
    """items: ids; sims: {id: cosine}; texts: {id: lower-case text}.
    Returns ([(score, id, cosine, matched terms)] best first, {term: weight} for every query term)."""
    import math
    ids = [i for i in items if i in sims]
    terms = query_terms(query)
    cap = math.log(1 + max(len(ids), 1) / SEM_IDF_FLOOR)
    if not ids:
        return [], {t: cap for t in terms}
    vals = [sims[i] for i in ids]
    mean = sum(vals) / len(vals)
    std = (sum((v - mean) ** 2 for v in vals) / len(vals)) ** 0.5 or 1.0
    weights, hit = {}, {i: [] for i in ids}
    for t in terms:
        match = term_matcher(t)
        docs = [i for i in ids if match(texts.get(i) or "")]
        weights[t] = math.log(1 + len(ids) / max(len(docs), SEM_IDF_FLOOR))
        for i in docs:
            hit[i].append(t)
    total = sum(weights.values())
    out = [((sims[i] - mean) / std + (SEM_LEXICAL_WEIGHT * sum(weights[t] for t in hit[i]) / total if total else 0.0), i, sims[i], hit[i]) for i in ids]
    out.sort(key=lambda x: (-x[0], x[1]))
    return out, weights


def coverage_note(label, shown, weights):
    """Facts about term overlap of the listed results, plus a caution when most of the query is not found in any of them."""
    notes = []
    if not weights or not shown:
        return notes
    found = {t for row in shown for t in row[3]}
    absent = [t for t in weights if t not in found]
    total = sum(weights.values()) or 1.0
    best = max(sum(weights[t] for t in row[3]) for row in shown) / total
    if absent:
        notes.append(f"{label}：列出的結果都沒有命中這些查詢詞：{'、'.join(absent)}。")
    if best < 0.5:
        notes.append(f"{label}：查詢中的主要詞有一半以上沒有出現在任何一筆列出的結果裡。這些結果可能與查詢無關，請逐筆讀內容確認，"
                     "並換用詞（中英文術語都試）再查，或確認這個主題是否在知識庫範圍內。")
    return notes


def semantic_scores(db, db_path, query):
    """Return ({(kind, id): similarity}, notes) for every record that has a vector."""
    import embed
    notes = []
    vp = Path(os.environ.get("XAI_KB_VECTORS") or Path(db_path).with_name(embed.VECTORS))
    try:
        sig = (str(vp), vp.stat().st_mtime_ns, vp.stat().st_size) if vp.is_file() else None
        if "vec" not in _SEM or _SEM.get("sig") != sig:          # reload when the weekly build replaces the file
            _SEM["vec"], _SEM["sig"] = embed.load(vp), sig
        if "emb" not in _SEM:
            _SEM["emb"] = embed.Embedder()
    except embed.Unavailable as e:
        raise UserError(str(e))
    z = _SEM["vec"]
    build = db.execute("SELECT value FROM meta WHERE key='site_build'").fetchone()[0]
    if z["meta"].get("site_build") != build:
        notes.append(f"向量檔是依 {z['meta'].get('site_build')} 建立的，知識庫是 {build}；較新的紀錄可能沒有向量。請執行 embed.py build。")
    q = _SEM["emb"].encode([query], "query")[0]
    sims = z["vectors"].astype("float32") @ q
    return {(k, i): float(s) for k, i, s in zip(z["kinds"].tolist(), z["ids"].tolist(), sims.tolist())}, notes


def cmd_semantic(db, a):
    check_page(a)
    if a.clip < 0:
        raise UserError("--clip 不可為負數。")
    asked = " ".join(a.query).strip()
    query, negated = split_negation(asked)
    if not query_terms(query) and len(re.findall(r"[一-鿿]", query)) < 2:
        raise UserError("請用一兩句話描述要找的研究（中文或英文皆可）。")
    scores, notes = semantic_scores(db, a.db_path, query)
    conds, desc, n2, where = loop_filter(db, a)
    notes += n2
    if negated:
        notes.append(f"查詢含否定（{'；'.join(negated)}）。語意搜尋不理解否定，已把這段從比對中拿掉；要排除某類做法請加欄位條件，例如 -w \"R!=read.07\"。")
    out = {"query": {"description": asked, "compared_as": query, "terms": query_terms(query), "in": a.scope, "by": a.by, **desc}}
    always = True
    if a.scope in ("loops", "all"):
        w, par = sql_of(conds)
        ids = [r[0] for r in db.execute(f"SELECT l.loop_id {BASE} WHERE {w}", par)]
        texts = dict(db.execute("SELECT loop_id, search_text FROM loops").fetchall())
        ranked, weights = hybrid_rank(query, ids, {i: scores[("loop", i)] for i in ids if ("loop", i) in scores}, texts)
        if len(ranked) < len(ids):
            notes.append(f"loops：{len(ids) - len(ranked)} 筆符合條件的紀錄沒有向量，未參與比較；請執行 embed.py build。")
        if a.by == "paper":
            best, order = {}, []
            pid = dict(db.execute("SELECT loop_id, paper_id FROM loops").fetchall())
            for row in ranked:
                i = row[1]
                if pid[i] not in best:
                    best[pid[i]] = row
                    order.append(pid[i])
            top = [best[p] for p in order[a.offset:a.offset + a.limit]]
            n_units = len(order)
        else:
            top, n_units = ranked[a.offset:a.offset + a.limit], len(ranked)
        rows = {r["loop_id"]: r for r in db.execute(f"{LOOP_SELECT} WHERE l.loop_id IN ({','.join('?' * len(top))})", [r[1] for r in top])} if top else {}
        wf = [("R1b" if f == "R" else f) for f, _, _ in where]
        brief = {b["loop_id"]: b for b in loop_brief(db, [rows[r[1]] for r in top], list(dict.fromkeys(BRIEF + wf)), ("P2",), clip_n=a.clip)}
        res = []
        for rank, (_, i, cos, hits) in enumerate(top, a.offset + 1):
            res.append({"position": rank, "similarity": round(cos, 3), "matched_terms": hits, **brief[i]})
        out["loops"] = {"compared": len(ranked), "unit": a.by, "units": n_units, "shown": len(res), "results": res}
        if not ids and conds:
            notes.append("loops：-w／-t／--phrase／--year／--min-cit 篩選後沒有任何 loop 可比較；這是條件造成的，請放寬條件。")
            always = False
        notes += coverage_note("loops", top, weights)
        if a.by == "paper" and top:
            notes.append("--by paper：每篇論文只列最相近的一個 loop；用 paper <ID> 看同篇的其他 loop。")
    if a.scope in ("candidates", "all"):
        if conds and a.scope == "candidates":
            raise UserError("候選清單沒有標註欄位，-w／-t／--phrase／--year／--min-cit 只能用在 loops；候選請用 --decision。")
        dec = decision_arg(db, a.decision)
        cand = {r["cand_id"]: r for r in db.execute(
            "SELECT cand_id, title, year, link, decision, component, gap, research_purpose, roles, missing FROM candidates"
            + (" WHERE decision=?" if dec else ""), [dec] if dec else [])}
        texts = dict(db.execute("SELECT cand_id, search_text FROM candidates").fetchall())
        ranked, weights = hybrid_rank(query, list(cand), {i: scores[("candidate", i)] for i in cand if ("candidate", i) in scores}, texts)
        if len(ranked) < len(cand):
            notes.append(f"candidates：{len(cand) - len(ranked)} 筆紀錄沒有向量，未參與比較；請執行 embed.py build。")
        top = ranked[a.offset:a.offset + a.limit]
        res = []
        for rank, (_, i, s, hits) in enumerate(top, a.offset + 1):
            d = dict(cand[i])
            for k in ("roles", "missing"):
                d[k] = json.loads(d[k]) if d[k] else None
            for k in ("component", "gap", "research_purpose"):
                d[k] = clip(d[k], a.clip)
            res.append({"position": rank, "similarity": round(s, 3), "matched_terms": hits, **d})
        out["candidates"] = {"compared": len(ranked), "decision": a.decision, "shown": len(res), "results": res}
        notes += coverage_note("candidates", top, weights)
        notes.append(f"candidates 只含判定為 {a.decision} 的紀錄（--decision 可改）。" if dec else "candidates 含所有判定的紀錄。")
        if conds and a.scope == "all":
            notes.append("-w 等條件只套用在 loops；candidates 沒有標註欄位，未受這些條件限制。")
    notes.append(SEM_NOTE + (SEM_ALWAYS if always else ""))
    out["notes"] = notes
    return out


# ---------------------------------------------------------------- output
def jv(v):
    return json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else str(v)


def md_loop(L, r, similar=False):
    L += [f"### {r['loop_id']} — {r['name']}"]
    if "title" in r:
        L.append(f"- 論文：{r['title']}（{r['year']}，{r['venue'] or '發布處未記錄'}" + (f"，{r['rank']}" if r["rank"] else "") + f"，引用 {r['citations']}）{r['link']}")
    if similar:
        L.append(f"- 相似度 {r['score']}；相同欄位：{', '.join(r['same_fields']) or '無'}")
        if r["different_fields"]:
            L.append("- 不同欄位：" + "；".join(f"{f}（目標 {jv(v['target'])} ↔ 此篇 {jv(v['this'])}）" for f, v in r["different_fields"].items()))
    L.append("- 欄位：" + "；".join(f"{k}={jv(v)}" for k, v in r["facets"].items()))
    for k in LOOP_TEXT:
        if r.get(k):
            L.append(f"- {k}：{jv(r[k])}")
    for k, v in (r.get("details") or {}).items():
        L.append(f"- {k}：{v}")
    L.append("")


def md_cand(L, cr):
    label = "可重用元件" if cr["decision"] == "candidate" else "暫記元件"
    L += [f"- 研究目的：{cr['research_purpose']}"] if cr.get("research_purpose") else []
    L += [f"- {label}：{cr['component']}"] if cr.get("component") else []
    L += [f"- 缺口：{cr['gap']}"] if cr.get("gap") else []
    L.append(f"- 提供的元件角色 {jv(cr['roles']) if cr.get('roles') is not None else '未記錄'}；尚缺的連結 {jv(cr['missing']) if cr.get('missing') is not None else '未記錄'}")
    L.append(f"- 歷史篩選紀錄：{cr['history_list_status']}" + (f"／{cr['history_category']}" if cr.get("history_category") else ""))
    for k, lab in (("reason", "判定理由"), ("abstract_zh", "摘要")):
        if cr.get(k):
            L.append(f"- {lab}：{cr[k]}")
    for m in cr.get("matched_mapping") or []:
        L.append(f"- 對照：{m['target']}（{m['relation']}）")
    for m in cr.get("mapping") or []:
        L.append(f"- 對照 {m.get('target')}（{m.get('relation')}）：{m.get('reason')}")
    for m in cr.get("proposals") or []:
        L.append(f"- 提案：{jv(m)}")


def md(obj, a):
    L = []
    src = obj.get("source")
    if src and src.get("site_build"):
        L.append(f"> 來源：{src.get('site_build')}（commit {str(src.get('published_commit'))[:8]}），分類標準 {src.get('codebook_version')}")
    if "error" in obj:
        return "\n".join(L + ["", "**錯誤**：" + obj["error"]])
    if obj.get("query"):
        L.append(f"> 查詢：`{json.dumps(obj['query'], ensure_ascii=False)}`")
    if "total" in obj:
        L.append(f"> 符合：{jv(obj['total'])}" + (f"，列出 {obj['shown']}" if "shown" in obj else ""))
    L.append("")
    c = a.cmd
    if c == "info":
        L += [f"- {k}: {jv(v)}" for k, v in obj["meta"].items()]
    elif c == "fields" and "field" in obj:
        f = obj["field"]
        L += [f"**{f['field']}**（{f['kind']}，{f['origin']}）：{f['description']}　定義：{f['defined_in']}", "",
              "| 值 | 名稱 | loops | papers |", "|---|---|---|---|"]
        L += [f"| {r['value']} | {r.get('name', '')} | {r['loops']} | {r['papers']} |" for r in obj["results"]]
        L += ["", *[f"- `{r['value']}`：{r['definition']}" for r in obj["results"] if r.get("definition")]]
    elif c == "fields" and obj.get("query"):
        L += ["| 類型 | 欄位 | 值 | 名稱 | loops | 用法或說明 |", "|---|---|---|---|---|---|"]
        L += [f"| {r['match']} | {r['field']} | {r.get('value', '')} | {r.get('name', '')} | {r.get('loops', '')} | {r.get('use') or r.get('description', '')} |"
              for r in obj["results"]]
    elif c == "fields":
        L += ["| 欄位 | 類型 | 來源 | 值的數量 | 說明 | 定義位置 |", "|---|---|---|---|---|---|"]
        L += [f"| {r['field']} | {r['kind']} | {r['origin']} | {r['n_values']} | {r['description']} | {r['defined_in']} |" for r in obj["results"]]
    elif c == "find" and obj.get("by") == "paper":
        for i, r in enumerate(obj["results"], 1):
            L.append(f"{i}. **{r['title']}**（{r['year']}，{r['venue'] or '發布處未記錄'}" + (f"，{r['rank']}／{r['venue_kind']}" if r["rank"] else "")
                     + f"，引用 {r['citations']}）{r['link']} — 符合的 loop：" + "；".join(f"{x['loop_id']}（{x['name']}）" for x in r["matching_loops"]))
    elif c in ("find", "similar"):
        if c == "similar":
            L += [f"目標設計：`{json.dumps(obj['target'], ensure_ascii=False)}`　比較池 {obj['pool']} 個 loop，最高分同分 {obj.get('tied_at_top_score', 0)} 個", ""]
        for r in obj["results"]:
            md_loop(L, r, c == "similar")
    elif c == "cross":
        L += [f"**{obj['field_a']} × {obj['field_b']}**，範圍內共 {obj['total_loops']} 個 loop", ""]
        nm = obj.get("value_names", {"a": {}, "b": {}})
        na = lambda v: f"{v} ({nm['a'][v]})" if v in nm["a"] else v
        nb = lambda v: f"{v} ({nm['b'][v]})" if v in nm["b"] else v
        if "matrix" in obj:
            cols = obj["matrix"]["columns"]
            L += [f"格子數：{obj['n_cells']['all']}，其中非 0 的 {obj['n_cells']['nonzero']} 格", "",
                  "| " + obj["field_a"] + " \\ " + obj["field_b"] + " | " + " | ".join(nb(x) for x in cols) + " | 該列 loop 數 |", "|---|" + "---|" * (len(cols) + 1)]
            L += [f"| {na(r['a'])} | " + " | ".join(str(x) for x in r["loops"]) + f" | {obj['margin_a'][r['a']]} |" for r in obj["matrix"]["rows"]]
            L.append("| 該欄 loop 數 | " + " | ".join(str(obj["margin_b"][x]) for x in cols) + f" | {obj['total_loops']} |")
        else:
            L += [f"條件：{obj['mode']}；共 {obj['n_sparse_cells']} 格，列出 {obj['shown']} 格", "",
                  f"| {obj['field_a']} | {obj['field_b']} | loops | papers | {obj['field_a']} 總數 | {obj['field_b']} 總數 | 整個知識庫的 loops |", "|---|---|---|---|---|---|---|"]
            L += [f"| {na(r['a'])} | {nb(r['b'])} | {r['loops']} | {r['papers']} | {r['margin_a']} | {r['margin_b']} | {r['loops_whole_kb']} |" for r in obj["results"]]
    elif c == "paper":
        L.append(f"**{obj['paper_id']}** 現行狀態：{obj['current'] or '—'}（紀錄：{', '.join(obj['status'])}）")
        if "paper" in obj:
            p = obj["paper"]
            L += [f"- {p['title']}（{p['year']}，{p['venue'] or '發布處未記錄'}" + (f"，{p['rank']}／{p['venue_kind']}" if p["rank"] else "")
                  + f"，引用 {p['citations']}［{p['citations_src']}］）{p['link']}", ""]
            for r in obj["loops"]:
                md_loop(L, r)
        if "candidate_record" in obj:
            cr = obj["candidate_record"]
            L += [f"**候選清單紀錄**（判定 {cr['decision']}）：{cr['title']} {cr['link']}"]
            md_cand(L, cr)
            for k in cr["components"]:
                L.append(f"- 元件 {k['idx']}：輸入 {k['input']}｜輸出 {k['output']}｜模型 {k['model']}｜時機 {k['timing']}｜已驗證環節 {k['verified']}"
                         f"｜缺 {jv(k['missing_codes']) if k['missing_codes'] else (k['missing_text'] or '未記錄')}")
            L.append("")
        if "history_excluded" in obj:
            e = obj["history_excluded"]
            L += [f"**歷史排除紀錄**（回補審查前的舊判定，僅供追溯；現行判定見上方）：{e['category']} — {e['reason']}"
                  + (f"（原 loop {', '.join(e['former_loop_ids'])}）" if e["former_loop_ids"] else ""), ""]
        for e in obj.get("excluded_loops", []):
            L.append(f"**未收錄的設定**（原 loop {e['former_loop_id']}，{e['category']}，{e['paper_status']}）：{e['reason']}")
        for h in obj.get("title_matches", []):
            L.append(f"- {h['id']}（{h['current']}）：{h['title']}")
    elif c == "semantic":
        if "loops" in obj:
            g = obj["loops"]
            L += [f"## 正式收錄的 loop（比較了 {g['compared']} 個，列出 {g['shown']}）", ""]
            for r in g["results"]:
                L.append(f"**第 {r['position']} 名**（命中的詞：{'、'.join(r['matched_terms']) or '無'}；similarity {r['similarity']}）")
                md_loop(L, r)
        if "candidates" in obj:
            g = obj["candidates"]
            L += [f"## 候選清單（判定 {g['decision']}，比較了 {g['compared']} 筆，列出 {g['shown']}）", ""]
            for r in g["results"]:
                L += [f"**第 {r['position']} 名**（命中的詞：{'、'.join(r['matched_terms']) or '無'}；similarity {r['similarity']}）", f"### {r['cand_id']} — {r['title']}", f"- {r['year']}，判定 {r['decision']}，{r['link']}"]
                L += [f"- 研究目的：{r['research_purpose']}"] if r.get("research_purpose") else []
                L += [f"- {'可重用元件' if r['decision'] == 'candidate' else '暫記元件'}：{r['component']}"] if r.get("component") else []
                L += [f"- 缺口：{r['gap']}"] if r.get("gap") else []
                L += [f"- 提供的元件角色 {jv(r['roles']) if r['roles'] is not None else '未記錄'}；尚缺的連結 {jv(r['missing']) if r['missing'] is not None else '未記錄'}", ""]
    elif c == "components":
        for r in obj["results"]:
            L += [f"### {r['cand_id']} 元件 {r['idx']}" + (f" — {r['name']}" if r["name"] else ""),
                  f"- 論文：{r['title']}（{r['year']}，判定 {r['decision']}）{r['link']}",
                  f"- 輸入：{r['input']}", f"- 輸出：{r['output']}", f"- 模型：{r['model']}", f"- 時機：{r['timing']}", f"- 已驗證環節：{r['verified']}",
                  f"- 元件缺：{jv(r['missing_codes']) if r['missing_codes'] else (r['missing_text'] or '未記錄')}",
                  f"- 整篇論文：提供的元件角色 {jv(r['paper_roles'])}；尚缺的連結 {jv(r['paper_missing'])}；缺口：{r['paper_gap']}", ""]
    elif c == "candidates":
        for r in obj["results"]:
            L += [f"### {r['cand_id']} — {r['title']}", f"- {r['year']}，判定 {r['decision']}，{r['link']}"]
            md_cand(L, r)
            L.append("")
    for n in obj.get("notes", []):
        L.append(f"> 註：{n}")
    return "\n".join(L)


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--db")
    common.add_argument("--format", choices=["json", "md"], default="json")
    flt = argparse.ArgumentParser(add_help=False)
    flt.add_argument("-w", "--where", action="append", metavar="FIELD=VALUE",
                     help="可重複（全部都要符合）；FIELD=A|B 為任一，FIELD!=A 為排除；R=... 同時比對 R1 與 R1b；值可寫代碼、名稱或唯一的片段")
    flt.add_argument("-t", "--text", action="append", metavar="WORDS",
                     help="可重複；以空白分開的每個詞都要出現（不分大小寫的子字串，詞內 A|B 為任一）。比對 loop 名稱與題名（英文）、P1–P3 與 E（繁體中文）及欄位說明")
    flt.add_argument("--phrase", action="append", metavar="TEXT", help="可重複；整段文字須原樣出現")
    flt.add_argument("--year", help="2025 或 2024..2026")
    flt.add_argument("--min-cit", type=int)
    ap = argparse.ArgumentParser(prog="xkb", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("info", parents=[common], help="知識庫版本與筆數")
    p = sub.add_parser("fields", parents=[common], help="列出欄位；指定欄位則列出全部值與筆數；--search 跨欄位找詞")
    p.add_argument("field", nargs="?")
    p.add_argument("--full", action="store_true", help="附上代碼的完整定義（R1、R1b、mech 有逐值定義）")
    p.add_argument("--search", metavar="TEXT", help="在欄位名、值、名稱與定義中找這段文字")
    p = sub.add_parser("find", parents=[common, flt], help="依欄位與文字篩選正式收錄的 loop")
    p.add_argument("--by", choices=["loop", "paper"], default="loop", help="paper：一篇論文一列（適合 related work 清單）")
    p.add_argument("--sort", choices=["cit", "year", "id"], default="cit")
    p.add_argument("--show", metavar="FIELDS", help="逗號分隔，額外輸出的欄位、文字或標註理由，例如 E,P3,V2,U3,boundary,uncertain,pi1_detail")
    p.add_argument("--clip", type=int, default=0, metavar="N", help="文字欄位超過 N 字時截短")
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--offset", type=int, default=0)
    p.add_argument("--full", action="store_true", help="輸出全部欄位與 P1–P3、E")
    p = sub.add_parser("cross", parents=[common, flt], help="兩個欄位的交叉統計")
    p.add_argument("field_a")
    p.add_argument("field_b")
    p.add_argument("--empty", action="store_true", help="只列出稀少的格子")
    p.add_argument("--max", type=int, default=0, help="--empty 時，loop 數不超過此值才列出（預設 0）")
    p.add_argument("--min-margin", type=int, default=30, help="--empty 時，兩個值各自至少要有這麼多 loop（預設 30）")
    p.add_argument("--all-values", action="store_true", help="軸上也列出範圍內完全沒出現的值")
    p.add_argument("--limit", type=int, default=40)
    p = sub.add_parser("similar", parents=[common], help="找標註欄位最接近的 loop")
    p.add_argument("--loop", help="以某個既有 loop 為目標")
    p.add_argument("-w", "--where", action="append", metavar="FIELD=VALUE", help="以欄位描述目標設計（可重複）")
    p.add_argument("-r", "--restrict", action="append", metavar="FIELD=VALUE", help="限制比較池（語法同 find 的 -w）")
    p.add_argument("-t", "--text", action="append")
    p.add_argument("--year")
    p.add_argument("--min-cit", type=int)
    p.add_argument("--same-paper", action="store_true", help="--loop 時也列出同一篇論文的其他 loop")
    p.add_argument("--limit", type=int, default=10)
    p = sub.add_parser("semantic", parents=[common, flt], help="用一段自然語言描述找語意最接近的 loop 與候選論文（需要 embedding 模型）")
    p.add_argument("query", nargs="+", help="一兩句話描述要找的研究，中文或英文皆可")
    p.add_argument("--in", dest="scope", choices=["loops", "candidates", "all"], default="all")
    p.add_argument("--by", choices=["loop", "paper"], default="paper", help="paper（預設）：每篇論文只列最相近的一個 loop")
    p.add_argument("--decision", default="candidate", help="候選清單的判定：candidate（預設）、excluded、reference、withdrawn、any")
    p.add_argument("--clip", type=int, default=300, metavar="N", help="文字欄位超過 N 字時截短（預設 300，0 為不截短）")
    p.add_argument("--limit", type=int, default=8)
    p.add_argument("--offset", type=int, default=0)
    p = sub.add_parser("paper", parents=[common], help="論文卡片：現行狀態、loop、候選紀錄、歷史排除紀錄")
    p.add_argument("id", help="arXiv ID、loop ID、網址、DOI，或題名的一部分")
    p.add_argument("--full", action="store_true")
    p.add_argument("--brief", action="store_true", help="每個 loop 只列主要欄位與 P1–P3")
    p = sub.add_parser("components", parents=[common], help="從候選清單找可重用元件")
    for n in ("input", "output", "model", "timing"):
        p.add_argument(f"--{n}", action="append", metavar="TEXT", help="子字串比對該欄位；元件欄位以繁體中文撰寫，英文術語只有原文保留時才會命中")
    p.add_argument("--text", action="append", metavar="WORDS", help="比對元件的全部文字（含欠缺連結的文字說明）；空白分開的詞都要出現")
    p.add_argument("--paper-text", action="append", metavar="WORDS", help="比對論文題名、中英文摘要、可重用元件、缺口與研究目的")
    p.add_argument("--missing", help="元件欠缺的連結代號，逗號分隔：R,pi,U,M,E,scope,source（都要符合；只比對以代號記錄的元件）")
    p.add_argument("--only-missing", action="store_true", help="欠缺的連結恰好是 --missing 所列")
    p.add_argument("--paper-missing", help="整篇論文欠缺的連結代號，逗號分隔（每篇都有代號）")
    p.add_argument("--decision", default="candidate", help="candidate（預設）、excluded、reference、withdrawn、any")
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--offset", type=int, default=0)
    p = sub.add_parser("candidates", parents=[common], help="查候選清單的論文")
    p.add_argument("-t", "--text", action="append", metavar="WORDS",
                   help="比對題名、中英文摘要、可重用元件、缺口與研究目的；可重複，空白分開的每個詞都要出現（子字串，詞內 A|B 為任一）")
    p.add_argument("--phrase", action="append", metavar="TEXT", help="可重複；整段文字須原樣出現")
    p.add_argument("--missing", help="整篇尚缺的連結代號，逗號分隔：R,pi,U,M,E,scope,source")
    p.add_argument("--role", help="論文提供的元件角色，逗號分隔：R,pi,U,M,E,V")
    p.add_argument("--target", help="與正式分類對照時用到的代碼，例如 read.10（含 R1/read.10 等寫法）；是否相符看結果的 relation")
    p.add_argument("--decision", default="candidate", help="candidate（預設）、excluded、reference、withdrawn、any")
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--offset", type=int, default=0)
    p.add_argument("--full", action="store_true")
    a = ap.parse_args(argv)
    code, src, db = 0, None, None
    try:
        db = connect(a.db)
        a.db_path = str(Path(a.db) if a.db else Path(os.environ.get("XAI_KB_DB") or HERE / "xai_kb.sqlite3"))
        src = source(db)
        obj = {"command": a.cmd, "source": src}
        obj.update({"info": cmd_info, "fields": cmd_fields, "find": cmd_find, "cross": cmd_cross, "similar": cmd_similar,
                    "paper": cmd_paper, "components": cmd_components, "candidates": cmd_candidates, "semantic": cmd_semantic}[a.cmd](db, a))
    except UserError as e:
        obj = {"command": a.cmd, **({"source": src} if src else {}), "error": str(e)}
        code = 3 if isinstance(e, NotFound) else 2
    except sqlite3.Error as e:
        obj = {"command": a.cmd, **({"source": src} if src else {}), "error": f"知識庫檔讀取失敗：{e}；請重新執行 build_kb.py。"}
        code = 2
    finally:
        if db is not None:
            db.close()
    print(md(obj, a) if a.format == "md" else json.dumps(obj, ensure_ascii=False, indent=1))
    return code


if __name__ == "__main__":
    sys.exit(main())
