"""第六版網頁組裝（建置代理 A）。

讀 xai/index.v3.html
  → 套用代理 B 的文字替換（xai/v6/page_text_v6.py 的 apply(s)；檔案不存在時印警告）
  → 第 03 節：3B 改為機制卡 mech.01–mech.08、背景路線圖代號改為 S／Q／H、加 S7、代號對照
  → 第 04 節：機制 × π3 矩陣（依實作）與依功能計數
  → 插入第 05 節（xai/v6/papers_section_v6.html），其後各節節號 +1
  → 第 07 節（屬性框架）：表格由設計檔 §2–§8 與 codebook.py 產生；舊版試標與重標紀錄標為舊版手冊
  → 注入代碼表（window.__CB）與 xai/v6/papers_v6.js、加 CSS
  → 輸出 xai/build_v6/index.html 與 xai/build_v6/data/{loops,excluded,prelim}.json（資料是附屬檔，不內嵌）

用法：python -X utf8 xai/v6/integrate_v6.py [--data PATH | --sample] [--no-check] [--out DIR] [--candidate-translations DIR]
  預設資料 xai/data/loops_v6.json；不存在時改用 handoff/checks/r23_code/sample_loops_v6.json 並警告。
不改動 xai/index.v3.html、xai/papers.js、xai/papers_section.html、xai/integrate.py、xai/data/loops.json。
"""
import json, re, os, sys, html, datetime, glob
from pathlib import Path

V6 = os.path.dirname(os.path.abspath(__file__))
XAI = os.path.dirname(V6)
ROOT = os.path.dirname(XAI)
sys.path.insert(0, V6)
import codebook as C
import derive as DV

DESIGN = os.path.join(ROOT, 'handoff', 'design_v6_2026-11-23.md')
SAMPLE = os.path.join(ROOT, 'handoff', 'checks', 'r23_code', 'sample_loops_v6.json')
REAL = os.path.join(XAI, 'data', 'loops_v6.json')
MERGE_REPORT = os.path.join(ROOT, 'handoff', 'checks', 'r23_code', 'merge_report.json')
OUT = os.path.join(XAI, 'build_v6')
WARNINGS = []


def warn(msg):
    WARNINGS.append(msg)
    print('WARNING:', msg)


def argval(name):
    for i, a in enumerate(sys.argv):
        if a == name and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
        if a.startswith(name + '='):
            return a.split('=', 1)[1]
    return None


def rd(p):
    return open(p, encoding='utf-8').read()


# ---------------------------------------------------------------- 資料
data_path = argval('--data') or (SAMPLE if '--sample' in sys.argv else REAL)
OUT = argval('--out') or OUT     # 測試建置可輸出到別的資料夾
if not os.path.exists(data_path):
    if data_path == REAL:
        warn('xai/data/loops_v6.json 不存在（標註尚未完成），改用 sample 資料 ' + os.path.relpath(SAMPLE, ROOT))
        data_path = SAMPLE
    else:
        sys.exit('資料檔不存在：' + data_path)
DATA_KIND = 'sample' if os.path.abspath(data_path) == os.path.abspath(SAMPLE) else os.path.basename(data_path)
loops = json.load(open(data_path, encoding='utf-8'))
assert isinstance(loops, list) and loops, 'loops 必須是非空陣列'

# derived 由 derive.py 產生；頁面只讀 derived。這裡重算一次比對，有差異時警告（不改資料）。
CHK = ('mech', 'mech2', 'U6', 'pi3', 'pi3_functional', 'views', 'warn', 'R4', 'D2', 'D3_read', 'D3_write', 'closed')
mism, bad, stale_exc = [], [], []
for r in loops:
    d = r.get('derived')
    if not isinstance(d, dict):
        bad.append(r.get('id'))
        continue
    dd = DV.derive({k: v for k, v in r.items() if k != 'derived'})
    d['B06_status'] = dd['B06_status']
    for k in CHK:
        if dd.get(k) != d.get(k):
            mism.append((r.get('id'), k, d.get(k), dd.get(k)))
    if r.get('exclude') not in (None, '', 'none'):
        stale_exc.append(r.get('id'))   # draft5：exclude ≠ none 與 B06 的列應由 merge_v6.py 移到排除清單
        continue
    if d.get('mech') not in C.MECH or d.get('pi3') not in C.PI3 or r.get('R1') not in C.READ:
        bad.append(r.get('id'))
if stale_exc:
    warn(f'{len(stale_exc)} 列 exclude ≠ none，仍在資料檔中（重跑 merge_v6.py 會移到排除清單）：{stale_exc[:8]}')
if bad:
    warn(f'{len(bad)} 列沒有 derived 或代碼不在 codebook 中：{bad[:8]}')
if mism:
    warn(f'{len(mism)} 個 derived 值和 derive.py 重算結果不同（頁面照資料檔的 derived 顯示），例如 {mism[:4]}')
vers = sorted({r.get('codebook_version') for r in loops}, key=str)
if vers != [C.VERSION]:
    warn(f'資料中的 codebook_version 有 {vers}，頁面統計只用 {C.VERSION}')

exc_path = argval('--exc') or os.path.join(XAI, 'data', 'excluded_v6.json')
loop_exc_path = argval('--loop-exc') or os.path.join(XAI, 'data', 'excluded_loops_v6.json')
report_path = argval('--report') or MERGE_REPORT
preview_note = argval('--preview-note') or ''
exc = json.load(open(exc_path, encoding='utf-8'))
exc_loops = json.load(open(loop_exc_path, encoding='utf-8')) if os.path.exists(loop_exc_path) else []
screen = os.path.join(XAI, 'data', 'r20_screen.json')
if os.path.exists(screen):  # 排除清單多數沒有題名：從第二十輪的初篩紀錄補上（舊 integrate.py 的做法）
    tt = {x['id']: x.get('title', '') for x in json.load(open(screen, encoding='utf-8'))}
    exc = [dict(e, title=e.get('title') or tt.get(e['id'], '')) for e in exc]
# 舊路線名稱的排除類別改用第六版的規則名稱（意義相同：設計檔 B06 效率類的收錄門檻）
CAT_RENAME = {'C4 heuristic importance': 'efficiency threshold (B06)'}
exc = [dict(e, category=CAT_RENAME.get(e.get('category'), e.get('category'))) for e in exc]
# 理由文字中的舊路線代號也改成第六版的規則名稱（頁面會顯示 reason）；題名不改（例如 2611.xxxxx 的真實題名「C3: Speech-Guided KV Retrieval」）
REASON_RENAME = [('as C4 heuristic importance', 'under the B06 efficiency threshold'), ('C4 strict rule', 'B06 efficiency threshold')]
for e in exc:
    if isinstance(e.get('reason'), str):
        for a, b in REASON_RENAME:
            e['reason'] = e['reason'].replace(a, b)
assert not any(re.search(r'(?<![A-Za-z0-9_.#-])C[1-8](?![0-9A-Za-z_])', e.get('reason', '')) for e in exc), 'excluded reason 仍有舊路線代號'
pre = json.load(open(os.path.join(XAI, 'data', 'prelim.json'), encoding='utf-8'))

read_fulltext = audit_rows = None
if os.path.exists(report_path):
    aud = json.load(open(report_path, encoding='utf-8')).get('audit', {})
    ids = [r['id'] for r in loops if r.get('id') in aud]
    if ids:
        audit_rows = len(ids)
        read_fulltext = sum(1 for i in ids if aud[i].get('read_fulltext') is True)
    if audit_rows != len(loops):
        warn(f'merge_report.json 的標註紀錄只涵蓋 {audit_rows} / {len(loops)} 列（第二十二輪的讀原文列數依涵蓋的列計算）')

# loop id → 連結（新資料優先，舊資料 xai/data/loops.json 補；只讀不改）
LINK = {}
try:
    for r in json.load(open(os.path.join(XAI, 'data', 'loops.json'), encoding='utf-8')):
        LINK[r['id']] = r.get('link', '')
except FileNotFoundError:
    pass
for r in loops:
    if r.get('link'):
        LINK[r['id']] = r['link']

# ---------------------------------------------------------------- 設計檔
MD = rd(DESIGN)
MDL = MD.split('\n')


def md_tables():
    out, i = [], 0
    while i < len(MDL):
        if MDL[i].startswith('|') and i + 1 < len(MDL) and re.match(r'^\|[-| ]+\|$', MDL[i + 1]):
            hdr = tuple(c.strip() for c in MDL[i].strip().strip('|').split('|'))
            rows, j = [], i + 2
            while j < len(MDL) and MDL[j].startswith('|'):
                cells = [c.strip() for c in MDL[j].strip().strip('|').split('|')]
                assert len(cells) == len(hdr), ('設計檔表格欄數不符', j + 1, cells[:2])
                rows.append(cells)
                j += 1
            out.append((hdr, rows, i, j))
            i = j
        else:
            i += 1
    return out


TABLES = md_tables()


def table(*hdr):
    t = [x for x in TABLES if x[0] == hdr]
    assert len(t) == 1, ('設計檔找不到表格', hdr)
    return t[0]


def line_idx(pat, start=0):
    for i in range(start, len(MDL)):
        if re.match(pat, MDL[i]):
            return i
    raise AssertionError('設計檔找不到：' + pat)


def lines_between(start_pat, end_pat, inclusive=True):
    s = line_idx(start_pat)
    e = line_idx(end_pat, s + 1)
    return MDL[s if inclusive else s + 1:e]


CITE = [('Kundisch et al.', 'https://link.springer.com/article/10.1007/s12599-021-00723-x'),
        ('Albalak et al.', 'https://openreview.net/forum?id=XfHWcNTSHp'),
        ('Nauta et al. 2023', 'https://doi.org/10.1145/3583558')]


def dref(t):
    """設計檔的章節引用改寫成「§x」（第 07 節開頭說明 §x 指設計檔章節）。"""
    def f(m):
        nxt = m.string[m.end():m.end() + 1]
        return '§' + m.group(1) + (' ' if re.match(r'[一-鿿]', nxt) else '')
    t = re.sub(r'(?<![第\d.§])(?<!第 )(\d{1,2}) 節', f, t)   # 「第 05 節」是本頁節號，不改
    t = re.sub(r'(?<=[依見照與（、 ])([24]\.[1-5])(?=[ ）、，。」]|$)', r'§\1', t)
    return t


def xlinks(t):
    return re.sub(r'(?<![\w/.])x(\d{4}\.\d{4,5})((?:-s2|-\d)?)', lambda m: f'<a href="https://arxiv.org/abs/{m.group(1)}">x{m.group(1)}{m.group(2)}</a>', t)


def mdi(t, cites=True, x=True):
    """設計檔的行內 markdown → HTML（跳脫、粗體、程式碼、文獻連結、章節引用、arXiv 編號連結）。"""
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    t = re.sub(r'`(.+?)`', r'<code>\1</code>', t)
    if cites:
        for name, url in CITE:
            t = t.replace(name, f'<a href="{url}">{name}</a>', 1)
    t = dref(t)
    if x:
        t = xlinks(t)
    return t


def loop_refs(t):
    """§2.4 的「名稱（loop id）」改成連到原文的連結。"""
    t = html.escape(t, quote=False)

    def f(m):
        name, lid = m.group(1), m.group(2)
        url = LINK.get(lid) or (f'https://arxiv.org/abs/{lid[1:]}' if re.match(r'^x\d{4}\.\d{4,5}', lid) else '')
        if not url:
            warn(f'§2.4 的例子 {lid} 找不到連結')
            return m.group(0)
        sep = '' if m.string[m.end():m.end() + 1] in ('：', '，', '；', '') else '：'
        return f'<a href="{html.escape(url)}" title="loop id：{lid}">{name}</a>{sep}'
    t = re.sub(r'([^；：（）、，]+?)（([a-z0-9][a-z0-9.\-]*)）', f, t)
    return dref(t)


def mech_chips(t):
    return re.sub(r'(?<![#\w])(mech\.0[1-8])(?![\w])', r'<a class="chip" href="#\1">\1</a>', t)


def bullets(lines):
    """markdown 項目清單（可有一層子清單）→ list of (html, [sub html])."""
    items = []
    for ln in lines:
        if re.match(r'^- ', ln):
            items.append([ln[2:], []])
        elif re.match(r'^\s{2,}- ', ln) and items:
            items[-1][1].append(ln.strip()[2:])
        elif ln.strip() and items:
            items[-1][0] += ln.strip()
    return items


def ul(items, conv=mdi):
    return '<ul class="cbl">' + ''.join('<li>' + conv(a) + (('<ul>' + ''.join('<li>' + conv(s) + '</li>' for s in sub) + '</ul>') if sub else '') + '</li>' for a, sub in items) + '</ul>'


def html_table(hdr, rows, row_ids=None, cls='cbtable'):
    h = '<div class="card tbl"><table class="' + cls + '"><thead><tr>' + ''.join(f'<th>{c}</th>' for c in hdr) + '</tr></thead><tbody>'
    for k, r in enumerate(rows):
        rid = f' id="{row_ids[k]}"' if row_ids else ''
        h += f'<tr{rid}>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>'
    return h + '</tbody></table></div>'


# ---------------------------------------------------------------- 頁面
s = rd(os.path.join(XAI, 'index.v3.html'))

# 0. 代理 B 的文字替換（必須先做：每條 old 都要在 index.v3.html 中恰好出現一次）
try:
    import page_text_v6
except ModuleNotFoundError as e:
    if e.name != 'page_text_v6':
        raise
    warn('xai/v6/page_text_v6.py 不存在：沒有套用代理 B 的文字替換（頁首、第 00–02 節、第 03 節導言、第 08–09 節、頁尾仍是舊文字）')
else:
    s = page_text_v6.apply(s)
    print('applied page_text_v6.apply')


def sub1(pat, repl, flags=re.S, what=None):
    global s
    n = len(re.findall(pat, s, flags))
    assert n == 1, f'{what or pat[:70]}：應命中 1 次，實際 {n} 次'
    s = re.sub(pat, repl, s, count=1, flags=flags)


def rep1(old, new):
    global s
    n = s.count(old)
    assert n == 1, f'{old[:70]}：應命中 1 次，實際 {n} 次'
    s = s.replace(old, new)


# 1. 節號：插入第 05 節後，原 05–08 節改為 06–09
for sid, num in (('s-attr', '07'), ('s-adj', '06')):
    sub1(r'(<h2 id="' + sid + r'"><span class="n">)\d\d(</span>)', r'\g<1>' + num + r'\g<2>', what=sid)
for sid in ('s-map', 's-surveys'):
    sub1(r'(<h2 id="' + sid + r'">)<span class="n">\d\d</span>', r'\1', what=sid)

# 2. 第 03 節 --------------------------------------------------------
MECH_T = {r[0]: r for r in next(x for x in TABLES if x[0][:3] == ('代號', '名稱', '定義') and len(x[0]) == 4 and '試算數量' in x[0][3])[1]}
EX_T = {r[0]: r for r in table('類別', '例子', '近似反例（不屬於此類）')[1]}
SEC_T = {r[0]: r for r in table('類別', '第二層的值 ← 來源代碼')[1]}
assert list(MECH_T) == list(C.MECH), '設計檔 §2.1 的機制代碼和 codebook.MECH 不一致'
for code, (nm, _) in C.MECH.items():
    assert MECH_T[code][1] == nm, f'{code} 名稱不一致：設計檔 {MECH_T[code][1]}，codebook {nm}'
