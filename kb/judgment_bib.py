"""判決書第捌節書目查核。從專案根目錄執行，僅寫入本批工作區。"""
import json, re, pathlib, hashlib, time, sys, subprocess, xml.etree.ElementTree as ET, unicodedata, urllib.parse as u
from pathlib import Path
R=Path(__file__).resolve().parents[1]
D=R/'kb/results/judgment_1213'
D.mkdir(parents=True,exist_ok=True)
def read(f):return json.loads(Path(f).read_text('utf8'))
def save(name,obj):
 p=D/('bib_'+name+'.json' if name else 'bib.json')
 tmp=p.with_suffix('.tmp')
 tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
 tmp.replace(p)
def load(name):
 p=D/('bib_'+name+'.json')
 return read(p) if p.exists() else {}
def fetch(url):
 p=subprocess.run(['curl.exe','-sS','--max-time','30','-w','%{http_code}',url],capture_output=True)
 raw,code=p.stdout[:-3],p.stdout[-3:].decode('ascii')
 with (D/'bib_requests.jsonl').open('a',encoding='utf8') as f:
  f.write(json.dumps(dict(url=url,status=code,sha256=hashlib.sha256(raw).hexdigest(),time=time.time(),error=p.stderr.decode('utf8','replace')[:100]))+'\n')
 if code!='200': raise ValueError(code+' '+p.stderr.decode('utf8','replace')[:50])
 return raw
def ax(url):
 t=D/'bib_last_arxiv'
 if t.exists():time.sleep(max(0,float(t.read_text())+3.25-time.time()))
 try:return fetch(url)
 finally:t.write_text(str(time.time()))
def pid(x):return (re.findall(r'\d{4}\.\d{5}',x['link']) or [x['id']])[0]
def parse(data):
 root=ET.fromstring(data)
 for row in root.findall('{*}entry'):
  def f(tag):return ' '.join((row.findtext('{*}'+tag) or '').split())
  m=re.search(r'(\d{4}\.\d{5})(v\d+)?$',f('id'))
  if m:yield m[1],dict(url=f('id'),published=f('published'),updated=f('updated'),title=f('title'),doi=f('doi'),journal=f('journal_ref'),comment=f('comment'),authors=[a.findtext('{*}name') for a in row.findall('{*}author')],withdrawn_text='withdraw' in (f('comment')+' '+f('summary')).lower())
def getax(ids,db,name):
 for start in range(0,len(ids),35):
  group=[k for k in ids[start:start+35] if k not in db]
  if not group: continue
  try:
   url='https://export.arxiv.org/api/query?id_list='+','.join(group)+'&max_results='+str(len(group))
   db.update(parse(ax(url)));save(name,db)
   print(name,len(db),len(ids),flush=True)
  except Exception as e:print(type(e).__name__,str(e)[:65],flush=True)
def extract():
 rule=(R/'handoff/XAI2_爭議與裁定判決書_2026-12-13.md').read_text('utf8')
 N=[k for n,k,op in re.findall(r'^\| \*\*(N\d+)\*\* \| .(\d{4}\.\d{5}). .*? \| \*\*(.*?)\*\*',rule,re.M) if op.startswith('A') or n in ['N007','N008']]
 assert len(N)==21,len(N)
 db=load('n')
 getax(N,db,'n')
 for k in ['2401.11983','2404.04924','2405.01855','2405.06290','2510.11837']:
  target=D/('bib_'+k+'.pdf')
  if target.exists():continue
  try:
   raw=ax('https://arxiv.org/pdf/'+k)
   if not raw.startswith(b'%PDF'):raise ValueError('no pdf')
   target.write_bytes(raw)
   print(k,len(raw),flush=True)
  except Exception as e:print(k,e,flush=True)
 a=load('ax')
 ids=sorted({pid(x) for x in rows if 'arxiv.org' in x['link']})
 getax(ids,a,'ax')
rows=[x for x in read(R/'xai/data/loops_v6.json') if set(x.get('uncertain') or [])&{'pub_year','venue','year','title'}]
if __name__=='__main__' and '--arxiv' in sys.argv:extract()

