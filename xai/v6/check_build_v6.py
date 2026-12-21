"""第六版網頁的靜態檢查（PAGE_V6.md 測試項目）。
python -X utf8 xai/v6/check_build_v6.py [xai/build_v6]
1. 去掉 <!--legacy-->…<!--/legacy--> 標記的舊版紀錄後，HTML 中沒有殘留舊路線 C1–C8、U7、heuristic statistic、固定算子算模型的一部分。
2. 每個 getElementById("…")／byId("…") 的 id 都存在於 HTML（動態產生的前綴另列）；靜態 id 沒有重複。
3. 每段內嵌 <script> 能被 node --check 解析（有 node 時）。
4. data/loops.json、excluded.json、prelim.json 存在且是 JSON 陣列。
5. data/loops.json、excluded.json 中會顯示在頁面上的文字欄（書目欄除外）沒有殘留舊路線代號 C1–C8 與 U7
   （E、P1–P3 只抓帶路線用語的寫法，例如「C4 strict rule」「路線 C7」）。
回傳 True／False；命令列模式失敗時 exit 1。"""
import json, os, re, sys, subprocess, tempfile, shutil

FORBID = [(r'(?<![A-Za-z0-9_.#-])C[1-8](?![0-9A-Za-z_])', '舊路線代號 C1–C8'), (r'U7', 'U7'), (r'heuristic statistic', 'heuristic statistic'),
          (r'固定算子算模型的一部分', '固定算子算模型的一部分')]


def strip_legacy(h):
    n_open, n_close = h.count('<!--legacy-->'), h.count('<!--/legacy-->')
    assert n_open == n_close, f'legacy 標記不成對：{n_open} 開、{n_close} 關'
    return re.sub(r'<!--legacy-->.*?<!--/legacy-->', ' ', h, flags=re.S), n_open


DATA_SKIP = {'title', 'title_detail', 'link', 'venue', 'venue_detail', 'id', 'name'}
DATA_ALLOW = ('C4 perplexity', 'C4 dataset', 'C4 calibration', 'C4 validation')
DATA_EVID = {'E', 'P1', 'P2', 'P3', 'notes'}
PAPER_LOCATOR = re.compile(
    r'(?:表|圖|附錄|\b(?:Table|Figure|Appendix))\s*'
    r'[A-Z]?\d+(?:[–—-][A-Z]?\d+)?'
    r'(?:\s*[、,，／/與及和]\s*[A-Z]?\d+(?:[–—-][A-Z]?\d+)?)*(?![A-Za-z0-9_])'
)
ROUTE_CTX = (r'(?<![A-Za-z0-9_.#-])C[1-8]\s*(?:strict rule|heuristic|route|compression|路線|嚴格規則)'
             r'|(?:route|路線)\s*C[1-8](?![0-9A-Za-z_])')


def data_scan(out):
    ok = True
    for name in ('loops.json', 'excluded.json'):
        try:
            d = json.load(open(os.path.join(out, 'data', name), encoding='utf-8'))
        except Exception:
            continue   # 讀不到的檔案已在上面報 FAIL
        hits = []
        for row in d:
            if not isinstance(row, dict):
                continue
            for k, v in row.items():
                if k in DATA_SKIP or not isinstance(v, str):
                    continue
                for a in DATA_ALLOW:
                    v = v.replace(a, ' ')
                # This paper uses C4 as the corpus name in both display fields.
                if row.get('id') == 'x2410.17413-s2' and k in {'setting', 'research_purpose'}:
                    v = re.sub(r'(?<![A-Za-z0-9_])C4(?=\s+(?:開放集選樣|預訓練語料))', ' ', v)
                v = PAPER_LOCATOR.sub(' ', v)
                pats = [(ROUTE_CTX, '舊路線用語'), FORBID[1]] if (k in DATA_EVID or k.endswith('_detail') or k == 'boundary') else FORBID[:2]
                for pat, label in pats:
                    m = re.search(pat, v)
                    if m:
                        hits.append((row.get('id'), k, label, v[max(0, m.start() - 40):m.end() + 40]))
        if hits:
            ok = False
            print(f'[check] FAIL data/{name} 文字欄殘留舊代號：{len(hits)} 處', hits[:8])
        else:
            print(f'[check] ok data/{name} 文字欄沒有殘留舊路線代號與 U7')
    return ok