cards = []
for code in C.MECH:
    x = ('<dl><dt>第二層</dt><dd>' + mech_chips(mdi(SEC_T[code][1])) + '</dd>'
         '<dt>例子</dt><dd>' + mech_chips(loop_refs(EX_T[code][1])) + '</dd>'
         '<dt>近似反例</dt><dd>' + mech_chips(loop_refs(EX_T[code][2])) + '</dd></dl>'
         f'<p class="loopline mstat" data-mech="{code}" data-load>第 04 章資料載入中…</p>')
    cards.append({'id': code, 'n': C.MECH[code][0], 'm': 'core', 'ask': mdi(MECH_T[code][2]), 'w': [], 'x': x,
                  'fb': f'<span class="mread" data-mech="{code}" data-load>載入中…</span>'})
G3B = ('{ id: "3B", t: "3B Feedback to the model（survey 主體）：機制類別 mech.01–mech.08", r: [\n'
       + ',\n'.join('        ' + json.dumps(o, ensure_ascii=False) for o in cards) + '\n      ]}')
assert '</script' not in G3B

m = re.search(r'  var LAYERS = \[.*?\n  \];\n', s, re.S)
assert m, 'LAYERS 陣列'
blk = m.group(0)
blk, n = re.subn(r'\{ id: "3B".*?\n      \]\}', lambda _: G3B, blk, count=1, flags=re.S)
assert n == 1, '3B 群組'
# 背景路線圖代號：L1–L6 → S1–S6、M1–M5 → Q1–Q5、U1–U4 → H1–H4（代理 B 已改過的不受影響）
blk = re.sub(r'(id: ")L(\d(?:\.\d)?)(")', r'\1S\2\3', blk)
blk = re.sub(r'(t: ")L(\d) ', r'\1S\2 ', blk)
blk = re.sub(r'C\("L(\d\.\d)"\)', r'C("S\1")', blk)
blk = re.sub(r'(id: ")M(\d)(")', r'\1Q\2\3', blk)
blk = blk.replace('{ id: "M", t: "M ', '{ id: "Q", t: "Q ')
blk = re.sub(r'C\("M(\d)"\)', r'C("Q\1")', blk)
blk = re.sub(r'(id: ")U(\d)(")', r'\1H\2\3', blk)
blk = re.sub(r'C\("U(\d)"\)', r'C("H\1")', blk)
left = re.findall(r'C\("C(\d)"\)', blk)
if left:  # 代理 B 沒改到的舊路線 chip：依設計檔 §5「相當於舊代號」改連社群視圖
    warn(f'LAYERS 中還有 {len(left)} 個舊路線 chip（C1–C8），依設計檔 §5 改成 view.01–view.08')
    blk = re.sub(r'C\("C(\d)"\)', r'C("view.0\1")', blk)
# 第一層各組的對應讀數類別（設計檔 §12）
RD = {'S1': ['read.13'], 'S2': ['read.01', 'read.02'], 'S3': None, 'S4': ['read.03'],
      'S5': ['read.04', 'read.05', 'read.06', 'read.07', 'read.08', 'read.09'], 'S6': ['read.12'], 'S7': ['read.10', 'read.11']}


def rd_html(g):
    if RD[g] is None:
        return ('對應讀數類別：依收錄方法逐一對應（多為 ' + '、'.join(f'<a class="chip" href="#{c}" title="{C.READ[c][0]}">{c}</a>' for c in ('read.04', 'read.07', 'read.08')) + '）')
    return ('對應讀數類別：' + '、'.join(f'<a class="chip" href="#{c}">{c}</a> {html.escape(C.READ[c][0])}' for c in RD[g])
            + f'<span class="rdcount" data-reads="{",".join(RD[g])}"></span>')


# 代理 B 的組標題已附「（讀數類別 …）」；rd 列會再列一次（含連結與計數），所以標題裡的括號去掉，避免重複
blk, n = re.subn(r'\{ id: "(S\d)", t: "([^"]*)", r: \[', lambda mm: '{ id: "%s", t: "%s", rd: %s, r: [' % (mm.group(1), re.sub(r'（讀數類別[^）]*）', '', mm.group(2)), json.dumps(rd_html(mm.group(1)), ensure_ascii=False)), blk)
assert n in (6, 7), f'第一層應有 S1–S6 六組，實際 {n}'
has_s7 = 'id: "S7"' in blk
if has_s7:
    print('note: LAYERS 已有代理 B 的 S7 群組（S7.1、S7.2），沒有再加第 A 版的 S7')
S7 = ('      ]},\n      { id: "S7", t: "S7 Internal-state statistics", rd: ' + json.dumps(rd_html('S7'), ensure_ascii=False) + ', r: [\n'
      '        { id: "S7.1", n: "Attention &amp; activation statistics", m: "part", ask: "不依學得的方向，直接統計注意力分數、激活大小或頻率、相似度與距離，描述模型內部的計算。", w: ["s7sink", "s7massive"], fb: "依注意力或激活統計決定保留哪些 KV cache、剪枝或量化哪些元件 → " + C("mech.08") + C("mech.04") + C("mech.05") },\n'
      '        { id: "S7.2", n: "Internal uncertainty estimates", m: "part", ask: "由中間層狀態或注意力算出模型對這次輸出的不確定度或信心，不用最後輸出分布。", w: ["s7inside"], fb: "依內部不確定度決定要不要檢索（" + L("seakr") + "）→ " + C("mech.07") }\n'
      '      ]}')
if not has_s7:
    blk, n = re.subn(r'\n      \]\}(\n    \]\},\n    \{ id: "layer2")', lambda mm: '\n' + S7 + mm.group(1), blk, count=1)
    assert n == 1, '第一層結尾（加 S7）'
blk = re.sub(r'(id: "layer[123]", t: "[^"]+",) q: "[^"]+", groups:', r'\1 groups:', blk)
s = s.replace(m.group(0), blk)
with open(os.path.join(V6, 'field_map_v6.js'), encoding='utf-8') as f:
    map_script = f.read()
assert '</script' not in map_script
sub1(r'  var MK = .*?(?=  document.getElementById\("adjacent"\))',
     lambda _: map_script + '\n', what='替換路線圖渲染')
sub1(r'  var routes = document.querySelectorAll\("\.route"\).*?(?=\n\}\)\(\);)',
     '', what='移除舊路線圖篩選器')
# S7 的代表作（只在加第 A 版 S7 時需要；第 09 節會列出 W 的每一條，沒被引用的不加）
if not has_s7:
    rep1('  var W = {\n', '  var W = {\n'
         '    s7sink: ["StreamingLLM／attention sink（Xiao et al., ICLR 2024）", ax("2309.17453")], s7massive: ["Massive Activations（Sun et al., COLM 2024）", ax("2402.17762")],\n'
         '    s7inside: ["INSIDE（Chen et al., ICLR 2024）", ax("2402.03744")],\n')
# 代號對照（設計檔 §12）
L12 = table('代號', '定義', '對應讀數類別')
VT = table('代號', '名稱', '規則', '相當於舊代號')
# 舊代號 → 新代號、舊路線 → 社群視圖的對照與改代號的理由在代理 B 的第 03 節導言（page_text_v6 s03-intro）；這裡只放 §12 的新代號定義與讀數類別對應
L12_rows = [[mdi(c.replace('說明改為：', '').replace('第 05 節收錄的回饋 loop', '第 04 章收錄的回饋 loop'))
             for c in r] for r in L12[1] if not r[0].startswith('●')]
MAPCARD = ('<details class="chapter-disclosure"><summary>查第六版路線與讀數代號</summary>\n'
           '    <p>第一層的分組對應到表中的 R1。卡上的機制定義來自第六版 codebook，統計取自第 04 章資料。<a href="#s-taxo">第 02 章分類規則</a></p>\n'
           '    ' + html_table(['代號', '定義', '對應讀數類別'], L12_rows).replace('<div class="card tbl">', '<div class="tbl">') + '\n'
           '  </details>\n  ')

# 3. 第 04 節（整節替換）＋ 插入第 05 節 ---------------------------------
SEC04 = '''<section aria-labelledby="s-matrix">
  <h2 id="s-matrix"><span class="n">04</span>機制 × π3 closure</h2>
  <p>把第 04 章計入統計的 <span id="mx-n" data-load>…</span> 個 loop（A、B 級，codebook_version 為 <span class="cbv">…</span>；C 級不計）依機制類別與閉合度（依實作判定）放進同一張表。每格列出 loop 名稱，點名稱開原文；L2 附重讀的時間軸（period）；<span class="tag t-warn">⚠</span> 表示 π3 = L2、M3 ∈ {model parameters, add-on memory}、M2 含 loss term 或 reward / preference signal，且 U1 ∈ {training, post-hoc}（training 時 U6 須為 direct differentiable 或 RL / preference；post-hoc 亦納入），也就是讀數在更新後重讀、又進入被最佳化目標或編輯，模型可能學會騙過讀數的位置。比例只代表這批核實樣本，不代表整個領域。</p>
  <div class="card tbl"><table id="matrix" class="matrix"><thead><tr><th>機制</th><th><span class="tag t-open">L0</span> open-loop, preset</th><th><span class="tag t-l1">L1</span> open-loop, one measurement</th><th><span class="tag t-closed">L2</span> closed-loop（period）</th></tr></thead><tbody><tr><td colspan="4" data-load>資料載入中…</td></tr></tbody></table></div>
  <h3>依功能計數</h3>
  <p>閉合度依實作判定：同一個狀態相依算子在執行時套用（例如每個 token 做投影移除）和事先併進權重，可能拿到不同標籤。依功能計數時，static_equivalent = yes 且 realization = run-time operator 的 loop 改計為併進權重版本會得到的標籤：讀數在本模型上算 → L1，只在其他模型上算 → L0——例外是若 π3 = L2 來自建構階段的重讀（post-hoc 作業內重讀、沿用方法的逐層程序或推論期校準逐層重估／依序建構，且標記與 U1 相符），依功能計數仍維持 L2；其餘與依實作相同（第六版設計檔 §4.5）。括號內是依實作的數量。</p>
  <div class="card tbl"><table id="matrix-func"><thead><tr><th>機制</th><th><span class="tag t-open">L0</span></th><th><span class="tag t-l1">L1</span></th><th><span class="tag t-closed">L2</span></th><th>標籤改變的 loop</th></tr></thead><tbody><tr><td colspan="5" data-load>資料載入中…</td></tr></tbody></table></div>
  <div class="card" style="display:grid;gap:6px">
    <h3>從這張表看得出的事</h3>
    <ul id="matrix-notes" style="margin:0;padding-left:1.2em;display:grid;gap:4px"><li data-load>資料載入中…</li></ul>
  </div>
</section>
'''
SEC05 = rd(os.path.join(V6, 'papers_section_v6.html'))
sub1(r'<section aria-labelledby="s-matrix">.*?</section>\n', lambda _: SEC04 + '\n\n' + SEC05.rstrip('\n') + '\n', what='第 04 節')

# 4. 第 07 節（屬性框架）：由設計檔與 codebook 產生 ---------------------------
FIELD_KEYS = {'M1': ['M1'], 'M2': ['M2'], 'M3': ['M3'], 'R1／R1b': ['R1', 'R1b'], 'R2': ['R2'], 'R3': ['R3_form', 'R3_producer'],
              'R5': ['R5'], 'π1': ['pi1'], 'π2': ['pi2'], 'π3': ['pi3', 'period'], 'U1': ['U1'], 'U2': ['U2'], 'U3': ['U3'],
              'U4': ['U4'], 'U5': ['U5'], 'U6': ['U6_override'], 'site': ['site'], 'G1': ['G1'], 'modality': ['modality'],
              'behavior': ['behavior'], 'V1': ['V1'], 'V2': ['V2'], 'V3': ['V3'], 'O1': ['O1'], 'F1': ['F1'], 'N': ['N'],
              'grade': ['grade'], 'realization': ['realization'], 'static_equivalent': ['static_equivalent'], 'gen_operator': ['gen_operator'],
              'edit_read': ['edit_read'], 'remove_target': ['remove_target'], 'localize_only': ['localize_only'], 'exclude': ['exclude']}
DERIVED_VALUES = {'R4': ['contrastive direction', 'internal statistic', 'explicit method'], 'D2': ['permanent', 'transient', 'add-on', 'mixed'],
                  'D3': ['讀取端：' + ' · '.join(C.D3_READ_NAMES), '寫入端：' + ' · '.join(C.D3_WRITE_NAMES)], 'U6': C.U6,
                  'codebook_version': [C.VERSION]}
SUFFIX = {'R1b': '（次值）', 'R3_producer': '：producer', 'R3_form': '：form', 'period': '：period', 'U6_override': '（人工覆寫）', 'pi3': '（標註值）'}
FT = table('代號', '名稱', '角色', '定義與允許值')
DROP_IN_DEF = ['（目前 93% 為 fixed rule）']   # 設計檔中的手寫統計，頁面不列（統計一律由程式算）
FLABEL, ATTR = {}, []
for code, name, role, dfn in FT[1]:
    for d in DROP_IN_DEF:
        dfn = dfn.replace(d, '')
    keys = FIELD_KEYS.get(code, [])
    for k in keys:
        FLABEL[k] = ('R1b' if k == 'R1b' else code.split('／')[0]) + ' ' + name + SUFFIX.get(k, '')
    vals = []
    if code in DERIVED_VALUES:
        vals.append(('推導值：' if code == 'U6' else '') + html.escape(' · '.join(DERIVED_VALUES[code])))
    for k in keys:
        v, multi = C.ALL_ENUMS[k]
        v = [x for x in v if x != '']
        vals.append((f'<b>{k}</b>{"（可複選）" if multi else ""}：' if len(keys) > 1 or multi or code in DERIVED_VALUES else '') + html.escape(' · '.join(v)))
    ATTR.append([html.escape(code), html.escape(name), html.escape(role), mdi(dfn), '<br>'.join(vals) if vals else '<span class="muted">自由文字或書目</span>'])
for k in ('N_parent', 'U6_override_reason', 'boundary', 'uncertain', 'codebook_version'):
    FLABEL.setdefault(k, k)
FLABEL['U6_override_reason'] = 'U6_override_reason U6 覆寫理由'
FLABEL['N_parent'] = 'N_parent 拆列的原 id（inner 列：外層 id）'
missing_lab = [k for k in C.ALL_ENUMS if k not in FLABEL]
assert not missing_lab, ('§6 欄位表沒有涵蓋的代碼欄', missing_lab)
DT = table('代號', '規則')
DERIVED = [[mdi(a), mdi(b)] for a, b in DT[1]]
B8 = bullets(lines_between(r'^## 8\.', r'^\*\*已知邊界\*\*', inclusive=False))
assert [re.match(r'\*\*(B\d\d)', a).group(1) for a, _ in B8] == [f'B{i:02d}' for i in range(1, 21)], '設計檔 §8 應依序有 B01–B20'
RULES = [mdi(a) + (('<ul>' + ''.join('<li>' + mdi(x) + '</li>' for x in sub) + '</ul>') if sub else '') for a, sub in B8]


