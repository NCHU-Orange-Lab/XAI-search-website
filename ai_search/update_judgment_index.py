"""Index verified release assets incrementally. Keep the prior release as history."""
import argparse,hashlib,sqlite3,json,time
from pathlib import Path
import search
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--release', type=Path, default=Path(search.PUBLISHED).parent)
base=parser.parse_args().release
if base.parent != Path('kb/results') or not base.name.replace('_','').isalnum():
    parser.error('Expected kb/results/<release>')
site=base/'production'
paths=[site/'index.html',site/'candidates.html',*sorted((site/'data').glob('*.json')),site/'kb/manifest.json']
assert len(paths)==11
verified={p.relative_to(site).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
paths.extend([Path('handoff/XAI2_爭議與裁定判決書_2026-12-13.md'),Path('handoff/KB_RULE_QUESTIONS.md'),Path('handoff/JUDGMENT_2026-12-14.md'),Path('kb/rules/README.md'),Path('kb/rules/intake.md')])
with sqlite3.connect(search.DATABASE.as_uri()+'?mode=rw',uri=True,timeout=60) as db:
    db.execute('PRAGMA cache_size=-131072')
    db.execute('BEGIN IMMEDIATE')
    b=search.Builder(db)
    last=db.execute('select max(id) from chunks').fetchone()[0]
    for p in paths:
        path=p.as_posix()
        raw=p.read_bytes()
        digest=hashlib.sha256(raw).hexdigest()
        if db.execute("select 1 from content where sha256=? and status='indexed'",(digest,)).fetchone():
            b.seen.add(digest)
        db.execute("delete from files where path=?",(path,))
        b.add(path,raw)
        status=db.execute('select status,note from content where sha256=?',(digest,)).fetchone()
        if status[0]!='indexed' and not (p.name=='prelim.json' and json.loads(raw)==[] and status[0]=='empty'):
            raise ValueError((path,status))
        print(path,status,flush=True)
    db.execute("update files set scope='history' where scope='published' and path not like ?",(site.as_posix()+'/%',))
    db.execute("update files set scope='published' where path like ?",(site.as_posix()+'/%',))
    db.execute("update files set scope='rules' where path in (?,?,?)",(paths[-5].as_posix(),'kb/rules/README.md','kb/rules/intake.md'))
    db.execute("update files set scope='rules' where path glob 'kb/rules/RULINGS_*.md' or path='kb/rules/candidates.md'")
    db.execute("insert into words(rowid,text) select id,text from chunks where id>?",(last,))
    got=db.execute("""select count(*) from words join chunks c on c.id=words.rowid join files f on f.sha256=c.sha256
    where words match '"N017"' and f.scope='published' and f.path like '%/loops.json' and c.paper_id='2405.14917'""").fetchone()[0]
    assert got>0
    # The index transaction may start during Pages deployment but is never
    # exposed to readers until the live byte checks have succeeded.
    for _ in range(120):
        if (base/'pages_receipt.json').exists():break
        time.sleep(5)
    receipt=json.loads((base/'pages_receipt.json').read_text('utf8'))
    assert all(receipt['verified_assets'][k]==v for k,v in verified.items())
    print('Indexed',got,'N017 hits in verified release',receipt['commit'])
