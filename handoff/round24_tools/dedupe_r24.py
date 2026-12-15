"""Mark round-24 candidates already handled: in loops (incl. round-23 additions), excluded, or screened in round 20.
Writes handoff/checks/r24_search/candidates_new.json (status == new) and prints counts."""
import json, re, os, glob, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
C = json.load(open(ROOT + '/handoff/checks/r24_search/results.json', encoding='utf-8'))
L = json.load(open(ROOT + '/xai/data/loops.json', encoding='utf-8'))
in_loops = set(m for x in L for m in re.findall(r'(\d{4}\.\d{4,5})', x.get('link', '')))
for f in glob.glob(ROOT + '/handoff/checks/r23_work/cand_*.json'):
    c = json.load(open(f, encoding='utf-8'))
    for k in ('arxiv',):
        if c.get(k): in_loops.add(re.search(r'(\d{4}\.\d{4,5})', str(c[k])).group(1))
in_loops.add('2509.00328')
titles = {re.sub(r'[^a-z0-9]', '', (x.get('title') or '').lower())[:60] for x in L}
excl = {e['id'] for e in json.load(open(ROOT + '/xai/data/r20_excluded.json', encoding='utf-8'))}
r20 = {r['id'] for r in json.load(open(ROOT + '/handoff/round20_tools/search/results.json', encoding='utf-8'))}
page = open(ROOT + '/xai/index.html', encoding='utf-8').read()
on_page = set(re.findall(r'(\d{4}\.\d{4,5})', page))
st = collections.Counter()
new = []
for c in C:
    t = re.sub(r'[^a-z0-9]', '', c['title'].lower())[:60]
    if c['id'] in in_loops or t in titles: s = 'in-loops'
    elif c['id'] in excl: s = 'excluded'
    elif c['id'] in r20: s = 'r20-screened'
    elif c['id'] in on_page: s = 'on-page'
    elif re.search(r'withdrawn', c.get('comment') or '', re.I): s = 'withdrawn'
    else: s = 'new'
    c['status'] = s; st[s] += 1
    if s == 'new': new.append(c)
json.dump(C, open(ROOT + '/handoff/checks/r24_search/results.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(new, open(ROOT + '/handoff/checks/r24_search/candidates_new.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(st)
print('new by year', collections.Counter(c['published'][:4] for c in new))
