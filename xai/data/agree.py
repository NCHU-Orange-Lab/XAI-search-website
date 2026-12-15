import json,re,sys,collections
L={l['id']:l for l in json.load(open('loops.json'))}
CATS={
'route':['C1','C2','C3','C4','C5','C6','C7','C8'],
'R1':[('logit lens','logit lens'),('decomposition','decomposition attribution (LRP)'),('lrp','decomposition attribution (LRP)'),('training data attribution','training data attribution'),('sparse dictionary','sparse dictionary (SAE)'),('sae','sparse dictionary (SAE)'),('nonlinear probe','nonlinear probe'),('linear','linear direction/probe'),('probe','linear direction/probe'),('gradient','gradient/perturbation attribution'),('perturbation','gradient/perturbation attribution'),('causal intervention','causal intervention/localization'),('architecture','architecture-built-in'),('judge','model-as-judge'),('statistic','internal statistics'),('uncertainty','internal statistics'),('entropy','internal statistics'),('other','other')],
'R2':[('single','single instance'),('dataset','dataset-level'),('cross-model','cross-model contrast')],
'pi1':[('constant','constant'),('fixed operator','fixed operator'),('threshold','threshold gate'),('conditional routing','conditional routing'),('selection','selection/ranking'),('proportional','continuous proportional'),('closed-form','closed-form solve'),('iterative','iterative search/optimization'),('becomes objective','becomes objective')],
'pi2':[('fixed rule','fixed rule'),('human','human'),('learned','learned controller'),('other model','other model')],
'pi3':[('L0','L0'),('L1','L1'),('L2','L2')],
'U1':[('pre-training-data','pre-training-data'),('training','training'),('post-hoc','post-hoc one-shot'),('inference','inference')],
'U6':[('none','none'),('indirect','indirect via data'),('structural','structural constraint'),('direct differentiable','direct differentiable'),('rl','RL/preference'),('preference','RL/preference')],
'G1':[('general capability','general capability'),('safety','safety'),('factual','factual knowledge'),('controllab','controllability'),('efficiency','efficiency'),('shortcut','shortcut/OOD'),('fairness','fairness'),('privacy','privacy/unlearning'),('unlearning','privacy/unlearning')],
}
FIELDS=['route','R1','R2','pi1','pi2','pi3','U1','U6','G1']
def norm(f,v):
    v=(v or '').strip()
    if f=='route': return v[:2].upper()
    if f=='pi3': m=re.search(r'L[012]',v); return m.group(0) if m else v
    low=v.lower(); best=None
    for k,c in CATS[f]:
        kk=k.lower()
        if f=='U6' and kk=='rl': i=low.find('rl ') if low.startswith('rl') else (low.find('rl/') if 'rl/' in low else -1)
        else: i=low.find(kk)
        if i>=0 and (best is None or i<best[0]): best=(i,c)
    return best[1] if best else v
def kappa(a,b):
    n=len(a); po=sum(x==y for x,y in zip(a,b))/n
    ca,cb=collections.Counter(a),collections.Counter(b)
    pe=sum(ca[k]*cb.get(k,0) for k in ca)/n/n
    return po,(po-pe)/(1-pe) if pe<1 else float('nan')
G={}
for line in open(sys.argv[1],encoding='utf-8'):
    p=[x.strip() for x in line.strip().split(';')]
    if len(p)>=10 and p[0] in L: G[p[0]]=dict(zip(['id']+FIELDS+['conf'],p))
print('parsed',len(G))
res={}; dis=[]
for f in FIELDS:
    a=[norm(f,L[i][f]) for i in G]; b=[norm(f,G[i][f]) for i in G]
    po,k=kappa(a,b); res[f]=(po,k)
    for i,x,y in zip(G,a,b):
        if x!=y: dis.append((i,f,x,y,G[i]['conf']))
    print(f'{f:6s} agree {po:.2f}  kappa {k:.2f}')
json.dump({'res':res,'dis':dis,'gem':G},open('agree_out.json','w'),ensure_ascii=False,indent=1)
for d in dis: print(d)
