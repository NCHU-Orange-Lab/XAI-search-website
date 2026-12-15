"""Round 21, part 2 (2026-11-22): two rows whose grade did not match what was read (found by the pre-publication claims review).
Both papers were re-read in full; outputs in handoff/checks/regrade_r21/*.json.
- fine (FiNE, arXiv 2503.01090): every experiment table read -> grade A; E, P2, P3 rewritten; M1, pi1, U4, V1, V3 corrected.
- p145 (MNEME, arXiv 2507.21084): the coded loop (retrain on high-activation samples to undo side effects) has no result
  anywhere: one sentence in the arXiv v1 abstract, no method, no numbers, and the EMNLP 2025 version drops the sentence.
  Everything the paper measures is the detection pipeline. Removed under inclusion test 2 (no improvement experiment),
  as Persona Features was in round 19.
Run from xai/data:  python patch30.py   (after patch29.py)
"""
import json, shutil, os
H = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(H, 'loops.json')
shutil.copy(P, os.path.join(H, '..', 'archive', 'data', 'loops.r21a.json'))
L = json.load(open(P, encoding='utf-8'))
G = os.path.join(H, '..', '..', 'handoff', 'checks', 'regrade_r21')
f = json.load(open(os.path.join(G, 'fine.json'), encoding='utf-8'))
x = next(r for r in L if r['id'] == 'fine')
x.update(grade=f['grade'], E=f['E'], P2=f['P2'], P3=f['P3'])
for k, v in (f.get('other_corrections') or {}).items():
    assert k in x, k
    x[k] = v['new']
assert x['grade'] == 'A'
before = len(L)
L = [r for r in L if r['id'] != 'p145']
assert len(L) == before - 1
src = open(os.path.join(H, '..', '..', 'handoff', 'checks', 'audit.py'), encoding='utf-8').read()
ns = {}; exec('import re\n' + src[src.index('EXPLICIT_KEYS'):src.index('mism=')], ns)
for r in L:
    r4 = ns['r4rule'](r)
    if r4 != r['R4']: print('R4', r['id'], r['R4'], '->', r4); r['R4'] = r4
json.dump(L, open(P, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
print(len(L), 'loops; fine ->', x['grade'], '| p145 removed')
