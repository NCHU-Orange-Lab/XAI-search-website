"""Stage O and C judgments for integration. Run from the workspace root. No live writes."""
import json
from pathlib import Path
from collections import defaultdict, Counter
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
H = ROOT / 'handoff'
K = ROOT / 'kb/results'
OUT = K / 'judgment_1213'
sys.path.insert(0, str(ROOT/'xai/v6'))
import derive


def text(file):
    return file.read_text('utf-8-sig')


def save(name, values):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(values, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def scan():
    book = text(H/'XAI2_爭議與裁定判決書_2026-12-13.md').splitlines()
    original = text(H/'XAI2_爭議與裁定總表_2026-12-13.md')
    refs = dict(re.findall(r'^### ([UB]\d{4})　`([^`]+)`', original, re.MULTILINE))
    assert len(refs) == 2255
    records = {}
    for i, line in enumerate(book):
        if not re.match(r'^- \*\*[OC]\d', line):
            continue
        m = re.fullmatch(r'- \*\*(\w+)\*\*（`([^`]+)`｜`([^`]+)`｜`([^`]+)`）→ (.*)', line)
        assert m and book[i+1].startswith('  - 理由：'), line
        n, paper, target, field, decision = m.groups()
        section = original.split('### '+n+'　', 1)[1].split('**我的裁定 '+n+'**',1)[0]
        assert paper in section and target in section
        links = re.findall(r'\[([UB]\d{4})\]\(', section)
        assert set(re.findall(r'`([UB]\d{4})`',decision)) <= set(links)
        records[n] = dict(paper=paper, target=target, field=field, source_line=i+1,
                          decision=decision.replace('`','').replace('**',''),
                          reason=book[i+1].split('理由：')[1].replace('`',''),
                          linked={ref:refs[ref] for ref in links})
    assert len(records)==137
    return records


# Named complications. Old r24 provisional setting IDs are not stable after regrouping.
NONFORMAL = {'O005':'candidate','O011':'candidate','O013':'excluded','O022':'excluded','C36':'excluded'}
MISSING = {
    'O029':'原 -s4 的端到端投影依 criterion-4 排除。現行 N_detail 記載 ReFT 未獨立成列，U0758 是 PartialOR，保留原設定。',
    'O050':'現行資料僅有 QA context 與 ranking loss 兩列，Table 6 的 middle reranker 沒有獨立列。裁定只適用該變體，直接評估的是 output selection。',
    'O070':'原 -s2 的 timestep 校準已撤併而未單列，按判決該變體 remove_target = no。正式列的 unlearning 目標保留原值。',
    'O075':'原 -s3 的偵測實驗依 T21 僅作為驗證證據，沒有獨立列，該偵測設定不編 pi1。',
    'C05':'原有六個設定後依 T08 合併訓練、依 T18 與 T16 移除獨立 thresholding，原 -s6 已改為 -s2。ASP facts 是翻譯輸入，維持現有訓練與 ASP 編輯兩列，不額外拆列。'
}
# In these cases a paper index points at more than one setting, only one of which
# uses the field at issue. Never clear flags using a paper match alone.
CONTEXT = {
    'O001':'六個正式設定的 V1 均為 correlational / qualitative。B06 依現行收錄規則只標記未達門檻。',
    'O028':'連續 SPL 用於挑選既有 PCA 軸。另一列按語音類別選軸，有不同標記條件，保留其 R1 與兩列的 R3_form 不確定性。',
    'O031':'執行時列以 read.09 交代下游的層定位。現行外層定位列已將 read.09 列為主值，read.08 是上游 token 定位，兩者均確認。',
    'O038':'混合讀數對應 -s2，另一設定的 U4 與 site 不在本題範圍。',
    'O052':'這一題針對 -s5 的 reward，U1581 指向 -s4 的 V1，保留該不確定性。',
    'O067':'W3 的 SAE 常數加法提示不適用於此列。式 (3) 依當次非零 latent 逐座標決定增量，U4 記 individual weight / feature、site 記 dictionary latent、U5 記 N/A。外層的定位與驗證疑義另保留。',
    'O078':'原題列號現為 ReLU 推論，判決明指 TopK 訓練，對應 U0125 的 -s6。每張圖計一次，period 記 once per example。',
    'O085':'依判決保留 assumed。缺少層間實作資訊，L1 是裁定採用的保守值，並非已驗證層間實作。',
    'O093':'論文首頁列 ICLR 2026 Workshop (Unifying Concept Representation Learning)，同年另一場為 ICLR 2026 Workshop (Trustworthy AI)。',
    'C06':'同機制與讀數的編輯器以 ROME 代表，KN 的讀數不同，維持另外一列。',
    'C19':'現行正式資料有內外兩列，兩列均為 read.04，外層 V1 不在本題範圍。',
    'C20':'內層的 Base 與 SAE 不因 R1 分列。另一列對應 firing frequency 事前篩選，維持巢狀關係。',
    'C21':'判決的模型評讀設定是 -s3，U0550 是 -s2，其控制器與時間軸不在本題範圍。',
    'C26':'僅確認 R1、R1b。現有 M2、M3、U2、U6、pi1 不確定性保留。',
    'C38':'U0771 的推論路由是現行主列。保留 L1 與不確定標記，另列的訓練目標不受影響。',
}
# Reset determinations only where the judgment settles the actual field.
EXPLICIT = {
    'O003':'exclude R1','O004':'exclude R1','O007':'exclude R1','O010':'exclude','O012':'exclude',
    'O016':'','O018':'R1 R1b','O031':'R1 R1b','O062':'U2 site','O067':'U4 U5 site',
    'O078':'pi3 period','O079':'pi3 period','O081':'pi3 period','O082':'pi3 period',
    'O083':'pi3 period','O085':'pi3 period','O086':'pi3 period','O077':'pi3 period',
    'C02':'N','C03':'N','C06':'N pi3','C09':'N','C11':'','C16':'R1 R1b',
    'C20':'R1 R1b N','C21':'R1 R1b','C22':'R1 R1b','C23':'R1 R1b','C26':'R1 R1b',
    'C30':'R1 exclude','C38':'','C39':'pi3 period',
}
# §7.2. Include additional settings only where they share the adjudicated decision.
MULTI={'O003','O017','O033','O056','O068','O083','O091','O093','C11','C19','C24'}
EXITS = {'O010':'criterion-2','O012':'criterion-1','C12':'criterion-2'}


def corrections(n, row, entry, primary):
    reason = entry['reason']
    rid = row['id']
    changes = {}
    if n in EXITS:
        changes.update(exclude=EXITS[n],exclude_detail=reason)
    elif n=='O014':
        changes['M1_detail']='Programmatic tree topology。'+reason
    elif n=='O024':
        changes.update(R1='read.08', R1b='read.03',
                       R1_detail='式 (9)–(12) 在 one-step SFT update 前後量測 loss，介入式讀數優先記 read.08。',
                       R1b_detail='介入前後分數歸給訓練樣本，樣本歸因記 read.03。')
    elif n=='O031':
        if primary:
            changes.update(R1b='read.09',
                R1_detail='式 (11)–(14) 的編輯 key、keys／values 與 covariance 為 read.10。設計階段決定位置的完整流程見外層列。',
                R1b_detail='式 (7) 的 causal tracing 決定 token，再以式 (8)–(10) vocabulary lens 決定層，定位次值取下游 read.09。')
        else:
            changes['R1b_detail']='式 (7) 的 AIER 決定 last-relation token，為 read.08。外層的主值為下游 vocabulary lens 的 read.09。'
    elif n=='O033':
        changes.update(R1b='read.12', R1b_detail='§3.2.3、Appendix C。'+reason)
    elif n=='O036':
        changes.update(R1b='read.01',R1_detail='§3.2–3.4，監督式 MLP 融合梯度（read.01）及原始 hidden states（read.10），主值為 read.06。',R1b_detail=reason)
    elif n=='O067':
        changes['U4_detail']=CONTEXT[n]
    elif n=='O072':
        changes.update(period='agent step',pi3='L2',pi3_detail='依 O072，以同一 chunk 內的逐命令遞迴為 L2 的時間軸。'+reason)
    elif n=='O078':
        changes.update(pi3='L1',period='once per example',pi3_detail='式 (5) 中每張圖計算一次固定 cosine alignment。'+reason)
    elif n=='O091':
        changes.update(G1='efficiency',G1_detail=reason)
        changes['B06_status']='passes threshold'
        changes['notes']=(row.get('notes','').replace('B06 不適用於此區域控制設定。','')
                          .replace('B06_status 修正為 not applicable，本列 G1 為 controllability，','')
                          .replace('，修正後的批次檢查未執行','').replace('，批次檢查未執行',''))
    elif n=='O092':
        changes.update(N='variant',N_detail=reason+' §5.1 的錯標偵測只作驗證。正式選樣列為 §5.2–5.3。')
    elif n=='O093':
        changes.update(venue='ICLR 2026 Workshop (Unifying Concept Representation Learning)',
                       venue_detail=row.get('venue_detail','').replace(CONTEXT[n],'').strip()+' '+CONTEXT[n])
    elif n=='O094':
        changes['venue']='Transactions on Machine Learning Research 2026'
    elif n=='O095':
        changes.update(venue='arXiv',venue_detail=reason)
    elif n=='C02' and rid.endswith(('-s2','-s6')):
        # A.3 and the original C02 options define the operator by the on/off delta.
        changes.update(pi3='L0',period='n/a',U2='add / subtract vector',pi3_detail=reason,
                       U2_detail='以相同的未施加 steering 的 replacement 為基準，線性 decoder 下的共同 latent 相消，寫入固定方向差量。')
        if rid.endswith('-s2'):
            changes.update(realization='n/a', static_equivalent='n/a', site='residual stream',U4='residual stream',
                           U4_detail='依相同 replacement 基準，固定差量經線性 decoder 加入 MLP 輸出，等價於 residual stream 上的常數加法。',
                           U5='single location',U5_detail='單一 replacement layer。')
    elif n=='C19' and primary:
        changes.update(R1='read.04',R1_detail='§3.2–§3.3、式 (6)。先以正負例差向量與各 steering 方向的 cosine 分派策略，再取各組負例 activation 的平均作 anchor，依最近中心決定策略。分派得到的策略是群組標籤，記 read.04。')
    elif n=='C25':
        changes.update(R1='read.08',R1_detail=reason+' 原有 probe 用於定位 shared heads，式 (9)–(11) 的點積仍為 FFN 選取讀數。')
    elif n=='C29':
        changes.update(R1='read.08',R1_detail=reason+' 超過門檻後改走 side memory。')
    elif n=='C30':
        changes.update(R1='read.11',R1b='read.13',R1_detail='Algorithm 1 以 committee 的概念預測分歧度（variation ratio／variance）選樣，整合於 RL 流程，屬 read.11。',
                       R1b_detail='Table 1 的概念預測是 disagreement 的輸入，保留 concept bottleneck 的 read.13。')
    return changes


def run():
    records = scan()
    source = json.loads(text(ROOT/'xai/data/loops_v6.json'))
    loops = {x['id']:x for x in source}
    bypaper = defaultdict(list)
    for x in source:
        p = re.search(r'\d{4}\.\d{5}',x['link'])
        if p:
            bypaper[p[0]].append(x['id'])
    excluded = {x['former_loop_id']:x for x in json.loads(text(ROOT/'xai/data/excluded_loops_v6.json'))}
    reviews = {x['id']:x for file in ['candidates','reviewed_other','needs_review']
                for x in map(json.loads,text(K/(file+'.jsonl')).splitlines())}
    patches, changed = {}, []
    for n, item in records.items():
        paper = item['paper']
        rid = item['target']
        ids = bypaper[paper]
        associated = set(item['linked'].values())
        item['current_ids'] = ids
        item['applied'] = {}
        if n=='O006':
            item['result']='separate'
            continue
        if n in NONFORMAL:
            assert reviews[paper]['status']==NONFORMAL[n] and not ids
            item['result']=NONFORMAL[n]
            item['context']='依補審已記錄的判定維持，不建立正式列。'
            continue
        if n=='C42':
            assert rid in excluded and excluded[rid]['category']=='efficiency threshold (B06)'
            item['result']='excluded_loop'
            item['context']='原 -s2 已在 excluded_loops_v6。其餘正式設定保留。'
            continue
        if rid not in ids:
            assert n in MISSING, (n, rid, ids)
            item['result']='historical_setting'
            item['context']=MISSING[n]
            target_ids=[ids[0]] if n!='C05' else [ids[-1]]
        else:
            item['result']='candidate' if n in EXITS else 'formal'
            target_ids=[rid]
            if n in MULTI or n in ('O031','C02'):
                target_ids=sorted(set(target_ids) | (associated & set(ids)))
            if n in ('O078','C38'):
                target_ids=sorted(associated & set(ids))
                assert len(target_ids)==1
            if n in CONTEXT:
                item['context']=CONTEXT[n]
        assert target_ids
        for target in target_ids:
            row = loops[target]
            unique = n in MISSING
            new = corrections(n,row,item,rid==target) if not unique else {}
            fields = set(EXPLICIT.get(n,item['field'].replace('/',' ')).split())
            if unique:
                fields.clear()
            if n=='C02' and target.endswith(('-s2','-s6')):
                fields.update(['pi3','period','U2'])
            if n=='C02' and target.endswith('-s4'):
                # The OPIUM calibration remains iterative, distinct from fixed CAA/SSV.
                assert row['pi3']=='L2'
            clear=[key for key in row['uncertain'] if key in fields]
            effective={**row,**new,'uncertain':[key for key in row['uncertain'] if key not in clear]}
            # Keep citations and substantive reasoning, and label prior provisional text as historical.
            for field in set(clear) | (fields & set(row)):
                key = field + '_detail'
                detail = row.get(key)
                if not detail or key in new or not re.search('暫判|uncertain|待裁定|不另裁定|暫定',detail):
                    continue
                if detail.startswith('依 2026-12-13 判決'):
                    continue
                new[key] = effective[key] = ('依 2026-12-13 判決 '+n+'，'+field+' = '+str(effective[field])+'。'
                                             +'以下保留舊版標註依據（其中暫判已更新）　'+detail)
            if not effective['uncertain'] and 'assumed' in (row.get('boundary') or '') and n!='O085':
                b=re.sub(r'\bassumed\b[:： \/、；，,]*','',row['boundary']).strip()
                if n=='O012':
                    b='一般 CBM 的架構概念監督不另構成回饋。'
                new['boundary']=effective['boundary']=b
            d=derive.derive(effective)
            assert not derive.validate(effective)+derive.strict_checks(effective,d), (n,target,d['problems'])
            if new.get('pi3'):
                assert d['pi3']==effective['pi3'], (n,target,d['pi3'],effective['pi3'])
            note='依 2026-12-13 判決 '+n+'。'
            if unique:
                note+=item['context']
            elif n in CONTEXT:
                note+=CONTEXT[n]
            else:
                note+=item['reason'].replace('四列統一改記','對應列統一記為')
            if n=='C02' and target.endswith(('-s2','-s6')):
                note+='以相同 replacement 為基準，差量可寫成固定加法，故按 L0 與相容的 U2 編碼。'
            if n=='O085':
                note+='QA assumed 警告來自判決明訂保留假設，同時解除已決的 pi3 與 period 不確定標記。'
            if n=='O062' and d['problems']:
                note+='W3 提示為常數加法的一般情形，本設定的實際增量取決於當次 latent，保留 dictionary latent。'
            if n=='O039':
                note+='QA 提示 L0／period 與既有 L1 差異，推導器按整部電影共用統計量取 L0，既有標註以當次前向計算電影中心取 L1。判決僅定案 R2 的聚合層級，保留原時間軸紀錄。'
            if n in ('O012','O019','O069','O094'):
                note+='QA 訓練期 U4／U5 提示按可更新的參數範圍記錄。'+row['U4_detail']+(row.get('U5_detail') or '')
            if target in patches:
                raise ValueError((n,target))
            payload={k:v for k,v in new.items() if row.get(k)!=v}
            patches[target]={**payload,'clear':clear,'note':note}
            item['applied'][target]={'cleared':clear,'before':{k:row.get(k) for k in payload},
                                     'after':payload,'problems':d['problems']}
            changed.append(effective | {'notes':(effective.get('notes') or '')+' '+note,'derived':d})
    save('oc.json',patches)
    save('oc_audit.json',records)
    save('oc_rows.json',changed)
    print('Outcomes',Counter(x['result'] for x in records.values()))
    print('Patch rows',len(patches),'cleared',sum(len(x['clear']) for x in patches.values()))


if __name__=='__main__':
    run()

