"""Map every fillable cell in the original ruling sheet to the resulting record."""
import json,re
from pathlib import Path
d=Path('kb/results/judgment_1213')
j=lambda p:json.loads(Path(p).read_bytes())
notes=next(Path('handoff').glob('*裁定總表*')).read_text('utf8')
ids=re.findall(r'我的裁定 ([^*]+)\*\*',notes)
ledger={}
idx=lambda arr:{x['id']:x for x in arr}
old=idx(j(d/'backup/xai/data/loops_v6.json'))
new=idx(j('xai/data/loops_v6.json'))
moved=idx(j(d/'changed.json'))
reviews=idx(j(d/'production/data/candidates.json'))
oc=j(d/'oc_audit.json')
n=j(d/'n_audit.json')
ev=j(d/'e.json')
for q,k in [('P01','2502.00127'),('P02','2502.18816'),('AUD-35','2509.06596'),('AUD-52','2607.08456')]:
    ledger[q]=dict(paper=k,decision=reviews[k]['decision'] if k in reviews else 'formal',reason=reviews[k]['review']['reason'] if k in reviews else new['x'+k]['notes'])
for q,x in oc.items():
    k=x['paper']
    ledger[q]=dict(paper=k,ruling=x['decision'],target=x['target'],decision=reviews[k]['decision'] if k in reviews else 'formal',
        loops=[v for v in new if v in x['current_ids'] or (q=='O006' and v=='x2511.16087')])
for q,x in ev.items():
    ledger[q]=dict(loop=x['id'],status='formal' if x['id'] in new else 'excluded setting',note=x['note'])
for q,x in n.items():
    k=x['paper']
    status=reviews[k]['decision'] if k in reviews else 'formal'
    assert status==x['status']
    ledger[q]=dict(paper=k,decision=status,reason=reviews[k]['review']['reason'] if k in reviews else new['x'+k]['notes'])
for q,k in re.findall(r'^### ([UB]\d{4})　`([^`]+)`',notes,re.M):
    a=old[k];b=new.get(k) or moved[k]
    change={f:[a.get(f),b.get(f)] for f in set(a)|set(b) if f not in ['notes','derived','uncertain'] and a.get(f)!=b.get(f)}
    ledger[q]=dict(loop=k,exclude=b['exclude'],cleared=sorted(set(a['uncertain'])-set(b['uncertain'])),remaining=b['uncertain'],changes=change)
    if q.startswith('B'):
        assert k in new
        extra=change.keys()-{'venue','year','pub_year','title','venue_detail','title_detail'}
        if extra:
            if q in ('B0110','B0111'):
                assert extra=={'B06_status','G1','G1_detail'} and b['G1']=='efficiency'
                ledger[q]['linked']='O091'
            else:
                assert q=='B0572' and extra=={'E'}
                ledger[q]['linked']='E016'
assert len(ids)==len(ledger)==2603 and set(ids)==ledger.keys()
(d/'ledger.json').write_text(json.dumps({i:ledger[i] for i in ids},ensure_ascii=False,indent=2),encoding='utf8')
print('Verified',len(ids),'items')

