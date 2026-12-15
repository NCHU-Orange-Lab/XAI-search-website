"""Gate the staged merge against the approved draft5 changes, then install after QA."""
from judgment_apply import d,stage,read,files,h,dump,v6,m,py,TRANSLATIONS,Path,sys,shutil,os,collections,subprocess
site=d/'production'
plan=read(d/'plan.json')
assert not plan['draft']
paths={f:stage/f for f in files}
assert all(h(staged)==plan['after'][f] for f,staged in paths.items())
manifest=read(site/'kb/manifest.json')
assert all(h(site/'data'/k)==v for k,v in manifest['source_assets'].items())
assert '[check] FAIL' not in (d/'production.log').read_text('utf8')
assert 'Dry run passed' in (d/'dryrun.log').read_text('utf8')
live=v6(read(site/'data/loops.json'))
base=d/'backup' if (d/'applied.json').exists() else Path('.')
source=v6(read(stage/m.LOOPS[0]))
incoming=v6(read(d/'changed.json'))
assert set(source)==set(live)==set(v6(read(stage/m.LOOPS[1])))
for f in m.LOOPS:
    old=v6(read(base/f));new=v6(read(stage/f))
    assert set(old)-set(new)==set(plan['excluded'])
    assert set(new)-set(old)==set(read(d/'revision.json')['additions'])
    assert all(new[k]==old[k] for k in old.keys()-incoming.keys())
    assert len(set(new))==len(old)-9+14
    for k,x in new.items():
        assert not x.get('exclude') or x['exclude']=='none'
        for field in ['R1','R1b','R2','M1','M2','pi3','U1','U2','V1','venue','year','pub_year','uncertain']:
            assert x.get(field)==live[k].get(field),(k,field,x.get(field),live[k].get(field))
        if f==m.LOOPS[1]:assert live[k].get('E')==x.get('E'),k
for x in read(d/'changed.json'):
    if x['derived']['problems']:assert x['notes'].strip()
assert source['x2511.16087']['R1']=='read.03'
for k,field,value in [('x2502.14133','R1b','read.12'),('x2505.06311','R1b','read.01'),('x2610.14832','venue','Transactions on Machine Learning Research 2026'),('x2508.06963','R1','read.04'),('x2508.06963-s2','R1','read.04'),('x2509.06596','R1','read.10')]:
    assert source[k][field]==value,(k,field)
for q,x in read(d/'e.json').items():
    if q not in ('E009','E024'):assert q in live[x['id']]['notes']
for row in read(d/'revision.json')['rows']:
    if row['exclude']=='criterion-1' and row['id'].startswith(('x2505.23312','x2510.16917','x2510.27400','x2512.13676')):
        assert not row['R1'] and not row['R2']
for k in ['x2510.16917-s2','x2510.16917-s3','x2510.27400-s2']:assert k in live
catalog=v6(read(site/'data/candidates.json'))
reviews={x['id']:x for f in m.REVIEWS for x in m.load_lines(stage/f)}
assert set(catalog)==set(reviews)
for k,x in reviews.items():
    assert catalog[k]['review']==x and x['status']==catalog[k]['decision'] and x['status'] not in ('rule_pending','needs_evidence'),k
assert reviews['2509.05669']['status']=='excluded'
for k in ['2502.00127','2502.18816','2406.02577','2603.07399','2402.17735','2607.08456']:assert reviews[k]['status']=='candidate'
for k,x in read(d/'decisions.json').items():assert read(site/'kb/papers'/f'{k}.json')['review']==x,k
for k in plan['added']:
    assert {r['id'] for r in read(site/'kb/papers'/f'{k}.json')['loops']}=={r['id'] for r in live.values() if r.get('paper_id')==k}
    assert k not in catalog
totals=dict(formal=len(source),changed=len(incoming),uncertain_rows=sum(bool(x.get('uncertain')) for x in source.values()),counts=manifest['counts'],reviews=len(reviews),N=plan['status'],N_formal=len(plan['added']),sources=manifest['source_assets'])
dump(d/'checked.json',totals)
print(totals['counts'],totals['uncertain_rows'],len(live))
if '--apply' in sys.argv:
    assert all(h(f)==plan['before'][f] for f in files)
    # Re-run the CLI from the exact input and require byte-identical merge outputs.
    final=d/'formal'
    final.mkdir(exist_ok=True)
    subprocess.run(py+['xai/v6/merge_v6.py','--revision-input',d/'revision.json','--dest',final/'loops_v6.json'],check=True)
    for f in files:
        if f.startswith('xai/data/'):
            paths[f]=final/Path(f).name
            assert h(paths[f])==plan['after'][f]
        copy=d/'backup'/f
        copy.parent.mkdir(parents=True,exist_ok=True)
        if not copy.exists():shutil.copy2(f,copy)
        assert h(copy)==plan['before'][f]
    newtrans='candidate_abstracts_zh_judgment1213.jsonl'
    dest=TRANSLATIONS/newtrans
    assert not dest.exists() or h(dest)==h(d/'translations'/newtrans)
    if not dest.exists():shutil.copyfile(d/'translations'/newtrans,dest)
    done=[]
    try:
        for f,staged in paths.items():
            assert h(f)==plan['before'][f]
            if h(f)==h(staged):continue
            tmp=Path(f+'.revision1213.tmp')
            shutil.copyfile(staged,tmp)
            assert h(tmp)==plan['after'][f]
            os.replace(tmp,f);done.append(f)
        assert all(h(f)==plan['after'][f] for f in files)
        dump(d/'applied.json',plan['after'])
    except BaseException:
        for f in reversed(done):shutil.copy2(d/'backup'/f,f)
        raise