def main(out):
    ok = True
    page = open(os.path.join(out, 'index.html'), encoding='utf-8').read()
    body, nleg = strip_legacy(page)
    print(f'[check] legacy 區塊 {nleg} 個（已排除在殘留檢查外）')
    for pat, label in FORBID:
        hits = [(m.start(), body[max(0, m.start() - 50):m.end() + 30].replace('\n', ' ')) for m in re.finditer(pat, body)]
        if hits:
            ok = False
            print(f'[check] FAIL 殘留 {label}：{len(hits)} 處')
            for _, ctx in hits[:12]:
                print('    …' + ctx + '…')
        else:
            print(f'[check] ok 沒有殘留 {label}')
    ids = re.findall(r'\bid="([^"]+)"', page)
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        ok = False
        print('[check] FAIL 重複的靜態 id：', dup)
    idset = set(ids)
    lit = sorted(set(re.findall(r'(?:getElementById|byId)\(\s*"([^"]+)"\s*\)', page)))
    miss = [i for i in lit if i not in idset]
    pre = sorted(set(re.findall(r'(?:getElementById|byId)\(\s*"([^"]+)"\s*\+', page)))
    pmiss = [p for p in pre if not any(i.startswith(p) for i in idset)]
    var = sorted(set(re.findall(r'(?:getElementById|byId)\(\s*([A-Za-z_][\w.]*)\s*\)', page)) - {'id'})
    print(f'[check] getElementById／byId 字面 id {len(lit)} 個，缺 {len(miss)} 個{"：" + ", ".join(miss) if miss else ""}；'
          f'前綴 {len(pre)} 個（{", ".join(pre)}），缺 {len(pmiss)}；以變數傳入（未檢查）：{", ".join(var) or "無"}')
    if miss or pmiss:
        ok = False
    node = shutil.which('node')
    scripts = re.findall(r'<script>(.*?)</script>', page, flags=re.S)
    if node:
        for k, sc in enumerate(scripts):
            with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
                f.write(sc)
                fn = f.name
            r = subprocess.run([node, '--check', fn], capture_output=True, text=True, encoding='utf-8')
            os.unlink(fn)
            if r.returncode:
                ok = False
                print(f'[check] FAIL script #{k} 語法錯誤：', r.stderr[:600])
        print(f'[check] node --check：{len(scripts)} 段內嵌 script')
    else:
        print('[check] 沒有 node，略過 JS 語法檢查')
    for name in ('loops.json', 'excluded.json', 'excluded_loops.json', 'prelim.json'):
        p = os.path.join(out, 'data', name)
        try:
            d = json.load(open(p, encoding='utf-8'))
            assert isinstance(d, list)
            if name == "loops.json":
                invalid = [r.get("id") for r in d if r.get("grade") not in ("A", "B", "C")]
                if invalid:
                    raise ValueError(f"{len(invalid)} 列缺少有效 grade，前 10 筆 {invalid[:10]}")
            print(f'[check] ok data/{name}：{len(d)} 筆')
        except Exception as e:
            ok = False
            print(f'[check] FAIL data/{name}：{e}')
    # 5. 資料附屬檔中會顯示在頁面上的文字欄（reason、*_detail、boundary、E、P1–P3 …）也不得殘留舊路線代號與 U7。
    #    書目欄不查（真實題名可能含「C3:」等字樣）；資料集名稱 C4 用 ALLOW 的片語排除。
    #    E、P1–P3 記原文事實，常有論文自己的代號（實驗條件 C1–C5、附錄 C2、C4 資料集），只抓帶路線用語的寫法。
    if not data_scan(out):
        ok = False
    if re.search(r'window\.__LOOPS\s*=', page):
        ok = False
        print('[check] FAIL 頁面仍內嵌資料（window.__LOOPS）')
    print('[check] 結果：', '全部通過' if ok else '有問題')
    return ok


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'build_v6')
    sys.exit(0 if main(out) else 1)
