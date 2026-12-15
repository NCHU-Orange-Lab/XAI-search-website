"""Build the compact research knowledge base (one SQLite file) from a published site build.

Usage (from the workspace root):
    python -X utf8 -B kb/research/build_kb.py [--site kb/results/site_.../production] [--out kb/research/xai_kb.sqlite3]

Without --site the build named by PUBLISHED in ai_search/search.py is used.
Only the eight published data files are read, so the result holds public data only.
The query tool is kb/research/xkb.py; it needs nothing but this file and the Python standard library.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_VERSION = 2

# Facet fields of a loop row. kind: single = one value, multi = list of values.
# The Chinese text is a reading aid checked against handoff/design_v6_2026-11-23.md (v6.0-draft5); that file and
# xai/v6/codebook.py stay the binding definitions. "§" numbers refer to the design file.
LOOP_FIELDS = [
    ("M1", "multi", "readout 讀取的模型狀態（可多個）", "§6 M1"),
    ("M2", "multi", "write surface 寫入面：讀數決定的改動直接寫入的狀態量（可多個，下游效果不記）；與 U1 一起推出 mech", "§6 M2"),
    ("M3", "single", "controlled state 受控狀態：判定閉合度（π3）所依的受控對象，也決定 L0／L1 的單位（一筆輸入、一筆訓練樣本或 batch、一次編輯請求、一個資料項、一個案例）", "§6 M3、§4.1 單位表、§4.2 STEP 0"),
    ("R1", "single", "readout family 讀數類別主值（read.01–read.13）：輸出直接驅動 controller 決定的那一個讀數", "§3、§6 R1／R1b"),
    ("R1b", "single", "readout family 次值（同一 loop 的另一個讀數類別）；沒有次值填 none", "§3、§6 R1／R1b"),
    ("R2", "single", "aggregation 聚合層級：R1 主值讀數在哪個層級算出。single instance = 對每個單位（一筆輸入、訓練樣本或 batch、資料項、編輯請求）另外算；cross-model contrast = 兩個模型或 checkpoint 的差；dataset-level = 在資料集上一次算好、所有單位共用；mixed = 無法判定", "§6 R2"),
    ("R3_form", "multi", "target specification 的形式：讀數或 controller 用到的外部「什麼算好」（annotation / score、contrastive samples、rule / knowledge、target examples、none）", "§6 R3"),
    ("R3_producer", "single", "「什麼算好」由誰提供：human、model、human + model、none", "§6 R3"),
    ("R5", "single", "讀數的角色（decision signal、safety monitor、failure detector）", "§6 R5"),
    ("pi1", "single", "controller 把讀數變成決定的形式", "§6 π1"),
    ("pi2", "single", "由誰做決定（fixed rule、learned controller、other model、human）", "§6 π2"),
    ("period", "single", "π3 的時間單位：L2 記重讀所沿的時間軸（token、layer、training step、round 等）；L1 記 once per <單位>（input、example、batch、edit request、data item、case）；L0 記 n/a", "§4.1 單位表、§4.4"),
    ("U1", "single", "介入發生的階段（pre-training-data、training、post-hoc、inference）", "§6 U1"),
    ("U2", "single", "介入的運算（add / subtract vector、gradient update、delete / prune 等）", "§2.5、§6 U2"),
    ("U3", "single", "介入方向（suppress、amplify、bidirectional、N/A）", "§6 U3"),
    ("U4", "single", "介入的結構粒度", "§6 U4"),
    ("U5", "single", "介入的位置數量", "§6 U5"),
    ("site", "single", "寫入位置：只用於 mech.05（推論時改前向內部狀態）的 loop，記寫入的是 residual stream、attention、MLP／neuron、dictionary latent、embedding／token、runtime weights／experts 或 concept layer；其他機制 n/a", "§6 site"),
    ("G1", "single", "目標（safety、efficiency、controllability 等）", "§6 G1"),
    ("modality", "single", "被改動的模型在主要實驗中實際處理的資料型態", "§6 modality"),
    ("behavior", "multi", "針對的行為（hallucination、harmful content / jailbreak 等，可多個）", "§6 behavior"),
    ("V1", "single", "對讀數本身的驗證強度", "§6 V1"),
    ("V2", "single", "成效用什麼量測（independent metric、same signal only 等）", "§6 V2"),
    ("V3", "single", "是否量測副作用或其他能力", "§6 V3"),
    ("O1", "single", "obfuscation check 規避檢驗：只對 ⚠ 的 loop（π3 = L2、讀數進 loss 或 reward、被訓練或編輯的是模型參數或外掛）填；yes = 論文明確檢驗模型是否繞過或壓低該讀數卻保留原行為，no = 沒有檢驗；其餘 N/A", "§6 O1、§7 ⚠"),
    ("F1", "single", "論文貢獻類型（method、analysis、evaluation）", "§6 F1"),
    ("N", "single", "同一篇內 loop 之間的關係（single、variant、parallel、inner、outer）", "§6 N"),
    ("realization", "single", "狀態相依算子的實作方式：run-time operator = 推論時執行；folded into weights = post-hoc 一次併進權重或結構；其餘 n/a", "§6 realization"),
    ("static_equivalent", "single", "靜態等價：只在 realization = run-time operator 時填。yes = 存在與輸入無關的權重修改或固定 attention／KV mask，對所有輸入完全重現這個執行時算子；no = 寫入依該輸入另外算出的量或經非線性；其餘 n/a", "§6 static_equivalent、§4.5 依實作判定"),
    ("edit_read", "single", "post-hoc 的讀取方式（只用於 U1 = post-hoc，決定 L0／L1）：per-unit = 寫入位置或寫入量由這次編輯請求或剪枝、量化作業在被編輯模型上的讀取決定（L1）；shared = 讀數來自作業前就存在的其他模型，或多個作業共用事先選好的位置與值（L0）；其他階段 n/a", "§6 edit_read"),
    ("gen_operator", "single", "生成時的算子：只用於 B20（讀數 steer 生成模型或教師，其輸出當作訓練資料或蒸餾目標；這類列 mech.01、U2 = augment data），記 steer 時所用的算子（mech.05 的九個 U2 值之一）；其他 n/a", "§6 gen_operator、§8 B20"),
    ("remove_target", "single", "移除對象旗標（推導 view.03）：yes = 以 projection removal、ablate、delete／prune 或 unlearning 抹除一個在論文中有語意名稱的概念、特徵、電路或知識；只減一個向量壓制行為不算", "§5 旗標判準、§6"),
    ("localize_only", "single", "只改定位處旗標（推導 view.06）：yes = 每個被改動的位置（層、head、neuron、參數）都由本 loop 的讀數選出，沒有讀數未選的位置被改動；推論期 steering 也適用", "§5 旗標判準、§6"),
    ("grade", "single", "閱讀等級（不是論文品質）：A = method 與每個實驗表都讀完；B = method 與主要結果有數字；C = 只核實機制、結果數字未記錄（設計檔規定 C 不進入統計）；(empty) = 未填", "§6 grade"),
    ("year", "single", "首次公開年份（arXiv v1，或同作者較早的會議／workshop 版本）", "§6 year"),
]
# Fields computed by xai/v6/derive.py and stored under "derived" in each row.
DERIVED_FIELDS = [
    ("pi3", "single", "closure 閉合度（網站採用值）：L0 = 執行時沒有依當下狀態的讀取；L1 = 每個單位依一次量測決定寫入、寫入後不再讀；L2 = 讀取發生在寫入之後並改變之後的寫入。L2 由人工判定，非 L2 的 L0／L1 由程式推出。closed = True 等於 pi3 = L2", "§4.1、§4.2、§4.5、§7 L0／L1"),
    ("closed", "single", "是否閉環：pi3 = L2 為 True；L0、L1 都是開環（False）", "§4.5 尺度、§7 開環／閉環"),
    ("pi3_functional", "single", "依功能計數的閉合度：static_equivalent = yes 且 realization = run-time operator 的 loop 改記其併進權重版本會得到的標籤（M1 只含 other model state → L0，否則 L1；建構階段的重讀造成的 L2 保留）；其餘與 pi3 相同", "§4.5 依實作判定"),
    ("mech", "single", "機制類別 mech.01–mech.08（由 U1 與 M2 推出）", "§2.1、§2.2"),
    ("mech2", "single", "機制第二層", "§2.5"),
    ("U6", "single", "optimization pressure：訓練期（U1 = pre-training-data 或 training）參數最佳化器如何因讀數調整權重：indirect via data、structural constraint、direct differentiable、RL / preference；U1 為 post-hoc 或 inference 一律 none", "§6 U6、§7 U6"),
    ("R4", "single", "interpretability grounding：只由 R1 主值推出，read.04 → contrastive direction；read.10、read.11 → internal statistic；其餘 → explicit method", "§3 R4、§6 R4"),
    ("D2", "single", "persistence 持續性，由 M2 與 U1 推出：transient（推論期的寫入）、permanent（資料、loss、參數、結構等訓練期或 post-hoc 寫入）、add-on（外掛模組）、mixed（M2 分屬兩類以上）", "§6 D2"),
    ("D3_read", "single", "讀取端最低存取權（取 M1 各值最高者）：black-box（只讀 generated text／CoT）、white-box、white-box + gradient", "§6 D3"),
    ("D3_write", "single", "寫入端最低存取權（取 M2 各值最高者）：input ＜ decoding ＜ forward state ＜ add-on mount ＜ weights and training control", "§6 D3"),
    ("views", "multi", "社群視圖 view.01–view.09：由 mech、π2、π3、G1、R5、remove_target、localize_only 推出的篩選條件，可重疊、可為空，加總不等於 100%", "§5"),
    ("B06_status", "single", "B06 效率門檻標註（只作標註，不影響收錄）：G1 ≠ efficiency → not applicable；G1 = efficiency 且 R1 = read.10 且 V1 不是 causal validation 或 cites prior work → below threshold；G1、R1 或 V1 列在 uncertain → uncertain；其餘 efficiency 列 → passes threshold", "§8 B06、kb/rules/intake.md、derive.py"),
]
# Paper-level facets copied onto every loop of the paper.
PAPER_FIELDS = [
    ("rank", "single", "發表處分級：會議為 CORE ICORE2026 的 A*／A／B／C（Findings 與非主軌道沿用主會議的分級，要只取主會議請加 venue_kind=conference），期刊為 SCImago SJR 2025 Best Quartile Q1–Q4；workshop、unranked 與未正式發表的論文為 (empty)", "venue_rank.json"),
    ("venue_kind", "single", "發表處類型：conference、findings、journal、workshop、unranked（有發表處但不在分級表）；(empty) = venue_rank.json 沒有這篇的紀錄", "venue_rank.json"),
    ("venue_acr", "single", "會議簡稱（只有 conference 與 findings 有值）", "venue_rank.json"),
]
MISSING_CODES = ["R", "pi", "U", "M", "E", "scope", "source"]
ROLE_CODES = ["R", "pi", "U", "M", "E", "V"]
TEXT_FIELDS = ["name", "title", "P1", "P2", "P3", "E"]


def norm(v):
    if v is None:
        return "(empty)"
    if isinstance(v, bool):
        return "True" if v else "False"
    s = str(v).strip()
    return s if s else "(empty)"


def values(v):
    if isinstance(v, list):
        out = [norm(x) for x in v]
        return out or ["(empty)"]
    return [norm(v)]


ARXIV = re.compile(r"(?:(?<![\d.])|(?<=arxiv\.))(\d{4}\.\d{4,5})(?:v\d+)?(?!\d)", re.I)
# One paper recorded under two links in loops.json (same title; ACL Anthology and arXiv).
PAPER_ALIAS = {"2025.emnlp-main.1781": "2506.04250"}


def paper_key(row):
    """arXiv id from the link; else the row's own arXiv paper_id; else the last path segment of the link."""
    m = re.search(r"arxiv\.org/abs/(\d{4}\.\d{4,5})", row.get("link") or "")
    if m:
        return m.group(1)
    own = str(row.get("paper_id") or "")
    if ARXIV.fullmatch(own):
        return ARXIV.fullmatch(own).group(1)
    k = ((row.get("link") or "").rstrip("/").rsplit("/", 1)[-1]) or row["id"]
    return PAPER_ALIAS.get(k, k)


