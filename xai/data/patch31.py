"""Round 22 (2026-11-22): full re-check of every row and every round-20 exclusion against the original papers.
Inputs (scratchpad, produced by the 'rows-full-recheck' and 'exclusions-full-recheck' workflows):
  recheck/<batch>.json        re-checker proposals (every field of every row)
  recheck_judge/<batch>.json  independent judge decisions: only decisions == 'change', removals == 'remove' and accepted
                              new rows are applied here
  recheck_excl/<batch>.json and <batch>.confirm.json  exclusion re-check and the independent confirmation
Outputs: loops.json (backup loops.r21.json), r20_excluded.json (backup r20_excluded.r21.json),
         handoff/checks/patch31_log.tsv (every change with evidence), handoff/checks/patch31_summary.json
Run from xai/data:  python patch31.py <scratchpad>
"""
import json, os, sys, glob, shutil, collections
H = os.path.dirname(os.path.abspath(__file__))
SP = sys.argv[1]
P = os.path.join(H, 'loops.json'); X = os.path.join(H, 'r20_excluded.json')
shutil.copy(P, os.path.join(H, 'loops.r21.json')); shutil.copy(X, os.path.join(H, 'r20_excluded.r21.json'))
L = json.load(open(P, encoding='utf-8')); EX = json.load(open(X, encoding='utf-8'))
KEYS = list(L[0].keys()); byid = {x['id']: x for x in L}
CK = os.path.join(H, '..', '..', 'handoff', 'checks')
log = open(os.path.join(CK, 'patch31_log.tsv'), 'w', encoding='utf-8')
log.write('kind\tbatch\trow\tfield\told\tnew\tevidence\n')
S = collections.Counter(); problems = []
ALIAS = {'π1': 'pi1', 'π2': 'pi2', 'π3': 'pi3', 'pi_1': 'pi1', 'pi_2': 'pi2', 'pi_3': 'pi3'}
def norm_val(field, v):
    if field == 'year':
        return int(str(v).strip()[:4])
    if field == 'obf':
        if v in (None, '', 'null', 'None', 'N/A'): return None
        s = str(v).strip()
        return 'yes' if s.lower().startswith('yes') else ('no' if s.lower().startswith('no') else s)
    return v
def clean(s): return str(s).replace('\t', ' ').replace('\n', ' ')[:600]

# ---- rows: judge decisions ----
removed = []; added = []
for jf in sorted(glob.glob(os.path.join(SP, 'recheck_judge', 'b*.json'))):
    b = os.path.basename(jf)[:-5]
    try:
        J = json.load(open(jf, encoding='utf-8'))
    except Exception as e:
        problems.append(f'unreadable judge file {b}: {e}'); continue
    for d in J.get('decisions') or []:
        if d.get('decision') != 'change': S['keep'] += 1; continue
        rid = d.get('row_id'); f = ALIAS.get(d.get('field'), d.get('field'))
        if rid not in byid: problems.append(f'{b}: unknown row {rid}'); continue
        if f not in KEYS: problems.append(f'{b}: unknown field {f} for {rid}'); continue
        old = byid[rid][f]; new = norm_val(f, d.get('final'))
        if new == old: S['same'] += 1; continue
        byid[rid][f] = new; S['changed'] += 1; S['field:' + f] += 1
        log.write('\t'.join(['change', b, rid, f, clean(old), clean(new), clean(d.get('evidence', '')) + ' | ' + clean(d.get('why', ''))]) + '\n')
    for r in J.get('removals') or []:
        if r.get('decision') != 'remove': continue
        for rid in r.get('row_ids') or []:
            if rid in byid:
                removed.append({'id': rid, 'name': byid[rid]['name'], 'title': byid[rid]['title'], 'link': byid[rid]['link'],
                                'category': r.get('category'), 'reason': r.get('reason'), 'batch': b})
                log.write('\t'.join(['remove', b, rid, '', clean(byid[rid]['name']), '', clean(r.get('category')) + ' | ' + clean(r.get('reason'))]) + '\n')
    for nr in J.get('new_rows') or []:
        if not isinstance(nr, dict) or set(nr.keys()) != set(KEYS):
            problems.append(f'{b}: new row with wrong keys {sorted(set(nr) ^ set(KEYS)) if isinstance(nr, dict) else nr}'); continue
        if nr['id'] in byid: problems.append(f'{b}: new row id exists {nr["id"]}'); continue
        added.append(nr); byid[nr['id']] = nr
        log.write('\t'.join(['add', b, nr['id'], '', '', clean(nr['name']), clean(nr.get('E', ''))[:200]]) + '\n')
