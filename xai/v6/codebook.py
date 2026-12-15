"""Codebook v6 (single source of truth for codes). Mirrors handoff/design_v6_2026-11-23.md (v6.0-draft5).
Every enumerated value used by derive.py, the validator, the page and the exports comes from here.
draft5: adopted rules of handoff/checks/r23_code/rule_gaps_merged.json (51 gaps; 10 decided by the user 2026-11-23);
user decisions of 2026-11-23, fourth batch (D1–D7) and fifth batch (P1–P5: READ read.04 / read.05 / read.10 per P5,
CONSTRUCTION_REREAD_* per P4)."""

VERSION = 'v6.0-draft5'

MECH = {   # descriptions follow design 2.1 (draft5)
    'mech.01': ('data-selection', '讀數決定訓練資料、rollout 或訓練環境：挑選、過濾、整筆樣本的納入或排除、取樣比例、補充或合成（含改寫、重標既有樣本）、修補環境（含任務設定、skill 與工具說明）；不論訓練前或訓練中'),
    'mech.02': ('train-objective', '訓練期，讀數本身或由讀數決定的方向、子空間、權重、遮罩出現在被最佳化的 loss 或 reward 式子中（含每筆樣本、token 或 advantage 的權重，以及作為 loss 或 reward 計算位置的層或元件）'),
    'mech.03': ('train-constraint', '訓練期，讀數只決定參數怎麼被更新，不出現在 loss 或 reward 式子中：遮罩、凍結、可訓練的子集、訓練前向中的固定投影或加向量、初始化、參數或 optimizer 重設、在讀數界定的範圍內訓練外掛模組'),
    'mech.04': ('posthoc-edit', '部署前一次把改動存進參數或結構，之後推論不再依讀數：為一個編輯請求（含一個待遺忘集合，即使同時以 retain set 或一般資料正則化）或一次壓縮作業所做的閉式編輯、梯度編輯（一步或多步，B15）、剪枝、量化、合併、權重正交化；與輸入無關、推論前就固定的權重改動（B11）'),
    'mech.05': ('infer-internal', '推論時在前向計算中改激活（含逐輸入的 gate、路由分數、混合權重與既有位置上的連續輸入向量）、注意力（含不寫回 cache 的 K／V 改動）、概念值、執行期的權重張量或結構，或掛上或選用外掛模組'),
    'mech.06': ('infer-output', '推論時改輸出：解碼分布重加權、在候選間選擇、提早結束、拒答或放棄、切換到另一個輸出頭或生成者；擴散模型改每個去噪步的 noise prediction、guidance 或去噪步之間的 latent'),
    'mech.07': ('infer-input', '推論時改輸入或 context：觸發檢索、重新提示、標記 context、挑選 in-context 範例、最佳化 prompt、進入語言模型前丟 token、重採樣影像輸入、生成中預填文字；插入新 token（含 soft token）或改離散輸入'),
    'mech.08': ('infer-kv', '推論時只改存回 KV cache、影響之後各步讀取的內容：保留或驅逐、預算分配、改精度、合併、重算並覆寫、對存入的 key 或 value 縮放'),
}

