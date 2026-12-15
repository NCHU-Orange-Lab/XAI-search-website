"""Reproduce the 2026-12-13 ruling from frozen, local evidence. No network or publication."""
from pathlib import Path
import sys,re,json,hashlib,subprocess,shutil,os,collections
import merge_review_batch as m
import derive
from publish_pages import source_lines,PRIVATE
from release_backfill import TRANSLATIONS
root=m.ROOT
os.chdir(root)
d=Path('kb/results/judgment_1213')
stage=d/'stage'
J=next(Path('handoff').glob('*判決書*')).read_text('utf8')
table=next(Path('handoff').glob('*裁定總表*')).read_text('utf8')
files=(*m.LOOPS,m.EXCLUDED,'xai/data/excluded_loops_v6.json',*m.REVIEWS)
py=[sys.executable,'-X','utf8','-B']
def read(p):return json.loads(Path(p).read_bytes())
def dump(p,data):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def h(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8')
def record(x,note):
    x['notes']=((x.get('notes') or '').strip()+' '+note).strip()
def v6(rows):return {x['id']:x for x in rows}
def qa(name,rows):
    dump(d/(name+'.json'),rows)
    log=d/(name+'.log')
    with log.open('w',encoding='utf8') as f:
        subprocess.run(py+['xai/v6/check_batch.py',d/(name+'.json')],stdout=f,check=True)
    print(log.read_text('utf8').splitlines()[-1])
def validate(rec):
    norm=lambda s:' '.join(s.split())
    cache={}
    for e in rec.get('evidence') or []:
        sha=e.get('source_sha256') or rec['source_sha256']
        url=e.get('source_url') or rec['source_url']
        if sha not in cache:cache[sha]=source_lines(rec.get('paper_id') or rec['id'],url,sha)
        a,b=e['line_start'],e['line_end']
        assert 1<=a<=b<=len(cache[sha]) and norm(e['quote']) and norm(e['quote']) in norm(' '.join(cache[sha][a-1:b])),(rec['id'],a,b)
def patch(x,op):
    x.update({k:v for k,v in op.items() if k not in ('note','clear','add')})
    x['uncertain']=[k for k in x['uncertain'] if k not in op.get('clear',[])]
    for k in op.get('add',[]):
        if k not in x['uncertain']:x['uncertain'].append(k)
    if op.get('note'):record(x,op['note'])
def revise(draft=False):
    assert not (d/'applied.json').exists()
    before={f:h(f) for f in files}
    orig=v6(read(m.LOOPS[0])); web=v6(read(m.LOOPS[1]))
    assert orig.keys()==web.keys() and len(orig)==7574
    current={p:v6(m.load_lines(Path(p))) for p in m.REVIEWS}
    prior={k:v for group in current.values() for k,v in group.items()}
    mapping=dict(re.findall(r'^### ([UB]\d{4})　`([^`]+)`',table,re.M))
    assert len(mapping)==2255 and all(orig[v]['uncertain'] for v in mapping.values())
    oc=read(d/'oc.json');bib=read(d/'bib.json')
    assert len(oc)==145 and len(bib)==603
    ops=collections.defaultdict(list)
    for k,v in bib.items():
        if k not in oc or 'venue_detail' not in oc[k]:ops[k].append(v)
    for k,v in oc.items():ops[k].append(v)
    assert orig['x2511.16087']['R1']=='read.03' and orig['x2511.16087']['R1b']=='read.10'
    ops['x2511.16087'].append(dict(clear=['exclude','R1'],note='依 2026-12-13 判決 O006。b080 已依 G05 收錄，TRAK 讀數與其近似器共同決定訓練資料的排序。'))
    ops['x2509.06596'].append(dict(add=['R1'],note='依 2026-12-13 判決 AUD-35 保留 source_limits。HAVE 改用 Attn×V，未交代是否重訓估計器與擬合標籤，維持 read.10。'))
    crepe='§6 的路由生成是前導實驗。§5、§7 及 Table 11 的門檻結果無法證實實際交付或攔截答案。依 S03、Q07 保留候選，待公開腳本確認。'
    ops['x2607.08456'].append(dict(exclude='criterion-2',exclude_detail=crepe,note='依 2026-12-13 判決 AUD-52。'+crepe))
    excluded_notes={};u={}
    for line in J.splitlines():
        if not line.startswith('| **U'):continue
        _,q,ident,verdict,reason,_=line.replace('*','').replace(chr(96),'').split('|')
        q=q.strip();k=ident.split()[0];assert mapping[q]==k
        v=dict(note=f'依 2026-12-13 判決 {q}。'+reason.strip())
        if q in ('U0362','U0363'):v['clear']=['exclude']
        if 'criterion-' in verdict:
            v.update(exclude=re.search('criterion-[14]',verdict)[0],exclude_detail=reason.strip(),clear=['exclude','R1','R2'])
            if v['exclude']=='criterion-1':v.update(R1='',R2='')
        u[q]=k;ops[k].append(v)
    assert len(u)==12
    if not draft or (d/'e.json').exists():
        ev=read(d/'e.json');assert len(ev)==54
        for q,v in ev.items():
            k=v['id']
            assert any(line.startswith('| **'+q+'**') and chr(96)+k+chr(96) in line for line in J.splitlines())
            note='依 2026-12-13 判決 '+q+'。'+v['note']
            if q in ('E009','E024'):
                excluded_notes[k]=note
                k={'E009':'x2512.22293-s2','E024':'x2606.24161'}[q]
            if q=='E009':continue
            if q=='E010':note='依 2026-12-13 判決 E009、E010。§7.2 推論時消融後為 88%，§7.3 訓練時消融後為 0%。兩者缺共同分母、切分與配對基線，不能直接計算改善幅度。HumanEval 僅有定性陳述。'
            v2={'note':note}
            if v.get('replacement'):v2['E']=v['replacement']
            elif q not in ('E007','E027','E054') and v['note'] not in orig[k]['E']:v2['E']=orig[k]['E']+' '+note.split('。',1)[1]
            ops[k].append(v2)
        links={}
        for block in re.split('^### ',table,flags=re.M):
            if not re.match('U[0-9]{4}　',block):continue
            tags=re.findall(r'\[(O\d{3}|C\d{2}|E\d{3}|AUD-\d\d)\]',block.split('**現值**')[0])
            if not tags:continue
            q=block[:5];key=mapping[q]
            links[q]=dict(id=key,tags=tags,before=orig[key]['uncertain'])
            for tag in tags:
                if tag.startswith('E') and ev[tag]['id']!=key:
                    ops[key].append(dict(note='同篇證據限制 '+tag+'（'+ev[tag]['id']+'）。'+ev[tag]['note']))
            if not ops.get(key) and any(t[0] in 'CO' for t in tags):
                ops[key].append(dict(note='同篇裁定 '+'、'.join(tags)+' 涉及其他設定或欄位，本列原有的疑義仍保留。'))
        assert len(links)==133
    additions=read(d/'n_parent_rows.json')+([] if draft else read(d/'n_rows.json'))
    addids={x['paper_id'] for x in additions}
    for x in additions:validate(x)
    decisions={} if draft else read(d/'n.json')
    need={k for k,x in prior.items() if x['status']=='needs_evidence'}
    if not draft:
        assert len(need)==153 and not addids&decisions.keys() and (addids|decisions.keys())==need,(need-addids-decisions.keys(),addids&decisions.keys())
    for k,t,q in [('2502.00127','§V-C、Fig. 5–6 及 Table III 的相似度變化未驗證實際輸出行為。待說話者驗證或語音合成等下游任務證據。','P01'),('2502.18816','以最新可核對的 v3 判定。v1 §VI、Table VII 的 fine-tuning 比較未見於 v3，舊實驗留在版本紀錄，待正式版本提供實驗再重開。','P02')]:
        assert prior[k]['status']=='rule_pending'
        decisions[k]=dict(prior[k],status='candidate',reason='依 2026-12-13 判決 '+q+'。'+t,gap=t)
    targets={'2406.02577':(147,'We were able to achieve results that altered the weights','加入權重懲罰的 PPO','read.10'),
             '2402.17735':(20,'Pronunciation interpolation and distance','PPG 發音編輯','read.13'),
             '2603.07399':(74,'the concept loss utilized Mean Squared Error (MSE)','CBM 概念回歸監督','read.13'),
             '2607.08456':(410,'We test this with a pre-registered pilot','錯誤前提的 probe 與選擇性拒答','read.05'),
             '2505.23312':(16,'We first derive a closed-form update','TRACE 閉式更新',None),
             '2512.13676':(118,'makes targeted rank-one parameter changes','ROME 參數編輯',None),
             '2610.26091':(19,'Navigator predicts this tangent at inference','GeoNaviDiff 的 Navigator',None)}
    for k,(num,quote,component,code) in targets.items():
        key='x'+k;reason=next(v['exclude_detail'] for v in ops[key] if 'exclude' in v)
        path=Path('handoff/fulltext_cache/papers')/(k+'.txt')
        decisions[k]=dict(id=k,status='candidate' if code else 'excluded',component=component,gap=reason,reason=reason,
            mapping=[dict(target=code,relation='component_only')] if code else [],roles=['R','U'] if code else ['U'],
            evidence=[dict(line_start=num,line_end=num,quote=quote)],source_url='https://arxiv.org/abs/'+k,source_sha256=h(path),source_version='sha256:'+h(path))
    for k,x in decisions.items():
        assert k==x['id'] and not set(x)-set(m.PUBLIC),(k,set(x)-set(m.PUBLIC))
        assert x['status']!='candidate' or x.get('evidence'),k
        validate(x)
        assert not PRIVATE.search(json.dumps(x,ensure_ascii=False).encode()),k
    for p,group in current.items():
        for k in addids|decisions.keys():group.pop(k,None)
        for k,x in decisions.items():
            if p==m.REVIEWS[0 if x['status']=='candidate' else 2]:group[k]=x
        save(stage/p,group.values())
    dump(d/'decisions.json',decisions)
    moves={'x'+k for k in targets}|{'x2510.16917','x2510.27400'}
    changed=[];sitechanges={}
    for k,patches in ops.items():
        a=orig[k];b=web[k]
        for op in patches:
            patch(a,op)
            if op.get('E') and k!='x2412.16451' and op['E'].startswith(oldE.get(k,'---missing---')):
                suffix=op['E'][len(oldE[k]):]
                op=dict(op,E=b['E']+suffix if suffix.strip() not in b['E'] else b['E'])
            patch(b,op)
        for x in [a,b]:
            dd=derive.derive(x)
            if x.get('B06_status'):x['B06_status']=dd['B06_status']
            if dd['problems'] and k not in oc:
                explanation=[]
                for problem in dd['problems']:
                    key=next((s for s in ['U4','U5','M1','M3','V1','realization','period','R1'] if s in problem),'')
                    detail=x.get(key+'_detail') or x.get('detail',{}).get(key) or x.get('boundary')
                    explanation.append(problem.split('（')[0][:80]+'。'+(str(detail) if detail else '保留原標註及來源限制，這次未裁定該技術欄位。'))
                record(x,'QA 提示沿用原編碼。'+' '.join(explanation))
            x['derived']=dd
        changed.append(a);sitechanges[k]=b
    for q,entry in links.items():
        entry['after']=orig[entry['id']]['uncertain']
        entry['moved']=entry['id'] in moves
    dump(d/'linked_133.json',links)
    for x in additions:sitechanges[x['id']]=x
    assert {r['id'] for r in changed if r['exclude']!='none'}==moves
    qa('changed',changed+additions);qa('web_changed',list(sitechanges.values()))
    spec=dict(base={Path(k).name:v for k,v in before.items() if k.startswith('xai/')},rows=changed+additions,excluded_notes=excluded_notes,additions=[x['id'] for x in additions],move_ids=sorted(moves))
    dump(d/'revision.json',spec)
    out=stage/'xai/data';out.mkdir(parents=True,exist_ok=True)
    subprocess.run(py+['xai/v6/merge_v6.py','--revision-input',d/'revision.json','--dest',out/'loops_v6.json'],check=True)
    report=read(out/'merge_report.json')
    assert not any(report[k] for k in ('problems','missing','codebook_version_not_current'))
    assert set(report['excluded_papers_added'])==targets.keys() and set(report['moved_to_excluded'])==moves
    formal=read(out/'loops_v6.json')
    web.update(sitechanges)
    dump(stage/m.LOOPS[1],[web[x['id']] for x in formal])
    trans=d/'translations';trans.mkdir(exist_ok=True)
    for f in TRANSLATIONS.glob('candidate_abstracts_zh_*.jsonl'):
        shutil.copyfile(f,trans/f.name)
    save(trans/'candidate_abstracts_zh_judgment1213.jsonl',[dict(id=k,abstract_zh=v) for k,v in read(d/'abstracts.json').items()])
    for name in ('citations.json','venue_rank.json'):
        shutil.copyfile(Path(m.LOOPS[1]).parent/name,(stage/m.LOOPS[1]).parent/name)
    assert all(h(f)==before[f] for f in files)
    dump(d/'plan.json',dict(draft=draft,before=before,after={k:h(stage/k) for k in files},added=sorted(addids),excluded=sorted(moves),status=collections.Counter(x['status'] for k,x in decisions.items() if k in need)))
if __name__=='__main__':
    oldE={x['id']:x['E'] for x in read(m.LOOPS[0])}
    revise('--draft' in sys.argv)