def jsarr(name, val):
    global s
    pat = r'  var ' + name + r' = \[.*?\n  \];\n' if name == 'DERIVED' else r'  var ' + name + r' = \[.*?\];\n'
    mm = re.search(pat, s, flags=re.S)
    assert mm, name
    js = json.dumps(val, ensure_ascii=False)
    assert '</script' not in js
    s = s[:mm.start()] + '  var ' + name + ' = ' + js + ';\n' + s[mm.end():]


jsarr('ATTR', ATTR)
jsarr('DERIVED', DERIVED)
jsarr('RULES', RULES)

# 4a. 第 07 節的靜態內容
mech_rows = [[f'<a class="chip" href="#{c}">{c}</a>', html.escape(r[1]), mdi(r[2])] for c, r in MECH_T.items()]
why = lines_between(r'^\*\*為什麼這樣定義\*\*', r'^### 2\.2')
why_p = mdi(why[0])
why_ol = '<ol class="cbl">' + ''.join('<li>' + mdi(re.sub(r'^\d+\.\s*', '', ln)) + '</li>' for ln in why[1:] if re.match(r'^\d+\.', ln)) + '</ol>'
mech_def = mdi(next(ln for ln in MDL[line_idx(r'^### 2\.1'):line_idx(r'^### 2\.2')] if ln.startswith('**機制 = ')))
T22 = table('直接寫入面（M2 代碼）', 'pre-training-data', 'training', 'post-hoc', 'inference')
t22_note = mdi(next(ln for ln in MDL[T22[3]:line_idx(r'^### 2\.3')] if ln.startswith('「—」')))
steps23 = '<ol class="cbl">' + ''.join('<li>' + mdi(re.sub(r'^\d+\.\s*', '', ln)) + '</li>' for ln in lines_between(r'^### 2\.3', r'^### 2\.4') if re.match(r'^\d+\.', ln)) + '</ol>'
T25 = table('類別', '第二層的值 ← 來源代碼')
site_line = mdi(next(ln for ln in MDL[T25[3]:line_idx(r'^## 3\.')] if ln.startswith('mech.05 另記')))
RT = table('代號', '名稱', '定義', '試算上下限')
for c, r in zip(C.READ, RT[1]):
    assert r[0] == c and r[1] == C.READ[c][0], f'設計檔 §3 與 codebook.READ 不一致：{r[0]} {r[1]}'
read_intro = mdi(MDL[line_idx(r'^## 3\.') + 1])
s3 = lines_between(r'^\*\*優先規則\*\*', r'^## 4\.')
s3_items = bullets(s3[1:])
DROP_RULE = 'R1 寫「linear direction / probe」的現有'   # 第四版資料的遷移指示（含手寫列數），不是讀者用的判定規則
prio = [it for it in s3_items if not it[0].startswith('**R4') and not it[0].startswith('**R5') and not it[0].startswith(DROP_RULE)]
r45 = [it for it in s3_items if it[0].startswith('**R4') or it[0].startswith('**R5')]
assert len(r45) == 2 and len(prio) == len(s3_items) - 3, '設計檔 §3 優先規則的結構改變了'
T43 = table('情形', '判定')
T44 = table('值', '定義')
v_intro = MDL[line_idx(r'^## 5\.') + 1]
assert '舊路線 C1–C8 停用。' in v_intro
v_intro = mdi(v_intro.replace('網頁公布視圖共現表', '網頁在第 05 章公布視圖共現表')).replace('舊路線 C1–C8 停用。', '<!--legacy-->舊路線 C1–C8 停用。<!--/legacy-->')
v_rows = [[f'<span class="chip">{r[0]}</span>', html.escape(r[1]), mdi(r[2]), '<!--legacy-->' + html.escape(r[3]) + '<!--/legacy-->'] for r in VT[1]]
flags = bullets(lines_between(r'^旗標判準', r'^## 6\.', inclusive=False))
roles = mdi(MDL[line_idx(r'^角色代號')]) + ' ' + mdi(MDL[line_idx(r'^分類與推導用到的欄位')])
stopped = mdi(MDL[line_idx(r'^停用：')])

# 將原本 SEC07 的規則與代號拆為「第 2 章：結構化規則與代號指南」＋「第 8 章：一致性檢驗與歷史沿革」
CH2_QUICK = f'''<section aria-labelledby="s-attr">
  <h2 id="s-attr">從一個例子開始判定</h2>
  <div class="card chapter-note">
    <h3>CAST 為什麼是 L1？</h3>
    <p>CAST 先在模型第一次處理 prompt 時，讀取指定層的 activation。接著計算它與預先建立的 condition vector 的相似度，並依門檻決定是否加上 behavior vector。這項介入直接改動推論時的 activation，因此記為 <code>mech.05</code>。後續生成 token 時沿用這個判斷，所以閉合度記為 <code>L1</code>。</p>
    <p class="muted"><a href="#s-closure">查看 L0、L1 和 L2 的判定</a> · <a href="https://arxiv.org/abs/2409.05907">CAST 原文，Figure 11</a></p>
  </div>

  <h3>標註流程</h3>
  <div class="rule-steps">
    <div class="rule-step"><span class="rs-num">1</span><b>確定要標哪個 loop</b><p>在主要實驗中找出符合第 01 章收錄條件的介入。不同機制或不同讀數類別等情形依拆列規則處理。</p></div>
    <div class="rule-step"><span class="rs-num">2</span><b>判讀數和機制</b><p>先找決定介入的 readout，再找改動直接寫入的位置與階段。</p></div>
    <div class="rule-step"><span class="rs-num">3</span><b>判閉合度</b><p>追蹤介入後的狀態、下一次讀取與下一次介入，依閉合度分頁的 <code>STEP 0–3</code> 判定。</p></div>
    <div class="rule-step"><span class="rs-num">4</span><b>記下證據和例外</b><p>記錄原文表圖或段落。若遇邊界情形，查 <code>B01–B20</code> 及各欄位的定義。</p></div>
  </div>

  <details class="card chapter-disclosure"><summary>查迴圈公式與代號速查</summary>
  <div class="card formula">s<sub>t</sub> = R(M<sub>t</sub>, x<sub>t</sub>)　readout：讀出訊號<br>u<sub>t</sub> = π(s<sub>t</sub>)　controller：決定介入<br>M<sub>t+1</sub> = U(M<sub>t</sub>, u<sub>t</sub>)　intervention：執行介入</div>

  <h3>代號與條文入口</h3>
  <div class="code-idx-grid">
    <button type="button" class="code-idx-card" data-ch2-tab="ch2-t-taxo">
      <span class="chip">mech.01–mech.08</span>
      <b>8 大機制類別（主分類一）</b>
      <p>依「直接寫入面 <code>M2</code> × 階段 <code>U1</code>」決定：涵蓋資料選擇、訓練目標、參數編輯、推論期內部／輸出／輸入改寫等。</p>
    </button>
    <button type="button" class="code-idx-card" data-ch2-tab="ch2-t-taxo">
      <span class="chip">read.01–read.13</span>
      <b>13 種讀數類別 R1（主分類二）</b>
      <p>模型內部讀出的訊號類型：從 gradient/attribution、linear probe、SAE latent、circuit、CoT monitor 到內部統計量。</p>
    </button>
    <button type="button" class="code-idx-card" data-ch2-tab="ch2-t-closure">
      <span class="chip">L0 · L1 · L2</span>
      <b>閉合度 π3 與 period（交叉軸）</b>
      <p><code>L0</code> 靜態預設、<code>L1</code> 單次依輸入調整、<code>L2</code> 寫入後於下游重讀再改；另公布依功能計數 <code>pi3_functional</code>。</p>
    </button>
    <button type="button" class="code-idx-card" data-ch2-tab="ch2-t-fields">
      <span class="chip">M · R · π · U</span>
      <b>核心迴圈結構欄位（§6）</b>
      <p>記錄模型狀態（<code>M1–M3</code>）、讀數聚合與依據（<code>R2–R5</code>）、控制律與主體（<code>π1–π2</code>）、介入操作與壓力（<code>U1–U6</code>）。</p>
    </button>
    <button type="button" class="code-idx-card" data-ch2-tab="ch2-t-fields">
      <span class="chip">G1 · V1–V3 · O1 · ⚠</span>
      <b>目標、驗證、核實等級與風險</b>
      <p><code>G1</code> 目標、<code>V1–V3</code> 驗證、<code>F1</code> 論文定位、<code>O1</code> 規避檢驗、<code>Grade A/B/C</code> 與程式推導的 <code>⚠</code> 規避風險標記。</p>
    </button>
    <button type="button" class="code-idx-card" data-ch2-tab="ch2-t-bounds">
      <span class="chip">B01–B20 · view.01–09</span>
      <b>邊界規則與 9 個社群視圖</b>
      <p>20 條固定邊界裁決（拆列、效率證據標註 <code>B06</code>、固定算子等）與可重疊的社群篩選視圖（<code>view.01–09</code>）。</p>
    </button>
  </div>

  </details>
  <details class="card chapter-disclosure"><summary>第六版手冊來源與版本沿革（v1 → {C.VERSION}）</summary>
    <div style="display:grid;gap:8px;margin-top:10px">
      <p>版本沿革：第一版與 Gemini 討論三輪定出；第二版是 30 篇試標兩輪後修訂；第三版改成依迴圈元件 M、R、π、U 組織欄位，並加上實驗與問題欄（E、P）；第四版依 Gemini 對第三版的挑錯、再逐條查證原文後修訂（π1 與 π2 分開、M3 改為 controlled state、加入 nested loop），2026-11-22 再補 F1 framing 與 O1 obfuscation check 兩欄；第五版（2026-11-22 設計草案）把機制改為由已標欄位推出的主分類、閉合度改照控制理論、舊路線改為可複選的社群標籤，2026-11-23 做盲測與審查後改寫成第六版，沒有用第五版標註資料；第六版（{C.VERSION}）定為兩個主分類（機制、讀數）加一個交叉軸（閉合度），所有分類值都用 codebook 固定的代碼，衍生欄由程式推出。框架、判定程序與邊界規則是本研究自訂的標準，不是文獻事實；第 08 章報告語言模型標註的一致程度，手冊版本維持 draft。</p>
      <p class="muted">本章所有表格與條文由組裝程式直接從第六版設計檔與 <code>codebook.py</code> 產生：機制類別（設計檔 §2）、讀數類別（§3）、閉合度（§4）、社群視圖（§5）、欄位（§6）、衍生欄與標記（§7）、邊界規則（§8 原文）。各機制類別的例子與近似反例（§2.4）見第 7 章路線卡。</p>
    </div>
  </details>
</section>'''

CH2_TAXO = f'''<section aria-labelledby="s-taxo">
  <h2 id="s-taxo"><span class="n">§2–§3</span>兩個主分類：機制類別（mech）與讀數類別（read）</h2>
  <h3>主分類一：機制類別（§2.1，每個 loop 單選）</h3>
  <p>{mech_def}</p>
  {html_table(['代號', '名稱', '定義'], mech_rows)}
  <div class="card" style="display:grid;gap:6px"><p>{why_p}</p>{why_ol}</div>

  <h3>直接寫入面（M2）× 階段（U1）→ 機制判定矩陣（§2.2）與步驟（§2.3）</h3>
  {html_table(list(T22[0]), [[mdi(c) for c in r] for r in T22[1]])}
  <div class="card" style="display:grid;gap:6px"><p class="muted">{t22_note}</p>{steps23}</div>

  <h3>機制第二層細分（§2.5）</h3>
  {html_table(list(T25[0]), [[f'<a class="chip" href="#{r[0]}">{r[0]}</a>', mdi(r[1])] for r in T25[1]])}
  <p class="muted">{site_line}</p>

  <h3>主分類二：讀數類別 R1（§3，每個 loop 單選）</h3>
  <p>{read_intro}</p>
  {html_table(['代號', '名稱', '定義'], [[f'<span class="chip">{r[0]}</span>', html.escape(r[1]), mdi(r[2])] for r in RT[1]], row_ids=[r[0] for r in RT[1]])}
  <div class="card" style="display:grid;gap:6px"><p><b>優先規則</b>（同時符合兩類時）：</p>{ul(prio)}{ul(r45)}</div>
</section>'''

CH2_CLOSURE_EXTRA = f'''<section aria-labelledby="s-closure-sub">
  <h2 id="s-closure-sub"><span class="n">§4.3–4.4</span>閉合度子規則與 period 值對照表</h2>
  <p class="muted">以下兩表整理閉合度判定常見特殊情形（設計檔 §4.3）與 L2 必填的 <code>period</code> 標準值（§4.4）。</p>
  {html_table(list(T43[0]), [[mdi(c) for c in r] for r in T43[1]])}
  {html_table(list(T44[0]), [[mdi(c) for c in r] for r in T44[1]])}
</section>'''

CH2_FIELDS = f'''<section aria-labelledby="s-fields">
  <h2 id="s-fields"><span class="n">§6–§7</span>全部欄位定義、允許代碼與衍生標記</h2>
  <h3>所有標註欄位與 codebook.py 代碼（§6）</h3>
  <p class="muted">{roles}最後一欄是 <code>codebook.py</code> 中這個欄位允許的代碼（機器版本，斜線寫成「 / 」）。</p>
  <div class="card tbl"><table id="attr-table"><thead><tr><th>代號</th><th>名稱</th><th>角色</th><th>定義與允許值（§6）</th><th>codebook.py 的代碼</th></tr></thead><tbody></tbody></table></div>
  <!--legacy--><p class="legacy-note">{stopped}</p><!--/legacy-->
  <h3>衍生欄與風險標記（§7，由程式自動推導，不另外標註）</h3>
  <div class="card tbl"><table id="derived-table"><thead><tr><th>代號</th><th>規則</th></tr></thead><tbody></tbody></table></div>
</section>'''

CH2_BOUNDS = f'''<section aria-labelledby="s-bounds">
  <h2 id="s-bounds"><span class="n">§5・§8</span>邊界規則 B01–B20 與社群視圖（view.01–09）</h2>
  <h3>邊界規則 B01–B20（§8 原文）</h3>
  <div class="card"><ol id="rules" style="margin:0;padding-left:1.3em;display:grid;gap:8px;list-style:none"></ol></div>
  <h3>社群視圖（§5，預先定義的篩選條件，可重疊，不是分類面向）</h3>
  <p>{v_intro}</p>
  {html_table(['代號', '名稱', '規則', '相當於舊代號'], v_rows, row_ids=[r[0] for r in VT[1]])}
  <div class="card" style="display:grid;gap:6px"><p><b>旗標判準</b></p>{ul(flags)}</div>
</section>'''

mm = re.search(r'<section aria-labelledby="s-attr">.*?</section>', s, re.S)
assert mm, 's-attr'
old_attr = mm.group(0)
lg = re.search(r'(<h3>試標結果.*?)\s*</section>$', old_attr, re.S)
assert lg, '舊版試標紀錄'
legacy = lg.group(1)
for a, b in (('<h3>試標結果（30 篇，2026-11-21）</h3>', '<h3>舊版手冊：試標結果（第二版手冊，30 篇，2026-11-21）</h3>'),
             ('<h3>v4 手冊的獨立重標（20 個 loop，2026-11-22）</h3>', '<h3>舊版手冊：第四版手冊的獨立重標（20 個 loop，2026-11-22）</h3>'),
             ('<h3>第二十一輪的獨立重標（第十輪之後新增的 loop 抽 20 個，2026-11-22）</h3>', '<h3>舊版手冊：第二十一輪的獨立重標（第四版手冊，第十輪之後新增的 loop 抽 20 個，2026-11-22）</h3>')):
    if legacy.count(a) == 1:
        legacy = legacy.replace(a, b)
    else:
        warn('舊版紀錄標題沒找到：' + a)