def legacy_key(row):
    """Key used by citations.json and venue_rank.json (xai/v6/fetch_citations.py): differs from paper_key when the link ends in '/'."""
    m = re.search(r"arxiv\.org/abs/(\d{4}\.\d{4,5})", row.get("link") or "")
    return m.group(1) if m else (((row.get("link") or "").rsplit("/", 1)[-1]) or row["id"])


def aliases(pid, rows):
    out = {pid, PAPER_ALIAS.get(pid, pid)}
    for r in rows:
        link = (r.get("link") or "").strip()
        out |= {r["id"], legacy_key(r), str(r.get("paper_id") or ""), link, link.rstrip("/"), link.rstrip("/").rsplit("/", 1)[-1]}
        out |= {re.sub(r"^https?://", "", link).rstrip("/")}
        m = re.search(r"doi\.org/(10\.\S+)", link)
        if m:
            out.add(m.group(1).rstrip("/"))
        m = re.search(r"[?&]id=([^&#]+)", link)
        if m:
            out.add(m.group(1))
        for k in ("source_url", "source_version"):
            m = ARXIV.search(str(r.get(k) or ""))
            if m and "arxiv" in str(r.get(k)).lower():
                out.add(m.group(1))
    out |= {k for k, v in PAPER_ALIAS.items() if v == pid}
    return {a.lower() for a in out if a}


