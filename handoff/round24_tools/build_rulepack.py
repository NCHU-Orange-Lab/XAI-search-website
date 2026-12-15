"""Build RULEPACK_V6.md: the coding rules a reader of NEW papers needs, extracted verbatim from the authoritative sources
so the pack never drifts from them:
  - handoff/design_v6_2026-11-23.md  §0–§7, §8 up to (not including) 「**已知邊界**」, §11
  - handoff/checks/r23_code/CODE_V6.md  draft5 補述 A–G, 原則, 每一列要填的欄位, 拆列, 輸出  (H 節 = 既有列的逐列判定，不收)
  - xai/v6/codebook.py  (verbatim, as the machine list of allowed values)
The header records codebook.VERSION and the SHA-256 of each source; qa_r24.py refuses outputs whose pack is stale.
Usage: python -X utf8 build_rulepack.py [--check]   (--check: exit 1 if the existing pack is stale)"""
import hashlib, re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
SRC = {'intake': ROOT + '/kb/rules/intake.md', 'design': ROOT + '/handoff/design_v6_2026-11-23.md', 'code_v6': ROOT + '/handoff/checks/r23_code/CODE_V6.md',
       'codebook': ROOT + '/xai/v6/codebook.py'}
OUT = ROOT + '/handoff/round24_tools/RULEPACK_V6.md'


KB_OUT = os.path.join(ROOT, 'kb', 'rules', 'RULEPACK_V6.md')

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def sections(text, level):
    """split markdown into [(heading, body_with_heading)] at the given heading level"""
    pat = re.compile(r'^' + '#' * level + r' (.+)$', re.M)
    idx = [(m.start(), m.group(1)) for m in pat.finditer(text)]
    out = []
    for i, (s, h) in enumerate(idx):
        e = idx[i + 1][0] if i + 1 < len(idx) else len(text)
        out.append((h.strip(), text[s:e]))
    return text[:idx[0][0]] if idx else text, out


def build():
    design = open(SRC['design'], encoding='utf-8').read()
    code = open(SRC['code_v6'], encoding='utf-8').read()
    cb = open(SRC['codebook'], encoding='utf-8').read()
    ver = re.search(r"VERSION\s*=\s*'([^']+)'", cb).group(1)
    _, ds = sections(design, 2)
    keep = []
    for h, body in ds:
        num = re.match(r'(\d+)\.', h)
        n = int(num.group(1)) if num else None
        if n is not None and n <= 7:
            keep.append(body)
        elif n == 8:
            cut = body.find('**已知邊界**')
            keep.append(body[:cut] if cut > 0 else body)
        elif n in (9, 11):
            keep.append(body)
    assert len(keep) >= 10, 'design sections not found'
    _, cs = sections(code, 2)
    code_keep = []
    for h, body in cs:
        if h.startswith('draft5 的補述'):
            # drop sub-section H (existing-row judgements)
            pre, subs = sections(body, 3)
            code_keep.append(pre + ''.join(b for sh, b in subs if not sh.startswith('H.')))
        elif h.startswith(('原則', '每一列要填的欄位', '拆列', '輸出')):
            code_keep.append(body)
    assert len(code_keep) == 5, f'CODE_V6 sections not found: {len(code_keep)}'
    head = f"""# 第六版標註規則包（新論文用；由 build_rulepack.py 自動產生，不要手改）

- codebook 版本：{ver}
- 來源與 SHA-256：
  - intake：`kb/rules/intake.md` {sha(SRC['intake'])}
  - design：`{SRC['design']}` {sha(SRC['design'])}
  - CODE_V6：`{SRC['code_v6']}` {sha(SRC['code_v6'])}
  - codebook：`{SRC['codebook']}` {sha(SRC['codebook'])}
- 內容：設計檔 §0–§7、§8（B01–B20，不含「已知邊界」之後的既有列維護內容）、§9（資料格式與書目寫法）、§11；CODE_V6 的 draft5 補述 A–G 節、〈原則〉、〈每一列要填的欄位〉、〈拆列〉、〈輸出〉；codebook.py 全文。
- 適用說明：本包的條文原封不動取自上列來源；衝突時以設計檔為準。CODE_V6 中針對**既有列遷移**的指示（`current_row`、`stored_fields`、邊界清單 A／B／C 表、`must_read`、批次檔欄位）不適用新論文；新論文的輸出格式以 `READ_V6.md` 為準。條文中當例子引用的既有 loop id（例如 x2605.xxxxx）只是例子。

"""
    body = ('\n\n---\n# 第一部分：設計檔（節選）\n\n' + '\n'.join(keep) +
            '\n\n---\n# 第二部分：CODE_V6（節選）\n\n' + '\n'.join(code_keep) +
            '\n\n---\n# 第三部分：codebook.py（允許值的機器版本，拼法以此為準）\n\n```python\n' + cb + '\n```\n')
    intake = open(SRC['intake'], encoding='utf-8').read()
    return head + "\n# 持續收錄與補審裁定（優先於歷史條文）\n\n" + intake + body, ver


def stale():
    if not os.path.exists(OUT):
        return True
    txt = open(OUT, encoding='utf-8').read(3000)
    return (any(sha(p) not in txt for p in SRC.values()) or not os.path.isfile(KB_OUT)
            or sha(KB_OUT) != sha(OUT))


if __name__ == '__main__':
    if '--check' in sys.argv:
        s = stale()
        print('STALE' if s else 'OK')
        sys.exit(1 if s else 0)
    txt, ver = build()
    open(OUT, 'w', encoding='utf-8').write(txt)
    with open(KB_OUT, 'w', encoding='utf-8') as out:
        out.write(txt)
    print('wrote', OUT, len(txt.encode('utf-8')) // 1000, 'kB', 'version', ver)
