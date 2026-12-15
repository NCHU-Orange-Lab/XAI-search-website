"""Build draft5 recode batches from the draft4 coding output (handoff/checks/r23_code/out/bNNN.json).
Each item: current row, the rule gaps that listed this loop (chosen rule text + expected effect), full-text path.
Also writes handoff/checks/r25_recode/DRAFT5_RULES.md (all 51 adopted rules).
Usage: python -X utf8 prep_recode.py"""
import json, os, re, glob, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
SRC = ROOT + '/handoff/checks/r23_code/out'
OUT = ROOT + '/handoff/checks/r25_recode'
os.makedirs(OUT + '/batches', exist_ok=True)
os.makedirs(OUT + '/out', exist_ok=True)
gaps = json.load(open(ROOT + '/handoff/checks/r23_code/rule_gaps_merged.json', encoding='utf-8'))['gaps']
loops = {r['id']: r for r in json.load(open(ROOT + '/xai/data/loops_v6.json', encoding='utf-8'))}


def base_id(rid):
    return re.sub(r'-s\d+$', '', rid)


# rules digest
lines = ['# draft5 採用的 51 條規則（由 rule_gaps_merged.json 產生；設計檔 draft5 為正式條文，衝突時以設計檔為準）', '']
for i, g in enumerate(gaps):
    o = g['options'][g['chosen']]
    who = '使用者決定' if g['needs_user'] else '推薦選項'
    lines.append(f"## {i}. {g['key']}（欄位：{'、'.join(g['fields'])}；{who}）")
    pass
    lines.append(f"規則：{o['rule_text']}")
    if g['key'] == 'G1-multi-goal':
        lines.append('補充：使用者選「取論文主旨」。另採推薦選項中與此相容的子規則：檢查能力保留或副作用的一般 benchmark 欄不算目標；'
                     '只降低讀數本身的計算成本不算 efficiency；清單外目標對照（對抗樣本或補丁穩健性 → shortcut / OOD；防止濫用或蒸餾 → safety；'
                     '只為讓電路或模型更易解釋 → general capability，寫 G1_detail）。')
    lines.append('')
open(OUT + '/DRAFT5_RULES.md', 'w', encoding='utf-8').write('\n'.join(lines))

G1_NOTE = ('補充：使用者選「取論文主旨」。另採推薦選項中與此相容的子規則：檢查能力保留或副作用的一般 benchmark 欄不算目標；只降低讀數本身的計算成本不算 efficiency；'
           '清單外目標對照（對抗樣本或補丁穩健性 → shortcut / OOD；防止濫用或蒸餾 → safety；只為讓電路或模型更易解釋 → general capability，寫 G1_detail）。')
hints = collections.defaultdict(list)
for i, g in enumerate(gaps):
    o = g['options'][g['chosen']]
    for lid in g['loop_ids']:
        hints[lid].append({'gap': i, 'key': g['key'], 'fields': g['fields'], 'decided_by': g['decided_by'], 'rule': o['rule_text'] + (' ' + G1_NOTE if g['key'] == 'G1-multi-goal' else ''), 'effect_if_rule_applies': o['effect']})


def fulltext(link):
    m = re.search(r'arxiv\.org/abs/([0-9]{4}\.[0-9]{4,5})', link or '')
    if not m:
        return None
    p = f"{ROOT}/handoff/fulltext_cache/papers/{m.group(1)}.txt"
    return p if os.path.exists(p) else None


BY_ID = ROOT + '/handoff/checks/r25_draft5/boundary_by_id.json'
bnd = json.load(open(BY_ID, encoding='utf-8')) if os.path.exists(BY_ID) else {}
print('boundary entries', len(bnd))

index, n_rows, n_hint, n_bnd = [], 0, 0, 0
for f in sorted(glob.glob(SRC + '/b*.json')):
    b = json.load(open(f, encoding='utf-8'))
    items = []
    for r in b['rows']:
        lp = loops.get(r['id']) or loops.get(base_id(r['id'])) or {}
        h = hints.get(r['id'], []) + ([x for x in hints.get(base_id(r['id']), [])] if base_id(r['id']) != r['id'] else [])
        be = bnd.get(r['id'], []) + (bnd.get(base_id(r['id']), []) if base_id(r['id']) != r['id'] else [])
        items.append({'id': r['id'], 'title': lp.get('title'), 'link': lp.get('link'), 'current_row': r,
                      'gap_hints': h, 'boundary_entries_draft5': be, 'must_read': bool(h) or bool(be),
                      'fulltext': fulltext(lp.get('link'))})
        n_rows += 1; n_hint += bool(h); n_bnd += bool(be)
    json.dump({'batch': b['batch'], 'items': items}, open(f"{OUT}/batches/{b['batch']}.json", 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    index.append({'batch': b['batch'], 'n': len(items), 'n_hint': sum(1 for x in items if x['must_read'])})
json.dump(index, open(OUT + '/batches/index.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
missing = [lid for lid in hints if lid not in {x['id'] for f in glob.glob(OUT + '/batches/b*.json')
                                                for x in json.load(open(f, encoding='utf-8'))['items']}
           and base_id(lid) == lid]
print('batches', len(index), 'rows', n_rows, 'rows with hints', n_hint, 'rows with boundary entries', n_bnd,
      'must_read', sum(x['n_hint'] for x in index), 'hint ids not found', len(missing), missing[:20])
