"""Batch QA and strictly serialized releases. Never overwrite the previous receipt before verification."""
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path
import argparse,json,sys,os,subprocess,time,shutil
import check_backfill_pdf as pdf
import run_backfill as rb
import release_backfill as release
from handoff_backfill import RESULT_FILES, handoff
from resume_readers import BASE,OLD,STOP,plan,target,original,folder,frozen,BATCHES,read,remaining,published
from merge_review_batch import load_lines,digest
sys.path.append(str(pdf.EARLY))
HANDOFF=rb.ROOT/'handoff/HANDOFF_KB_2026-12-05.md'
NOTE=rb.ROOT/'handoff/HANDOFF_CODEX_2026-12-12.md'
LIVE=rb.ROOT/'handoff/RESUME_STATUS_2026-12-12.md'
def stamp():
    return datetime.now(timezone(timedelta(hours=8))).strftime('%Y-%m-%d %H:%M:%S')
def run(*args):
    print(stamp(),*map(str,args[:2]),flush=True)
    subprocess.run([*rb.RUN_PYTHON,*map(str,args)],cwd=rb.ROOT,check=True)
def records(b,jobs):
    d=folder(b)
    if b>'b188':
        run('kb/claude_register_labels.py','--through',b)
        run('kb/run_backfill.py','--batch',b,'--local-only','--reuse-reader-checkpoints',b,'--codex','NONE','--out',d.parent)
        return load_lines(d/'decisions.jsonl')
    results=original(b)
    for idx,r in enumerate(results):
        p=r['id']
        rec=rb.load(target(b,p)) if p in jobs[b] else r
        rb.require(rec.get('source_sha256')==r.get('source_sha256'),'Revision source mismatch '+p)
        rb.validate(rec,*frozen(r))
        results[idx]=rec
    rows=[row for r in results for row in r['rows']]
    rb.check_rows(rows)
    rb.filter_terms([dict(id=r['id'],decision=r['status'],review=r) for r in results if r['status']!='formal'])
    rb.write_lines(d/'decisions.jsonl',results)
    rb.write_lines(d/'candidates.jsonl',(r for r in results if r['status']=='candidate'))
    rb.write_lines(d/'reviewed_other.jsonl',(r for r in results if r['status'] not in ('candidate','formal')))
    rb.dump(d/'formal_rows.json',rows)
    rb.refresh_handoff(d.parent,b,BATCHES[b],results)
    return results

def qa(b,jobs):
    d=folder(b)
    if (d/'release/inputs.json').exists() or (BASE/'qa'/(b+'.json')).exists():
        x=rb.load(BASE/'qa'/(b+'.json'))
        rb.require(all(digest(d/k)==v for k,v in x['files'].items()),'QA input changed')
        return
    rb.require(all(target(b,p).is_file() for p in jobs[b]),'Not ready '+b)
    rs=records(b,jobs)
    assert [r['id'] for r in rs]==BATCHES[b]
    audit=pdf.audit(d)
    rb.dump(BASE/'pdf'/(b+'.json'),audit)
    rb.require(audit['ok'],f'Check PDF report {b}')
    run('xai/v6/check_batch.py',d/'formal_rows.json')
    with __import__('tempfile').TemporaryDirectory() as tmp:
        release.prepare(d,Path(tmp))
    rb.dump(BASE/'qa'/(b+'.json'),dict(batch=b,time=stamp(),counts=dict(Counter(x['status'] for x in rs)),
        pdf_quotes=audit['matched'],reviewed=list(jobs[b]),issues=sum(len(r['issues']) for r in rs),
        files={n:digest(d/n) for n in RESULT_FILES}))
    print(stamp(),b,'QA OK',flush=True)

def done(b):
    return BASE/'verified'/(b+'.json')

def should_pause():
    if STOP.exists() or (BASE/'STOPPED.md').exists():
        return True
    quota=remaining()
    rb.dump(BASE/'quota.json',dict(remaining=quota,at=time.time()))
    if quota<=3:
        rb.save(BASE/'STOPPED.md',f'{stamp()} Codex 剩 {quota:g}%，依指示暫停。\n')
        return True
    return False
def install(b):
    d=folder(b)
    if b>'b188':return
    src=BASE/'original'/b
    files=[*RESULT_FILES,*['release/'+s for s in ('accepted_rows.json','final.jsonl','inputs.json','HANDOFF.md','staging/merge_manifest.json','pages_receipt.json')]]
    with rb.exclusive(OLD/'run.lock'):
        for name in files:
            path=OLD/b/name
            rb.require(digest(path) in (digest(src/name),digest(d/name)),f'{b} {name} changed after checkpoint')
        for name in files:
            path=OLD/b/name
            if digest(path)==digest(d/name):continue
            path.parent.mkdir(parents=True,exist_ok=True)
            tmp=path.with_suffix('.revision-tmp')
            shutil.copyfile(d/name,tmp)
            tmp.replace(path)