def n_abs():
 n=load('n')
 for k in ['2401.11983','2404.04924','2405.01855','2405.06290']:
  try:
   raw=ax('https://arxiv.org/abs/'+k)
   (D/('bib_'+k+'.html')).write_bytes(raw)
   print(k,len(raw),flush=True)
  except Exception as e:print(k,e,flush=True)
def oa():
 db=load('openalex')
 src={**load('n'),**load('ax')}
 ids=list(src)
 for j in range(0,len(ids),40):
  g=ids[j:j+40]
  if all(i in db for i in g):continue
  url='https://api.openalex.org/works?filter=doi:'+('%7C'.join('10.48550/arxiv.'+i for i in g))+'&per_page=100&select=id,title,doi,locations,authorships'
  try:
   raw=json.loads(fetch(url))
   for z in raw['results']:
    k=z['doi'].split('.')[-2][-4:]+'.'+z['doi'].split('.')[-1]
    if k in g:
     db[k]={'url':z['id'],'title':z['title'],'authors':[q['raw_author_name'] for q in z['authorships']],'locations':[dict(url=q['landing_page_url'],published=q['is_published'],name=(q['source'] or {}).get('display_name')) for q in z['locations']]}
   save('openalex',db)
  except Exception as e:
   print(e);break
  time.sleep(0.25)
 print('openalex',len(db),flush=True)
def norm(t):return ' '.join(unicodedata.normalize('NFKC',t or '').casefold().split())
def cr():
 db=load('crossref')
 src={**load('n'),**load('ax')}
 order=sorted(src,key=lambda k:(k not in load('n'),not src[k]['doi'],k))
 for i,k in enumerate(order):
  if k in db:continue
  x=src[k]
  doi=x.get('doi') if k!='2405.15831' else '10.1109/TPWRS.2023.3298007'
  title=x['title']
  if not title:continue
  url='https://api.crossref.org/works/'+(doi if doi else '?'+u.urlencode(dict([('query.title',title),('rows',3),('select','title,author,DOI,container-title,published-print,published-online,published,volume,type')])))
  try:
   msg=json.loads(fetch(url))['message']
   hits=[msg] if doi else msg['items']
   results=[]
   for h in hits:
    dt=lambda tag: (h.get(tag) or {}).get('date-parts',[[]])[0]
    ht=(h.get('title') or [''])[0]
    if not doi and norm(ht)!=norm(title):continue
    results.append(dict(doi=h['DOI'],title=ht,authors=[' '.join((a.get('given',''),a.get('family',''))).strip() for a in h.get('author',[])],container=(h.get('container-title') or [''])[0],online=dt('published-online'),print=dt('published-print'),date=dt('published'),volume=h.get('volume'),type=h.get('type')))
   db[k]=results
   save('crossref',db)
  except Exception as e:
   print('crossref',k,e,flush=True)
   if str(e).startswith(('429','403')):break
  if i%25==0:print('crossref',i,len(db),flush=True)
  time.sleep(.28)
if __name__=='__main__':
 if '--abs' in sys.argv:n_abs()
 if '--oa' in sys.argv:oa()
 if '--cr' in sys.argv:cr()

def extra():
 k='2510.12957'
 raw=ax('https://arxiv.org/abs/'+k)
 (D/('bib_'+k+'.html')).write_bytes(raw)
 db={}
 for key,rec in load('openalex').items():
  for loc in rec['locations']:
   url=loc['url'] or ''
   if not loc['published'] or 'proceedings.mlr.press/' not in url:continue
   try:
    body=fetch(url).decode('utf8')
    db[key]=dict(url=url,meta=[x.strip() for x in body.splitlines() if 'citation_' in x])
    save('pmlr',db)
   except Exception as e:print(key,e)
if __name__=='__main__' and '--extra' in sys.argv:extra()