def split_missing(m):
    """Component `missing` is either a list of codes or a free-text sentence. Return (codes, text)."""
    fix = lambda x: "pi" if str(x).strip() in ("π", "PI", "Pi") else str(x).strip()
    if m is None or m == "" or m == []:
        return [], ""
    if isinstance(m, list):
        codes = [fix(x) for x in m if fix(x) in MISSING_CODES]
        rest = [str(x).strip() for x in m if fix(x) not in MISSING_CODES and str(x).strip()]
        return sorted(set(codes), key=MISSING_CODES.index), "；".join(rest)
    text = str(m).strip()
    toks = [fix(t) for t in re.split(r"[、,，/\s]+", text) if t.strip()]
    if toks and all(t in MISSING_CODES for t in toks):
        return sorted(set(toks), key=MISSING_CODES.index), ""
    # a code list followed by an explanation, e.g. "pi、U：probe 結果未驅動介入": keep the codes and the whole sentence
    code = r"(?:R|pi|π|U|M|E|scope|source)"
    lead = re.match(rf"^({code}(?:\s*[、,，/]\s*{code})*)\s*[：:；;。.]", text)
    if lead:
        codes = {fix(t) for t in re.split(r"[、,，/\s]+", lead.group(1)) if t.strip()}
        return sorted(codes, key=MISSING_CODES.index), text
    return [], text


