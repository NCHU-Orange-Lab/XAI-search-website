"""Evidence and v6 decisions N017–N022. Keep the original batch records immutable."""
from pathlib import Path
import hashlib,json,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'xai/v6'))
import derive
d=root/'kb/results/judgment_1213'
bib=json.loads((d/'bib_n.json').read_text('utf8'))
cross=json.loads((d/'n_cross.json').read_text('utf8'))
out=[]
for i,k in enumerate('2405.14917 2405.15304 2405.15831 2405.17241 2405.17418 2405.17458'.split(),17):
    n=f'N{i:03}'
    rec=next(x for x in map(json.loads,(d.parent/'backfill'/('b009' if i<19 else 'b010')/'decisions.jsonl').read_text('utf8').splitlines()) if x['id']==k)
    src=(root/rec['source_path']).read_bytes()
    assert hashlib.sha256(src).hexdigest()==rec['source_sha256']
    lines=src.decode('utf-8-sig').splitlines()
    ev=[{a:b for a,b in e.items() if a!='source_path'} for e in rec['evidence']]
    def quote(line,part=None):
        q=part or lines[line-1].strip()
        assert q and q in lines[line-1]
        ev.append(dict(line_start=line,line_end=line,quote=q))
    b=bib[k]
    assert b['published'][:4]=='2024' and k+'v' in b['url']
    venue,year={17:('ICML 2025',2025),18:('AAAI 2025',2025),19:('IEEE Transactions on Power Systems 2024',2024),20:('SIAM Journal on Imaging Sciences 2025',2025)}.get(i,('arXiv',None))
    ref='https://proceedings.mlr.press/v267/huang25aa.html' if i==17 else 'https://doi.org/'+cross[n]['items'][0]['DOI'] if year else '未確認與預印本相符的正式出版紀錄。'
    r=dict(id='x'+k,paper_id=k,link='https://arxiv.org/abs/'+k,title=b['title'],year='2024',venue=venue,pub_year=year,grade='B',codebook_version='v6.0-draft5',read_fulltext=True,exclude='none',exclude_detail='',M1=['other model state'],M2=['loss term'],M3='model parameters',R1='read.10',R1b='none',R2='single instance',R3_form=['none'],R3_producer='none',R5='decision signal',pi1='becomes objective',pi2='fixed rule',pi3='L2',period='training step',U1='training',U2='gradient update',U3='N/A',U4='whole model',U5='N/A',U6_override='',U6_override_reason='',site='n/a',G1='general capability',modality='other',behavior=['none'],V1='none',V2='independent metric',V3='no',O1='N/A',F1='method',N='single',N_parent='',realization='n/a',static_equivalent='n/a',edit_read='n/a',gen_operator='n/a',remove_target='no',localize_only='no',boundary='',uncertain=[] if year else ['venue','pub_year'],evidence=ev,notes=f'依 2026-12-13 判決 {n}。arXiv v1 公開於 {b["published"][:10]}。{ref} ',**{a:rec[a] for a in ('source_version','source_url','source_sha256','research_purpose')})
    if i==17:
        quote(584);quote(606,'When the average bit-widths remains constant, random and head-tail mixed-precision allocation prove ineffective and even result in performance degradation, as shown in Fig. 5(a).')
        for z in [1659,1664]:quote(z)
        r.update(name='SliM-LLM 的群組位寬配置',M1=['weights','MLP / neuron activation'],M2=['model parameters'],R2='dataset-level',pi1='selection / ranking',pi3='L0',period='n/a',U1='post-hoc',U2='quantize',U4='subcomponent',U5='multiple locations',edit_read='shared',G1='efficiency',modality='text',V1='causal validation',grade='A')
        p='相同平均位寬下，哪些權重群組應保留較高精度？'
        e='Fig. 5(a) 在相同平均位寬比較 SBA、隨機與依位置配置。作者報告 SBA 改善量化後的表現。Table 14 的 LLaMA-2-70B 在 3-bit 下，GPTQ 與 SliM-LLM 的 PPL 分別為 3.85、3.67。'
        loc='Fig. 5(a)、Algorithm 2、Table 14'
        why='SBA 由群組平均顯著度排序。Fig. 5(a) 在相同平均位寬下以隨機配置替換，依 G12 記 causal validation。部署前決定共用配置。'
    elif i==18:
        for z in [442,443,586,587,589,590]:quote(z)
        r.update(name='DoCo 概念移除與保留梯度修正',M1=['other model state','gradients'],M2=['loss term','gradient / freeze mask'],R1='read.06',R1b='read.10',R3_form=['annotation / score'],R3_producer='human',U1='post-hoc',pi1='conditional routing',boundary='建構階段的重讀：post-hoc 作業內',period='iteration',edit_read='shared',G1='privacy / unlearning',modality='image / video generation',behavior=['privacy / memorization / unlearning'],V3='yes')
        p='擴散模型移除目標概念時，如何限制其他概念的品質損失？'
        e='Table 3 中，從只用 L2 到加入 CP，Snoopy 的 CA 由 60.25 降至 35.77，Mickey 的 FID 由 47.54 降至 33.21。'
        loc='Fig. 2、式 (8)–(10)、Table 3'
        why='PatchGAN 以條件概念標籤學習判別，梯度內積判斷衝突。兩個訊號共同改變去噪網路的更新。每輪重讀，Mickey 與 Spongebob 為非目標測試。'
    elif i==19:
        for z in [451,457,917,918]:quote(z)
        r.update(name='MAM 任務相依節點加權',M1=['attention'],M2=['forward activation'],M3='forward activations',pi1='continuous proportional',period='agent step',U1='inference',U2='scale / mask / reweight',U4='non-structural',site='attention',G1='controllability',behavior=['action attribute'],realization='run-time operator',static_equivalent='no',V1='correlational / qualitative')
        p='電網調度如何依當前任務區別各節點的影響？'
        e='118、300、9241 節點系統的 MAM 測試成功率分別為 96.61%、94.80%、42.86%。'
        loc='式 (14)–(15)、原文第 913–930 行'
        why='節點權重直接用於加權聚合。下一次決策讀取經前一步控制改變的模擬狀態。出版年依正式卷期 2024 年 3 月，DOI 字串中的 2023 不作卷期年。'
    elif i==20:
        quote(1494);quote(1496)
        r.update(name='空間可變 NeurTV',M1=['gradients'],R1='read.01',pi1='continuous proportional',modality='vision')
        p='如何讓正則化強度隨神經表示在不同空間位置的變化而調整？'
        e='Table 3 影像修補，取樣率 0.2 時，Plane 的 PSNR／SSIM 為 NeurTV 26.13／0.840、TCTV 25.65／0.818。'
        loc='Algorithm 3.1、Table 3、§4.4'
        why='以輸出對座標的局部導數逐位置打分，反覆更新正則化與網路參數。區別只更新尺度的點雲設定與同時更新方向的影像設定。'
        quote(1500)
    elif i==21:
        for z in [480,1517,1662]:quote(z)
        r.update(name='SC-VLA 慢系統的失敗診斷與提示修正',M1=['generated text / CoT'],M2=['input / context'],M3='generation state',R1='read.09',R5='failure detector',pi1='conditional routing',pi3='L1',period='once per input',U1='inference',U2='re-prompt',U4='non-structural',modality='vision-language',G1='controllability',behavior=['action attribute'],uncertain=['venue','pub_year','pi3','period'])
        p='快系統提出的姿態失敗後，如何依錯誤類型選擇修正訊息？'
        e='原文第 1514–1518 行的五項任務中，Fast 平均成功率為 0.63，Fast+Slow 為 0.91。'
        loc='Fig. 2、原文第 438–445、1514–1518 行'
        why='主文第 480 行設定 EMA α = 0.999，附錄式 (3) 另述動態調整。依裁定採主文固定值。此列只計慢系統提示修正，未證實同次修正後重新診斷，保守記 L1。'
    else:
        for z in [525,639,640]:quote(z)
        r.update(name='凍結 CINN 引導 SAC 策略更新',M2=['reward / preference signal','loss term'],pi3='L1',period='once per example',U6_override='RL / preference',U6_override_reason='式 (11) 形成內在獎勵，與式 (12) 的逆向損失共同引導 SAC。',G1='controllability',behavior=['action attribute'],uncertain=['venue','pub_year','pi3','period','R1'])
        p='如何把預先訓練的正向預測與逆向動作估計結合到策略學習？'
        e='§5.7 報告 RL+CINN 在 DMMS.R 模擬中有較高的累積獎勵及較穩定的控制。此為作者的模擬結果。'
        loc='式 (11)–(12)、§5.7，第 1629–1636 行'
        why='兩個差異量同時進入控制目標。式 (12) 以次一步狀態為輸入，但未確認實驗取值時機或寫入後重讀，保守按單次轉移記 L1。'
    r['research_purpose']=rec['research_purpose'].split('。')[0]+'。'
    r.update(P1=p,P2=rec['component'],P3=e,E=e,E_locator=loc,detail={'R1':why,'pi3':why,'M2':rec['component'],'V1':loc})
    if i in (19,22):r['modality_detail']='電網節點量測' if i==19 else '模擬器中的生理狀態時間序列'
    r['notes']+=why
    dd=derive.derive(r)
    if dd['warn']:r['O1']='no'
    dd=derive.derive(r)
    r['B06_status']=dd['B06_status']
    r['derived']=dd
    print(n,dd['mech'],dd['B06_status'],dd['problems'],derive.validate(r)+derive.strict_checks(r,dd))
    out.append(r)
