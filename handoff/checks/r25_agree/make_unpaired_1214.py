"""Rebuild the κ appendix of unpaired loop IDs against the current formal data.

Reads unpaired_review_220.json (kept unchanged) and kappa.json, re-locates every evidence
pointer in the current xai/data files, and writes unpaired_review_1214.json.
Usage: python -X utf8 -B handoff/checks/r25_agree/make_unpaired_1214.py
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
A = ROOT / 'handoff/checks/r25_agree'
loops_bytes = (ROOT / 'xai/data/loops_v6.json').read_bytes()
LOOPS = json.loads(loops_bytes)
EXC = json.loads((ROOT / 'xai/data/excluded_v6.json').read_text(encoding='utf-8'))
EXL = json.loads((ROOT / 'xai/data/excluded_loops_v6.json').read_text(encoding='utf-8'))
old = json.loads((A / 'unpaired_review_220.json').read_text(encoding='utf-8'))
kappa = json.loads((A / 'kappa.json').read_text(encoding='utf-8'))
sha = hashlib.sha256(loops_bytes).hexdigest()
if kappa['reference_sha256'] != sha:
    raise SystemExit('kappa.json 不是以目前的 xai/data/loops_v6.json 計算')

# Paper-level facts that changed after revision 220, checked by hand against the cited files.
UPDATES = {
    'p149': {
        'status_1214': '同篇同設定現以 x2402.12865 收錄（2026-12-14 使用者裁定維持），ID 不同未配對',
        'appendix_note': 'Backward Lens 舊列 p149 依 criterion-1 排除。2026-12-12 歷史補審 b004 以新 ID x2402.12865 收錄同一 forward pass shifting 設定，2026-12-14 使用者裁定維持收錄。κ 仍依 loop ID 配對，未把兩個 ID 視為同一列。',
        'extra_evidence': [
            {'path': 'kb/results/backfill/b004/decisions.jsonl', 'locator': 'id = 2402.12865'},
            {'path': 'kb/rules/intake.md', 'locator': '2026-12-14 使用者裁定 第 1 項'},
        ],
    },
}


def paper_key(link):
    return str(link or '').rstrip('/').split('/')[-1]


def loop_index(loop_id):
    return next((i for i, row in enumerate(LOOPS) if row['id'] == loop_id), None)


rows = []
by_id = {row['loop_id']: row for row in old['rows']}
for loop_id in kappa['missing_final']:
    src = by_id[loop_id]
    pid = paper_key(src['paper'])
    same_paper = [(i, row['id']) for i, row in enumerate(LOOPS) if paper_key(row.get('link')) == pid]
    exc = [i for i, row in enumerate(EXC) if pid in json.dumps(row, ensure_ascii=False)]
    exl = [i for i, row in enumerate(EXL) if pid in json.dumps(row, ensure_ascii=False)]
    evidence = [e for e in src['evidence'] if not e['path'].startswith('xai/data/')]
    evidence += [{'path': 'xai/data/loops_v6.json', 'locator': f'/{i}', 'loop_id': lid} for i, lid in same_paper]
    evidence += [{'path': 'xai/data/excluded_v6.json', 'locator': f'/{i}'} for i in exc]
    evidence += [{'path': 'xai/data/excluded_loops_v6.json', 'locator': f'/{i}'} for i in exl]
    row = {k: src[k] for k in ('loop_id', 'name', 'paper', 'original_sample', 'disposition', 'reason', 'appendix_note') if k in src}
    for key in ('rule', 'retained_other_loops'):
        if key in src:
            row[key] = src[key]
    row['status_220'] = src['disposition']
    row['same_paper_loops_1214'] = [lid for _, lid in same_paper]
    row['in_excluded_papers_1214'] = bool(exc)
    row['in_excluded_loops_1214'] = bool(exl)
    upd = UPDATES.get(loop_id, {})
    row['status_1214'] = upd.get('status_1214', '與第 220 版相同')
    if 'status_1214' in upd:
        row['disposition'] = upd['status_1214']
    if 'appendix_note' in upd:
        row['appendix_note'] = upd['appendix_note']
    row['evidence'] = evidence + upd.get('extra_evidence', [])
    if loop_index(loop_id) is not None:
        raise SystemExit(f'{loop_id} 已在正式資料中')
    rows.append(row)

# Sanity checks on the dispositions that depend on current files.
for row in rows:
    d, lid = row['status_220'], row['loop_id']
    if d == '整篇排除' and lid not in UPDATES and (row['same_paper_loops_1214'] or not row['in_excluded_papers_1214']):
        raise SystemExit(f'{lid} 的整篇排除狀態已改變')
    if d == '排除單一 loop' and not row['in_excluded_loops_1214']:
        raise SystemExit(f'{lid} 找不到排除 loop 紀錄')
    if d in ('合併', '退役並合併', '排除（同篇設定，無獨立公開排除列）') and not row['same_paper_loops_1214']:
        raise SystemExit(f'{lid} 找不到同篇保留的 loop')

newly_paired = [r['loop_id'] for r in old['rows'] if r['loop_id'] not in kappa['missing_final']]
out = {
    'reference_label': kappa['reference_label'],
    'reference_sha256': sha,
    'previous_appendix': 'handoff/checks/r25_agree/unpaired_review_220.json',
    'blind_pairs': kappa['n_both_coded'],
    'exact_id_pairs_with_reference': kappa['n_paired_final'],
    'newly_paired_since_220': [
        {'loop_id': lid, 'note': 'Dummy Forcing 現為正式 loop（同一 head 分類及 KV 裁減設定），x2601.20499 依 ID 配對。',
         'evidence': [{'path': 'xai/data/loops_v6.json', 'locator': f'/{loop_index(lid)}'},
                      {'path': 'handoff/checks/r25_agree/batches/a06.json', 'locator': '/items/2'}]}
        for lid in newly_paired
    ],
    'dispositions_1214': {},
    'rows': rows,
}
for row in rows:
    key = row['disposition']
    out['dispositions_1214'][key] = out['dispositions_1214'].get(key, 0) + 1
(A / 'unpaired_review_1214.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: out[k] for k in ('exact_id_pairs_with_reference', 'dispositions_1214')}, ensure_ascii=False))
print([r['loop_id'] for r in out['newly_paired_since_220']])