review_body = rd(os.path.join(V6, 'quality_section_v6.html')).replace('<!-- ARCHIVE -->', legacy)

# 4b. Google 風格頂欄 + 7 章左側導覽 Rail + Hero 搜尋入口 + 7 章一頁一章組裝 ----
TOPBAR = '''<div class="g-topbar" role="banner">
  <div class="g-topbar-in">
    <div class="g-top-left">
      <a class="g-brand" href="#ch=overview" data-ch-go="overview"><span class="g-brand-dot" aria-hidden="true"></span>XAI Feedback Survey <small class="cbv">v6.0-draft5</small></a>
      <span class="g-cur-ch" id="g-cur-ch">00｜導覽與核心迴圈</span>
    </div>
    <div class="g-topbar-right">
      <span class="g-top-hint muted">按 <kbd class="g-kbd">/</kbd> 快速搜尋</span>
      <button type="button" id="theme-btn" class="theme-btn" aria-label="切換深色／淺色主題">🌓 深淺切換</button>
    </div>
  </div>
</div>
<script>
(function(){
  try {
    var saved = localStorage.getItem("xai_theme");
    if (saved === "light" || saved === "dark") document.documentElement.setAttribute("data-theme", saved);
  } catch(e){}
  var btn = document.getElementById("theme-btn");
  if (btn) btn.addEventListener("click", function(){
    var cur = document.documentElement.getAttribute("data-theme");
    var isDark = cur === "dark" || (!cur && window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches);
    var nxt = isDark ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", nxt);
    try { localStorage.setItem("xai_theme", nxt); } catch(e){}
  });
})();
</script>'''

RAIL = '''<aside class="g-rail" id="g-rail" aria-label="章節目錄">
  <div class="g-rail-in">
    <div class="g-rail-title">9 章導覽</div>
    <nav class="g-rail-nav">
      <a href="#ch=overview" data-ch-go="overview" class="rail-active" aria-current="page"><span class="rn">00</span><span><b>導覽與核心迴圈</b><small>摘要・Hero 搜尋・迴圈圖</small></span></a>
      <a href="#ch=scope" data-ch-go="scope"><span class="rn">01</span><span><b>研究範圍與閱讀路線</b><small>收錄條件・統計樣本</small></span></a>
      <a href="#ch=closure" data-ch-go="closure"><span class="rn">02</span><span><b>如何判定一個 loop</b><small>案例・標註流程・正式規則</small></span></a>
      <a href="#ch=candidates" data-ch-go="candidates"><span class="rn">03</span><span><b>候選論文搜尋 <i class="rail-badge" id="rail-b-candidates"></i></b><small>探索可用於開發新 loop 的研究</small></span></a>
      <a href="#ch=explorer" data-ch-go="explorer" class="rail-hi"><span class="rn">04</span><span><b>論文檢索資料庫 <i class="rail-badge" id="rail-b-papers"></i></b><small>書目與標註搜尋・詳情</small></span></a>
      <a href="#ch=landscape" data-ch-go="landscape"><span class="rn">05</span><span><b>樣本分布與比較</b><small>讀圖・樣本篩選・交叉表</small></span></a>
      <a href="#ch=insights" data-ch-go="insights"><span class="rn">06</span><span><b>主要發現與證據限制</b><small>全樣本・規避風險・排除紀錄</small></span></a>
      <a href="#ch=field" data-ch-go="field"><span class="rn">07</span><span><b>與既有 XAI 研究的關係</b><small>相鄰方法・綜述對照・領域地圖</small></span></a>
      <a href="#ch=codebook" data-ch-go="codebook"><span class="rn">08</span><span><b>一致性與來源查核</b><small>模型盲標 κ・參考文獻</small></span></a>
    </nav>
  </div>
</aside>'''

HERO_SEARCH = '''  <div class="g-hero-search">
    <div class="g-pill-wrap g-hero-pill">
      <span class="g-search-ic" aria-hidden="true">🔍</span>
      <label class="sr-only" for="hero-q">直接搜尋論文庫</label>
      <input id="hero-q" type="search" placeholder="直接搜尋論文、方法、讀數或發表處（如 SAE L2、probe、venue:ICLR）…">
      <button type="button" id="hero-go" class="btn-primary-sm">搜尋論文</button>
    </div>
    <div class="g-hero-ctas">
      <a class="btn-tonal" href="#ch=explorer" data-ch-go="explorer">直接進入第 4 章：論文檢索資料庫 →</a>
      <a class="btn-ghost" href="#ch=closure" data-ch-go="closure">讀第 2 章：判定規則與全部代號指南</a>
      <a class="btn-ghost" href="#ch=landscape" data-ch-go="landscape">看第 5 章：全局圖表與矩陣</a>
    </div>
  </div>
</header>'''

sub1(r'<body>\s*\n<main>', lambda _: '<body>\n' + TOPBAR + '\n<div class="g-shell">\n' + RAIL + '\n<main id="top">', what='頂欄與左側導覽 Rail')
sub1(r'(<header style="display:grid;gap:12px">[\s\S]*?)</header>', lambda m: m.group(1) + HERO_SEARCH, what='Hero 搜尋入口')
sub1(
    r'(<h2 id="s-loop">[^\n]*</h2>)\n  <p>[^\n]*</p>',
    lambda _: '''<h2 id="s-loop"><span class="n">00</span>從 readout 到介入</h2>
  <p>論文檢索資料庫的每一列描述一個 loop。先從模型狀態 <b>M</b> 讀出訊號（<b>readout R</b>），由 <b>controller π</b> 決定怎麼介入，再由 <b>intervention U</b> 改變模型狀態、訓練、輸入或這次的輸出。</p>
  <div class="card chapter-note">
    <h3>Open-loop（開環）與 closed-loop（閉環）</h3>
    <p><strong>看這次介入造成的變化，是否會被讀回來，並影響同一個 loop 的下一次介入。</strong></p>
    <ul>
      <li><b>L0 · Open-loop（CAA 的做法）</b><br>先在正反範例上讀取 activations → 平均每對範例的差值，建立 steering vector → 生成時，在 prompt 後的每個 token 位置加上事先算好的向量（乘以選定係數）。<strong>向量來自範例資料，生成時直接套用。</strong> <a href="https://aclanthology.org/2024.acl-long.828.pdf#page=3">CAA §3，Eq. (1)</a> · <a href="https://aclanthology.org/2024.acl-long.828.pdf#page=1">Figure 1</a></li>
      <li><b>L1 · Open-loop（ReDiverse-TF 的做法）</b><br>讀取 teacher 的 activations → 決定要加什麼向量 → 在 student 第一步加向量 → student 照常完成後續去噪。 <a href="https://arxiv.org/html/2611.18550#S4.SS2">ReDiverse-TF §4.2</a></li>
      <li><b>L2 · Closed-loop（P-PINN 的做法）</b><br>讀取目前網路的 activations → 算 neuron 的 importance score → 剪掉分數最高的一批 neuron → <strong>在已剪過的網路上重新讀取 activations、重算分數</strong> → <strong>依新分數決定下一輪剪哪些 neuron</strong>。Algorithm 1 的第 8–9 行讀取並打分，第 10–11 行選擇並剪枝，第 12 行回到下一輪。 <a href="https://arxiv.org/html/2602.19967v1#S3.SS4">P-PINN §3.4，Algorithm 1 Part II</a></li>
    </ul>
    <p>切換下方的迴圈圖，比較 readout 只用於分析、用於介入，以及介入後再回讀的三種情形。 <a href="#s-closure">查看第 02 章的 closure 判定規則</a></p>
  </div>''',
    what='第 00 章 closure 說明',
)
rep1('但之後不再讀', '未回饋到下次介入')
rep1('有讀數、控制器和寫入，但寫入之後沒有讀取再影響寫入（左邊虛線）。L0（事先決定、所有單位共用）與 L1（每個單位依自己的量測決定一次）都屬於開環。',
     '介入事先決定（L0），或依當下讀數決定（L1）。這次介入造成的變化沒有被讀回來用於決定後續介入。')
sub1(r'</head>', lambda _: '<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 32 32\'%3E%3Ccircle cx=\'16\' cy=\'16\' r=\'14\' fill=\'%231a73e8\'/%3E%3Ctext x=\'16\' y=\'21\' text-anchor=\'middle\' font-size=\'15\' font-family=\'sans-serif\' font-weight=\'700\' fill=\'white\'%3EX%3C/text%3E%3C/svg%3E">\n</head>', what='favicon')
sub1(r'</main>', lambda _: '  <a class="btt" href="#top" aria-label="回到頁面頂端">↑ 頂端</a>\n</main>\n</div>', what='回到頂端按鈕與 g-shell 結尾')

# 4c. 將 <main> 內所有區塊依內容重編為 7 個獨立章節頁（一頁一章） ----------------
m_main = re.search(r'(<main id="top">)([\s\S]*?)(  <a class="btt"[\s\S]*?</main>)', s)
assert m_main, '找不到 <main id="top"> 區塊'
main_inner = m_main.group(2)

def pop_sec(pat, name):
    m = re.search(pat, main_inner)
    assert m, f'分章組裝找不到區塊：{name}'
    return m.group(0)

blk_header = pop_sec(r'<header style="display:grid;gap:12px">[\s\S]*?</header>', 'header')
blk_loop = pop_sec(r'<section aria-labelledby="s-loop">[\s\S]*?</section>', 's-loop')
blk_def = pop_sec(r'<section aria-labelledby="s-def">[\s\S]*?</section>', 's-def')
blk_closure = pop_sec(r'<section aria-labelledby="s-closure">[\s\S]*?</section>', 's-closure')
blk_map = pop_sec(r'<section aria-labelledby="s-map">[\s\S]*?</section>', 's-map')
blk_matrix = pop_sec(r'<section aria-labelledby="s-matrix">[\s\S]*?</section>', 's-matrix')
blk_adj = pop_sec(r'<section aria-labelledby="s-adj">[\s\S]*?</section>', 's-adj')
blk_surveys = pop_sec(r'<section aria-labelledby="s-surveys">[\s\S]*?</section>', 's-surveys')

legacy_map_codes = re.search(r'<!--legacy-->[\s\S]*?<!--/legacy-->', blk_map)
assert legacy_map_codes, '找不到舊版路線代號'
old_map_legend = re.search(r'    <div class="card legend">[\s\S]*?    </div>\s+  </div>\s+  <div class="tiles" id="tiles"></div>', blk_def)
assert old_map_legend, '找不到舊版路線圖圖例'
blk_def = blk_def[:old_map_legend.start()] + blk_def[old_map_legend.end():]
blk_def = blk_def.replace('  <div class="legend-wrap">\n', '', 1)
blk_def = blk_def.replace('<h2 id="s-def"><span class="n">01</span>收錄定義與標記</h2>', '<h2 id="s-def">什麼會收進 survey？</h2>', 1)
scope_routes = '''<section aria-labelledby="s-reading">
  <h2 id="s-reading">選一條閱讀路線</h2>
  <div class="chapter-paths">
    <div class="card chapter-note">
      <h3>先看全貌 <small class="muted">Top-down</small></h3>
      <p>想知道這批研究最常怎麼介入、結果能推到哪裡，先讀樣本分布，再看主要發現與限制。遇到不熟的代號時，再回判定規則。</p>
      <p><a href="#ch=landscape">05 樣本分布</a> → <a href="#s5-p-findings">06 主要發現</a> → <a href="#ch=field">07 文獻對照</a> → <a href="#ch=codebook">08 查核證據</a></p>
    </div>
    <div class="card chapter-note">
      <h3>先看一筆怎麼判 <small class="muted">Bottom-up</small></h3>
      <p>想學會自己判定或核對一筆標註，先看第 02 章的案例，再到論文庫檢查原文證據，最後回到圖表比較。</p>
      <p><a href="#s-attr">02 判定案例</a> → <a href="#ch=explorer">04 論文庫</a> → <a href="#ch=landscape">05 回到整體分布</a></p>
    </div>
  </div>
</section>'''
scope_grades = '''<section class="card chapter-note" aria-labelledby="s-stat-scope">
  <h2 id="s-stat-scope">哪些列進入圖表？</h2>
  <p><b>A／B／C</b> 描述原文的核實範圍。A 涵蓋方法與各實驗表，B 涵蓋方法與有數字的主要結果，C 只核實機制。</p>
  <p>論文庫可查 A、B、C 三級的 loop。第 05–06 章的統計採用同一 codebook 版本的 A／B 級 loop。</p>
  <p class="muted">完整核實定義見<a href="#s-fields">欄位定義</a>。效率類的證據標註見<a href="#s-bounds">邊界規則 B06</a>。</p>
</section>'''
field_intro = '''<section class="card chapter-note" aria-labelledby="s-field-position">
  <h2 id="s-field-position">同一個概念預測，可以怎麼用？</h2>
  <p>以鳥種辨識為例，concept bottleneck model 可以先預測鳥喙形狀等人定義的概念，再用概念輔助分類。<a href="https://arxiv.org/abs/2610.23421">Res-SCBM 原文</a></p>
  <div class="chapter-paths">
    <div class="card chapter-note">
      <h3>查看概念值</h3>
      <p>研究者查看個案的概念預測，分類仍沿用原本的概念值。這是用解釋來檢視預測的情境。</p>
    </div>
    <div class="card chapter-note">
      <h3>修正概念後重新預測</h3>
      <p>Res-SCBM 在測試實驗中隨機挑選概念，用資料集的標註模擬修正，再以 Gaussian conditioning 更新與修正概念統計相依的 residual 表徵。分類器用更新後的表徵重新預測。<a href="https://arxiv.org/abs/2610.23421">Res-SCBM §3.2、Appendix A.3</a></p>
    </div>
  </div>
  <p>本 survey 收錄第二種用法。這個案例的 <b>readout</b> 是模型預測的概念值（<code>read.13</code>），<b>intervention</b> 直接改動的是推論中的表徵（<code>mech.05</code>）。<a href="#s-def">收錄條件</a> · <a href="#s-taxo">讀數與機制定義</a></p>
</section>'''
field_adj = blk_adj.replace(
    '<h2 id="s-adj"><span class="n">06</span>相鄰但不收錄（背景脈絡）</h2>',
    '<h2 id="s-adj">改動是由什麼訊號決定的？</h2>', 1).replace(
    '<div class="refs" id="adjacent"></div>',
    '<details class="card chapter-disclosure"><summary>查相鄰方法與代表論文</summary>\n'
    '    <div class="refs" id="adjacent"></div>\n  </details>', 1)
field_surveys = blk_surveys.replace(
    '<h2 id="s-surveys">既有綜述怎麼分類</h2>',
    '<h2 id="s-surveys">Dynamic steering 怎麼對應 L1 和 L2？</h2>', 1)
