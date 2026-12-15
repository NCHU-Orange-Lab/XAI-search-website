"""Convert round-24 final outputs into merge_v6.py inputs (merge_v6.py --extra-in <OUT_ROOT>/merge_in).
Writes <OUT_ROOT>/merge_in/coded/r24_NNN.json ({"batch","codebook_version","rows"} like the coding batches),
<OUT_ROOT>/merge_in/stored.json (bibliographic + E/P fields by loop id, the role stored_fields play for older rows) and
<OUT_ROOT>/merge_in/excluded.json (excluded papers, same keys as xai/data/r20_excluded.json).
Refuses to run if qa_r24.py --stage final reports errors (override with --force, which is recorded in the output).
Usage: python -X utf8 r24_to_merge.py --root OUT_ROOT [--force]"""
import json, os, sys, glob, argparse, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
sys.path.insert(0, ROOT + '/xai/v6')
import codebook as C  # noqa: E402
BIB = ('name', 'title', 'link', 'year', 'venue', 'pub_year', 'grade', 'E', 'P1', 'P2', 'P3')

ap = argparse.ArgumentParser()
ap.add_argument('--root', required=True)
ap.add_argument('--force', action='store_true')
a = ap.parse_args()
root = a.root.rstrip('/\\')
qa = subprocess.run([sys.executable, '-X', 'utf8', ROOT + '/handoff/round24_tools/qa_r24.py', '--root', root, '--all', '--stage', 'final'],
                    capture_output=True, text=True, encoding='utf-8')
if qa.returncode and not a.force:
    sys.exit('qa_r24 --stage final reports errors; fix them first (see qa_report_final.json)\n' + qa.stdout[-2000:])
out = root + '/merge_in'
os.makedirs(out + '/coded', exist_ok=True)
stored, excluded, rows = {}, [], []
for f in sorted(glob.glob(root + '/final/*.json')):
    d = json.load(open(f, encoding='utf-8'))
    if d['verdict'] == 'exclude':
        excluded.append({'id': d['paper'], 'category': d.get('exclusion_category'), 'reason': d.get('reason', ''),
                         'title': (json.load(open(f'{root}/rows/{d["paper"]}.json', encoding='utf-8')).get('rows') or [{}])[0].get('title', '')
                         if os.path.exists(f'{root}/rows/{d["paper"]}.json') else '', 'round': 24})
        continue
    for r in d['rows']:
        stored[r['id']] = {k: r.get(k) for k in BIB}
        c = {k: v for k, v in r.items() if k not in ('E', 'P1', 'P2', 'P3')}
        c['round'] = 24
        rows.append(c)
for i in range(0, len(rows), 50):
    json.dump({'batch': f'r24_{i // 50:03d}', 'codebook_version': C.VERSION, 'rows': rows[i:i + 50]},
              open(f'{out}/coded/r24_{i // 50:03d}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(stored, open(out + '/stored.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(excluded, open(out + '/excluded.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({'qa_forced': bool(qa.returncode and a.force), 'rows': len(rows), 'excluded_papers': len(excluded)},
          open(out + '/manifest.json', 'w', encoding='utf-8'), indent=1)
print('rows', len(rows), 'papers excluded', len(excluded), 'qa forced' if (qa.returncode and a.force) else 'qa clean')
