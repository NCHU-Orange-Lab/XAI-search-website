"""Stratified sample for the model-model agreement check (design §10).
~150 A/B loops; every mechanism (>= 8 each) and every R1 class (>= 4 each, or all if fewer) and every boundary rule
code seen in the data (>= 1 each) represented; the rest proportional to mechanism counts. Split rows (-sN) excluded.
Coders get only identifying text (name, title, link, P2, sibling loop names) -- no codes.
Writes handoff/checks/r25_agree/sample.json and batches/aNN.json (5 loops each, grouped by paper).
Usage: python -X utf8 sample_agree.py"""
import json, os, re, random, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
OUT = ROOT + '/handoff/checks/r25_agree'
os.makedirs(OUT + '/batches', exist_ok=True)
os.makedirs(OUT + '/coder1', exist_ok=True)
os.makedirs(OUT + '/coder2', exist_ok=True)
L = json.load(open(ROOT + '/xai/data/loops_v6.json', encoding='utf-8'))
rng = random.Random(20261123)
pool = [r for r in L if r.get('grade') in ('A', 'B') and not re.search(r'-s\d+$', r['id'])]
rng.shuffle(pool)
mech = lambda r: r['derived']['mech']
bcodes = lambda r: set(re.findall(r'\bB(\d\d)\b', r.get('boundary') or ''))
TARGET = 150
chosen, seen = [], set()


def take(r):
    if r['id'] not in seen:
        seen.add(r['id']); chosen.append(r)


for m in sorted({mech(r) for r in pool}):
    for r in [r for r in pool if mech(r) == m][:8]:
        take(r)
for c in sorted({r['R1'] for r in pool}):
    have = sum(1 for r in chosen if r['R1'] == c)
    for r in [r for r in pool if r['R1'] == c and r['id'] not in seen][:max(0, 4 - have)]:
        take(r)
for b in sorted(set().union(*[bcodes(r) for r in pool])):
    if not any(b in bcodes(r) for r in chosen):
        r = next((r for r in pool if b in bcodes(r) and r['id'] not in seen), None)
        if r: take(r)
cnt = collections.Counter(mech(r) for r in pool)
while len(chosen) < TARGET:
    have = collections.Counter(mech(r) for r in chosen)
    m = max(cnt, key=lambda k: cnt[k] / len(pool) * TARGET - have[k])
    r = next((r for r in pool if mech(r) == m and r['id'] not in seen), None)
    if r is None:
        cnt.pop(m); continue
    take(r)

by_link = collections.defaultdict(list)
for r in L:
    by_link[r.get('link')].append(r)


def fulltext(link):
    m = re.search(r'arxiv\.org/abs/([0-9]{4}\.[0-9]{4,5})', link or '')
    p = f"{ROOT}/handoff/fulltext_cache/papers/{m.group(1)}.txt" if m else None
    return p if p and os.path.exists(p) else None


items = []
for r in chosen:
    sib = [{'id': s['id'], 'name': s['name']} for s in by_link[r.get('link')] if s['id'] != r['id']]
    items.append({'id': r['id'], 'name': r['name'], 'title': r['title'], 'link': r['link'], 'description': r.get('P2'),
                  'other_loops_in_same_paper': sib, 'fulltext': fulltext(r.get('link'))})
items.sort(key=lambda x: (x['link'] or '', x['id']))
batches = [items[i:i + 5] for i in range(0, len(items), 5)]
for i, b in enumerate(batches):
    json.dump({'batch': f'a{i:02d}', 'items': b}, open(f'{OUT}/batches/a{i:02d}.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
json.dump({'ids': [r['id'] for r in chosen], 'seed': 20261123,
           'by_mech': collections.Counter(mech(r) for r in chosen), 'by_R1': collections.Counter(r['R1'] for r in chosen),
           'boundary_codes': sorted(set().union(*[bcodes(r) for r in chosen]))},
          open(OUT + '/sample.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('sample', len(chosen), 'batches', len(batches), 'no fulltext', sum(1 for x in items if not x['fulltext']))
print(collections.Counter(mech(r) for r in chosen))
print(collections.Counter(r['R1'] for r in chosen))
print('boundary codes covered', sorted(set().union(*[bcodes(r) for r in chosen])), 'of', sorted(set().union(*[bcodes(r) for r in pool])))