field_map = f'''<section aria-labelledby="s-map">
  <h2 id="s-map">從 XAI 路線圖找相關研究</h2>
  <p>依研究問題查訊號來源、驗證方法或應用。同一篇論文可以出現在多個位置。</p>
  <details class="card chapter-disclosure xai-map">
    <summary>展開路線圖與篩選器</summary>
    <div class="map-content">
      <nav id="map-nav" aria-label="選擇研究問題">
        <button type="button" data-layer="layer1" aria-controls="layer1" aria-pressed="true"><b>訊號從哪裡來？</b><span>查概念、attribution、probe 等訊號</span></button>
        <button type="button" data-layer="layer2" aria-controls="layer2" aria-pressed="false"><b>怎麼驗證訊號？</b><span>查 faithfulness、規避風險與使用者研究</span></button>
        <button type="button" data-layer="layer3" aria-controls="layer3" aria-pressed="false"><b>訊號用在哪裡？</b><span>查外部用途或本 survey 的八種介入</span></button>
      </nav>
      <p class="map-example">以本章的鳥種辨識為例，可以先查<a href="#S1.2">模型如何讀出概念值</a>，再查<a href="#mech.05">如何在推論時修正概念值</a>。</p>
      <div class="map-toolbar" role="search" aria-label="篩選目前的路線圖">
        <label>搜尋本層<input type="search" id="map-query" placeholder="輸入方法、代號或代表作"></label>
        <label id="map-group-field">分類<select id="map-group"></select></label>
        <button type="button" id="map-reset" hidden>清除篩選</button>
      </div>
      <p id="map-status" class="map-status" role="status"></p>
      <p id="map-empty" class="map-empty" role="status" hidden>這一層沒有符合的路線。可清除篩選，或選另一個研究問題。</p>
      <div id="layers"></div>
      <div class="map-reference">
        <a href="#map-nav">回到路線圖篩選器</a>
        {MAPCARD}
        {legacy_map_codes.group(0)}
      </div>
    </div>
  </details>
</section>'''
field_body = '\n\n'.join((field_intro, field_adj, field_surveys, field_map))

m_p5 = re.search(r'<section id="s-papers"[^>]*>[\s\S]*?<!-- SPLIT:CH4_STATS -->([\s\S]*?)<!-- SPLIT:CH5_INSIGHTS -->([\s\S]*?)<!-- SPLIT:DRAWER -->([\s\S]*?</aside>)', main_inner)
assert m_p5, '找不到 papers_section_v6 的分章切點'
blk_ch3_papers = re.search(r'<section id="s-papers"[^>]*>[\s\S]*?(?=<!-- SPLIT:CH4_STATS -->)', main_inner).group(0).strip()
blk_ch4_stats = m_p5.group(1).strip()
blk_ch5_insights = m_p5.group(2).strip()
blk_drawer = m_p5.group(3).strip()

blk_ch2_rules = f'''<div class="ws-tabs" id="ch2-tabs" role="tablist" aria-label="第 2 章規則指南分頁">
  <button type="button" role="tab" id="ch2-t-quick" aria-selected="true" aria-controls="ch2-p-quick">1. 案例與標註流程</button>
  <button type="button" role="tab" id="ch2-t-taxo" aria-selected="false" aria-controls="ch2-p-taxo">2. 機制與讀數（mech・read）</button>
  <button type="button" role="tab" id="ch2-t-closure" aria-selected="false" aria-controls="ch2-p-closure">3. 閉合度判定（L0–L2・測驗）</button>
  <button type="button" role="tab" id="ch2-t-fields" aria-selected="false" aria-controls="ch2-p-fields">4. 全部欄位與衍生標記（M・R・π・U・⚠）</button>
  <button type="button" role="tab" id="ch2-t-bounds" aria-selected="false" aria-controls="ch2-p-bounds">5. 邊界規則（B01–B20）與視圖</button>
</div>
<div class="ws-panel" id="ch2-p-quick" role="tabpanel" aria-labelledby="ch2-t-quick">{CH2_QUICK}</div>
<div class="ws-panel" id="ch2-p-taxo" role="tabpanel" aria-labelledby="ch2-t-taxo" hidden>{CH2_TAXO}</div>
<div class="ws-panel" id="ch2-p-closure" role="tabpanel" aria-labelledby="ch2-t-closure" hidden>{blk_closure}\n\n{CH2_CLOSURE_EXTRA}</div>
<div class="ws-panel" id="ch2-p-fields" role="tabpanel" aria-labelledby="ch2-t-fields" hidden>{CH2_FIELDS}</div>
<div class="ws-panel" id="ch2-p-bounds" role="tabpanel" aria-labelledby="ch2-t-bounds" hidden>{CH2_BOUNDS}</div>'''

CHAPTER_DEFS = [
    ('overview', '00', '導覽與核心迴圈', '先看模型如何讀出訊號、決定怎麼介入，再執行介入。', blk_header + '\n\n' + blk_loop, False),
    ('scope', '01', '研究範圍與閱讀路線', '每列記錄一個用 readout 參與改動模型、訓練、輸入或輸出的 loop。', scope_routes + '\n\n' + blk_def + '\n\n' + scope_grades, True),
    ('closure', '02', '如何判定一個 loop', '用一筆案例走過判定流程，再查機制、readout、閉合度和邊界規則。', blk_ch2_rules, True),
    ('candidates', '03', '候選論文搜尋', '從候選論文找可參考的方法與相關研究。', '<div id="candidate-search-host"></div>', True),
    ('explorer', '04', '論文檢索資料庫', '查 2024 年起的論文，了解每個回饋 loop 的方法與證據。', blk_ch3_papers, True),
    ('landscape', '05', '樣本分布與比較', '比較目前篩選結果中的介入機制、讀數與閉合度。', blk_ch4_stats + '\n\n'
     + '<details class="card chapter-disclosure"><summary>按機制與閉合度查全樣本的原文</summary>\n' + blk_matrix + '\n</details>', True),
    ('insights', '06', '主要發現與證據限制', '用完整統計樣本解讀主要發現，再追查規避檢驗或收錄決定。', blk_ch5_insights, True),
    ('field', '07', '與既有 XAI 研究的關係', '用案例理解收錄邊界，再對照其他綜述的術語與 XAI 路線圖。', field_body, True),
    ('codebook', '08', '一致性與來源查核', '看盲標結果如何解讀，並跟著一筆論文紀錄查回原文。', review_body, True),
]

ch_html = []
for idx, (cid, cnum, ctitle, cdesc, cbody, show_banner) in enumerate(CHAPTER_DEFS):
    banner = (f'<div class="ch-banner"><span class="ch-kicker">章節 {cnum}（第 {idx+1} / {len(CHAPTER_DEFS)} 頁）</span>'
              f'<h1>{ctitle}</h1><p class="lead">{cdesc}</p></div>\n') if show_banner else ''
    prev_btn = (f'<button type="button" class="ch-pg-btn" data-ch-go="{CHAPTER_DEFS[idx-1][0]}">'
                f'<small>← 上一章</small><b>{CHAPTER_DEFS[idx-1][1]}｜{CHAPTER_DEFS[idx-1][2]}</b></button>') if idx > 0 else '<span></span>'
    next_btn = (f'<button type="button" class="ch-pg-btn ch-pg-next" data-ch-go="{CHAPTER_DEFS[idx+1][0]}">'
                f'<small>下一章 →</small><b>{CHAPTER_DEFS[idx+1][1]}｜{CHAPTER_DEFS[idx+1][2]}</b></button>') if idx + 1 < len(CHAPTER_DEFS) else '<span></span>'
    hid = '' if idx == 0 else ' hidden'
    ch_html.append(f'<div class="ch-page" id="ch-{cid}" data-ch="{cid}"{hid}>\n{banner}{cbody}\n<nav class="ch-pager" aria-label="章節上下頁">{prev_btn}{next_btn}</nav>\n</div>')

new_main = m_main.group(1) + '\n' + '\n\n'.join(ch_html) + '\n\n' + blk_drawer + '\n' + m_main.group(3)
s = s[:m_main.start()] + new_main + s[m_main.end():]

# 5. 代碼表與 papers_v6.js -------------------------------------------------
KAPPA_PATH = os.path.join(ROOT, 'handoff', 'checks', 'r25_agree', 'kappa.json')
KAPPA = None
if os.path.exists(KAPPA_PATH):
    _kd = json.load(open(KAPPA_PATH, encoding='utf-8'))
    KAPPA = {
        'n_sample': _kd.get('n_sample'),
        'n_both_coded': _kd.get('n_both_coded'),
        'n_paired_final': _kd.get('n_paired_final'),
        'reference_label': _kd.get('reference_label'),
        'coder1_vs_coder2': {k: {x: v[x] for x in ('kappa', 'macro_code_kappa', 'agree', 'exact_set_agree', 'ci95', 'ci95_macro', 'n') if x in v}
                             for k, v in (_kd.get('coder1_vs_coder2') or {}).items()},
        'coder1_vs_data': {k: {x: v[x] for x in ('kappa', 'macro_code_kappa', 'n') if x in v}
                           for k, v in (_kd.get('coder1_vs_data') or {}).items()},
        'coder2_vs_data': {k: {x: v[x] for x in ('kappa', 'macro_code_kappa', 'n') if x in v}
                           for k, v in (_kd.get('coder2_vs_data') or {}).items()},
    }
    # 每次重算 κ 另存一份附表（unpaired_review_<版本>.json），只採用與 kappa.json 比對同一份正式資料的那份。
    _appendices = []
    for _appendix_path in sorted(glob.glob(os.path.join(os.path.dirname(KAPPA_PATH), 'unpaired_review_*.json'))):
        with open(_appendix_path, encoding='utf-8') as _file:
            _appendix = json.load(_file)
        if _appendix.get('reference_sha256') == _kd.get('reference_sha256'):
            _appendices.append(_appendix)
    if len(_appendices) > 1:
        raise ValueError('有多份 κ 附表對應同一份正式資料')
    if _kd.get('missing_final') and not _appendices:
        print('warning: 找不到對應 kappa.json 的未配對附表，第 08 章不列附表')
    for _appendix in _appendices:
        _appendix_rows = _appendix['rows']
        if [row['loop_id'] for row in _appendix_rows] != _kd['missing_final']:
            raise ValueError('κ 附表與未配對的 loop ID 不符')
        KAPPA['unpaired'] = [
            {key: row[key] for key in ('loop_id', 'disposition', 'appendix_note')}
            for row in _appendix_rows
        ]

SECOND03 = []
for _, lab in C.SECOND_03:
    if lab not in SECOND03:
        SECOND03.append(lab)
CB = {
    'VERSION': C.VERSION,
    'MECH': {k: list(v) for k, v in C.MECH.items()}, 'READ': {k: list(v) for k, v in C.READ.items()}, 'VIEWS': C.VIEWS,
    'SECOND': {m: [lab for _, lab in v] for m, v in C.SECOND.items()}, 'SECOND02': ['differentiable loss', 'RL／preference reward'], 'SECOND03': SECOND03,
    'ORD': {'U1': C.U1, 'U2': C.U2, 'U6': C.U6, 'R2': C.R2, 'M3': C.M3, 'G1': C.G1, 'MOD': C.MODALITY, 'BEH': C.BEHAVIOR, 'V1': C.V1,
            'PI1': C.PI1, 'PI2': C.PI2, 'F1': C.F1, 'GRADE': C.GRADE, 'R4': ['explicit method', 'contrastive direction', 'internal statistic'],
            'PERIOD': C.PERIOD, 'O1': C.O1, 'R5': C.R5},
    'FIELDS': list(C.ALL_ENUMS) + ['N_parent', 'U6_override_reason', 'boundary', 'uncertain', 'codebook_version'],
    'FLABEL': FLABEL,
    'BUILD': {'data': DATA_KIND, 'read_fulltext': read_fulltext, 'audit_rows': audit_rows, 'preview_note': preview_note, 'built': datetime.date.today().isoformat()},
    'KAPPA': KAPPA,
}
cbjs = json.dumps(CB, ensure_ascii=False).replace('</', '<\\/')
sub1(r'</main>\s*\n</div>\s*\n<script>', lambda _: '</main>\n</div>\n\n<script>window.__CB = ' + cbjs + ';</script>\n<script>', what='main script')
js = rd(os.path.join(V6, 'papers_v6.js'))
assert '</script' not in js
sub1(r'\n\}\)\(\);\s*\n</script>\s*\n</body>', lambda _: '\n' + js.rstrip('\n') + '\n})();\n</script>\n</body>', what='main IIFE 結尾')