TARGET_PREFIXES = {"mech": "mech", "mechanism": "mech", "view": "views", "views": "views", "read": "R1", "exclude": "exclude",
                   "criterion": "exclude", "r3": "R3", "e": "E", "u": "U", "v": "V", "m": "M", "r": "R", "pi": "pi"}


def split_target(raw, field_names):
    """'R1/read.10', 'R1: read.10', 'pi1:threshold gate' -> [(field, value)]; a bare value keeps field ''.
    A composite target ('mech.05 / M2: forward activation', 'M2 = input / context；mech.07') gives one pair per part.
    field_names maps lower-case names to the catalogue spelling."""
    raw = str(raw or "").strip().replace("／", "/")
    known = {**TARGET_PREFIXES, **field_names}
    out = []
    for part in re.split(r"\s*[；;]\s*|\s*/\s*(?=[A-Za-z][A-Za-z0-9_]*\s*[:=])", raw):
        part = part.strip()
        if not part:
            continue
        m = re.match(r"^([A-Za-z0-9_π]+)\s*([/:=.])\s*(.+)$", part)
        name = m.group(1).replace("π", "pi").lower() if m else ""
        ok = bool(m) and name in known and part.lower() != "n/a"
        if ok and m.group(2) == ".":            # 'pi1.conditional routing' yes; 'mech.05', 'read.10' no
            ok = name in field_names and not m.group(3)[0].isdigit()
        if ok and name == "read" and not m.group(3).lower().startswith("read."):
            ok = False
        if ok and name == "n" and m.group(2) == "/":
            ok = False
        if not ok:
            out.append(("", part))
            continue
        value = m.group(3).strip()
        if name == "r3":
            value = re.sub(r"^(form|producer)\s*/\s*", "", value, flags=re.I)
        out.append((known[name], value))
    return out or [("", raw)]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def default_site():
    text = (ROOT / "ai_search/search.py").read_text(encoding="utf-8")
    m = re.search(r'^PUBLISHED\s*=\s*"([^"]+)"', text, re.M)
    if m and (ROOT / m.group(1) / "data" / "loops.json").is_file():
        return ROOT / m.group(1)
    cached = sorted((Path(__file__).resolve().parent / "site_cache").glob("*/production"))      # a clone set up by bootstrap.py
    if cached:
        return cached[-1]
    sys.exit("no site build found: on the main machine pass --site; on a clone run kb/research/bootstrap.py")


