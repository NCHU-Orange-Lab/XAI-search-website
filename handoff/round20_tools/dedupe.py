"""Mark search candidates already present anywhere in the survey (loops.json links, page text incl. exclusions / bibliography).
Usage: python dedupe.py <scratchpad> <repo>"""
import sys, json, re, os
S, R = sys.argv[1], sys.argv[2]
C = json.load(open(os.path.join(S, 'search', 'results.json'), encoding='utf-8'))
L = json.load(open(os.path.join(R, 'xai', 'data', 'loops.json'), encoding='utf-8'))
page = open(os.path.join(R, 'xai', 'index.html'), encoding='utf-8').read()
in_loops = set(m for x in L for m in re.findall(r'(\d{4}\.\d{4,5})', x['link']))
in_page = set(re.findall(r'(\d{4}\.\d{4,5})', page))
titles = {re.sub(r'[^a-z0-9]', '', x['title'].lower())[:60] for x in L if x.get('title')}
for c in C:
    t = re.sub(r'[^a-z0-9]', '', c['title'].lower())[:60]
    c['status'] = 'in-loops' if (c['id'] in in_loops or t in titles) else ('on-page' if c['id'] in in_page else 'new')
json.dump(C, open(os.path.join(S, 'search', 'results.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
from collections import Counter
print(Counter(c['status'] for c in C))
print('2026 loops already in table:', sum(1 for x in L if x['year'] == 2026))
for c in C:
    if c['status'] != 'new': print(c['status'], c['id'], c['title'][:90], c['q'])