# batches whose re-check proposed errors but have no judge file
for rf in sorted(glob.glob(os.path.join(SP, 'recheck', 'b*.json'))):
    b = os.path.basename(rf)[:-5]
    try: R = json.load(open(rf, encoding='utf-8'))
    except Exception as e: problems.append(f'unreadable recheck file {b}: {e}'); continue
    need = any(c.get('severity') in ('error', 'style') for p in R.get('papers', []) for c in p.get('row_checks', [])) or \
           any(p.get('proposed_removal') or p.get('new_rows') for p in R.get('papers', []))
    if need and not os.path.exists(os.path.join(SP, 'recheck_judge', b + '.json')):
        problems.append(f'{b}: proposals but no judge file')
    for p in R.get('papers', []):
        if p.get('read_status') != 'full': S['read_' + str(p.get('read_status'))] += 1

L = [x for x in L if x['id'] not in {r['id'] for r in removed}] + added

# ---- exclusions ----
exd = {e['id']: e for e in EX}; ex_changes = []; ex_included = []
for cf in sorted(glob.glob(os.path.join(SP, 'recheck_excl', 'e*.confirm.json'))):
    b = os.path.basename(cf).split('.')[0]
    C = json.load(open(cf, encoding='utf-8'))
    for e in C.get('entries') or []:
        i = e.get('id'); fd = e.get('final_decision')
        key = i if i in exd else ('x' + i if 'x' + i in exd else i.lstrip('x'))
        if key not in exd: problems.append(f'{b}: unknown excluded id {i}'); continue
        if fd == 'fix-reason':
            old = dict(exd[key]); exd[key]['category'] = e.get('category') or exd[key]['category']; exd[key]['reason'] = e.get('reason') or exd[key]['reason']
            ex_changes.append({'id': key, 'old': old, 'new': dict(exd[key])})
            log.write('\t'.join(['excl-fix', b, key, 'category/reason', clean(old['category'] + ' | ' + old['reason']), clean(exd[key]['category'] + ' | ' + exd[key]['reason']), clean(e.get('evidence', ''))]) + '\n')
        elif fd == 'include':
            rows = e.get('rows') or []
            ok = [r for r in rows if isinstance(r, dict) and set(r.keys()) == set(KEYS) and r['id'] not in byid]
            if not ok: problems.append(f'{b}: include {key} but no valid rows'); continue
            L.extend(ok); [byid.__setitem__(r['id'], r) for r in ok]
            ex_included.append({'id': key, 'rows': [r['id'] for r in ok], 'old': dict(exd[key])}); del exd[key]
            log.write('\t'.join(['excl-include', b, key, '', '', ','.join(r['id'] for r in ok), clean(e.get('evidence', ''))]) + '\n')
EX = [e for e in EX if e['id'] in exd]

# ---- derived fields ----
src = open(os.path.join(CK, 'audit.py'), encoding='utf-8').read()
ns = {}; exec('import re\n' + src[src.index('EXPLICIT_KEYS'):src.index('mism=')], ns)
for x in L:
    r4 = ns['r4rule'](x)
    if r4 != x['R4']:
        log.write('\t'.join(['derived', '', x['id'], 'R4', x['R4'], r4, 'r4rule after field changes']) + '\n'); x['R4'] = r4; S['R4_rederived'] += 1
json.dump(L, open(P, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
json.dump(EX, open(X, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
summary = {'rows_now': len(L), 'changes': S['changed'], 'kept': S['keep'], 'unchanged_same': S['same'],
           'fields': {k[6:]: v for k, v in S.items() if k.startswith('field:')}, 'R4_rederived': S['R4_rederived'],
           'removed': removed, 'added': [a['id'] for a in added], 'excl_fixed': len(ex_changes), 'excl_included': ex_included,
           'excl_now': len(EX), 'read_status_not_full': {k: v for k, v in S.items() if k.startswith('read_')}, 'problems': problems}
json.dump(summary, open(os.path.join(CK, 'patch31_summary.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in summary.items() if k not in ('removed', 'excl_included')}, ensure_ascii=False, indent=1))
print('removed', len(removed), 'excl_included', len(ex_included))
