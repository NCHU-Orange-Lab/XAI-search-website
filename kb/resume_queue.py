"""Preflight complete reader batches and keep a durable status even during slow site builds."""
import time,os,sys,traceback
from resume_publish import *

def reason(jobs):
    if (BASE/'STOPPED.md').is_file():return read(BASE/'STOPPED.md').strip()
    if STOP.exists():return '收到暫停要求，保留已完成的逐篇檢查點。'
    if all(done(b).is_file() for b in jobs):return '已完成全部批次，須一次彙整規則疑義。'
    pending=rb.RESULTS/'backfill_release_pending.json'
    if pending.exists():return Path(rb.load(pending)['batch']).name+' 正式合併／線上驗證待完成。'
    return '核對進度時，僅將已取得 GitHub Pages 線上回執且更新交接的批次列為已發布。'

def main():
    jobs=plan()
    with rb.exclusive(BASE/'queue.lock'):
        attempts={}
        while True:
            status(jobs,reason(jobs))
            if STOP.exists() or (BASE/'STOPPED.md').exists() or all(done(b).is_file() for b in jobs):
                return
            current=next((b for b in jobs if not done(b).is_file()),None)
            outstanding=[b for b in jobs if not done(b).is_file()]
            # Keep the current and next batch exclusively in the publisher.
            for b in outstanding[2:]:
                if (BASE/'qa'/(b+'.json')).is_file() or b in attempts:continue
                if not all(target(b,p).is_file() for p in jobs[b]):continue
                if STOP.exists() or (BASE/'STOPPED.md').exists():break
                if not (BASE/'quota.json').exists() or rb.load(BASE/'quota.json')['remaining']<=3:break
                if time.time()-rb.load(BASE/'quota.json')['at']>120 and remaining()<=3:break
                if b in [k for k in jobs if not done(k).is_file()][:2]:continue
                try:
                    qa(b,jobs)
                except Exception:
                    attempts[b]=stamp()
                    rb.save(BASE/'qa_errors'/(b+'.txt'),traceback.format_exc())
                    print(stamp(),'ERROR',b,flush=True)
            time.sleep(25)

if __name__=='__main__':main()
