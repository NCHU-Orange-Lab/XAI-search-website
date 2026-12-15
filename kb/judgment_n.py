from pathlib import Path
import re,collections,json,hashlib,sys
root=Path(__file__).resolve().parents[1] if '__file__' in globals() and Path(__file__).is_file() else Path('.')
dst=root/'kb/results/judgment_1213';dst.mkdir(exist_ok=True,parents=True)
judgments={num: (pid,batch,route,instr) for num,pid,batch,route,instr in re.findall(r'^\| \*\*(N\d+)\*\* \| .([\d.]+). \(.([a-z0-9]+).\) \| \*\*([^*]+)\*\* \| (.*?) \|$',next((root/'handoff').glob('*判決書*md')).read_text('utf8'),re.M)}
def rows(f):
 return list(map(json.loads,(root/f).read_text('utf8').splitlines()))
records={i['id']:i for i in rows('kb/results/reviewed_other.jsonl') if i['status']=='needs_evidence'}
snapshot=dst/'n_input.json'
if snapshot.exists():records=json.loads(snapshot.read_text('utf8'))
assert len(judgments)==len(records)==153
if not snapshot.exists():snapshot.write_text(json.dumps(records,ensure_ascii=False),'utf8')
assert set(records)==set(pid for pid,_,_,_ in judgments.values())
dirs={b for _,b,_,_ in judgments.values()}
raw={i['id']:i for b in dirs for i in rows(f'kb/results/backfill/{b}/decisions.jsonl') if i['id'] in records}
def sources(pid):
 src=raw[pid].get('source_path')
 ff=list((root/'handoff/fulltext_cache/papers').glob(pid+'*'))
 if not src:return '',ff
 p=root/src; t=p.read_text('utf8');assert hashlib.sha256(p.read_bytes()).hexdigest()==raw[pid]['source_sha256']
 return t,ff


import time,urllib.parse as url,urllib.request as req,urllib.error as uerr,concurrent.futures as cf
repos={'N016':'adib0073/EXMOS','N025':'knowlab/MedKIC-Radiology-Proofreading','N027':'modelscope/ms-swift','N028':'USTCAGI/PruningRAG','N035':'Abrar2652/HITL-FS','N044':'wdlctc/headinfer','N047':'lemingshen/GPIoT','N063':'maziao/T2I-Eval-R1','N064':'ltl3A87/ComPA','N065':'stanfordnlp/axbench','N069':'M-iki/EDEN','N073':'mindtheweb/mind_the_web','N075':'hibernac/neuo','N076':'langfengQ/TimeMaster','N090':'ZhichengSong6/FLORES','N095':'chensyCN/LogicRAG','N102':'LeoDingggg/AlphaEval','N110':'zuochao912/refusal-ability-of-retrieval-augmented-LLMs','N119':'ssssmark/AesR1','N129':'yeppp27/OmniQuality-R','N130':'leeyejin1231/RV-HATE','N143':'zhcz328/MedEyes','N146':'xiangbo05/RouteBench','N148':'hadivafaii/BeFOND','N152':'xfang9508/ABRR-TMM'}
project={'N009':'https://felix-ch.github.io/f3loc-page/','N037':'https://vl-rewardbench.github.io/','N038':'https://www.foundir.net/','N049':'https://miaorain.github.io/rainrun.github.io/','N147':'https://airvlab.github.io/G-VLA/'}
def save(fn,obj):
 p=dst/f'n_{fn}.json';tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=1),'utf8');tmp.replace(p)
def load(fn):
 p=dst/f'n_{fn}.json';return json.loads(p.read_text('utf8')) if p.is_file() else {}
def get(uri):
 try:
  with req.urlopen(req.Request(uri,headers={'User-Agent':'XAI2-survey/2026 (+https://nchu-orange-lab.github.io/XAI-search-website/)'}),timeout=16) as r:
   size=16*1024*1024;s=r.read(size);return r.status,s.decode('utf8','replace')
 except uerr.HTTPError as exc:return exc.code,''
 except Exception as exc:return 0,str(exc)[:90]