def log_release(b,jobs,receipt):
    x=rb.load(BASE/'qa'/(b+'.json'))
    c=receipt['commit']
    key=f'<!-- codex-20261212-{b} -->'
    if key not in read(HANDOFF):
        old=b<='b188'
        n=sum(len(ids) for k,ids in BATCHES.items() if k<=max(b,'b188'))
        stage='套用裁定／通則' if old else '補審'
        keys=list(jobs);i=keys.index(b)
        nxt=keys[i+1] if i<len(keys)-1 else '完成後彙整規則疑義'
        text=(f'\n{key}\n\n{stamp()}　{b} {stage}。單人 medium 審查 {len(jobs[b])} 篇，整批 {len(BATCHES[b])} 篇通過 QA。'
          f'判定 {json.dumps(x["counts"],ensure_ascii=False)}。PDF 引文 {x["pdf_quotes"]} 段，規則疑義 {x["issues"]} 項。'
          f'[處理 ID 與檔案指紋](../kb/results/resume_20261212/qa/{b}.json) · '
          f'[GitHub Pages 回執](../kb/results/backfill/{b}/release/pages_receipt.json) \`{c}\`。'
          f'累計發布 {n:,}/8,650 篇，下一批 {nxt}。\n')
        with HANDOFF.open('a',encoding='utf8') as fp:fp.write(text)
    rb.dump(done(b),dict(time=stamp(),commit=c,reviewed=list(jobs[b]),counts=x['counts']))
    print(stamp(),b,'VERIFIED',c,flush=True)

def publish(b,jobs,base):
    revision=b<='b188'
    d=folder(b) if revision else OLD/b
    if not revision:handoff(folder(b),OLD)
    args=['kb/release_backfill.py',d,'--apply','--first-receipt',rb.RESULTS/'formal15/github_receipt.json','--expected-base',base]
    if revision:args+=['--supersedes',BASE/'original'/b/'release']
    receipt=d/'release/pages_receipt.json'
    if not receipt.exists():run(*args)
    elif (rb.RESULTS/'backfill_release_pending.json').exists():run(*args)
    release.validate_receipt(receipt)
    install(b)
    log_release(b,jobs,rb.load(receipt))
    return rb.load(receipt)['commit']

def status(jobs,reason=''):
    checked={b:[p for p in ids if target(b,p).exists()] for b,ids in jobs.items()}
    qa_ok=[b for b in jobs if (BASE/'qa'/(b+'.json')).exists()]
    released=[b for b in jobs if done(b).exists()]
    nxt=next((b for b in jobs if b not in released),'全部完成')
    next_paper=next((b+' / '+p for b,ids in jobs.items() for p in ids if p not in checked[b]),'逐篇檢查已完成')
    v=rb.load(BASE/'quota.json') if (BASE/'quota.json').exists() else {}
    current=sum(len(ids) for b,ids in BATCHES.items() if b<='b188' or b in released)
    lines=['# 補審進度與暫停點','',f'{stamp()}（臺灣時間）。{reason}', '',
        f'- 最近一次 Codex 額度讀數為 {v.get("remaining","未知")}%。剩 3% 即暫停。','- 一篇一位 medium 審查者，最多同時 12 位。無獨立核對。',
        f'- 裁定與通則逐篇 QA {sum(len(a) for b,a in checked.items() if b<="b188")}/343，整批 QA {sum(b<="b188" for b in qa_ok)}/141，已驗證重新發布 {sum(b<="b188" for b in released)}/141 批。',
        f'- 新審逐篇 QA {sum(len(a) for b,a in checked.items() if b>"b188")}/1,130，整批 QA {sum(b>"b188" for b in qa_ok)}/29，已驗證發布 {sum(b>"b188" for b in released)}/29 批。',
        f'- GitHub Pages 累計已驗證 {current:,}/8,650 篇。上次完成批次 {released[-1] if released else "原 b188"}。下一個發布批次 {nxt}。',
        f'- 依序第一篇待完成的工作為 {next_paper}。續跑時保留已有檢查點。',
        '- [續跑步驟與規則](HANDOFF_CODEX_2026-12-12.md) · [批次紀錄](HANDOFF_KB_2026-12-05.md) · [待處理規則歧義](../kb/results/resume_20261212/REMAINING_ISSUES.md)']
    rb.save(LIVE,'\n'.join(lines)+'\n')
    questions=[]
    for b,ids in checked.items():
        for p in ids:
            for q in rb.load(target(b,p)).get('issues',[]):questions.append(f'- {b} / {p}　{q}')
    rb.save(BASE/'REMAINING_ISSUES.md','# 已完成逐篇 QA 後仍待裁定的規則歧義\n\n全部工作完成後一次詢問。目前共 '+str(len(questions))+' 項。\n\n'+'\n'.join(questions)+'\n')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--only-qa',action='store_true')
    ap.add_argument('--last',default='b217')
    ap.add_argument('--status',action='store_true')
    a=ap.parse_args()
    jobs=plan()
    if a.status:
        status(jobs);print(read(LIVE));return
    with rb.exclusive(BASE/'publish.lock'):
        run('handoff/round24_tools/build_rulepack.py','--check')
        base=release.validate_receipt(BASE/'original/b188/release/pages_receipt.json')
        for b in jobs:
            if b>a.last:break
            if done(b).exists():
                base=rb.load(done(b))['commit'];continue
            while not all(target(b,p).is_file() for p in jobs[b]):
                if STOP.exists() or (BASE/'STOPPED.md').exists():
                    status(jobs,'暫停中，詳見本機停止紀錄。');return
                status(jobs,'等候逐篇 QA。')
                time.sleep(25)
            if should_pause():
                status(jobs,'已暫停，不再啟動下批。');return
            status(jobs,'進行整批 QA 與發布檢查。')
            qa(b,jobs)
            if a.only_qa:continue
            if should_pause():
                status(jobs,'已暫停，保留已完成 QA。');return
            base=publish(b,jobs,base)
            status(jobs,'GitHub Pages 已驗證，交接已更新。')
        if all(done(b).exists() for b in jobs):
            run('kb/claude_collect_issues.py')
            status(jobs,'各批發布均已驗證，請依疑義清單一次詢問。')

if __name__=='__main__':
    try:main()
    except Exception as exc:
        status(plan(),'發布或批次 QA 待修復。請查最新發布日誌及 pending 檔。')
        raise