READ = {
    'read.01': ('gradient / perturbation attribution', '對輸入或內部狀態的梯度、Integrated Gradients、以梯度學出的元件 mask 或重要度，或對輸入元素（含在主語言模型第一層之前去掉一個模態，模態本身算一個輸入元素；須對個別輸入元素給分，比較整段輸入的兩種條件（例如含概念 prompt 對空 prompt）不屬本類；第八批決定 T29；Q12）遮蔽或擾動後的輸出或內部狀態變化'),
    'read.02': ('decomposition attribution', 'LRP、contextual decomposition 等逐層分配；direct logit attribution（逐元件對 logit 的線性貢獻）'),
    'read.03': ('training-data attribution', '以訓練樣本為對象的歸因或表示：influence function、TracIn、datamodels／subset surrogate、逐樣本參數梯度（含低秩投影）'),
    'read.04': ('contrastive direction', '限有標籤群組（兩組或以上；群組由標籤界定即可，不論標籤來源，含模型產生的 pseudo-label）之間的對比，沒有擬合分類參數：兩組激活或權重向量（含 unembedding 列、兩組 token 的 embedding）的平均差；在對比資料上算出的 PCA、SVD、LDA 方向（含多類 LDA；LDA 只取方向寫入，當分類器用屬 read.05）；同一輸入在兩種輸入條件（不含內部介入）下的逐樣本激活差（當方向或取其大小）；以有標籤類別平均為中心的最近中心距離（兩類或以上，不論類別數；最近中心的決策至少要有兩個中心）；對兩個以上有標籤群組的中心只算相似度或距離、沒有最近中心決策；在各有標籤群組內做無監督分群（K-means 等）再取最近中心（決策是有標籤群組之間的對比，分群只提供每類多個原型）；只用標籤對比、沒有擬合分類參數的逐維或逐 neuron 鑑別統計（AUC、t 值、平均差排序）及依此選出的單元；單一學得方向接單調函數、以對比 loss 訓練的 encoder；同一輸入在兩個 checkpoint 上的配對激活差（checkpoint 身分視為界定群組的標籤，第八批決定 S12）；兩個有標籤群組整個激活分布的距離或 transport 另以數值直接決定寫入者（只作為擬合寫入映射或 erasure objective 的 loss、擬合結果之外沒有獨立讀數者記 exclude = criterion-4；第八批決定 T32、S07；Q03）。中心的相似度或距離依每一次距離的操作對象判定（第八批決定 S15）；各有標籤組內分別取 Top-K 或門檻集合、再以集合差、聯集或成員關係跨組組合時，跨組集合運算只是選擇規則，不另記本類（第八批決定 S13）。只在單一組資料上的統計（含只用單一有標籤群組中心的相似度或距離）屬 read.10（使用者 2026-11-23 第五批決定 P5）'),
    'read.05': ('trained probe', '在激活上以標籤擬合分類或回歸參數的線性方法，以及以標籤擬合的高斯判別 posterior（每個有標籤群組各擬合一個高斯，當分類器用；不論 covariance 是否共用，不共用時是二次判別，也歸本類；第五批決定 P5 (2)）：logistic／線性分類器或回歸、decision stump 的門檻、閉式 ridge、當分類器用的 LDA（bias 與門檻驅動決定，不論類別數）、當分類器用的以標籤擬合的高斯模型 posterior（無標籤擬合的 GMM 的 component posterior 屬 read.10）；以讀數目標的標籤監督、學得參數只有一個線性映射後接固定函數（sigmoid、softmax、atan2、norm）的打分元件（gate、verifier、打分頭；含單一學得方向接單調函數、以標籤訓練的 encoder）'),
    'read.06': ('nonlinear probe', '以讀數目標的標籤監督、含學得隱藏層或 attention pooling 的分類器或回歸；在學得線性頭之前先對原激活施作固定非線性核特徵映射、以該分數或對原激活的導數決定介入的 probe（如 GeoSteer 的 Polynomial Count Sketch）；kNN 等非參數分類器'),
    'read.07': ('sparse dictionary', 'SAE、transcoder、crosscoder 的特徵；其他有稀疏瓶頸的 latent（TopK LoRA adapter）'),
    'read.08': ('causal localization', '為量測內部元件對特定行為的因果貢獻而做的 activation patching、ablation、causal tracing、path patching（依讀數定義的量，即使以 activation×weight 閉式計算，限算式與介入定義恆等；不恆等的近似依實際計算分類：梯度類 → read.01，非梯度的上界代理、權重統計等 → read.10，第八批決定 T07）；差值無法單獨歸因於內部介入時不屬本類，依可確定的其他成分分類（輸入擾動 → read.01，仍須對個別輸入元素給分；SAE 特徵 → read.07 等），沒有可確定的合格成分時 exclude = criterion-1（第八批決定 T35、T29）；介入前後的差只用作 loss 約束、語意保留或未指定行為的局部 proxy 時屬 read.10（第八批決定 T36）；以任務輸出指標掃描方法本身的層、方向或強度不算，試做的介入另外為量測元件效應而設、和正式寫入不同時屬本類（第八批決定 T22）'),
    'read.09': ('logit lens–style', '把中間表示解碼到詞表或文字（logit lens、tuned lens、Patchscopes、SelfIE）；層間分布的差異、對比、距離'),
    'read.10': ('internal statistics', '不依 read.04–read.07 所得方向、probe 或特徵的內部統計（只以重建誤差學得的單一方向，以及與端到端學出之向量的相似度，都歸本類；端到端學出的向量本身不是讀數）：注意力分數、激活大小或頻率、activation×weight、相似度與距離（對 read.04–read.07 方向、probe 或特徵的投影或相似度依該類別）、非輸出不確定度的 entropy；只讀元件當下的激活值，或另一模型、另一次前向的原始激活本身（拿來覆寫或內插）；單一組資料上的 PCA、SVD、covariance、零空間、spectral signature、conceptor、平均激活；單一學得方向接單調函數、只以重建誤差訓練（沒有標籤、沒有正負對比）的 encoder（等同單一組資料上的主成分）；GMM、MFA、k-means（在各有標籤群組內分群再取最近中心屬 read.04；以標籤擬合（每個有標籤群組各擬合一個高斯）的高斯模型 posterior 當分類器屬 read.05；無標籤擬合的 GMM 的 component posterior（含用來分配或 gate）仍屬本類）；與無標籤聚類中心或儲存原型的距離、相似度（原型由配對差向量只經平均或無標籤分群得來者屬 read.04；再經學得映射才拿來比較者仍屬本類，R1b 記 read.04；第八批決定 T31），以及只用單一有標籤群組中心的相似度或距離（以有標籤類別平均為中心的最近中心距離（兩類或以上，不論類別數）、對兩個以上有標籤群組中心的相似度或距離屬 read.04；第五批決定 P5）；與端到端學出、不屬 read.04–read.07 的向量的相似度（R1_detail 記向量來源）'),
    'read.11': ('internal uncertainty', '不依學得方向、由中間層狀態或注意力算出的輸出不確定度或信心（含 logit lens 分布上逐單位的 entropy、margin；由中介量（中介概念預測、router 指派分布、attention 轉折位置）算出、代表這次輸出信心的 proxy，第八批決定 T34）；由模型結構本身提供的概念（concept bottleneck，read.13）的機率或 evidence 算出的 entropy 或 uncertainty 屬 read.13，R1b 記 read.11（第八批決定 T33）；只用最後輸出分布 → exclude = criterion-1'),
    'read.12': ('model-as-judge', '另一個模型或人讀思維鏈或模型的內部輸出並給判斷（另一個模型只把文字轉成解析結果或向量表示、判斷由固定相似度門檻或確定性規則完成者不屬本類；第八批決定 S14）'),
    'read.13': ('architecture-built-in', '模型結構本身提供的概念或原型'),
}