if __name__=='__main__' and '--versions' in sys.argv:
 for k in ['2507.22075v1','2411.00664v1','2508.04136v1']:
  try:
   html=ax('https://arxiv.org/abs/'+k)
   (D/('bib_'+k+'.html')).write_bytes(html)
   print(k,len(html))
  except Exception as e:print(k,e)

if __name__=='__main__' and '--supplement' in sys.argv:
 for k in ['2503.08199','2504.11850']:
  try:
   pdf=ax('https://arxiv.org/pdf/'+k)
   assert pdf.startswith(b'%PDF')
   (D/('bib_'+k+'.pdf')).write_bytes(pdf)
   print(k,len(pdf))
  except Exception as e:print(k,e)

# These annotations refer to arXiv's journal_ref or accepted/publication comment
# for the exact record. Exclude submission-only and multi-event ambiguities.
stated={
'2401.04336':'SDM 2024','2401.05571':'QCE 2023','2402.03469':'EMNLP 2024','2402.09424':'ISCAS 2024',
'2402.10612':'SIGIR-AP 2025','2402.11078':'Findings of ACL 2024','2402.11819':'Findings of EMNLP 2024',
'2403.08161':'CVPR 2024','2403.09377':'ECCV 2024','2403.09577':'ECCV 2024','2403.10153':'ECCV 2024',
'2404.05667':'ECCV 2024','2404.07520':'CVPR 2024 Workshop (LIMIT)','2404.07794':'ACM MM 2024','2404.08761':'CVPR 2024 Workshop (LIMIT)',
'2405.00349':'IJCAI 2024','2405.03144':'CVPR 2024','2405.03279':'EMNLP 2024','2405.20653':'USENIX Security 2025',
'2406.08825':'Interspeech 2024','2406.17167':'IEEE SAM Workshop 2024','2406.17840':'ICCV 2025','2406.18746':'ICRA 2024',
'2406.19477':'ECAI 2023','2407.13567':'IROS 2024','2408.05901':'IJCAI 2025','2409.08464':'WACV 2025',
'2410.09243':'ACCV 2024','2410.15556':'NeurIPS 2024','2412.13983':'AAAI 2025','2412.14191':'IEEE BigData 2025','2412.18053':'ACL 2025',
'2503.05082':'CVPR 2025','2503.08751':'ICCV 2025','2503.09202':'Findings of NAACL 2025','2503.19903':'CVPR 2025','2503.20826':'CVPR 2025',
'2505.02579':'SIGDIAL 2025','2505.09338':'ACL 2025','2505.11611':'ICLR 2026','2505.11739':'ICLR 2026',
'2505.16415':'ICLR 2026','2505.16448':'ICLR 2026','2505.18757':'ECCV 2026',
'2506.01471':'MICCAI 2025','2506.01770':'FSE 2026','2506.01783':'CVPR 2026','2506.01926':'NeurIPS 2025',
'2506.02057':'Interspeech 2025','2506.04022':'NeurIPS 2026','2506.18184':'ICLR 2026','2507.03167':'ICML 2025 Workshop (Reliable and Responsible Foundation Models)','2507.04644':'IJCAI 2024 Workshop (DSO)',
'2507.06265':'Transactions on Machine Learning Research 2026','2507.06671':'ACM MM 2025','2507.13579':'ICLR 2026',
'2507.23318':'AAAI 2026','2508.02190':'ICCV 2025','2508.02366':'FLLM 2025','2508.07607':'AAAI 2026',
'2508.15212':'AAAI 2026','2509.07617':'EMNLP 2025','2510.11194':'ICLR 2026','2510.11689':'ICRA 2026',
'2510.11851':'COLM 2026','2510.13154':'EMNLP 2026','2510.13251':'ICLR 2026','2511.05541':'ICLR 2026'
}
overrides={'2510.08219':('O093','ICLR 2026 Workshop (Unifying Concept Representation Learning)'),
           '2610.14832':('O094','Transactions on Machine Learning Research 2026'),
           '2412.08521':('O095','arXiv')}
