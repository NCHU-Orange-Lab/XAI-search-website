"""Round 21 (2026-11-22): independent re-annotation of 20 post-round-10 loops, adjudication, and the C8 definition.
- Second annotation: Gemini 4 Neon (high) for 5 loops (full-text PDFs uploaded), a blind Claude Sonnet annotator for 15
  (gemini2_all.txt, blind2_all.txt; prompt gemini2_blind_prompt.md); agreement in agree2_out.json.
- Every disagreement was adjudicated against the paper text (agree2_adjudication.json): the dataset label was wrong in 5,
  right in 7, both defensible in 4. The 5 corrections and 2 wording clarifications are applied here.
- C8 is defined on the page (section 03) as "monitor readings put into a training reward or penalty". Rows whose readout is
  used only at inference (gating refusal, abstention, answer selection, re-prompting) are moved to C7, as decided by the
  user on 2026-11-22. The rule is applied to every row, including the round-20 rows added by patch28.py.
Run from xai/data:  python patch29.py   (after patch28.py)
"""
import json, shutil, os
H = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(H, 'loops.json')
shutil.copy(P, os.path.join(H, '..', 'archive', 'data', 'loops.r20.json'))
L = json.load(open(P, encoding='utf-8'))
I = {x['id']: x for x in L}
ADJ = json.load(open(os.path.join(H, 'agree2_adjudication.json'), encoding='utf-8'))
log = []
for d in ADJ:
    v = d.get('corrected_value')
    if not v: continue
    x = I[d['id']]; f = d['field']
    log.append((d['id'], f, str(x[f])[:50], v[:60], d['verdict']))
    x[f] = v
# C8 = training reward / penalty only
for x in L:
    if x['route'] == 'C8' and str(x['U1']).startswith('inference'):
        log.append((x['id'], 'route', 'C8', 'C7', 'C8 definition: inference-only monitor gate'))
        x['route'] = 'C7'
# R4 follows the rule after R1 / V1 edits
src = open(os.path.join(H, '..', '..', 'handoff', 'checks', 'audit.py'), encoding='utf-8').read()
ns = {}; exec('import re\n' + src[src.index('EXPLICIT_KEYS'):src.index('mism=')], ns)
for x in L:
    r4 = ns['r4rule'](x)
    if r4 != x['R4']: log.append((x['id'], 'R4', x['R4'], r4, 'rule')); x['R4'] = r4
json.dump(L, open(P, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
for r in log: print(*r, sep=' | ')
import collections
print(len(L), collections.Counter(x['route'] for x in L if x['grade'] != 'C'))