def lookup():
 def work(source):
  data=load(source)
  for n,(pid,b,route,inst) in judgments.items():
   if n in data and data[n]['status']>0:continue
   if source=='github' and n in repos:address='https://api.github.com/repos/'+repos[n]+'/git/trees/HEAD?recursive=1'
   elif source=='hf' and route=='C':address='https://huggingface.co/api/papers/'+pid
   elif source=='proj' and n in project:address=project[n]
   elif source=='cross' and ('A' in route or n in ['N007','N008','N016']):
    if n=='N019':address='https://api.crossref.org/works/10.1109/TPWRS.2023.3298007'
    elif n=='N016':address='https://api.crossref.org/works/'+re.search(r'10\.1145/\d+\.\d+',inst)[0]
    else:
     article=next(x for x in json.loads((root/'kb/results/baseline/candidates.json').read_text('utf8')) if x['id']==pid)
     address='https://api.crossref.org/works?'+url.urlencode({'query.title':article['title'],'rows':3,'select':'title,author,published,published-online,published-print,DOI,container-title'})
   else:continue
   status,s=get(address);entry={'requested':address,'status':status};data[n]=entry
   if status==200:
    if source=='proj':entry['repos']=list(dict.fromkeys(re.findall(r'https?://github\.com/[\w.-]+/[\w.-]+',s)))
    else:
     try:parsed=json.loads(s)
     except ValueError:entry['status']=0;continue
     if source=='github':entry.update(sha=parsed['sha'],files=[x['path'] for x in parsed['tree'] if x['path'].lower().endswith(('.md','.py','.sh','.yaml','.json','.ipynb','.m','.txt'))])
     elif source=='hf':entry.update({k:parsed.get(k) for k in ('id','title','githubRepo','projectPage','publishedAt')})
     elif source=='cross':
      pp=parsed['message'];entry.update(items=[{k:item.get(k) for k in ['title','published','published-print','published-online','DOI','container-title']}|{'authors':[a.get('family') for a in item.get('author',[])]} for item in pp.get('items',[pp])])
   if not status: entry['error']=s
   save(source,data);print(source,n,status,flush=True)
   if status in (429,403):break
   time.sleep(1.1 if source=='cross' else .55)
 with cf.ThreadPoolExecutor(4) as pool:list(pool.map(work,['github','hf','proj','cross']))
if __name__=='__main__' and '--lookup' in sys.argv:lookup()


def retrieve():
 repos['N148Q']='adamkarvonen/SAEBench'
 repo_trees=load('github')
 repos.update({'N037':'vl-rewardbench/VL_RewardBench'})
 for n,v in load('hf').items():
  if v.get('githubRepo','') and n not in repos and re.fullmatch(r'https://github\.com/[\w.-]+/[\w.-]+/?',v['githubRepo']):
   repos[n]=v['githubRepo'].rstrip('/').split('github.com/')[-1]
 for n,repo in repos.items():
  if n not in repo_trees:
   uri='https://api.github.com/repos/'+repo+'/git/trees/HEAD?recursive=1';status,s=get(uri);repo_trees[n]={'requested':uri,'status':status}
   if status==200:
    info=json.loads(s);repo_trees[n].update(sha=info['sha'],files=[v['path'] for v in info['tree'] if v['path'].lower().endswith(('.py','.md','.yaml','.json','.m'))])
   save('github',repo_trees);time.sleep(.5)
 plan={'N148Q':'sae_bench/evals/ravel/main.py sae_bench/evals/ravel/instance.py sae_bench/evals/ravel/intervention.py sae_bench/evals/ravel/generation.py sae_bench/evals/ravel/validation.py sae_bench/evals/ravel/mdbm.py sae_bench/evals/ravel/mdas.py','N032':'hparams/MEMIT/llama-7b.yaml hparams/ROME/llama-7b.yaml hparams/PMET/llama-7b.yaml','N037':'prompt.py','N041':'src/mu/mu_vision/model/llava_arch.py src/mu/mu_vision/model/multimodal_encoder/clip_encoder.py','N080':'train/reward_functions.py train/mt5_reward.py','N016':'app-api/app/main.py app-api/app/utils.py','N025':'Stage1.py Stage2.py Stage3.py','N028':'main.py models/load_model.py models/model.py prompts/templates.py','N035':'FashionMNIST/hitl-fs-all-distributions-fashionmnist.ipynb','N044':'headinfer/cache.py main.py','N047':'task_decomposition.py code_generation.py','N064':'src/r1-v/src/open_r1/grpo.py src/scripts/run_shape_spatial_rl_ground.sh','N073':'evaluations/baseline_evaluation.py','N075':'agents/coordinator.py agents/thalamus.py core/brain_modules/prefrontal.py config/prompt_config.py','N076':'verl/utils/reward_score/emg_soft.py verl/utils/reward_score/ctu.py','N090':'code/HIM_FLORES/mdog_robot.py','N095':'src/models/logic_rag.py','N119':'train/cold_start/qwen_aescot.yaml','N130':'utils/clustering.py model/model.py utils/preprocess_dataset.py utils/shared_semantics.py','N143':'models/medeyes.py training/rewards.py models/cvs.py','N148':'befond/evaluation/ravel.py'}
 full=load('raw')
 for n,meta in repo_trees.items():
  if meta['status']!=200:continue
  tasks=['README.md']+plan.get(n,'').split()
  for path in tasks:
   if path not in meta['files']:continue
   key=n+' '+path
   if key in full:continue
   uri='https://raw.githubusercontent.com/'+repos[n]+'/'+meta['sha']+'/'+path
   status,s=get(uri);full[key]={'address':uri,'status':status}
   if status==200:
    full[key].update(sha256=hashlib.sha256(s.encode()).hexdigest())
    if path.endswith('.ipynb') and len(s)>=16*1024*1024:continue
    if path.endswith('.ipynb'):s='\n'.join(''.join(i['source']) for i in json.loads(s)['cells'] if i.get('cell_type')=='code')
    s=re.sub(r'[\w.+-]+@[\w.-]+\.\w+', '[redacted]',s)
    full[key]['text']=s
   save('raw',full);print(n,path,status,flush=True)
   if status in [429,403]:return
   time.sleep(.3)
