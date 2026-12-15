"""Round 20 (2026-11-22): systematic 2026 search via the arXiv API, full-text reading of every 'likely' candidate.
Inputs (written by the round-20 collection step, see handoff/HANDOFF.md section 10):
  r20_rows.json      included rows (36 keys each), one or more per paper, ids x<arXiv id>[-k]
  r20_excluded.json  papers read in full and excluded, with category and reason
  r20_screen.json    every screened candidate (title + abstract screen: likely / maybe), with read status
Outputs: loops.json (rows appended), prelim.json (screened candidates NOT read in full; listed on the page, never counted).
Run from xai/data:  python patch28.py
"""
import json, shutil, os, collections
H = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(H, 'loops.json')
shutil.copy(P, os.path.join(H, '..', 'archive', 'data', 'loops.r19.json'))
L = json.load(open(P, encoding='utf-8'))
KEYS = list(L[0].keys()); ids = {x['id'] for x in L}
NEW = json.load(open(os.path.join(H, 'r20_rows.json'), encoding='utf-8'))
for x in NEW:
    assert list(x.keys()) == KEYS, (x.get('id'), set(KEYS) ^ set(x))
    assert x['id'] not in ids, x['id']
    ids.add(x['id']); L.append(x)
json.dump(L, open(P, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
SCR = json.load(open(os.path.join(H, 'r20_screen.json'), encoding='utf-8'))
pre = [dict(n=s['id'], link='https://arxiv.org/abs/' + s['id'], title=s['title'], venue='arXiv 2026', route=s['route'],
            pi3='', note=s['verdict'] + ': ' + s['note']) for s in SCR if not s['read']]
pre.sort(key=lambda p: (p['route'], p['n']))
json.dump(pre, open(os.path.join(H, 'prelim.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False)
LP = [x for x in L if x['grade'] != 'C']
print(len(L), 'loops;', len(NEW), 'new;', len(pre), 'prelim')
print('grade', collections.Counter(x['grade'] for x in L))
print('pi3 (A+B)', collections.Counter(x['pi3'] for x in LP))
print('year (A+B)', sorted(collections.Counter(x['year'] for x in LP).items()))
