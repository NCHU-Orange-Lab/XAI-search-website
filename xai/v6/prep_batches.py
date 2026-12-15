"""Build coding batches for the v6 migration.
Output: handoff/checks/r23_code/batches/bNNN.json and index.json."""
import json, os, re, collections, glob
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
OUT = ROOT + '/handoff/checks/r23_code/batches'
os.makedirs(OUT, exist_ok=True)
rows = json.load(open(ROOT + '/xai/data/loops.json', encoding='utf-8'))
RETRACTED = {'asa', 'x2606.22886'}
rows = [r for r in rows if r['id'] not in RETRACTED]

# new candidate papers (round 23): use their 36-field rows as stored fields
for f in sorted(glob.glob(ROOT + '/handoff/checks/r23_work/cand_*.json')):
    c = json.load(open(f, encoding='utf-8'))
    if c.get('decision') != 'include':
        continue
    for r36 in c.get('rows_36') or []:
        r = dict(r36)
        r['_new_r23'] = os.path.basename(f)
        r['_draft_v6'] = next((v for v in (c.get('rows_v6') or []) if v.get('id') in (None, r['id'])), None)
        rows.append(r)

# boundary list entries by id (tables A, B, C, E; D is the mechanism count table and has no loop rows)
bl = open(ROOT + '/handoff/boundary_list_v6_2026-11-23.md', encoding='utf-8').read()
entries = collections.defaultdict(list)
table = None
for line in bl.split('\n'):
    if line.startswith('## A.'): table = 'A'
    elif line.startswith('## B.'): table = 'B'
    elif line.startswith('## C.'): table = 'C'
    elif line.startswith('## D.'): table = None
    elif line.startswith('## E.'): table = 'E'
    if table and line.startswith('| ') and not line.startswith('| loop id') and not line.startswith('|---'):
        cells = [c.strip() for c in line.strip('|').split('|')]
        entries[cells[0]].append({'table': table, 'cells': cells})
NINE = {'x2603.03326', 'x2605.01699-2', 'x2606.18790-2', 'x2608.29458', 'x2609.20722-2', 'x2609.34678', 'x2610.07996', 'x2610.07996-2', 'x2610.40055-2'}
# split rows that exist only in loops_v6.json (<id>-sN): their boundary entries go to the batch item of the original id, tagged for_id
_ids = {r['id'] for r in rows}
for _rid in [k for k in entries if k not in _ids]:
    _m = re.match(r'^(.*)-s\d+$', _rid)
    if _m and _m.group(1) in _ids:
        for _e in entries.pop(_rid):
            entries[_m.group(1)].append(dict(_e, for_id=_rid))
_orphans = sorted(k for k in entries if k not in _ids)


def must_read(rid):
    for e in entries.get(rid, []):
        if e['table'] == 'C':
            return True
        if e['table'] in ('A', 'B', 'E') and e['cells'][-1] == '是':
            return True
    return rid in NINE


def fulltext(link):
    m = re.search(r'arxiv\.org/abs/([0-9]{4}\.[0-9]{4,5})', link or '')
    if not m:
        return None
    p = f"{ROOT}/handoff/fulltext_cache/papers/{m.group(1)}.txt"
    return p if os.path.exists(p) else None


# group by paper (link), pack into batches of <= 8 rows
by_paper = collections.OrderedDict()
for r in rows:
    by_paper.setdefault(r.get('link') or r['id'], []).append(r)
batches, cur = [], []
for link, rs in by_paper.items():
    if cur and len(cur) + len(rs) > 8:
        batches.append(cur); cur = []
    cur.extend(rs)
    if len(cur) >= 8:
        batches.append(cur); cur = []
if cur:
    batches.append(cur)

index = []
for i, b in enumerate(batches):
    items = []
    for r in b:
        items.append({'id': r['id'], 'stored_fields': {k: v for k, v in r.items() if not k.startswith('_')},
                      'draft_v6_from_r23_reader': r.get('_draft_v6'), 'boundary_entries': entries.get(r['id'], []),
                      'must_read': must_read(r['id']) or bool(r.get('_new_r23')), 'fulltext': fulltext(r.get('link'))})
    name = f'b{i:03d}'
    json.dump({'batch': name, 'items': items}, open(f'{OUT}/{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    index.append({'batch': name, 'ids': [r['id'] for r in b], 'n_must_read': sum(1 for x in items if x['must_read'])})
json.dump(index, open(OUT + '/index.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('boundary ids not in any batch row:', _orphans)
print('rows', len(rows), 'batches', len(batches), 'must_read', sum(x['n_must_read'] for x in index),
      'no_fulltext', sum(1 for r in rows if not fulltext(r.get('link'))))