# 6. CSS（Google Material Design 3 + Scholar / Dataset Search / PAIR 風格）----
CSS = ''':root{
  --bg:#f8f9fa;--surface:#ffffff;--surface-2:#f1f3f4;--ink:#202124;--muted:#5f6368;--line:#dadce0;
  --accent:#1a73e8;--accent-bg:#e8f0fe;--core:#137333;--core-bg:#e6f4ea;
  --part:#b06000;--part-bg:#fef7e0;--adj:#1a73e8;--adj-bg:#e8f0fe;--nil:#5f6368;--nil-bg:#f1f3f4;
  --lp-none:#5f6368;--lp-none-bg:#f1f3f4;--lp-open:#b06000;--lp-open-bg:#fef7e0;
  --lp-l1:#1a73e8;--lp-l1-bg:#e8f0fe;--lp-closed:#137333;--lp-closed-bg:#e6f4ea;
  --warn:#c5221f;--warn-bg:#fce8e6;
  --elev-1:0 1px 2px rgba(60,64,67,.12),0 1px 3px 1px rgba(60,64,67,.06);
  --elev-2:0 2px 6px 2px rgba(60,64,67,.12),0 1px 2px rgba(60,64,67,.16);
  --font-display:"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;
}
@media(prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#131314;--surface:#1e1f20;--surface-2:#282a2c;--ink:#e3e3e3;--muted:#c4c7c5;--line:#3c4043;
  --accent:#8ab4f8;--accent-bg:#1a2d4a;--core:#81c995;--core-bg:#132a1d;
  --part:#fdd663;--part-bg:#33270d;--adj:#8ab4f8;--adj-bg:#1a2d4a;--nil:#c4c7c5;--nil-bg:#282a2c;
  --lp-none:#c4c7c5;--lp-none-bg:#282a2c;--lp-open:#fdd663;--lp-open-bg:#33270d;
  --lp-l1:#8ab4f8;--lp-l1-bg:#1a2d4a;--lp-closed:#81c995;--lp-closed-bg:#132a1d;
  --warn:#f28b82;--warn-bg:#3b1918;
  --elev-1:0 1px 2px rgba(0,0,0,.35);--elev-2:0 4px 12px rgba(0,0,0,.45);
}}
:root[data-theme="dark"]{
  --bg:#131314;--surface:#1e1f20;--surface-2:#282a2c;--ink:#e3e3e3;--muted:#c4c7c5;--line:#3c4043;
  --accent:#8ab4f8;--accent-bg:#1a2d4a;--core:#81c995;--core-bg:#132a1d;
  --part:#fdd663;--part-bg:#33270d;--adj:#8ab4f8;--adj-bg:#1a2d4a;--nil:#c4c7c5;--nil-bg:#282a2c;
  --lp-none:#c4c7c5;--lp-none-bg:#282a2c;--lp-open:#fdd663;--lp-open-bg:#33270d;
  --lp-l1:#8ab4f8;--lp-l1-bg:#1a2d4a;--lp-closed:#81c995;--lp-closed-bg:#132a1d;
  --warn:#f28b82;--warn-bg:#3b1918;
  --elev-1:0 1px 2px rgba(0,0,0,.35);--elev-2:0 4px 12px rgba(0,0,0,.45);
}

html,body{max-width:100%;overflow-x:clip}
.card{border-radius:12px;box-shadow:var(--elev-1)}
.card,.tbl,.card.tbl,.g-shell>*,.g-results-col,.ws-panel{min-width:0;max-width:100%}
.tbl{overflow-x:auto;-webkit-overflow-scrolling:touch}
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap}

/* 1. Google Topbar & Developers Left Sticky Rail（7 章一頁一章） */
.g-topbar{background:var(--surface);border-bottom:1px solid var(--line)}
.g-topbar-in{max-width:1440px;margin:0 auto;padding:10px clamp(14px,3vw,32px);display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.g-top-left{display:flex;align-items:center;gap:10px;flex-wrap:wrap;min-width:0}
.g-brand{display:inline-flex;align-items:center;gap:8px;font-weight:700;text-decoration:none;color:var(--ink);font-size:.98rem;white-space:nowrap}
.g-brand-dot{width:10px;height:10px;border-radius:50%;background:var(--accent);display:inline-block}
.g-brand small{font-family:var(--font-mono);font-size:.76rem;color:var(--accent);background:var(--accent-bg);padding:1px 7px;border-radius:999px;font-weight:600}
.g-cur-ch{font-size:.82rem;color:var(--muted);padding-left:10px;border-left:1px solid var(--line);white-space:nowrap}
@media(max-width:720px){.g-cur-ch{display:none}}
.g-topbar-right{display:flex;align-items:center;gap:10px}
.g-top-hint{font-size:.8rem}
@media(max-width:600px){.g-top-hint{display:none}}
.theme-btn{font:inherit;font-size:.82rem;padding:5px 12px;border:1px solid var(--line);border-radius:999px;background:var(--surface);color:var(--ink);cursor:pointer;white-space:nowrap}
.theme-btn:hover{background:var(--surface-2)}

.g-shell{max-width:1440px;margin:0 auto;display:grid;grid-template-columns:236px minmax(0,1fr);align-items:start}
.g-shell main{max-width:none;width:100%;margin:0;padding:26px clamp(16px,3vw,36px) 64px;display:grid;gap:28px;min-width:0}
.g-rail{position:sticky;top:0;max-height:100vh;overflow-y:auto;padding:22px 10px 24px 14px;border-right:1px solid var(--line)}
.g-rail-title{font-size:.74rem;font-weight:700;letter-spacing:.04em;color:var(--muted);padding:0 10px 10px;text-transform:uppercase}
.g-rail-nav{display:grid;gap:4px}
.g-rail-nav a{display:flex;align-items:flex-start;gap:9px;font-size:.84rem;text-decoration:none;color:var(--muted);padding:8px 10px;border-radius:10px;line-height:1.35}
.g-rail-nav a .rn{font-family:var(--font-mono);font-size:.74rem;font-weight:700;opacity:.7;min-width:20px;padding-top:2px}
.g-rail-nav a span{display:grid;gap:1px;min-width:0}
.g-rail-nav a b{font-weight:600;color:var(--ink);font-size:.86rem}
.g-rail-nav a small{font-size:.73rem;color:var(--muted)}
.g-rail-nav a:hover{background:var(--surface-2)}
.g-rail-nav a.rail-hi b{color:var(--accent)}
.g-rail-nav a.rail-active{background:var(--accent-bg);color:var(--accent)}
.g-rail-nav a.rail-active b,.g-rail-nav a.rail-active .rn{color:var(--accent);font-weight:700;opacity:1}
.rail-badge{font-style:normal;font-family:var(--font-mono);font-size:.7rem;padding:0 6px;border-radius:999px;background:var(--accent-bg);color:var(--accent);margin-left:4px}
@media(max-width:1120px){
  .g-shell{grid-template-columns:minmax(0,1fr)}
  .g-rail{position:static;max-height:none;border-right:0;border-bottom:1px solid var(--line);background:var(--surface);padding:8px clamp(12px,3vw,24px);overflow-x:auto}
  .g-rail-title{display:none}
  .g-rail-nav{display:flex;gap:6px;white-space:nowrap}
  .g-rail-nav a{padding:5px 11px;border-radius:999px;border:1px solid var(--line);align-items:center}
  .g-rail-nav a small{display:none}
  .g-rail-nav a .rn{padding-top:0}
  .g-rail-nav a.rail-active{border-color:var(--accent)}
}

/* 一頁一章容器與上下章切換列 */
.ch-page{display:grid;gap:36px;min-width:0;max-width:100%}
.ch-page[hidden]{display:none}
.ch-page>section,.ch-page>header,.ch-page>footer{min-width:0;max-width:100%}
.chapter-paths{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:12px}
.chapter-note{display:grid;gap:8px}
#ch-field .chapter-paths>.chapter-note{align-content:start}
.chapter-note h3 small{font-weight:500;font-size:.83em;margin-left:4px}
.chapter-points{margin:0;padding-left:1.25em;display:grid;gap:8px}
.chapter-disclosure{min-width:0;max-width:100%}
.chapter-disclosure>summary{cursor:pointer;font-weight:700}
.chapter-disclosure[open]>summary{margin-bottom:12px}
.chapter-disclosure>section{margin-top:12px}
.xai-map{padding:clamp(12px,2vw,24px)}
.xai-map[open]>summary{margin-bottom:16px}
.map-content{display:grid;gap:16px;min-width:0}
#map-nav{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
#map-nav button{font:inherit;display:grid;align-content:start;gap:3px;min-height:76px;padding:12px;text-align:left;color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:12px;cursor:pointer}
#map-nav button span{color:var(--muted);font-size:.86rem;line-height:1.4}
#map-nav button[aria-pressed="true"]{border-color:var(--accent);background:var(--accent-bg)}
#map-nav button[aria-pressed="true"] b{color:var(--accent)}
.map-example{max-width:none;padding:9px 12px;border-left:3px solid var(--accent);background:var(--surface-2);border-radius:0 8px 8px 0;font-size:.9rem}
.map-toolbar{display:flex;align-items:flex-end;gap:10px;flex-wrap:wrap}
.map-toolbar label{flex:1 1 180px;display:grid;gap:4px;min-width:0;font-size:.85rem;font-weight:600}
.map-toolbar label:first-child{flex:2 1 240px}
.map-toolbar input,.map-toolbar select,.map-toolbar button{font:inherit;color:var(--ink);min-height:42px;border:1px solid var(--line);border-radius:10px;background:var(--surface);padding:7px 10px;min-width:0}
.map-toolbar button{cursor:pointer;color:var(--accent);font-weight:600}
.map-status,.map-empty,.map-read{font-size:.85rem;color:var(--muted)}
.map-status:empty{display:none}
.map-empty{padding:12px;background:var(--surface-2);border-radius:10px}
.map-layer{display:grid;gap:22px}
.map-family{display:grid;grid-template-columns:minmax(0,1fr);gap:10px}
.map-family>header{gap:4px;padding:0 0 6px}
.map-read{max-width:none}
.map-read .chip{margin-right:3px}
.map-routes{display:grid;align-items:start;gap:9px;grid-template-columns:repeat(2,minmax(0,1fr))}
.map-route{display:grid;gap:6px;min-width:0;border:1px solid var(--line);border-radius:10px;padding:11px 12px;background:var(--surface-2);overflow-wrap:anywhere}
.map-route>header{display:flex;justify-content:space-between;gap:6px 10px;flex-wrap:wrap;align-items:baseline}
.map-route h4{margin:0;font-size:.96rem}
.map-route>header code{color:var(--muted);font-size:.75rem}
.map-lead,.map-route-body{font-size:.88rem}
.map-route-details>summary{cursor:pointer;color:var(--accent);font-size:.84rem}
.map-route-body{display:grid;gap:9px;margin-top:9px;padding-top:9px;border-top:1px solid var(--line)}
.map-route-body .map-term{font-weight:700}
.map-route-body dl{display:grid;gap:4px;margin:0}
.map-route-body dt{font-weight:600}
.map-route-body dd{margin:0 0 6px}
.map-library-link{justify-self:start;font-weight:600}
.map-reference{display:grid;gap:8px;border-top:1px solid var(--line);padding-top:12px;font-size:.88rem}
.map-reference .tbl{max-width:100%}
.map-content [hidden]{display:none}
.map-layer,.map-family,.map-route,#map-nav{scroll-margin-top:70px}
@media(max-width:760px){
  #map-nav,.map-routes{grid-template-columns:minmax(0,1fr)}
  #map-nav button{min-height:0;padding:8px 10px}
}
.review-nav{display:flex;flex-wrap:wrap;gap:8px}
.review-nav a{display:block;padding:6px 12px;border:1px solid var(--line);border-radius:999px;background:var(--surface);text-decoration:none;font-size:.88rem}
.review-nav a:hover{background:var(--accent-bg)}
.review-kappa,.review-detail{display:grid;gap:12px;min-width:0}
.review-sample,.review-limit{max-width:none;padding:10px 14px;border-radius:8px;background:var(--surface-2)}
.review-limit{border-left:3px solid var(--accent)}
.review-metrics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.review-metric{display:grid;gap:6px;align-content:start}
.review-metric h4{margin:0}
.review-metric p:not(.review-value){font-size:.88rem}
.review-value{font-weight:700;font-variant-numeric:tabular-nums;font-size:1.8rem;color:var(--accent);line-height:1.25}
.review-value small{font-size:.85rem}
.review-kappa details>p{margin-bottom:8px}
.review-table{width:100%;margin-top:8px}
.review-table table{min-width:525px;font-variant-numeric:tabular-nums}
.review-reference table{min-width:390px}
.review-table th[scope="row"]{background:transparent}
.review-table td{white-space:nowrap}
.review-table td small{display:block;color:var(--muted)}
.review-unpaired td{white-space:normal}
.review-table:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.review-explainer{display:grid;gap:10px;margin:0 0 10px}
.review-explainer dt{font-weight:700}
.review-explainer dd{margin:0}
.review-source{list-style:decimal;margin:0;padding:0 0 0 24px;display:grid;gap:10px}
.review-source li{padding:10px 12px;border:1px solid var(--line);border-radius:10px;background:var(--surface);min-width:0}
.review-source li::marker{color:var(--accent);font-weight:700}
.review-source h3{margin-bottom:3px}
.review-source p,.review-detail p{max-width:none;overflow-wrap:anywhere}
.review-bib{display:grid;gap:9px}
.review-bib label{font-weight:700}
.review-bib input{font:inherit;color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:9px 12px;min-width:0;width:min(100%,580px)}
.review-bib #biblio{column-width:auto;margin:0;padding:0 0 0 24px;overflow-wrap:anywhere}
.review-bib #biblio li{margin:0;padding:6px 0;border-top:1px solid var(--line)}
.review-bib #biblio .muted{display:block;font-size:.81rem}
.review-bib #biblio [hidden],.review-bib [hidden]{display:none}
.review-more{justify-self:start;padding:7px 12px;font:inherit;font-weight:600;color:var(--accent);background:var(--surface);border:1px solid var(--line);border-radius:10px;cursor:pointer}
.review-archive{min-width:0}
.review-archive>.card{min-width:0}
@media(max-width:760px){
  .review-metrics{grid-template-columns:minmax(0,1fr)}
  .review-metric{grid-template-columns:minmax(0,1fr) auto;align-items:center}
  .review-metric p:not(.review-value){grid-column:1/-1}
}
#s5-p-stats{display:grid;gap:16px}
#s5-p-stats>.xgrid>.card{grid-column:1/-1}
.ch-banner{display:grid;gap:6px;padding-bottom:16px;border-bottom:1px solid var(--line)}
.ch-kicker{font-family:var(--font-mono);font-size:.78rem;font-weight:700;color:var(--accent);letter-spacing:.04em}
.ch-banner h1{font-size:1.65rem;line-height:1.3}
.ch-pager{display:grid;grid-template-columns:1fr 1fr;gap:12px;padding-top:24px;margin-top:8px;border-top:1px solid var(--line)}
.ch-pg-btn{display:grid;gap:3px;text-align:left;padding:12px 16px;border:1px solid var(--line);border-radius:12px;background:var(--surface);color:var(--ink);cursor:pointer;font:inherit;box-shadow:var(--elev-1)}
.ch-pg-btn:hover{border-color:var(--accent);background:var(--accent-bg)}
.ch-pg-btn small{font-size:.76rem;color:var(--muted)}
.ch-pg-btn b{font-size:.9rem;color:var(--accent)}
.ch-pg-next{text-align:right}
@media(max-width:600px){.ch-pager{grid-template-columns:1fr}.ch-pg-next{text-align:left}}

/* 第 2 章結構化規則與代號速查元件 */
.rule-steps{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
@media(max-width:900px){.rule-steps{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:520px){.rule-steps{grid-template-columns:1fr}}
.rule-step{background:var(--surface);border:1px solid var(--line);border-top:3px solid var(--accent);border-radius:12px;padding:12px 14px;display:grid;gap:4px;align-content:start;box-shadow:var(--elev-1)}
.rs-num{font-family:var(--font-mono);font-size:.72rem;font-weight:700;color:var(--accent);letter-spacing:.05em}
.rule-step b{font-size:.94rem;color:var(--ink)}
.rule-step p{font-size:.82rem;color:var(--muted);line-height:1.5}
.code-idx-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,280px),1fr));gap:10px}
.code-idx-card{text-align:left;font:inherit;background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px 14px;display:grid;gap:6px;align-content:start;cursor:pointer;box-shadow:var(--elev-1);transition:border-color .15s,box-shadow .15s}
.code-idx-card:hover{border-color:var(--accent);box-shadow:var(--elev-2);background:var(--accent-bg)}
.code-idx-card .chip{justify-self:start;background:var(--accent-bg);border-color:transparent;font-weight:700}
.code-idx-card b{font-size:.92rem;color:var(--ink)}
.code-idx-card p{font-size:.82rem;color:var(--muted);line-height:1.5}

/* Hero Search Entry */
.g-hero-search{margin-top:8px;display:grid;gap:10px;max-width:760px}
.g-pill-wrap{display:flex;align-items:center;gap:8px;background:var(--surface);border:1px solid var(--line);border-radius:24px;padding:4px 8px 4px 14px;box-shadow:var(--elev-1);min-width:0}
.g-pill-wrap:focus-within{border-color:var(--accent);box-shadow:0 1px 6px rgba(26,115,232,.24)}
.g-search-ic{font-size:.95rem;opacity:.7;user-select:none}
.g-pill-wrap input{flex:1 1 auto;min-width:0;border:0;background:transparent;color:var(--ink);font:inherit;font-size:.94rem;padding:6px 4px;outline:none}
.g-pill-wrap input::-webkit-search-cancel-button{display:none}
.g-hero-pill{padding:6px 8px 6px 16px}
.g-hero-ctas{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.btn-primary-sm{display:inline-flex;align-items:center;gap:4px;font:inherit;font-size:.84rem;font-weight:600;padding:6px 14px;border-radius:999px;border:0;background:var(--accent);color:#fff;text-decoration:none;cursor:pointer;white-space:nowrap}
:root[data-theme="dark"] .btn-primary-sm{color:#0f172a}
.btn-primary-sm:hover{filter:brightness(.94)}
.btn-tonal{display:inline-flex;align-items:center;font-size:.86rem;font-weight:600;padding:6px 14px;border-radius:999px;background:var(--accent-bg);color:var(--accent);text-decoration:none}
.btn-ghost{display:inline-flex;align-items:center;font-size:.86rem;padding:6px 12px;border-radius:999px;border:1px solid var(--line);color:var(--muted);text-decoration:none;background:var(--surface)}
.btn-ghost:hover{color:var(--ink);background:var(--surface-2)}
.g-kbd{font-family:var(--font-mono);font-size:.74rem;padding:1px 6px;border:1px solid var(--line);border-radius:4px;background:var(--surface-2);color:var(--muted)}
.g-q-clear{border:0;background:none;color:var(--muted);cursor:pointer;font-size:.9rem;padding:2px 6px;border-radius:50%}
.g-q-clear:hover{background:var(--surface-2);color:var(--ink)}

.btt{position:fixed;right:18px;bottom:18px;z-index:15;background:var(--surface);border:1px solid var(--line);border-radius:999px;padding:6px 14px;font-size:.82rem;text-decoration:none;color:var(--ink);box-shadow:var(--elev-2)}
.noticebox{border-left:4px solid var(--accent);background:var(--accent-bg);font-size:.9rem;border-color:transparent}
#ch-explorer{gap:20px}
.explorer-scope,.explorer-help{font-size:.85rem;color:var(--muted)}
.explorer-scope{margin:5px 0 0}
.explorer-help{margin:0 0 6px}
.explorer-help summary,.dr-sibling-list summary,.dr-method summary{cursor:pointer;color:var(--accent)}
.explorer-help[open]>p{margin:6px 0}
.explorer-help .g-bar-right{justify-content:flex-start;margin-top:8px}
.explorer-paper{display:grid;gap:8px;padding:13px}
.explorer-paper h4{margin:0}
.explorer-loop{display:flex;flex-wrap:wrap;gap:5px 10px;align-items:center;padding:8px 0;border-top:1px solid var(--line)}
.explorer-loop button{font:inherit;color:var(--accent);font-weight:600;background:none;border:0;padding:0;text-align:left;cursor:pointer;overflow-wrap:anywhere}
.explorer-loop small{color:var(--muted)}
.dr-sibling-list{width:100%}
.dr-sibling-list select{font:inherit;color:var(--ink);background:var(--surface);width:100%;margin-top:5px;padding:6px}
.dr-method dd{margin:0 0 8px;overflow-wrap:anywhere}
.dr-method dt{font-weight:600}
@media(max-width:700px){
  #ch-explorer{gap:14px}
  #ch-explorer .ch-banner{padding-bottom:8px}
  #ch-explorer #pf-pager-top{display:none}
  #ch-explorer .explorer-table-paper{display:block}
  #ch-explorer .explorer-table-paper th{display:block;overflow-wrap:anywhere}
}

/* KPI & M3 Tabs */
.kpi-strip{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.kpi-card{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px 16px;display:grid;gap:2px;box-shadow:var(--elev-1)}
.kpi-card b{font-family:var(--font-mono);font-size:1.55rem;line-height:1.2;color:var(--ink)}
.kpi-card span{font-size:.82rem;color:var(--muted)}
.kpi-closed b{color:var(--lp-closed)}
.kpi-warn b{color:var(--warn)}
@media(max-width:760px){.kpi-strip{grid-template-columns:repeat(2,1fr)}}

.ws-tabs{display:flex;gap:4px;flex-wrap:wrap;border-bottom:1px solid var(--line);padding-bottom:0}
.ws-tabs [role="tab"]{font:inherit;font-size:.9rem;font-weight:500;padding:10px 14px;border:0;border-bottom:3px solid transparent;border-radius:8px 8px 0 0;background:transparent;color:var(--muted);cursor:pointer;display:inline-flex;align-items:center;gap:6px}
.ws-tabs [role="tab"]:hover{background:var(--surface-2);color:var(--ink)}
.ws-tabs [role="tab"][aria-selected="true"]{color:var(--accent);border-bottom-color:var(--accent);font-weight:700;background:transparent}
.tab-badge{font-family:var(--font-mono);font-size:.74rem;padding:1px 7px;border-radius:999px;background:var(--surface-2);color:var(--muted)}
.ws-tabs [role="tab"][aria-selected="true"] .tab-badge{background:var(--accent-bg);color:var(--accent)}
.ws-panel{display:grid;gap:14px;min-width:0}
.ws-panel[hidden]{display:none}

/* 2. Google Scholar / Dataset Search Bar + Chips + Left Facet Sidebar */
.g-searchbar{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:10px;align-items:center}
.g-bar-right{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.g-bar-right select{font:inherit;font-size:.84rem;padding:7px 10px;border:1px solid var(--line);border-radius:20px;background:var(--surface);color:var(--ink);min-height:38px;max-width:220px;text-overflow:ellipsis}
@media(max-width:1040px){.g-searchbar{grid-template-columns:1fr}.g-bar-right{width:100%}.g-bar-right select{flex:1 1 140px;max-width:100%}}
@media(max-width:520px){.g-bar-right{display:grid;grid-template-columns:1fr 1fr;gap:8px}.g-bar-right select{width:100%;font-size:.8rem;padding:6px 8px}}

.g-chips-row{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px}
.pp-presets{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.pchip-btn{font:inherit;font-size:.82rem;font-weight:500;padding:5px 12px;border-radius:8px;border:1px solid var(--line);background:var(--surface);color:var(--ink);cursor:pointer}
.pchip-btn:hover{background:var(--surface-2)}
.pchip-btn[aria-pressed="true"]{background:var(--accent-bg);color:var(--accent);border-color:var(--accent);font-weight:700}
.g-chips-actions{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.g-left-col{display:grid;gap:12px;align-content:start;min-width:0}
.pp-sort-builder{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px;display:grid;gap:8px;box-shadow:var(--elev-1);min-width:0}
.pp-sb-head{display:flex;justify-content:space-between;align-items:center;gap:6px;padding-bottom:6px;border-bottom:1px solid var(--line);font-size:.86rem}
.pp-sb-sub{font-size:.74rem;line-height:1.35}
.pp-sb-levels{display:grid;gap:6px;min-width:0}
.pp-sb-item{display:flex;flex-wrap:wrap;align-items:center;gap:4px;background:var(--surface-2);border:1px solid var(--line);border-radius:8px;padding:4px 6px;min-width:0}
.pp-sb-ord{font-family:var(--font-mono);font-size:.74rem;font-weight:700;color:var(--accent);padding:0 2px}
.pp-sb-sel{flex:1 1 88px;min-width:0;font:inherit;font-size:.78rem;border:0;background:transparent;color:var(--ink);padding:2px;cursor:pointer}
.pp-sb-dir,.pp-sb-rm{font:inherit;font-size:.74rem;border:1px solid var(--line);border-radius:6px;background:var(--surface);color:var(--ink);padding:2px 6px;cursor:pointer;white-space:nowrap}
.pp-sb-dir:hover{border-color:var(--accent);color:var(--accent)}
.pp-sb-rm{border:0;background:transparent;color:var(--muted);padding:2px 4px;font-size:.9rem}
.pp-sb-rm:hover{color:var(--warn)}
.pp-sb-note{font-size:.71rem;color:var(--muted);white-space:nowrap;flex-basis:100%;padding-left:18px}
.btn-subtle{font:inherit;font-size:.82rem;padding:5px 11px;border:1px solid var(--line);border-radius:8px;background:var(--surface);color:var(--ink);cursor:pointer;white-space:nowrap}
.btn-subtle:hover{background:var(--surface-2)}
.mobile-only{display:none}

.g-search-layout{display:grid;grid-template-columns:264px minmax(0,1fr);gap:16px;align-items:start}
.g-facets{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px;display:grid;gap:10px;box-shadow:var(--elev-1)}
.g-facets-head{display:grid;gap:2px;padding-bottom:6px;border-bottom:1px solid var(--line);font-size:.86rem}
.g-facets-head .muted{font-size:.76rem}
.facet-grp{border-bottom:1px solid var(--line);padding-bottom:8px}
.facet-grp:last-child{border-bottom:0;padding-bottom:0}
.facet-grp summary{cursor:pointer;font-size:.8rem;font-weight:700;color:var(--ink);padding:4px 0;list-style:none;display:flex;justify-content:space-between;align-items:center;gap:4px}
.facet-act-cnt{margin-left:auto;font-size:.72rem;font-weight:600;color:var(--accent);white-space:nowrap;flex-shrink:0}
.facet-grp summary::after{content:"▾";font-size:.76rem;color:var(--muted)}
.facet-grp:not([open]) summary::after{content:"▸"}
.facet-body{display:grid;gap:8px;padding-top:6px}
.facet-body label{display:grid;grid-template-columns:minmax(0,1fr);gap:2px;font-size:.78rem;color:var(--muted)}
.facet-body select{font:inherit;font-size:.82rem;padding:5px 8px;border:1px solid var(--line);border-radius:8px;background:var(--surface-2);color:var(--ink);width:100%;max-width:100%;min-height:32px}
.facet-body select:focus{border-color:var(--accent);background:var(--surface);outline:none}

@media(max-width:960px){
  .mobile-only{display:inline-flex}
  .g-search-layout{grid-template-columns:minmax(0,1fr)}
  .g-left-col{display:none}
  .g-left-col.facets-open{display:grid}
}

.g-results-col{display:grid;gap:12px;min-width:0}
.pp-statusbar{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;padding:4px 2px}
.pp-status-left{display:grid;gap:6px;min-width:0}
.pp-active-chips{display:flex;flex-wrap:wrap;gap:6px}
.act-chip{font:inherit;font-size:.76rem;padding:2px 9px;border-radius:999px;border:1px solid var(--accent);background:var(--accent-bg);color:var(--accent);cursor:pointer;font-weight:500}
.pp-view-ctrls{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.seg-sm button{font-size:.78rem;padding:4px 10px}
.pp-psize-lbl{display:inline-flex;align-items:center;gap:4px;font-size:.8rem;color:var(--muted)}
.pp-psize-lbl select{font:inherit;padding:3px 6px;border:1px solid var(--line);border-radius:6px;background:var(--surface);color:var(--ink)}

.pager{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:.84rem}
.pager button{font:inherit;font-size:.8rem;padding:4px 10px;border:1px solid var(--line);border-radius:8px;background:var(--surface);color:var(--ink);cursor:pointer}
.pager button:hover:not(:disabled){background:var(--surface-2)}
.pager button:disabled{opacity:.42;cursor:default}
.pager button.pg-cur{background:var(--accent);color:#fff;border-color:var(--accent);font-weight:700}
:root[data-theme="dark"] .pager button.pg-cur{color:#0f172a}
.pager .pg-info{margin-left:auto;font-size:.8rem}

/* 3. Quiet Google Scholar Cards + Zero-Result Rescue */
.ppcards{display:grid;gap:10px;min-width:0}
.ppcards[hidden]{display:none}
.pp-card{display:grid;gap:6px;min-width:0;overflow-wrap:anywhere;padding:14px 16px;transition:border-color .15s,box-shadow .15s}
.pp-card:hover{border-color:var(--accent);box-shadow:var(--elev-2)}
.pp-card-active{border-color:var(--accent);box-shadow:0 0 0 2px var(--accent-bg)}
.pp-c-top{display:flex;justify-content:space-between;align-items:flex-start;gap:8px;flex-wrap:wrap}
.pp-c-badges{display:flex;flex-wrap:wrap;gap:5px;align-items:center}
.badge{font-size:.74rem;padding:1px 8px;border-radius:6px;border:0;background:var(--surface-2);color:var(--muted);white-space:nowrap;font-weight:500}
.b-grade{font-family:var(--font-mono);font-weight:700;color:var(--ink)}
.b-same,.b-grp{background:var(--accent-bg);color:var(--accent);cursor:pointer;font-weight:600}
.b-same-sm{font-size:.72rem;padding:0 5px;background:var(--accent-bg);color:var(--accent);border:0;border-radius:4px}
.pp-c-actions,.pp-c-top-act{display:flex;gap:8px;align-items:center;flex-shrink:0}
.pp-mini-btn{font:inherit;font-size:.78rem;padding:2px 8px;border:1px solid var(--line);border-radius:6px;background:var(--surface);color:var(--muted);cursor:pointer;white-space:nowrap;flex-shrink:0}
.pp-mini-btn:hover{color:var(--accent);border-color:var(--accent);background:var(--accent-bg)}
.pp-ext{font-size:.8rem;text-decoration:none;white-space:nowrap;font-weight:600}
.pp-c-name{margin:0;font-size:1.02rem;line-height:1.4}
.pp-title-btn{font:inherit;font-weight:700;text-align:left;color:var(--accent);background:none;border:0;padding:0;cursor:pointer;overflow-wrap:anywhere}
.pp-title-btn:hover{text-decoration:underline}
.g-bib-line{font-size:.82rem;color:var(--muted);line-height:1.4}
.pp-cite,.pp-core{white-space:nowrap}.pp-core{font-weight:600}
.g-bib-pub{color:var(--core);font-weight:600}
.pp-flow{display:flex;flex-wrap:wrap;gap:5px;align-items:center;background:var(--surface-2);border-radius:8px;padding:6px 10px;font-size:.82rem}
.flow-step{display:inline-flex;flex-wrap:wrap;align-items:center;gap:4px}
.flow-step small{color:var(--muted);font-size:.72rem;font-weight:700}
.flow-arr{color:var(--muted);font-weight:700}
.pp-c-p{display:grid;gap:3px;font-size:.86rem;line-height:1.55;color:var(--ink)}
.pp-grp-sum{font-size:.83rem;color:var(--muted);padding:2px 0 4px 2px}
.pp-snip{font-size:.82rem;background:var(--part-bg);border-left:3px solid var(--part);padding:5px 9px;border-radius:0 6px 6px 0}
.snip-lbl{font-weight:700;color:var(--part)}
mark{background:#fde293;color:#202124;padding:0 2px;border-radius:2px}
:root[data-theme="dark"] mark{background:#6e5200;color:#fff7d6}
.pp-c-foot{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;padding-top:4px}
.btn-expand{font:inherit;font-size:.82rem;font-weight:600;background:none;border:0;color:var(--accent);cursor:pointer;padding:2px 0}
.btn-expand:hover{text-decoration:underline}
.pp-c-id{font-size:.76rem}
.pp-paper-grp{display:grid;gap:10px;border-left:4px solid var(--accent)}
.pp-grp-head{display:flex;justify-content:space-between;align-items:flex-start;gap:10px}
.pp-grp-loops{display:grid;gap:8px}
.pp-grp-loops .pp-card{background:var(--bg);box-shadow:none}

.g-zero{display:grid;gap:10px;padding:20px;text-align:left}
.g-zero-acts{display:flex;flex-wrap:wrap;gap:8px}
.rescue-btn{font:inherit;font-size:.84rem;padding:6px 12px;border-radius:999px;border:1px solid var(--accent);background:var(--accent-bg);color:var(--accent);cursor:pointer;font-weight:600}
.rescue-btn:hover{filter:brightness(.95)}

/* 4. Google Dataset Search Right Detail Side Drawer */
.g-drawer-bg{position:fixed;inset:0;background:rgba(32,33,36,.36);z-index:40}
.g-drawer-bg[hidden]{display:none}
.g-drawer{position:fixed;top:0;right:0;bottom:0;width:min(600px,100vw);z-index:50;background:var(--surface);border-left:1px solid var(--line);box-shadow:-6px 0 28px rgba(0,0,0,.22);display:flex;flex-direction:column}
.g-drawer[hidden]{display:none}
.dr-head{padding:14px 18px 0;border-bottom:1px solid var(--line);display:grid;gap:8px;background:var(--surface);flex:0 0 auto}
.dr-head-top{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}
.dr-nav,.dr-actions{display:flex;gap:6px;align-items:center}
.dr-close-btn{font:inherit;font-size:1rem;width:32px;height:32px;border-radius:50%;border:1px solid var(--line);background:var(--surface);color:var(--ink);cursor:pointer}
.dr-close-btn:hover{background:var(--surface-2)}
.dr-title{font-size:1.08rem;line-height:1.35;margin:0;color:var(--ink)}
.dr-sub{font-size:.82rem;color:var(--muted);line-height:1.45}
.dr-siblings{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:6px 8px;background:var(--surface-2);border-radius:8px;font-size:.78rem}
.dr-siblings[hidden]{display:none}
.sib-btn{font:inherit;font-size:.78rem;padding:3px 9px;border-radius:999px;border:1px solid var(--line);background:var(--surface);color:var(--ink);cursor:pointer}
.sib-btn.sib-cur{background:var(--accent);color:#fff;border-color:var(--accent);font-weight:700}
:root[data-theme="dark"] .sib-btn.sib-cur{color:#0f172a}
.dr-tabs{display:flex;gap:4px;margin-top:2px}
.dr-tabs [role="tab"]{font:inherit;font-size:.84rem;font-weight:600;padding:8px 12px;border:0;border-bottom:3px solid transparent;background:transparent;color:var(--muted);cursor:pointer}
.dr-tabs [role="tab"][aria-selected="true"]{color:var(--accent);border-bottom-color:var(--accent)}
.dr-body{padding:16px 18px 28px;overflow-y:auto;flex:1 1 auto;display:grid;gap:12px;align-content:start}
.dr-body [hidden]{display:none}
.dr-badges{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}
.dr-flow-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-bottom:12px}
@media(max-width:520px){.dr-flow-grid{grid-template-columns:1fr}}
.dr-flow-grid>div{background:var(--surface-2);border-radius:8px;padding:8px 10px;display:grid;gap:2px;font-size:.82rem}
.dr-flow-grid small{color:var(--muted);font-size:.72rem;font-weight:700}
.dr-card{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:10px 12px;display:grid;gap:4px;margin-bottom:10px}
.dr-card b{font-size:.84rem;color:var(--accent)}
.dr-card p{font-size:.86rem;line-height:1.65;overflow-wrap:anywhere}
.dr-exp-card{border-left:3px solid var(--core)}
.dr-exp-card b{color:var(--core)}

/* 5. Google PAIR / Looker Studio Overview SVG Charts & Heatmap Crosstabs */
.xcharts-grid{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))}
.xcharts-grid h4{margin:0 0 8px;font-size:.92rem;color:var(--ink)}
.svg-box svg{display:block;width:100%;height:auto}
.svg-row{cursor:pointer}
.svg-row:hover rect{opacity:.82}
.svg-row:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
.svg-lbl{font-family:var(--font-body);font-size:11.5px;fill:var(--ink)}
.svg-val{font-family:var(--font-mono);font-size:11px;fill:var(--muted);font-weight:600}
.svg-leg{font-family:var(--font-body);font-size:11px;fill:var(--muted)}

.stats-bar,.warn-head,.excl-head{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap}
.excl-head input{font:inherit;font-size:.86rem;padding:7px 12px;border:1px solid var(--line);border-radius:20px;background:var(--surface);color:var(--ink);min-width:min(100%,300px)}
.th-sort{font:inherit;font-weight:600;color:var(--muted);background:none;border:0;padding:0;cursor:pointer;text-align:left;white-space:nowrap}
.th-sort:hover{color:var(--accent)}
td.xjump{cursor:pointer}
td.xjump:hover,td.xjump:focus-within{outline:2px solid var(--accent);outline-offset:-2px}
td.xjump button{border:0;padding:0;background:none;color:inherit;font:inherit;cursor:pointer}

.tbl .pptable{font-size:.76rem;min-width:0;width:100%}.pptable th{white-space:normal;vertical-align:bottom;font-size:.73rem}.pptable th,.pptable td{padding:5px 3px}.pptable td{vertical-align:top;overflow-wrap:break-word}.pptable td:nth-child(9),.pptable td:nth-child(10){white-space:nowrap}@media(min-width:701px){.pptable th:nth-child(8),.pptable td:nth-child(8),.pptable th:nth-child(9),.pptable td:nth-child(9),.pptable th:nth-child(10),.pptable td:nth-child(10){text-align:center}}@media(max-width:700px){.pptable{font-size:.82rem}}.pptable tr.explorer-table-paper th{white-space:normal;overflow-wrap:anywhere;background:var(--surface-2);color:var(--ink);font-size:.85rem;padding:8px 10px;text-align:left}.pprow{cursor:pointer}.pprow:hover td,.pprow:focus td{background:var(--accent-bg)}.pprow[hidden],.ppdet[hidden]{display:none}
.ppdl{display:grid;grid-template-columns:minmax(130px,max-content) 1fr;gap:5px 14px;margin:0;font-size:.84rem}.ppdl dt{color:var(--muted);font-weight:600}.ppdl dd{margin:0;min-width:0;overflow-wrap:anywhere}
@media(max-width:520px){.ppdl{grid-template-columns:1fr}.ppdl dt{margin-top:6px}}
.xgrid{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(min(100%,420px),1fr))}.xgrid h4{margin:0 0 6px;font-size:.94rem}.xgrid table{font-size:.82rem;min-width:0}.xgrid td,.xgrid th{text-align:center;padding:5px 6px}.xgrid tbody th{text-align:left;font-weight:500;white-space:normal}
.xgrid td.hit{font-weight:700;background:var(--accent-bg);background:color-mix(in srgb,var(--accent) calc(var(--heat,.25) * 44%),var(--surface))}
.xgrid td.diag{font-weight:700;background:var(--core-bg);background:color-mix(in srgb,var(--core) calc(var(--heat,.35) * 44%),var(--surface))}
.xgrid tr.tot td,.xgrid tr.tot th{border-top:2px solid var(--line);color:var(--muted);background:var(--surface-2)}
.xgrid .wide{grid-column:1/-1}.xgrid thead th{white-space:normal;vertical-align:bottom}.xnote{font-size:.8rem;color:var(--muted);margin-top:6px}
details.card>summary{cursor:pointer}
.matrix details.more{margin-top:4px}.matrix details.more summary{cursor:pointer;font-size:.85rem;color:var(--muted)}.mxn{font-size:.8rem;color:var(--muted);margin-bottom:2px}.loopline a{color:inherit}
main>section,main>header{min-width:0}
.loadmsg{color:var(--muted)}.loadmsg[hidden]{display:none}.loaderr{color:var(--warn);font-weight:500}
.legacy{border-left:4px solid var(--line);padding-left:12px}.legacy-note{color:var(--muted);font-size:.9rem}details.legacy>summary{color:var(--muted)}
.cbtable td{overflow-wrap:anywhere}.cbtable code,.cbl code{font-family:var(--font-mono);font-size:.85em}.cbl{margin:0;padding-left:1.2em;display:grid;gap:4px}.cbl ul{padding-left:1.2em}
#rules li{padding-left:0}#attr-table td:last-child{font-size:.84rem;color:var(--muted)}
@media(min-width:701px){#matrix td:first-child{width:190px}}
@media(max-width:700px){.xgrid .tbl{overflow-x:auto;-webkit-overflow-scrolling:touch}.xgrid table{min-width:max-content!important;font-size:.74rem}.xgrid td,.xgrid th{padding:3px 4px}.xgrid thead th{max-width:96px}.xgrid tbody th{position:sticky;left:0;background:var(--surface);z-index:1;max-width:160px}.xgrid .card{padding:10px}}
@media(max-width:700px){.pptable,.pptable tbody{display:block;width:100%;min-width:0!important;max-width:100%}.pptable thead{display:none}.pptable tr.explorer-table-paper{display:block;width:100%;max-width:100%;margin-top:8px}.pptable tr.explorer-table-paper th{display:block;width:100%;max-width:100%;box-sizing:border-box;white-space:normal;overflow-wrap:anywhere}.pptable tr.pprow{display:grid;grid-template-columns:1fr 1fr;gap:2px 10px;padding:8px 0;border-bottom:1px solid var(--line)}.pptable tr.pprow td{border:0;padding:1px 0}.pptable tr.pprow td:first-child{grid-column:1/-1}.pptable tr.pprow td[data-l]::before{content:attr(data-l);display:block;font-size:.72rem;color:var(--muted)}.btt{right:12px;bottom:12px;padding:5px 11px;font-size:.78rem;opacity:.92}.g-shell main{padding-bottom:76px}}
</style>'''
rep1('</style>', CSS)

