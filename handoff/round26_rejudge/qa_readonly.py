"""Read-only final-stage QA over all round-24 final files (uses qa_r24 functions; writes only the report path given).
Usage: python -X utf8 qa_readonly.py <report.json>"""
import json, os, sys, subprocess, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(os.sep, '/')
sys.path.insert(0, ROOT + '/handoff/round24_tools')
import qa_r24 as qa
R = ROOT + '/handoff/checks/r24_read'
rp = subprocess.run([sys.executable, '-X', 'utf8', ROOT + '/handoff/round24_tools/build_rulepack.py', '--check'], capture_output=True, text=True)
ok = rp.returncode == 0
print('rulepack --check', (rp.stdout + rp.stderr).strip())
meta, existing = qa.arxiv_meta(), qa.existing_ids()
idx = {p: b['batch'] for b in json.load(open(R + '/batches/index.json', encoding='utf-8')) for p in b['ids']}
tot = collections.Counter(); rep = {}
for f in sorted(os.listdir(R + '/final')):
    aid = f[:-5]
    E, Wn = qa.check_paper(R, aid, 'final', meta, existing, ok)
    E += qa.stage_checks(R, aid)
    rep[aid] = {'batch': idx.get(aid), 'errors': E, 'warnings': Wn}
    tot['papers'] += 1; tot['errors'] += len(E); tot['warnings'] += len(Wn); tot['papers_with_errors'] += bool(E)
    for x in Wn:
        tot['W:' + x.split('] ')[-1].split(' ')[0]] += 1
    for x in E:
        tot['E:' + x.split('] ')[-1].split(' ')[0]] += 1
json.dump({'summary': tot, 'papers': rep}, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(tot, ensure_ascii=False))