M1 = ['input embedding', 'residual stream', 'attention', 'MLP / neuron activation', 'weights', 'gradients',
      'logits / output distribution', 'generated text / CoT', 'other model state']
M2 = ['training data', 'loss term', 'reward / preference signal', 'gradient / freeze mask', 'training-time activation operator',
      'initialization', 'parameter / optimizer reset', 'add-on module', 'model parameters', 'topology', 'forward activation',
      'attention', 'concept values', 'KV cache', 'input / context', 'decoding distribution', 'output selection', 'output head']
M3 = ['forward activations', 'generation state', 'model parameters', 'add-on memory', 'training dataset', 'human-in-the-loop system']
R2 = ['single instance', 'cross-model contrast', 'dataset-level', 'mixed']     # 6 節 R2: take the first that holds, in this order
R3_FORM = ['annotation / score', 'contrastive samples', 'rule / knowledge', 'target examples', 'none']
R3_PRODUCER = ['human', 'model', 'human + model', 'none']
R5 = ['decision signal', 'safety monitor', 'failure detector']
PI1 = ['threshold gate', 'conditional routing', 'becomes objective', 'selection / ranking', 'closed-form solve',
       'iterative search / optimization', 'continuous proportional', 'fixed operator', 'constant']
PI2 = ['human (real)', 'human (simulated)', 'learned controller', 'other model', 'fixed rule']
PI3 = ['L0', 'L1', 'L2']
PERIOD_L2 = ['agent step', 'human round', 'retrieval round', 'context round', 'reasoning step', 'chunk', 'token', 'denoising step', 'layer',
             'iteration', 'training step', 'every k steps', 'edit round', 'round']     # draft5: context round after retrieval round (4.4)
PERIOD_L1 = ['once per input', 'once per example', 'once per batch', 'once per edit request', 'once per data item', 'once per case']
PERIOD = PERIOD_L2 + PERIOD_L1 + ['n/a']
U1 = ['pre-training-data', 'training', 'post-hoc', 'inference']
U2_MECH05 = ['hidden-state optimization', 'projection removal', 'ablate', 'delete / prune', 'clamp / overwrite', 'rotation',
             'affine map / adapter / flow', 'scale / mask / reweight', 'add / subtract vector']