# 7. 輸出 ----------------------------------------------------------------
os.makedirs(os.path.join(OUT, 'data'), exist_ok=True)
s = s.replace('開環', '開迴路').replace('閉環', '閉迴路')
from build_candidate_search import build_candidate_search
candidate_count = build_candidate_search(ROOT, OUT, loops, exc, argval('--candidate-translations'), argval('--candidate-results'))
candidate_source = rd(os.path.join(OUT, 'candidates.html'))
candidate_style = re.search(r'<style>([\s\S]*?)</style>', candidate_source).group(1)
candidate_body = re.search(r'<main>[\s\S]*?</main>', candidate_source).group(0)
candidate_body = re.sub(r'<header class="standalone-header">[\s\S]*?</header>', '', candidate_body, count=1)
candidate_body = candidate_body.replace('<main>', '<div class="candidate-content">').replace('</main>', '</div>')
candidate_script = re.search(r'(function mountCandidateSearch\([\s\S]*?)\nmountCandidateSearch\(document,', candidate_source).group(1)
candidate_translated = json.dumps(bool(argval('--candidate-translations')))
candidate_mount = f"""
<template id="candidate-search-template"><style>{candidate_style}</style>{candidate_body}</template>
<script>
(() => {{
  {candidate_script}
  const chapter = document.getElementById("ch-candidates");
  const host = document.getElementById("candidate-search-host");
  const observer = new MutationObserver(loadCandidates);
  function loadCandidates() {{
    if (chapter.hidden) return;
    observer.disconnect();
    const root = host.attachShadow({{mode: "open"}});
    root.append(document.getElementById("candidate-search-template").content.cloneNode(true));
    mountCandidateSearch(root, {candidate_translated});
  }}
  observer.observe(chapter, {{attributes: true, attributeFilter: ["hidden"]}});
  loadCandidates();
}})();
</script>
"""
s = s.replace('</body>', candidate_mount + '</body>', 1)