def fmt(k,r):
 n=r['container']
 years=r.get('print') or r.get('date') or r.get('online')
 if not years or not n or years[0]>2026 or r['type'] in ('posted-content','dataset','report'):return
 y=years[0]
 if k=='2406.19413':return 'ICDSA 2024',y
 if k in ('2404.07520','2406.19477','2404.05667','2403.09377','2403.09577','2403.10153'):return stated[k],y
 if n.startswith('Findings of the Association for Computational Linguistics:'):return 'Findings of '+n.split(':')[-1].strip(),y
 m=re.search(r'/\d{4}\.(acl|emnlp|eacl|naacl|coling|aacl)-(\w+)\.',r['doi'])
 if m:return (m[1].upper()+(' Demo' if m[2]=='demo' else '')+' '+str(y)),y
 for key,venue in [('Proceedings of the AAAI Conference','AAAI'),('Advances in Neural Information Processing Systems','NeurIPS'),('International Joint Conference on Autonomous Agents','AAMAS'),('ACM SIGKDD Conference','KDD'),('International Conference on Multimedia in Asia','ACM MM Asia'),('ACM International Conference on Multimedia','ACM MM'),('ACM/IEEE Design Automation Conference','DAC'),('International Joint Conference on Artificial Intelligence','IJCAI'),(' International Conference on Future and Sustainable Energy','ACM e-Energy')]:
  if key in n:return venue+' '+str(y),y
 if 'SIGIR' in n and 'Asia Pacific' in n:return 'SIGIR-AP '+str(y),y
 m=re.search(r'\((CVPRW|CVPR|ICCV|ICRA|IROS|ISCAS|BIBM|WACV|ICASSP|ICME|SDM|QCE|ICDE|ICDM|ICIP|IJCNN|ICCKE|SLT|IPAS|CVPRF|ICTAI)\)',n)
 if m:return m[1]+' '+str(y),y
 if r['type']=='journal-article':
  vol=r.get('volume') or ''
  return n+(' '+str(vol)+' ('+str(y)+')' if vol else ' '+str(y)),y
 if 'Lecture Notes in Computer Science' in n and k not in stated:return
 if k in stated:return stated[k],y
 return (n if str(y) in n else n+' '+str(y)),y
def exact(ax,r):
 return bool(r['authors'] and norm(r['title'])==norm(ax['title']) and list(map(norm,r['authors']))==list(map(norm,ax['authors'])))
def accepted(k,ax,db,oa,pmlr):
 for r in db.get(k,[]):
  direct=ax['doi'] and norm(ax['doi'])==norm(r['doi'])
  if not direct and not exact(ax,r):continue
  # 2407.09538 lists this precise DOI. Crossref uses US spelling and a middle initial.
  if direct and k!='2407.09538' and norm(ax['title'])!=norm(r['title']) and list(map(norm,ax['authors']))!=list(map(norm,r['authors'])):continue
  ok=fmt(k,r)
  if ok:return *ok,'https://doi.org/'+r['doi'],'arXiv 登錄 DOI' if direct else '題名與作者完整一致'
 for v in oa.get(k,{}).get('locations',[]):
  if not v['published'] or not v['url']:continue
  m=re.match(r'https://proceedings.iclr.cc/paper_files/paper/(\d{4})/',v['url'])
  if m:return 'ICLR '+m[1],int(m[1]),v['url'],'OpenAlex 以 arXiv DOI 連結正式出版頁'
  if k in pmlr and v['url']==pmlr[k]['url']:
   meta=' '.join(pmlr[k]['meta'])
   y=re.search(r'citation_publication_date" content="(\d{4})/',meta)[1]
   t=re.search(r'citation_conference_title" content="([^"]+)',meta)[1]
   title={'International Conference on Machine Learning':'ICML','Causal Learning and Reasoning':'CLeaR','International Conference on Artificial Intelligence and Statistics':'AISTATS','Conference on Robot Learning':'CoRL'}.get(t,t)
   if k=='2407.08693':title='CoRL 2024'
   else:title+=' '+y
   return title,int(y),v['url'],'arXiv DOI 連結 PMLR 論文集'
 if k in stated:
  y=int(re.search(r'20\d\d',stated[k])[0])
  return stated[k],y,ax['url'].replace('http:','https:'),'arXiv 書目所附發表資訊'