for n,k,batch in [('N034','2411.00664','b023'),('N089','2507.22075','b057')]:
    rec=next(x for x in map(json.loads,(d.parent/'backfill'/batch/'decisions.jsonl').read_text('utf8').splitlines()) if x['id']==k)
    src=(root/rec['source_path']).read_bytes()
    assert hashlib.sha256(src).hexdigest()==rec['source_sha256']
    lines=src.decode('utf-8-sig').splitlines()
    b=bib[k]
    assert k+'v2' in b['url'] and k+'v2' in lines[100 if n=='N034' else 85]
    ev=[{a:b for a,b in e.items() if a not in ('source_path','source_url')} for e in rec['evidence']]
    ref=cross[n]['items'][0]
    assert b['title']==ref['title'][0]
    assert all(u.endswith(v) for u,v in zip(b['authors'],ref['authors'],strict=True))
    year=ref['published']['date-parts'][0][0]
    for z in ([940,1043,1047,1048] if n=='N034' else [541,706,707,714]):quote(z)
    for z in range(3 if n=='N034' else 2):
        r=dict(id='x'+k+(f'-s{z+1}' if z else ''),paper_id=k,link='https://arxiv.org/abs/'+k,title=b['title'],year=b['published'][:4],venue=ref['container-title'][0]+' '+str(year),pub_year=year,grade='B',codebook_version='v6.0-draft5',read_fulltext=True,exclude='none',exclude_detail='',M1=['attention'],M2=['attention'],M3='forward activations',R1='read.10',R1b='none',R2='single instance',R3_form=['none'],R3_producer='none',R5='decision signal',pi1='selection / ranking',pi2='fixed rule',pi3='L1',period='once per input',U1='inference',U2='scale / mask / reweight',U3='N/A',U4='non-structural',U5='N/A',U6_override='',U6_override_reason='',site='attention',G1='efficiency',modality='audio / speech',behavior=['none'],V1='correlational / qualitative',V2='independent metric',V3='yes',O1='N/A',F1='method',N='parallel',N_parent='x'+k if z else '',realization='run-time operator',static_equivalent='no',edit_read='n/a',gen_operator='n/a',remove_target='no',localize_only='no',boundary='',uncertain=[],evidence=ev,notes=f'依 2026-12-13 判決 {n}。v1 公開於 {b["published"][:10]}，正文及引文雜湊對應 v2（{b["updated"][:10]}）。正式出版記錄 https://doi.org/'+ref['DOI']+'。',source_version=k+'v2',source_url='https://arxiv.org/abs/'+k+'v2',source_sha256=rec['source_sha256'],research_purpose=rec['research_purpose'])
        if n=='N034':
            p='如何在大型詞條目錄中提供語境資訊，減少語音辨識的實體錯誤？'
            q=['FSQ 近似逐訊框內積，TopK 遮去未選詞條，選出的詞條進入完整交叉注意力。','逐訊框 TopK 命中的詞條只進入 OpenLLaMA v2 的提示，經延遲融合影響解碼。','同一檢索結果同時供完整交叉注意力與 LLM 提示，合併評估。'][z]
            r['name']=['FSQ 檢索與完整交叉注意力','FSQ 檢索與 LLM 提示','FSQ 交叉注意力及 LLM 提示併用'][z]
            if z==1:r.update(M2=['input / context'],M3='generation state',U2='re-prompt',site='n/a',realization='n/a',static_equivalent='n/a',G1='general capability')
            if z==2:r.update(M2=['attention','input / context'],G1='general capability')
            e=rec['gap'].splitlines()[1+z].split('：',1)[1]
            loc='§V.B，Tables II–IV' if not z else '§V.B，Table V'
            why='逐訊框計分，各訊框未證實重新讀取先前寫入的結果。另量其他類別 NEER。Fig. 5 計時只涵蓋查詢與鍵的計分，無法推及完整 ASR 延遲。'
        else:
            r.update(M1=['other model state'],R3_form=['contrastive samples'],R3_producer='model',U1='training',M3='model parameters',pi3='L2',period='iteration',site='n/a',modality='vision-language',G1='shortcut / OOD',behavior=['OOD / distribution shift'],V3='no',realization='n/a',static_equivalent='n/a')
            r['notes']+='v1 題名及 v2 正文使用 Prototype-Guided Pseudo-Labeling 與 ALPHA。v2 書目及期刊登錄為 RCPN，採 2026 線上出版年，卷期為 2027。'
            p='CLIP 適應新資料時，如何避免直接用錯誤偽標籤進行訓練？'
            if not z:
                r.update(name='ALPHA 的 PICS 篩選',R1='read.04',M2=['training data'],M3='training dataset',pi1='threshold gate',U2='select / filter data')
                q='PICS 比較同類原型與異類樣本的相似度，保留類內分數較高的樣本。記憶庫更新後重算原型。'
                e='Table 2 六資料集平均準確率，ALPHA-B 為 73.19%，ALPHA-CS 移除 NALR 時為 77.11%。'
            else:
                r.update(name='ALPHA 的 NALR 近鄰修正',M2=['loss term'],period='training step',pi1='continuous proportional',U2='gradient update',U4='subcomponent',U5='multiple locations',R3_form=['target examples'])
                q='以近鄰與圖文相似度修正標籤、調整損失權重，更新記憶庫，再重算原型。主要設定只微調 layer normalization 參數。'
                e='Table 2 六資料集平均準確率，ALPHA-CS 從移除 NALR 的 77.11% 到完整版的 78.41%。'
            loc='原文第 292、357、434–484 行與 Table 2'
            why='原文第 481–484 行記載更新記憶庫後重新使用精修的偽標籤。第 541 行指定 layer normalization 參數，U4 按可更新範圍記錄。'
        r.update(P1=p,P2=q,P3=e,E=e,E_locator=loc,detail={'R1':q,'M2':q,'pi3':why,'U4':why,'V1':loc})
        r['notes']+=why
        if derive.derive(r)['warn']:r['O1']='no'
        dd=derive.derive(r)
        r['B06_status']=dd['B06_status']
        r['derived']=dd
        print(n,r['id'],dd['mech'],dd['problems'],derive.validate(r)+derive.strict_checks(r,dd))
        out.append(r)
(d/'n_parent_rows.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')




