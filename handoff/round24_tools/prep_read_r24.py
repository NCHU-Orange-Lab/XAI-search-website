"""Pack the round-24 screened candidates into reading batches (likely: 4 papers per batch, maybe: 6 per batch).
Papers already decided in handoff/checks/r24_read/rows/ are skipped.
Writes handoff/checks/r24_read/batches/rNNN.json and index.json.
Usage: python -X utf8 prep_read_r24.py"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
OUT = ROOT + '/handoff/checks/r24_read'
for d in ('batches', 'rows', 'verify', 'judge'):
    os.makedirs(f'{OUT}/{d}', exist_ok=True)
kept = json.load(open(ROOT + '/handoff/checks/r24_search/screen_kept.json', encoding='utf-8'))
meta = {c['id']: c for c in json.load(open(ROOT + '/handoff/checks/r24_search/results.json', encoding='utf-8'))}
done = {f[:-5] for f in os.listdir(OUT + '/rows') if f.endswith('.json')}


def item(k):
    m = meta.get(k['id'], {})
    t = f"{ROOT}/handoff/fulltext_cache/papers/{k['id']}.txt"
    return {'id': k['id'], 'title': m.get('title'), 'published': m.get('published'), 'comment': m.get('comment'),
            'screen_level': k['level'], 'screen_note': k.get('note'), 'fulltext': t if os.path.exists(t) else None}


batches = []
for level, size in (('likely', 4), ('maybe', 6)):
    todo = sorted((k for k in kept if k['level'] == level and k['id'] not in done), key=lambda k: k['id'])
    for i in range(0, len(todo), size):
        batches.append([item(k) for k in todo[i:i + size]])
index = []
for i, b in enumerate(batches):
    name = f'r{i:03d}'
    json.dump({'batch': name, 'papers': b}, open(f'{OUT}/batches/{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    index.append({'batch': name, 'ids': [p['id'] for p in b], 'level': b[0]['screen_level']})
json.dump(index, open(OUT + '/batches/index.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('batches', len(batches), 'papers', sum(len(b) for b in batches), 'skipped (decided)', len(done),
      'no fulltext', sum(1 for b in batches for p in b if not p['fulltext']))