def merge():
 ax,db,oa,pmlr=map(load,['ax','crossref','openalex','pmlr'])
 out={};summary={}
 for x in rows:
  k=pid(x);r=x['id']
  q=set(x['uncertain']);clear=set();v={};note=[]
  if k in overrides:
   n,venue=overrides[k]
   v['venue']=venue
   clear.add('venue')
   note.append('依 2026-12-13 判決 '+n+'。')
   if n=='O093':note.append('另列 ICLR 2026 Workshop (Trustworthy AI) https://trustworthy-ai-workshop.github.io/iclr2026/papers')
  elif k=='xmatsteer':
   v['year']=2025;clear.add('year')
   note.append('ACL Anthology 正式論文首頁載 2025 https://aclanthology.org/2025.acl-long.1007/')
  elif k in ax:
   src=ax[k]
   if 'year' in q:
    v['year']=int(src['published'][:4]);clear.add('year')
    note.append(f"arXiv:{k} v1 公開日 {src['published'][:10]}。")
   if {'venue','pub_year'}&q:
    m=accepted(k,src,db,oa,pmlr)
    if m:
     venue,y,url,match=m
     v['venue']=venue;v['pub_year']=y;clear.update(q&{'venue','pub_year'})
     note.append(f"{match}，{url}")
     if y<2024:note.append(f"正式出版年 {y}，arXiv v1 公開日 {src['published'][:10]}，依第捌節沿用收錄狀態。")
     if k=='2503.18334':note.append('同篇亦錄取 ICLR 2025 Workshop (Foundation Models in the Wild)。')
     if k=='2507.03167':note.append('arXiv 註明 v1 獲此 workshop 錄取。')
     summary[k]=m
    elif not x.get('venue'):
     v['venue']='arXiv'
     note.append('尚無足以確認正式出版的同篇書目，保留 arXiv 與書目不確定標記。')
     if k=='2410.12841':note.append('所附 DOI 的正式版題名及作者名單均有差異，未據此改記。')
   if 'title' in q and norm(src['title'])==norm(x.get('title')): 
    clear.add('title');note.append(f'arXiv:{k} 版本題名與現值一致。')
   if k=='2510.12957': note.append('arXiv 僅 v3 標示撤稿，v4 未標示撤稿，保留版本差異。')
  if v or clear:
   v['clear']=sorted(clear&q);v['note']=' '.join(note)
   out[r]=v
 assert not set(out)-{x['id'] for x in rows}
 assert all(set(x)<=set('year venue title pub_year clear note'.split()) for x in out.values())
 assert all(set(out[x['id']]['clear'])<=set(x['uncertain']) for x in rows if x['id'] in out)
 times=[v['time'] for v in map(json.loads,(D/'bib_requests.jsonl').read_text('utf8').splitlines()) if re.match(r'^https://(export\.)?arxiv\.org/',v['url'])]
 assert all(b-a>=3 for a,b in zip(times,times[1:]))
 assert len(rows)==651 and len(ax)==293 and all(k in db for k in ax), 'Use the pre-judgment snapshot and finish all metadata requests before exporting'
 save('audit',dict(total=len(rows),known=len(out),formal_match_count=len(summary),arxiv_requests=len(times),min_gap_seconds=min(b-a for a,b in zip(times,times[1:])),crossref_papers=len(db),updated_field_count={f:sum(f in x['clear'] for x in out.values()) for f in ('venue','pub_year','year','title')},untouched=[x['id'] for x in rows if x['id'] not in out],crossref_missing=sorted(set(ax)-set(db)),dblp='出現人機驗證，未繼續查詢。',targets=[dict(loop=x['id'],pid=pid(x),uncertain=x['uncertain']) for x in rows]))
 save('',out);save('matched',summary)
 print(len(rows),len(out),len(summary),len(db))
if __name__=='__main__' and '--merge' in sys.argv:merge()

