"""Merge an incremental revision into an exact, already published draft5 snapshot."""
import hashlib,json,re
from collections import defaultdict
from pathlib import Path
import codebook,derive

def merge_revision(root, revision, dest, exc_dest, loop_dest, report, categories):
    data=Path(root)/'xai/data'
    spec=json.loads(Path(revision).read_text('utf8'))
    def read(name):
        raw=(data/name).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=spec['base'][name]:
            raise ValueError('Changed revision base: '+name)
        return json.loads(raw)
    original=read('loops_v6.json')
    exc=read('excluded_v6.json')
    prior=read('excluded_loops_v6.json')
    ids={r['id'] for r in original}
    updates={r['id']:r for r in spec['rows']}
    additions=set(spec['additions'])
    if len(ids)!=len(original) or len(updates)!=len(spec['rows']) or updates.keys()-ids!=additions:
        raise ValueError('Invalid replacement or addition IDs')
    def pid(x):
        a=re.search(r'arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})',x.get('link',''))
        return a[1] if a else x.get('paper_id',x['id'])
    byid={x['id']:x for x in original}
    for k,x in updates.items():
        if k in byid and pid(x)!=pid(byid[k]):raise ValueError(k)
    byid.update(updates)
    problems={};warnings={};versions=defaultdict(list);kept=[];moves=[]
    for k,x in byid.items():
        if x.get('codebook_version')!=codebook.VERSION:versions[str(x.get('codebook_version'))].append(k)
        dd=derive.derive(x)
        errs=derive.validate(x)+derive.strict_checks(x,dd)
        if errs:problems[k]=errs
        if dd['problems']:warnings[k]=dd['problems']
        if x.get('exclude')!='none':
            if k not in updates:raise ValueError('Unplanned exclusion '+k)
            moves.append(dict(id=pid(x),category=categories[x['exclude']],title=x['title'],former_loop_id=k,
                              reason=f"{x['exclude']}（loop {k}）：{x['exclude_detail']}"))
        else:
            if k in updates:
                x['derived']=dd
                if 'B06_status' in x:x['B06_status']=dd['B06_status']
            kept.append(x)
    active={pid(r) for r in kept}
    if {m['former_loop_id'] for m in moves}!=set(spec['move_ids']):raise ValueError('Unexpected exclusion set')
    former={x['former_loop_id']:x for x in prior}
    for k,note in spec['excluded_notes'].items():
        former[k]['reason']+=' '+note
    grouped=defaultdict(list);loop_level=[]
    for m in moves+prior:
        if m['id'] in active:
            loop_level.append(dict(m,paper_status='paper still has included loops'))
        else:grouped[m['id']].append(m)
    reinstated={pid(updates[k]) for k in additions}
    exc=[x for x in exc if x['id'] not in reinstated]
    for key,items in grouped.items():
        block=dict(items[0],former_loop_ids=[m['former_loop_id'] for m in items],
                   reason='；'.join(m['reason'] for m in items))
        block.pop('paper_status',None)
        cats=list(dict.fromkeys(m['category'] for m in items))
        if len(cats)>1:block['categories']=cats
        exc.append(block)
    if len(set(x['id'] for x in exc))!=len(exc):raise ValueError('Duplicate paper-level exclusion')
    result=dict(problems=problems,warnings=warnings,codebook_version_not_current=versions,
                missing=sorted(ids-({r['id'] for r in kept}|{m['former_loop_id'] for m in moves})),
                moved_to_excluded=[m['former_loop_id'] for m in moves],excluded_papers_added=list(grouped),
                excluded_loops_paper_kept=[m['former_loop_id'] for m in moves if m['id'] in active],
                additions=sorted(additions),base=spec['base'],included=len(kept))
    Path(report).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    if problems or versions or result['missing']:raise ValueError('Check '+str(report))
    for path,records in [(dest,kept),(exc_dest,exc),(loop_dest,loop_level)]:
        Path(path).write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    print(len(kept),'included,',len(moves),'moved,',len(additions),'added')