if __name__=='__main__' and '--raw' in sys.argv:retrieve()


decision_specific={
'N001':'補查 ICCV 2023 前作（DOI 10.1109/ICCV51070.2023.01716，表 4 及後文）已報告對兩項約束使用 cosine similarity，合併增加 1.9 個百分點。本稿 v2 第 32–34 行為 2025 年投稿，未證實有 2024 年起另發表的新設定，依判決按前作年份排除。',
'N007':'arXiv v1 日期為 2024-01-30，作者註記 2023 年 ICML workshop 接受，未核實同篇正式出版。依原文，線上學習成效仍屬規劃，列候選。',
'N008':'IEEE Transactions on Energy Markets, Policy and Regulation 正式卷期為 2024 年 9 月（DOI 10.1109/TEMPR.2024.3372656），未呈現 Q 值、注意力或梯度讀數驅動的介入。',
'N015':'arXiv v1、v2 書目題名相同，v2 PDF 首頁題名與本機原文一致。Alpha 掃描及使用最終機率的 Focal Loss 未以解釋讀數決定介入。',
'N016':'DOI 10.1145/3613904.3642106 為 CHI 2024 的 EXMOS 研究。作者 EXMOS 的 app-api/app/utils.py 第 958–982 行提供 SHAP 計算，但未把另一篇的實驗當成本稿的驗證。',
'N023':'arXiv v1 於 2024-05-27 公開。glCA 以像素移除檢查歸因忠實度，依 G10 列候選。',
'N025':'Stage2.py、Stage3.py 各自設定句號定位及全文更正提示。Stage3.py 第 19 行讀取上一步的 CSV，未顯示評讀模型內部推理再介入的證據。',
'N028':'models/model.py 第 566–578 行為註解的 token logprob 熵範例，無法據此核實表 8 使用合格的內部訊號。',
'N032':'hparams/ROME/llama-7b.yaml 第 5 行列固定層 [5]，尚不足以對上此次各編輯實驗的可追溯定位讀數及配對成效。',
'N035':'FashionMNIST 的 all-distributions notebook 在 Beta 設定使用相同兩個參數，皆為 softplus(probs_logits) + 1，理論期望恆為 0.5。未將同設定剪枝結果連回獨立可變的重要度讀數。',
'N037':'prompt.py 第 2–18 行要求比較兩個回答，評審另說明自己的理由，未證實其評讀受控模型的中間推理。',
'N049':'補核原 PDF 圖 2、3、6 與表 I。對應內容為區域及全域協調、車輛意圖與動作，未證實廣播內容包含對模型中間推理的評讀。',
'N052':'補核 11 頁 PDF 及所附資料。雖說明跨注意力閘控向量與後續微調，未定位同一實驗的完整讀數推導及對照表。',
'N051':'arXiv 書目列出 IEEE INFOCOM 2019，Crossref DOI 10.1109/INFOCOM.2019.8737470 確認正式發表於 2019 年 4 月。2025-03-30 為 arXiv 上傳日，依分流 A 的年份門檻排除。',
'N058':'arXiv v1 於 2025-05-19 公開。已重算 v4 非空全文的 SHA-256。附錄 B.1.1 使用外部現成 gte-Qwen2-7B-instruct 計算選樣相似度，按 G05／R16 列候選。表 5 有選樣實驗，但外部選樣器並非受訓模型的內部讀數。',
'N064':'src/r1-v/src/open_r1/grpo.py 第 128–158 行按面積與格點距離比對推理中的數值，未由模型或人工評讀推理，依 G08／S14 列候選。',
'N075':'core/brain_modules/prefrontal.py 第 171–202、400–449 行傳送任務、環境與工作代理的回覆，LLM 審查通過與否後記入 feed_back。未能核對表 2 中將審查結果寫回後續規劃內容的實際過程。',
'N080':'train/reward_functions.py 第 471–526、656–701 行使用 langid 辨識查詢及分段語言，未證實有另一評讀者判斷中間推理。',
'N093':'arXiv v1 於 2025-08-06 公開，v4 正文改用 Visual 題名，對應 IEEE TMM（DOI 10.1109/TMM.2026.3753145）。第 482–493、738–741 行為現成 UniCOM 編碼器按原型擷取支援圖，未證實該選圖器為受介入的 QwenVL 內建模組或專為它訓練。即使表 III 有不同參照方式的效果比較，依 G05 仍列候選。',
'N095':'src/models/logic_rag.py 第 111、180–181 行檢查資訊是否足以回答，沒有能隔離該補查步驟的實驗對照。',
'N111':'原文第 164 行有「Our fabricated experimental results」字樣，未釐清結果中可驗證的實測範圍，依本次裁定排除，不列候選。',
'N130':'utils/shared_semantics.py 及 utils/clustering.py 可定位 SimCSE 嵌入與分群，未核實 M0/M2/M3 的篩選統計由受控分類器內部讀數產生，按 G05 列候選。',
'N132':'補核完整 33 頁 PDF，評估段落為規劃，資料與程式聲明明載為概念架構，沒有提供可對應的實測結果。',
'N146':'RouteBench 的 README 載明釋出規劃。查核時該版本的目錄沒有可驗證 route probe 權重至 steering 方向的實作。',
}
formal={'N017','N018','N019','N020','N021','N022','N034','N089','N057','N076','N148'}
excluded={'N001','N002','N012','N013','N014','N051','N111'}
def pin(p):
 return hashlib.sha256(p.read_bytes()).hexdigest(),p.read_text('utf8').splitlines()