U2_REST = ['gradient update', 'closed-form weight edit', 'merge weights', 'quantize', 'KV select / evict', 'KV budget', 'KV quantize',
           'KV merge', 'KV recompute and overwrite', 'select / filter data', 'set sampling weights', 'augment data', 'patch environment', 'trigger retrieval',
           're-prompt', 'mark context', 'select in-context examples', 'optimize prompt', 'drop input tokens', 'resample visual input', 'select visual region', 'abstain / refuse / defer',
           'stop / exit', 'select candidate', 'reweight decoding', 'continuous output correction', 'other']
U2 = U2_MECH05 + U2_REST          # priority order (6 節 U2)
U3 = ['suppress', 'amplify', 'bidirectional', 'N/A']
U4 = ['whole model', 'layer', 'residual stream', 'attention sublayer', 'MLP sublayer', 'subcomponent', 'individual weight / feature', 'non-structural']
U5 = ['single location', 'multiple locations', 'all', 'N/A']
U6 = ['none', 'indirect via data', 'structural constraint', 'direct differentiable', 'RL / preference']
SITE = ['residual stream', 'attention', 'MLP / neuron', 'dictionary latent', 'embedding / token', 'runtime weights / experts', 'concept layer', 'n/a']
G1 = ['safety', 'privacy / unlearning', 'fairness', 'factual knowledge', 'shortcut / OOD', 'efficiency', 'controllability', 'general capability']
MODALITY = ['text', 'vision', 'vision-language', 'image / video generation', 'audio / speech', 'other']
BEHAVIOR = ['hallucination', 'factual knowledge', 'truthfulness / honesty', 'sycophancy', 'harmful content / jailbreak', 'toxicity',
            'over-refusal', 'bias / fairness', 'privacy / memorization / unlearning', 'reward hacking / specification gaming',
            'shortcut / spurious correlation', 'OOD / distribution shift', 'reasoning length / overthinking', 'style / sentiment / persona',
            'language control', 'instruction following', 'action attribute',
            'repetition / degeneration', 'calibration / confidence', 'content / topic control', 'other',   # draft5 (user 2026-11-23); other ⇒ behavior_detail
            'none']
V1 = ['causal validation', 'correlational / qualitative', 'cites prior work', 'architecture guarantee', 'none']
V2 = ['same signal only', 'independent metric', 'both', 'qualitative only']
V3 = ['yes', 'no']
O1 = ['yes', 'no', 'N/A']
F1 = ['method', 'analysis', 'evaluation']
N = ['single', 'outer', 'inner', 'parallel', 'variant']
REALIZATION = ['run-time operator', 'folded into weights', 'n/a']
YESNO_NA = ['yes', 'no', 'n/a']
EDIT_READ = ['per-unit', 'shared', 'n/a']
GEN_OPERATOR = U2_MECH05 + ['n/a']      # the first nine mech.05 U2 values (no quantize)
YESNO = ['yes', 'no']
GRADE = ['A', 'B', 'C']
# draft5 (gap exclusion-coding-criterion1): administrative code for "not included under §1 criterion n"; reason in exclude_detail.
EXCLUDE = ['none', 'criterion-1', 'criterion-2', 'criterion-3', 'criterion-4', 'criterion-5', 'criterion-6']