def dump(obj, name):
    with open(os.path.join(OUT, 'data', name), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))


dump(loops, 'loops.json')
dump(exc, 'excluded.json')
dump(exc_loops, 'excluded_loops.json')
dump(pre, 'prelim.json')

from json_parts import write_parts
loop_parts = write_parts(Path(OUT) / "data", "loops.json")
s = s.replace('["data/loops.json"]', json.dumps(loop_parts))
loader = rd(os.path.join(V6, 'json_loader.js'))
s = s.replace('<script>window.__CB = ', '<script>' + loader + '\nwindow.__CB = ', 1)

s = s.replace('id="rail-b-candidates"></i>', f'id="rail-b-candidates">{candidate_count:,}</i>', 1)
s = s.replace('id="rail-b-papers"></i>', f'id="rail-b-papers">{len(loops)}</i>', 1)
s = s.replace('</body>', '<footer><a href="kb/index.html">XAI 知識庫與 AI 資料入口</a></footer></body>', 1)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8', newline='\n').write(s)

# optional ranking data (data/citations.json from fetch_citations.py, data/venue_rank.json from build_venue_rank.py):
# taken from the folder of the --data file first, else xai/data; copied into the build when present
for _name in ('citations.json', 'venue_rank.json'):
    for _dir in (os.path.dirname(os.path.abspath(data_path)), os.path.join(XAI, 'data')):
        _p = os.path.join(_dir, _name)
        if os.path.exists(_p):
            dump(json.load(open(_p, encoding='utf-8')), _name)
            break
print(f'ok: {os.path.relpath(OUT, ROOT)}/index.html {len(s):,} chars; data: {DATA_KIND}, {len(loops)} loops, {len(exc)} excluded, {len(exc_loops)} excluded_loops, {len(pre)} prelim')

if '--no-check' not in sys.argv:
    import check_build_v6
    ok = check_build_v6.main(OUT)
    if not ok:
        WARNINGS.append('靜態檢查有問題（見上方）')
if WARNINGS:
    print(f'\n{len(WARNINGS)} warning(s):')
    for w in WARNINGS:
        print(' -', w)

if DATA_KIND != 'sample':
    sys.path.insert(0, os.path.join(ROOT, 'kb'))
    from build_catalog import build as build_catalog
    build_catalog(Path(OUT), Path(OUT) / 'kb')
    # README.md shown on the repository page of the main branch (template: xai/v6/README_main.md)
    _man = json.loads((Path(OUT) / 'kb' / 'manifest.json').read_text(encoding='utf-8'))
    _site = _man['base_url'][:-len('kb/')]
    _readme = (Path(XAI) / 'v6' / 'README_main.md').read_text(encoding='utf-8')
    for _k, _v in {'site': _site, 'repo': 'NCHU-Orange-Lab/XAI-search-website', 'n_papers': f"{_man['counts']['正式收錄']:,}",
                   'n_loops': f"{len(json.loads((Path(OUT) / 'data' / 'loops.json').read_text(encoding='utf-8'))):,}",
                   'n_candidates': f"{len(json.loads((Path(OUT) / 'data' / 'candidates.json').read_text(encoding='utf-8'))):,}",
                   'build': Path(OUT).resolve().parent.name, 'codebook': C.VERSION if hasattr(C, 'VERSION') else 'v6.0-draft5'}.items():
        _readme = _readme.replace('{' + _k + '}', _v)
    assert '{' not in _readme.replace('{id}', ''), 'README_main.md has an unknown placeholder'
    (Path(OUT) / 'README.md').write_text(_readme, encoding='utf-8', newline='\n')
    # Precomputed query results for assistants that can only read public URLs. Optional: a failure leaves the site valid.
    try:
        sys.path.insert(0, os.path.join(ROOT, 'kb', 'research'))
        from build_web import build as build_web
        print('kb/api:', build_web(Path(OUT)))
    except Exception as e:
        print('warning: kb/api was not built:', type(e).__name__, e)