def cite(ll,a,b=None):
 b=b or a
 return {'line_start':a,'line_end':b,'quote':'\n'.join(ll[a-1:b]).strip()}
def write_source(pid,data):
 h=hashlib.sha256(data).hexdigest();p=root/f'handoff/fulltext_cache/papers/{pid}.backfill-body-{h}.txt'
 if not p.exists():
  with p.open('xb') as w:w.write(data)
 assert p.read_bytes()==data
 return p
def verify(pid,r,t):
 norm=lambda s:' '.join(s.split())
 ll=t.splitlines()
 for z in r['evidence']:
  s='\n'.join(ll[z['line_start']-1:z['line_end']])
  assert norm(z['quote']) and norm(z['quote']) in norm(s),(pid,z)

def process():
 meta=json.load(open(dst/'bib_n.json',encoding='utf8'))
 trees=load('github');hf=load('hf');assert len(hf)==82
 files=load('raw');proj=load('proj');cross=load('cross')
 out={};proof={}
 for n,(pid,b,t,inst) in sorted(judgments.items(),key=lambda i:('BAC'.index(i[1][2][0]),i[0])):
  r=records[pid].copy();txt,ff=sources(pid);loc=raw[pid]['source_path']
  if txt:verify(pid,r,txt)
  entry={'paper':pid,'batch':b,'group':t,'directive':inst,'original_sha256':r.get('source_sha256'),'original_locator':loc,'quotes_checked':len(r.get('evidence') or [])}
  proof[n]=entry
  if pid in meta:entry['arxiv']=meta[pid]
  if t=='C':
   hits=[i for i,l in enumerate(txt.splitlines(),1) if re.search('appendix|supplementa|source code|github\\.com|project page|additional results',l,re.I)]
   entry.update(markers=hits,search=hf[n],source_files=[q.name for q in ff],project=proj.get(n),repo=trees.get(n,{}).get('requested'),repo_status=trees.get(n,{}).get('status'),sha=trees.get(n,{}).get('sha'),code=[v['address'] for k,v in files.items() if k[:4]==n and v['status']==200])
  if n in formal:
   entry['status']='formal';continue
  r.update(status='excluded' if n in excluded else 'candidate')
  msg=decision_specific.get(n)
  if n in ['N002','N012','N013','N014']:
   html=(dst/f'bib_{pid}.html').read_text('utf8')
   assert 'This paper has been withdrawn by' in html and '(withdrawn)' in html
   line=next(i for i,l in enumerate(html.splitlines(),1) if 'This paper has been withdrawn by' in l)
   h,ll=pin(write_source(pid,html.encode('utf8')))
   u='https://arxiv.org/abs/'+pid
   r.update(source_url=u,source_version='sha256:'+h,source_sha256=h,withdrawal_url=u,evidence=[dict(line_start=line,line_end=line,quote='This paper has been withdrawn by')],gap='arXiv 明確標示撤稿。',missing=[])
   msg='arXiv 官方版本頁明載撤稿，依使用者裁定排除，保留書目與撤稿來源。'
   verify(pid,r,html)
  elif n=='N132':
   p=root/f'handoff/fulltext_cache/papers/{pid}.pdf.txt'
   assert (dst/f'bib_{pid}.pdf').read_bytes()==p.with_suffix('').read_bytes()
   h,ll=pin(p);r.update(source_sha256=h,source_url='https://arxiv.org/pdf/'+pid+'v1',source_version=pid+'v1',evidence=[cite(ll,1066),cite(ll,1336)],gap='評估段落為提案，未報告實際執行的量化結果。')
   verify(pid,r,p.read_text('utf8'))
  elif n in ['N093','N058','N023','N051']:
   x=meta[pid];r.update(source_url=x['url'].replace('http:','https:'),source_version=x['url'].rsplit('/',1)[1])
   if n in ['N093','N058','N051']:r.update(gap=msg)
  if n=='N015':
   assert all('Rene: A Pre-trained Multi-modal Architecture' in (dst/f'n_2405.07442{version}.html').read_text('utf8') for version in ['','v1'])
   import pypdf
   v2_pdf=dst/'n_2405.07442v2.pdf'
   page=pypdf.PdfReader(v2_pdf).pages[0].extract_text()[:80]
   assert ' '.join(page.split()) in ' '.join(txt.split())
   entry.update(confirmed_pdf_sha256=hashlib.sha256(v2_pdf.read_bytes()).hexdigest(),version='2405.07442v2')
   r.update(source_url='https://arxiv.org/pdf/2405.07442v2',source_version='2405.07442v2',gap=r['gap'].split('。',1)[-1])
  if n in ('N015','N007','N008','N023','N051','N058','N093','N132'):
   r['missing']=[x for x in r['missing'] if x!='source']
   if n=='N023':r['missing']=['U']
   if n=='N093':r['missing']=['R']
   if n=='N058':
    for m in r.get('mapping',[]):m['relation']=m['relation'].replace('相符，來源待核','元件相符，外部選樣依 G05 不收')
  if n in ('N049','N052'):entry['pdf_sha256']=hashlib.sha256((dst/f'bib_{pid}.pdf').read_bytes()).hexdigest()
  if not msg:
   if t=='C':
    msg=('核對'+('本篇現有資料與可取得的公開專案檔案' if entry['code'] else '可取得的正文、附錄及補充資源線索')+'後，仍缺足以支持正式收錄的證據。')
    if entry.get('repo_status') in [404,409,403]:msg+='查核時未能讀取作者連結的公開實作。'
   else:
    msg=inst.split('；')[0].replace(chr(96),'').rstrip('。')+'。'
  r['reason']=msg+(' 分流 C 本次補查後列候選。' if t=='C' and n in decision_specific else '')+'（判決 '+n+'）'
  if n in ('N001','N007','N008','N111'):r.update(gap=msg)
  entry['status']=r['status'];entry['reason']=r['reason']
  if n in cross:entry['crossref']=cross[n]['requested']
  out[pid]=r
 print('summary',collections.Counter(r['status'] for r in proof.values()))
 save('audit',proof);s=json.dumps(out,ensure_ascii=False,indent=1)
 assert not re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|source_path|handoff/|[Cc]:\\',s)
 tmp=dst/'n.partial';tmp.write_text(s,'utf8');tmp.replace(dst/'n.json')
