"""Round 19, part 2 (2026-11-22): appendix sample check (15 B-grade rows, stratified by route, seed 20261122) and link-title fixes.
Each row was re-read in full (body + appendices + secondary tables) by a separate reader; the field corrections, P3 additions and
grade upgrades below come from handoff/checks/appendix_check_r19/*.json (copied from the reader output), applied verbatim.
Run from xai/data:  python patch27.py
"""
import json, shutil, os, glob
H = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(H, 'loops.json')
shutil.copy(P, os.path.join(H, '..', 'archive', 'data', 'loops.r19a.json'))
L = json.load(open(P, encoding='utf-8'))
I = {x['id']: x for x in L}
A = os.path.join(H, '..', '..', 'handoff', 'checks', 'appendix_check_r19')
log = []
for f in sorted(glob.glob(os.path.join(A, '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    x = I[d['id']]
    for k, v in (d.get('field_corrections') or {}).items():
        assert k in x, (d['id'], k)
        new = v['new']
        if k == 'year': new = int(new)
        log.append((d['id'], k, str(x[k])[:60], str(new)[:60]))
        x[k] = new
    add = (d.get('P3_addition') or '').strip()
    if add and add not in x['P3']:
        x['P3'] = x['P3'].rstrip() + ' Appendix check (round 19): ' + add
    if d.get('upgrade_to_A') and x['grade'] == 'B':
        x['grade'] = 'A'; log.append((d['id'], 'grade', 'B', 'A'))
# R4 follows the rule (V1 / R1 may have changed)
import re
src = open(os.path.join(H, '..', '..', 'handoff', 'checks', 'audit.py'), encoding='utf-8').read()
ns = {}; exec('import re\n' + src[src.index('EXPLICIT_KEYS'):src.index('mism=')], ns)
for d in glob.glob(os.path.join(A, '*.json')):
    x = I[json.load(open(d, encoding='utf-8'))['id']]
    r4 = ns['r4rule'](x)
    if r4 != x['R4']: log.append((x['id'], 'R4', x['R4'], r4)); x['R4'] = r4
# codebook producer vocabulary (human | model | human + model | none): the verifier only compares with human ground truth
if I['step']['R3'].startswith('annotation / score · rule'):
    I['step']['R3'] = 'annotation / score · human (ground-truth answers; trace correctness checked by a deterministic rule-based verifier, App. A.2)'
# link check (handoff/checks/linkcheck_manual_r19.txt): current official titles
I['drift']['title'] = 'DRIFT: Data Selection for LLM Instruction Tuning via On-Policy Attribution (v1 title: DRIFT: Refining Instruction Data via On-Policy Data Attribution)'
I['safesteer']['title'] = 'A Simple Yet Effective Method for Non-Refusing Context Relevant Fine-grained Safety Steering in LLMs'
json.dump(L, open(P, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
for r in log: print(*r, sep=' | ')
import collections
print(len(L), collections.Counter(x['grade'] for x in L))
