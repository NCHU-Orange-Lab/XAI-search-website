"""Collect rule issues from every reviewed record (published + pending) into one Markdown file."""
import json, glob, os, collections
seen = {}
for f in sorted(glob.glob('kb/results/backfill/b*/decisions.jsonl')):
    for l in open(f, encoding='utf8'):
        if l.strip():
            r = json.loads(l); seen[r['id']] = (os.path.basename(os.path.dirname(f)), r)
for f in sorted(glob.glob('kb/results/backfill_parallel/b*/b*/native/reader/outputs/*.json')):
    try: r = json.load(open(f, encoding='utf8'))
    except ValueError: continue
    b = f.replace(os.sep, '/').split('/')[3]
    seen.setdefault(r['id'], (b, r))
rows = [(b, pid, r['status'], i) for pid, (b, r) in seen.items() for i in r.get('issues', [])]
rows.sort()
by = collections.Counter(s for _, _, s, _ in rows)
out = ['# 全量補審規則疑義彙整（待使用者一次裁定）', '',
       f'共 {len(rows)} 項疑義、{len({p for _, p, _, _ in rows})} 篇論文；依判定分布 {dict(by)}。', '',
       '每項保留審查者原文；同類疑義請以一條裁定涵蓋，裁定後依新規則回查相關論文。', '']
for b, pid, s, i in rows:
    out.append(f'- **{b} / {pid}**（{s}）：{i.strip()}')
open('kb/results/backfill/RULE_ISSUES_ALL.md', 'w', encoding='utf8').write('\n'.join(out) + '\n')
print(len(rows), len({p for _, p, _, _ in rows}), dict(by))