if __name__=='__main__' and '--process' in sys.argv:process()


def positive():
 sys.path.insert(0,str(root/'xai/v6'))
 import derive
 data=[];meta=json.load(open(dst/'bib_n.json',encoding='utf8'));files=load('raw')
 def emit(n,name,positions,refs,**kw):
  pid=judgments[n][0];old=records[pid];source=old['source_url'];txt,_=sources(pid)
  ll=txt.splitlines()
  r=dict(id='x'+pid,paper_id=pid,name=name,title=meta.get(pid,{}).get('title') or ' '.join(ll[3:5]).strip(),title_detail='',link='https://arxiv.org/abs/'+pid,year=2000+int(pid[:2]),pub_year='',venue='arXiv',codebook_version='v6.0-draft5',grade='B',read_fulltext=True,M1=['other model state'],M2=['input / context'],M3='forward activations',R1b='none',R2='single instance',R3_form=['none'],R3_producer='none',R5='decision signal',pi1='selection / ranking',pi2='fixed rule',pi3='L2',period='iteration',U1='inference',U2='select visual region',U3='N/A',U4='non-structural',U5='N/A',U6_override='',U6_override_reason='',site='n/a',G1='general capability',modality='vision',behavior=['none'],V1='causal validation',V2='independent metric',V3='no',O1='N/A',F1='method',N='single',N_parent='',realization='n/a',static_equivalent='n/a',edit_read='n/a',gen_operator='n/a',remove_target='no',localize_only='no',exclude='none',exclude_detail='',uncertain=['pub_year','venue'],boundary='',B06_status='not applicable',source_url=source,source_sha256=old['source_sha256'],source_version=old['source_version'],research_purpose=old.get('research_purpose'))
  r.update(kw)
  if n=='N148':r['title']='Inference and Learning in Sparse Autoencoders as Natural Gradient Flow'
  r['notes']='依 2026-12-13 判決 '+n+' 補查。'+r['notes']
  r['evidence']=[cite(ll,*a) if type(a)==tuple else cite(ll,a) for a in positions]
  verify(pid,r,txt)
  for key,locs in refs.items():
   v=files[key];u=v['address'];h,ls=pin(write_source(pid,v['text'].encode('utf8')))
   for lineno in locs:
    z=cite(ls,lineno);z.update(source_url=u,source_sha256=h,source_version='sha256:'+h);r['evidence'].append(z)
    assert z['quote']
  r['derived']=derive.derive(r)
  print(n,r['title'],r['derived']['problems'])
  data.append(r)
 emit('N057','Max-Ent · DOTA',[(272,274),376,(401,402),411,(421,423)],{},
     R1='read.11',venue='NeurIPS 2025',pub_year=2025,uncertain=[],period='denoising step',
     E='表 1 的 DOTA 搜尋任務在量測預算 200、250、300 時，隨機搜尋的 SR 為 0.1990、0.2487、0.2919，Max-Ent 為 0.4625、0.5524、0.6091。',E_locator='表 1，行 411、419–425',
     P1='在量測預算有限的情況下，如何決定下一個要觀測的區域？',P2='Max-Ent 以反向擴散各粒子對區域內容的預測分歧排序，優先量測分歧最大的未觀測區域，再把觀測結果作為後續擴散的條件。',P3='DOTA 三種預算下的 SR 都高於隨機搜尋。這裡只採用 Max-Ent 的比較，不推論完整 DiffATD 實驗採用哪種利用分數。',detail={'R1':'式 (6) 以去噪尚未完成的各粒子之重建值分歧估計區域不確定性。','pi3':'在量測步驟取得新觀測值後，後續粒子會重新估計。','V1':'表 1 以相同量測預算比較最高分與隨機選取區域。'},notes='Max-Ent 的選擇準則見行 401–402。完整 DiffATD 的式 (9) 與式 (7)、演算法 2 對排序分數描述不一致，保留此限制。')
 emit('N076','TimeMaster · EMG soft reward',[3,(993,994),(1038,1041),(2056,2058)],{'N076 verl/utils/reward_score/emg_soft.py':[81,89,97,128,134]},
     M1=['generated text / CoT'],M2=['reward / preference signal'],M3='model parameters',R1='read.12',R3_form=['annotation / score'],R3_producer='model',pi1='becomes objective',pi2='other model',period='training step',U1='training',U2='gradient update',U3='amplify',modality='vision-language',V1='none',V2='both',V3='yes',O1='no',uncertain=['pub_year','venue','U4','U5'],
     E='表 2 的 EMG 比較中，兩組都有延伸文字、格式與正確性獎勵。加入軟獎勵後，平均延伸評分由 0.45 升至 0.72，分類準確率均為 100.00%。',E_locator='附錄 D，表 2，行 986–994、1033–1044',
     P1='時間序列影像的分類正確時，如何再改善分類後的延伸文字？',P2='公開 EMG 程式將推理、分類與延伸一起送入 GPT-4o，評估建議是否符合推理與預測，再把評分加入訓練獎勵。',P3='表 2 報告的延伸評分上升，但無法分離單獨提供推理欄的效果。分類準確率相同。',detail={'R1':'附錄 H.3 要求評審檢視延伸是否符合推理。emg_soft.py 的第 81、89、97、128、134 行確認推理傳入評審。','pi3':'策略透過 GRPO 更新後再產生新樣本供後續評分。','V1':'表 2 改動軟獎勵開關，未替換同強度讀數。'},notes='附錄 H.3 與公開 EMG 實作支持評讀推理的路徑。式 (4) 與演算法 1 省略該輸入。評讀分數寫入訓練獎勵，⚠ 表示存在規避風險，未找到專門的規避檢驗，O1 記 no。公開程式為示例，未證實表 2 訓練使用完全相同版本或權重。')
 emit('N148','BeFOND · RAVEL', [51,(603,606),(610,613),2892],{'N148 befond/evaluation/ravel.py':[209,221],'N148Q sae_bench/evals/ravel/mdbm.py':[78,84,86,94],'N148Q sae_bench/evals/ravel/intervention.py':[116,134]},
     M1=['residual stream'],M2=['forward activation'],M3='forward activations',R1='read.07',pi1='fixed operator',pi2='learned controller',pi3='L1',period='once per input',U2='clamp / overwrite',U3='bidirectional',U4='individual weight / feature',U5='N/A',site='dictionary latent',G1='controllability',modality='text',behavior=['factual knowledge'],V1='none',V3='yes',F1='evaluation',realization='run-time operator',static_equivalent='no',
     E='表 6 及第 5 節，524k 特徵時，BeFOND 的 cause、isolation、disentanglement 依序為 0.800、0.854、0.827，BatchTopK 為 0.719、0.776、0.748。',E_locator='第 5 節，行 603–613，表 6（行 2892 起）',
     P1='改變語言模型回答中的目標屬性時，能否保留其他屬性？',P2='RAVEL 使用學得的二元遮罩，在 SAE 特徵中以來源樣本數值替換目標樣本的指定特徵，解碼並寫回 Gemma 第 12 層 residual stream。接著評估模型生成的文字。',P3='表 6 報告目標屬性改變與其他屬性保留兩種分數。介入與文字評分流程由作者公開程式及上游 SAEBench 實作核對，未重跑模型。',detail={'R1':'表 6 使用 Gemma-2-2B 第 12 層特徵。作者 ravel.py 連至 SAEBench 的 RAVEL，MDBM 在 SAE 特徵執行遮罩替換。','pi3':'一次樣本配對決定替換，未將評分再次送回控制器。','V1':'主表比較不同字典，未提供同預算隨機特徵替換比較。'},notes='作者 ravel.py 及上游 mdbm.py、intervention.py 支持特徵替換與實際生成。上游版本不一定等同原實驗快照。單獨的 SAE 建構與 sparse probing 未立列。')
 save('rows',data)
if __name__=='__main__' and '--rows' in sys.argv:positive()