def load_codebook():
    spec = importlib.util.spec_from_file_location("xai_codebook", ROOT / "xai/v6/codebook.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site")
    ap.add_argument("--out", default=str(ROOT / "kb/research/xai_kb.sqlite3"))
    a = ap.parse_args()
    build(Path(a.site).resolve() if a.site else default_site(), Path(a.out))


def build(site, out, quiet=False):
    """Build the knowledge base file `out` from the site build at `site` (the folder that holds data/)."""
    data = site / "data"

    def load(name):
        return json.loads((data / name).read_text(encoding="utf-8"))

    loops = load("loops.json")
    cands = load("candidates.json")
    excluded = load("excluded.json")
    excluded_loops = load("excluded_loops.json")
    cites = load("citations.json")["items"]
    ranks = load("venue_rank.json")["items"]
    zh = load("candidate_abstracts_zh.json")
    cb = load_codebook()

    out = Path(out)
    tmp = out.with_suffix(".tmp")
    if tmp.exists():
        tmp.unlink()
    db = sqlite3.connect(tmp)
    db.executescript("""
    CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);
    CREATE TABLE fields(field TEXT PRIMARY KEY, scope TEXT, kind TEXT, origin TEXT, description TEXT, defined_in TEXT);
    CREATE TABLE labels(field TEXT, code TEXT, name TEXT, description TEXT, PRIMARY KEY(field, code));
    CREATE TABLE vocab(field TEXT, value TEXT, position INTEGER, PRIMARY KEY(field, value));
    CREATE TABLE papers(paper_id TEXT PRIMARY KEY, title TEXT, link TEXT, year INTEGER, pub_year TEXT, venue TEXT,
        venue_kind TEXT, venue_acr TEXT, venue_name TEXT, rank TEXT, track TEXT, citations INTEGER, citations_src TEXT,
        n_loops INTEGER);
    CREATE TABLE paper_alias(alias TEXT, paper_id TEXT, PRIMARY KEY(alias, paper_id));
    CREATE TABLE loops(loop_id TEXT PRIMARY KEY, paper_id TEXT, name TEXT, title TEXT, link TEXT, year INTEGER, grade TEXT,
        P1 TEXT, P2 TEXT, P3 TEXT, E TEXT, E_locator TEXT, boundary TEXT, notes TEXT, uncertain TEXT, source_version TEXT,
        search_text TEXT, row_json TEXT);
    CREATE TABLE loop_facets(loop_id TEXT, field TEXT, value TEXT);
    CREATE TABLE candidates(cand_id TEXT PRIMARY KEY, title TEXT, year TEXT, link TEXT, list_status TEXT, decision TEXT,
        category TEXT, abstract TEXT, abstract_zh TEXT, component TEXT, gap TEXT, research_purpose TEXT, reason TEXT,
        roles TEXT, missing TEXT, mapping TEXT, proposals TEXT, source_version TEXT, search_text TEXT);
    CREATE TABLE cand_facets(cand_id TEXT, field TEXT, value TEXT);
    CREATE TABLE cand_mapping(cand_id TEXT, target_raw TEXT, target_field TEXT, target_value TEXT, relation TEXT);
    CREATE TABLE components(cand_id TEXT, idx INTEGER, name TEXT, input TEXT, output TEXT, model TEXT, timing TEXT,
        verified TEXT, missing_kind TEXT, missing_codes TEXT, missing_text TEXT, search_text TEXT, PRIMARY KEY(cand_id, idx));
    CREATE TABLE comp_missing(cand_id TEXT, idx INTEGER, value TEXT);
    CREATE TABLE excluded(id TEXT, kind TEXT, category TEXT, title TEXT, reason TEXT, former_loop_id TEXT, paper_status TEXT);
    """)

    # ---- field catalogue, labels, enum order
    catalogue = []
    for origin, items in (("loop", LOOP_FIELDS), ("derived", DERIVED_FIELDS), ("paper", PAPER_FIELDS)):
        for f, kind, desc, where in items:
            catalogue.append(f)
            db.execute("INSERT INTO fields VALUES(?,?,?,?,?,?)", (f, "loop", kind, origin, desc, where))
    for code, (name, desc) in cb.READ.items():
        for f in ("R1", "R1b"):
            db.execute("INSERT INTO labels VALUES(?,?,?,?)", (f, code, name, desc))
    for code, (name, desc) in cb.MECH.items():
        db.execute("INSERT INTO labels VALUES(?,?,?,?)", ("mech", code, name, desc))
    for code, name in cb.VIEWS.items():
        db.execute("INSERT INTO labels VALUES(?,?,?,?)", ("views", code, name, ""))
    orders = {}
    for f, spec in cb.ALL_ENUMS.items():
        if f in catalogue:
            orders[f] = list(spec[0] if isinstance(spec, tuple) else spec)
    orders.update({"R1": list(cb.READ), "R1b": list(cb.READ) + ["none"], "mech": list(cb.MECH), "views": list(cb.VIEWS),
                   "rank": ["A*", "A", "B", "C", "Q1", "Q2", "Q3", "Q4"], "pi3": ["L0", "L1", "L2"],
                   "pi3_functional": ["L0", "L1", "L2"], "closed": ["True", "False"], "U6": list(cb.U6),
                   "D3_read": list(cb.D3_READ_NAMES), "D3_write": list(cb.D3_WRITE_NAMES),
                   "R4": ["contrastive direction", "internal statistic", "explicit method"],
                   "D2": ["transient", "permanent", "add-on", "mixed"]})
    for f, order in orders.items():
        for i, v in enumerate(order):
            db.execute("INSERT OR IGNORE INTO vocab VALUES(?,?,?)", (f, str(v), i))

    # ---- papers and loops
    papers = {}
    for r in loops:
        papers.setdefault(paper_key(r), []).append(r)
    titles = {}
    for pid, rows in papers.items():
        titles.setdefault(re.sub(r"[^a-z0-9]", "", (rows[0].get("title") or "").lower()), []).append(pid)
    for t, pids in titles.items():
        if t and len(pids) > 1:
            print("warning: same title under several paper ids:", pids, file=sys.stderr)
    derived_names = {f for f, _, _, _ in DERIVED_FIELDS}
    for pid, rows in papers.items():
        r0 = rows[0]
        keys = [pid] + [legacy_key(r) for r in rows] + [k for k, v in PAPER_ALIAS.items() if v == pid]
        rk = next((ranks[k] for k in keys if k in ranks), {})
        ct = max((cites[k] for k in dict.fromkeys(keys) if k in cites), key=lambda c: (c.get("fetched") or "", c.get("n") or 0), default={})
        rank = rk.get("rank") or rk.get("sjr")
        years = [int(r["year"]) for r in rows if str(r.get("year") or "").isdigit()]
        db.execute("INSERT INTO papers VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            pid, r0.get("title"), r0.get("link"), min(years) if years else None, norm(r0.get("pub_year")) if r0.get("pub_year") else None,
            r0.get("venue"), rk.get("kind"), rk.get("acr"), rk.get("name"), rank, rk.get("track"),
            ct.get("n"), ct.get("src"), len(rows)))
        db.executemany("INSERT OR IGNORE INTO paper_alias VALUES(?,?)", [(al, pid) for al in aliases(pid, rows)])
        for r in rows:
            d = r.get("derived") or {}
            text = "\n".join(str(r.get(k) or "") for k in TEXT_FIELDS)
            detail = "\n".join(str(v) for k, v in r.items() if k.endswith("_detail") and isinstance(v, str))
            db.execute("INSERT INTO loops VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
                r["id"], pid, r.get("name"), r.get("title"), r.get("link"),
                int(r["year"]) if str(r.get("year") or "").isdigit() else None, r.get("grade"),
                r.get("P1"), r.get("P2"), r.get("P3"), r.get("E"),
                json.dumps(r.get("E_locator"), ensure_ascii=False) if isinstance(r.get("E_locator"), list) else r.get("E_locator"),
                r.get("boundary"), r.get("notes"), json.dumps(r.get("uncertain") or [], ensure_ascii=False),
                r.get("source_version"), (text + "\n" + detail).lower(), json.dumps(r, ensure_ascii=False)))
            facets = []
            for f, _, _, _ in LOOP_FIELDS:
                facets += [(f, v) for v in values(r.get(f))]
            for f in derived_names:
                facets += [(f, v) for v in values(d.get(f))]
            facets += [("rank", norm(rank)), ("venue_kind", norm(rk.get("kind"))), ("venue_acr", norm(rk.get("acr")))]
            db.executemany("INSERT INTO loop_facets VALUES(?,?,?)", [(r["id"], f, v) for f, v in set(facets)])

    # ---- candidates and their components
    fnames = {f.lower(): f for f in catalogue}
    js = lambda v: json.dumps(v, ensure_ascii=False) if v is not None else None
    fix = lambda x: "pi" if str(x).strip() in ("π", "PI", "Pi") else norm(x)
    for c in cands:
        rv = c.get("review") or {}
        comps = rv.get("components") or []
        decision = c.get("decision") or rv.get("status") or "unreviewed"
        text = "\n".join(str(x or "") for x in (c.get("title"), c.get("abstract"), zh.get(c["id"]), rv.get("component"), rv.get("gap"),
                                                 rv.get("research_purpose")))
        db.execute("INSERT INTO candidates VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            c["id"], c.get("title"), str(c.get("year") or ""), c.get("link"), c.get("status"), decision, c.get("category"),
            c.get("abstract"), zh.get(c["id"]), rv.get("component"), rv.get("gap"), rv.get("research_purpose"), rv.get("reason"),
            js([fix(x) for x in (rv.get("roles") or [])]), js([fix(x) for x in (rv.get("missing") or [])]) if rv.get("missing") is not None else None,
            js(rv.get("mapping")), js(rv.get("proposals")), rv.get("source_version"), text.lower()))
        cf = {("decision", norm(decision)), ("list_status", norm(c.get("status"))), ("category", norm(c.get("category")))}
        cf |= {("role", fix(x)) for x in (rv.get("roles") or [])}
        cf |= {("missing", fix(x)) for x in (rv.get("missing") or [])}
        db.executemany("INSERT INTO cand_facets VALUES(?,?,?)", [(c["id"], f, v) for f, v in cf])
        for m in rv.get("mapping") or []:
            if isinstance(m, dict) and m.get("target"):
                for tf, tv in split_target(m["target"], fnames):
                    db.execute("INSERT INTO cand_mapping VALUES(?,?,?,?,?)", (c["id"], str(m["target"]), tf, tv, m.get("relation")))
        for i, k in enumerate(comps):
            raw = k.get("missing")
            codes, mtext = split_missing(raw)
            kind = "codes" if codes else ("text" if mtext else "none")
            ctext = "\n".join(str(k.get(x) or "") for x in ("name", "input", "output", "model", "timing", "verified")) + "\n" + mtext
            db.execute("INSERT INTO components VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", (
                c["id"], i, k.get("name"), k.get("input"), k.get("output"), k.get("model"), k.get("timing"), k.get("verified"),
                kind, json.dumps(codes, ensure_ascii=False), mtext, ctext.lower()))
            db.executemany("INSERT INTO comp_missing VALUES(?,?,?)", [(c["id"], i, m) for m in codes])

    for e in excluded:
        former = [e["former_loop_id"]] if e.get("former_loop_id") else []
        former += [x for x in (e.get("former_loop_ids") or []) if x not in former]
        for fl in former or [None]:
            db.execute("INSERT INTO excluded VALUES(?,?,?,?,?,?,?)", (e.get("id"), "paper", e.get("category"), e.get("title"), e.get("reason"), fl, None))
    for e in excluded_loops:
        db.execute("INSERT INTO excluded VALUES(?,?,?,?,?,?,?)", (e.get("id"), "loop", e.get("category"), e.get("title"), e.get("reason"),
                                                                  e.get("former_loop_id"), e.get("paper_status")))

    db.executescript("""
    CREATE INDEX lf_fv ON loop_facets(field, value);
    CREATE INDEX lf_l ON loop_facets(loop_id, field, value);
    CREATE INDEX l_p ON loops(paper_id);
    CREATE INDEX cf_fv ON cand_facets(field, value);
    CREATE INDEX cf_c ON cand_facets(cand_id, field, value);
    CREATE INDEX cmap_c ON cand_mapping(cand_id);
    CREATE INDEX cm_v ON comp_missing(value);
    CREATE INDEX cm_k ON comp_missing(cand_id, idx, value);
    CREATE INDEX ex_id ON excluded(id);
    CREATE INDEX ex_fl ON excluded(former_loop_id);
    """)

    receipt = site.parent / "pages_receipt.json"
    rc = json.loads(receipt.read_text(encoding="utf-8")) if receipt.exists() else {}
    meta = {
        "schema_version": SCHEMA_VERSION,
        "site_build": site.parent.name,
        "published_commit": rc.get("commit", ""),
        "site_url": rc.get("url", ""),
        "codebook_version": ",".join(sorted({str(r.get("codebook_version")) for r in loops})),
        "n_loops": len(loops), "n_papers": len(papers), "n_candidates": len(cands),
        "n_components": db.execute("SELECT count(*) FROM components").fetchone()[0],
        "n_components_missing_codes": db.execute("SELECT count(*) FROM components WHERE missing_kind='codes'").fetchone()[0],
        "n_components_missing_text": db.execute("SELECT count(*) FROM components WHERE missing_kind='text'").fetchone()[0],
        "n_components_missing_none": db.execute("SELECT count(*) FROM components WHERE missing_kind='none'").fetchone()[0],
        "target_prefixes": json.dumps(sorted(set(fnames) | set(TARGET_PREFIXES))),
        "n_excluded_papers": len(excluded), "n_excluded_loops": len(excluded_loops),
        "citations_meta": json.dumps(load("citations.json")["_meta"], ensure_ascii=False),
        "venue_rank_meta": json.dumps(load("venue_rank.json")["_meta"], ensure_ascii=False),
        "source_sha256": json.dumps({n: sha256(data / n) for n in ("loops.json", "candidates.json", "excluded.json", "excluded_loops.json",
                                                                    "citations.json", "venue_rank.json", "candidate_abstracts_zh.json")}),
    }
    db.executemany("INSERT INTO meta VALUES(?,?)", [(k, str(v)) for k, v in meta.items()])
    db.commit()
    assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    db.execute("VACUUM")
    db.close()
    os.replace(tmp, out)
    if not quiet:
        print(f"ok: {out} {out.stat().st_size/1e6:.1f} MB; loops {len(loops)}, papers {len(papers)}, candidates {len(cands)}, "
              f"components {meta['n_components']}, build {meta['site_build']} commit {meta['published_commit'][:8]}")


if __name__ == "__main__":
    main()