# coded fields: name -> (allowed values, multi?)
ENUMS = {
    'M1': (M1, True), 'M2': (M2, True), 'M3': (M3, False), 'R1': (list(READ), False), 'R1b': (list(READ) + ['none'], False),
    'R2': (R2, False), 'R3_form': (R3_FORM, True), 'R3_producer': (R3_PRODUCER, False), 'R5': (R5, False),
    'pi1': (PI1, False), 'pi2': (PI2, False), 'pi3': (PI3, False), 'period': (PERIOD, False),
    'U1': (U1, False), 'U2': (U2, False), 'U3': (U3, False), 'U4': (U4, False), 'U5': (U5, False),
    'U6_override': ([v for v in U6 if v != 'none'] + ['none_override', ''], False), 'site': (SITE, False), 'G1': (G1, False), 'modality': (MODALITY, False),
    'behavior': (BEHAVIOR, True), 'V1': (V1, False), 'V2': (V2, False), 'V3': (V3, False), 'O1': (O1, False), 'F1': (F1, False),
    'N': (N, False), 'realization': (REALIZATION, False), 'static_equivalent': (YESNO_NA, False), 'edit_read': (EDIT_READ, False),
    'gen_operator': (GEN_OPERATOR, False), 'remove_target': (YESNO, False), 'localize_only': (YESNO, False), 'grade': (GRADE, False),
}
# Administrative coded fields added in draft5. Kept out of ENUMS so that callers which require every ENUMS key to have a
# §6 label (integrate_v6.FIELD_KEYS) keep working; derive.validate() checks ALL_ENUMS.
ADMIN_ENUMS = {'exclude': (EXCLUDE, False)}
ALL_ENUMS = {**ENUMS, **ADMIN_ENUMS}
# Non-enumerated code fields (free text or ids): N_parent = original id on split rows from the second row on (1 節, 6 節 N_parent).
TEXT_CODE_FIELDS = ['N_parent', 'U6_override_reason', 'boundary', 'exclude_detail']
# List code field (6 節 uncertain, 9 節代碼欄): field codes whose value could not be determined from the source.
LIST_CODE_FIELDS = {'uncertain': '欄位代號的 list'}
# Field codes an `uncertain` entry may name: every coded field plus grouped or free-text fields annotators refer to.
UNCERTAIN_OK = set(ALL_ENUMS) | set(TEXT_CODE_FIELDS) | {'R3', 'U6', 'E', 'P1', 'P2', 'P3', 'year', 'pub_year', 'venue', 'title'}
# boundary marker for an L2 that comes from a construction-stage reread (design 4.2 STEP 2「建構階段的重讀」, 4.5, 6 節 boundary;
# user 2026-11-23 fifth batch P4): the annotator writes 「建構階段的重讀：<kind>」 in boundary, kind copied from the list below;
# derive.functional_pi3 keeps such an L2 when counting by function.
CONSTRUCTION_REREAD_MARK = '建構階段的重讀'
CONSTRUCTION_REREAD_KINDS = ['post-hoc 作業內', '沿用方法的逐層程序', '推論期校準逐層重估', '推論期校準依序建構']
CONSTRUCTION_REREAD_U1 = {'post-hoc 作業內': 'post-hoc', '沿用方法的逐層程序': 'post-hoc', '推論期校準逐層重估': 'inference', '推論期校準依序建構': 'inference'}

VIEWS = {
    'view.01': 'explanation-guided training', 'view.02': 'interactive / human-in-the-loop', 'view.03': 'concept / feature / circuit removal',
    'view.04': 'compression & efficiency', 'view.05': 'data curation', 'view.06': 'locate-then-edit / localized update',
    'view.07': 'representation steering & decoding intervention', 'view.08': 'safety-monitor feedback', 'view.09': 'adaptive retrieval & re-prompting',
}

# 2.2 table for non-training stages (training is decided by U6, 2.3 step 3)
CELL = {
    'pre-training-data': {'training data': 'mech.01'},
    'post-hoc': {'loss term': 'mech.04', 'reward / preference signal': 'mech.04', 'gradient / freeze mask': 'mech.04',
                 'add-on module': 'mech.04', 'model parameters': 'mech.04', 'topology': 'mech.04'},
    'inference': {'add-on module': 'mech.05', 'model parameters': 'mech.05', 'topology': 'mech.05', 'forward activation': 'mech.05',
                  'attention': 'mech.05', 'concept values': 'mech.05', 'KV cache': 'mech.08', 'input / context': 'mech.07',
                  'decoding distribution': 'mech.06', 'output selection': 'mech.06', 'output head': 'mech.06'},
}
# training column: M2 values allowed at U1 = training (others are '—')
TRAINING_OK = {'training data', 'loss term', 'reward / preference signal', 'gradient / freeze mask', 'training-time activation operator',
               'initialization', 'parameter / optimizer reset', 'add-on module', 'model parameters', 'topology', 'input / context'}
INFER_PRIORITY = ['mech.05', 'mech.08', 'mech.06', 'mech.07']
STATE_DEP_U2 = {'hidden-state optimization', 'projection removal', 'ablate', 'delete / prune', 'clamp / overwrite', 'rotation',
                'affine map / adapter / flow', 'scale / mask / reweight', 'KV select / evict', 'KV budget', 'KV quantize', 'KV merge', 'KV recompute and overwrite', 'quantize'}

SECOND = {
    'mech.01': [('select / filter data', '挑選／過濾'), ('set sampling weights', '取樣比例'), ('augment data', '補充或合成'), ('patch environment', '修補環境')],
    'mech.04': [('closed-form weight edit', '閉式編輯'), ('gradient update', '梯度編輯'), ('delete / prune', '剪枝'), ('quantize', '量化'), ('merge weights', '合併')],   # 2.5 labels
    'mech.05': [(v, v) for v in U2_MECH05] + [('quantize', 'quantize（激活量化）')],
    'mech.06': [('abstain / refuse / defer', '拒答／放棄／轉交'), ('stop / exit', '提早結束'), ('select candidate', '候選選擇'),
                ('reweight decoding', '分布重加權'), ('continuous output correction', '連續輸出修正')],
    'mech.07': [('trigger retrieval', '觸發檢索'), ('re-prompt', '重新提示或預填'), ('mark context', '標記 context'), ('select in-context examples', '挑選 in-context 範例'),
                ('optimize prompt', 'prompt 最佳化'), ('drop input tokens', '輸入前丟 token'), ('resample visual input', '重採樣影像輸入'),
                ('select visual region', '選取影像區域')],
    'mech.08': [('scale / mask / reweight', '縮放'), ('KV select / evict', '選擇／驅逐'), ('KV budget', '預算分配'), ('KV quantize', '量化／精度'),
                ('KV merge', '合併'), ('KV recompute and overwrite', '重算並覆寫 KV')],     # draft5 (gap M2-KV-attention-gate): scaling keys or values stored in the cache; order = 6 節 U2 global order
}
MECH06_U2 = {code for code, _ in SECOND['mech.06']}

# 4.1 unit table: L1 period and L2 main time axes by M3 (U1 decides the model-parameters / add-on-memory row; the
# human-in-the-loop row adds the time axes of the row its U1 maps to). draft5: context round (period-axes);
# post-hoc adds layer and iteration (posthoc-in-operation-reread, user 2026-11-23).
_AX_FWD = ['agent step', 'retrieval round', 'context round', 'reasoning step', 'chunk', 'token', 'denoising step', 'layer', 'iteration']
_AX_TRAIN = ['training step', 'every k steps', 'round']
_AX_POST = ['edit round', 'round', 'layer', 'iteration']
_AX_DATA = ['round', 'training step', 'every k steps', 'iteration']   # 第八批決定 T26；Q15: training dataset row adds iteration (4.4 definition)
UNIT_ROWS = {   # key -> (L1 periods, L2 time axes)
    'forward': (['once per input'], _AX_FWD),
    'train': (['once per example', 'once per batch'], _AX_TRAIN),
    'post': (['once per edit request'], _AX_POST),
    'data': (['once per data item'], _AX_DATA),
    'memory_inf': (['once per input'], ['retrieval round']),   # add-on memory, U1 = inference（§1 工具建構不計入，Q01 補充；第九批決定 R71；X11、X12）
}
U1_ROW = {'inference': 'forward', 'training': 'train', 'post-hoc': 'post', 'pre-training-data': 'data'}
SECOND_03 = [('gradient / freeze mask', '參數遮罩／凍結／子集'), ('training-time activation operator', '訓練中的激活算子'), ('initialization', '初始化'),
             ('parameter / optimizer reset', '重設'), ('add-on module', '受限訓練的外掛模組'), ('model parameters', '參數子集或結構限制'), ('topology', '參數子集或結構限制')]

D3_READ = {'generated text / CoT': 0, 'logits / output distribution': 1, 'input embedding': 1, 'residual stream': 1, 'attention': 1,
           'MLP / neuron activation': 1, 'weights': 1, 'other model state': 1, 'gradients': 2}
D3_READ_NAMES = ['black-box', 'white-box', 'white-box + gradient']
D3_WRITE = {'input / context': 0, 'decoding distribution': 1, 'output selection': 1, 'forward activation': 2, 'attention': 2, 'concept values': 2,
            'KV cache': 2, 'add-on module': 3, 'output head': 3}
D3_WRITE_NAMES = ['input', 'decoding', 'forward state', 'add-on mount', 'weights and training control']
PERMANENT = {'training data', 'input / context', 'loss term', 'reward / preference signal', 'gradient / freeze mask', 'training-time activation operator',
             'initialization', 'parameter / optimizer reset', 'model parameters', 'topology'}
