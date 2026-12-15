import json,re,os
# 2026-11-22 (round 19): paths relative to this script; reads index.v3.html directly (same as cp index.v3.html index.html) and writes LF line endings
B=os.path.dirname(os.path.abspath(__file__))
p=os.path.join(B,'index.html'); s=open(os.path.join(B,'index.v3.html'),encoding='utf-8').read()
def rep(old,new,count=1):
    global s
    assert s.count(old)>=1, old[:80]
    s=s.replace(old,new,count)

# 1. renumber later sections (do before inserting the new 05)
rep('<h2 id="s-bib"><span class="n">08</span>','<h2 id="s-bib"><span class="n">09</span>')
rep('<div class="card"><ol id="biblio"','<p class="muted">第 05 節「初判、尚未讀原文」清單的論文只列在該節，不重複列在這裡。</p>\n  <div class="card"><ol id="biblio"')
rep('<h2 id="s-surveys"><span class="n">07</span>','<h2 id="s-surveys"><span class="n">08</span>')
rep('<h2 id="s-attr"><span class="n">06</span>','<h2 id="s-attr"><span class="n">07</span>')
rep('<h2 id="s-adj"><span class="n">05</span>','<h2 id="s-adj"><span class="n">06</span>')

# 2. insert section 05 after the matrix section
sec=open(os.path.join(B,'papers_section.html'),encoding='utf-8').read()
anchor='<ul id="matrix-notes" style="margin:0;padding-left:1.2em;display:grid;gap:4px"></ul>\n  </div>\n</section>\n'
rep(anchor, anchor+'\n'+sec)

# 3. cross-references to field numbers
rep('閉合度（屬性框架 #5）：無回饋、L0、L1、L2。見下一節','閉合度（屬性框架 π3 closure）：L0、L1、L2（沒有回饋的研究不收錄）。見下一節')
rep('優化適應壓力（屬性框架 #6）','optimization pressure（屬性框架 U6）')
rep('（屬性框架 #6 的「直接可微」「強化／偏好」）','（屬性框架 U6 的 direct differentiable、RL / preference）')
rep('<p>#5 讀出時機與閉合度、#6 優化適應壓力。這只代表','<p>π3 closure、U6 optimization pressure，以及 R2 aggregation。這只代表')
rep('<p>只用外部提供的標籤、人寫的資料，或模型的任務輸出分數來改模型的，不算；這些列在「相鄰但不收錄」。</p>',
    '<p>只用外部提供的標籤、人寫的資料，或模型的任務輸出分數來改模型的，不算；這些列在「相鄰但不收錄」。只為了驗證因果而做的介入（ablation、patching 後只量測、不拿來改進模型）屬於 pure diagnosis，也不收錄。</p><p>回饋可以落在模型內部（激活、權重、KV cache、訓練資料與目標），也可以只落在輸入端（改寫 prompt、補檢索、標記證據）或輸出端（解碼重加權、在候選間選擇、拒答或提早結束）。後兩者沒有改變模型本身的計算，但讀數決定了模型這次產生什麼，所以收錄，並在第 05 節的 U7 locus 標出、可單獨篩除；只偵測、不改變產生內容的不收。年份範圍是正式發表或首次公開任一落在 2024–2026。</p>')
smap={'"#12 存取需求（已併入衍生欄 D3）"':'"D3 minimum access"','"#11(a) 忠實度"':'"V1 readout faithfulness"','"#4 控制器（互動方式）、#11"':'"π2 agent（互動方式）、V1–V3"',
 '"#2 讀出機制"':'"R1 readout mechanism"','"#1 讀取對象、#9 結構位置"':'"M1 read surface、U4 granularity"','"#11 驗證嚴謹度"':'"V1–V3 validation"',
 '"#8 介入對象、#10 介入目標"':'"M2 write surface、G1 goal"','"#8 介入對象、#3 目標規格"':'"M2 write surface、R3 target specification"','"#4 控制器、#8 介入對象"':'"π2 agent、M2 write surface"',
 '"#4 控制器、#10 介入目標"':'"π2 agent、G1 goal"','"D2 持續性、#8"':'"D2 persistence、M2"','"D2 持續性、#9 結構位置"':'"D2 persistence、U4 granularity"',
 '"#2、#9、#10"':'"R1、U4、G1"','"#10、#9、#2、#8"':'"G1、U4、R1、U2"'}
for a,b in smap.items():
    if a=='"#2 讀出機制"': s=s.replace(a,b)
    else: rep(a,b)

# 4. attribute section intro + table + pilot text
rep(re.search(r'<p>用來標註 3B 的每一篇論文。.*?</p>',s).group(0),
 '<p>用來標註 3B 的每一篇論文，第 05 節的逐篇標註就是用這一版。標註單位是「一個回饋迴圈」，一篇論文有多個獨立機制就拆成多列。版本沿革：第一版與 Gemini 討論三輪定出；第二版是 30 篇試標兩輪後修訂（下方「試標結果」用的是第二版的 #1–#11 編號）；第三版改成依迴圈元件 M、R、π、U 組織欄位，並加上實驗與問題欄（E、P）；第四版依 Gemini 對第三版的挑錯、再逐條查證原文後修訂（π1 與 π2 分開、M3 改為 controlled state、加入 nested loop、固定算子與 continuous proportional 的判準）；2026-11-22 依四輪逐篇核實的經驗再補 F1 framing 與 O1 obfuscation check 兩欄。框架屬於本研究自訂的定義，不是文獻事實。</p>')
rep('<table id="attr-table"><thead><tr><th>#</th><th>屬性</th><th>定義</th><th>可填的值</th><th>例子</th></tr></thead>',
    '<table id="attr-table"><thead><tr><th>Field</th><th>Attribute</th><th>定義</th><th>Values</th><th>例子（見第 05 節）</th></tr></thead>')
rep('<h3>衍生欄（由主欄自動推導，不另外標註）</h3>','<h3>Derived fields（由主欄推導，不另外標註）</h3>')
rep('<h3>試標結果（30 篇，2026-11-21）</h3>','<h3>試標結果（第二版手冊，30 篇，2026-11-21）</h3>')
rep(re.search(r'<p><b>仍待處理：</b>.*?</p>',s).group(0),
 '<p><b>欄位對照：</b>#1→M1、#2→R1、#3→R3、#4→π2、#5→π3、#6→U6、#7→U1、#8e→M2、#8o→U2＋U3、#9→U4＋U5、#10→G1、#11→V1–V3。</p>'
 '<p><b>第四版已處理的分歧：</b>#10 介入目標（第二輪完全一致率 0.70）改成單選 G1 primary goal；#8o 拆成 U2 form 與 U3 polarity；#9 拆成 U4 granularity 與 U5 scope。試標時從未出現的值，在第 05 節已有實例：learned controller（MAT-Steer、Probing for arithmetic errors）、other model（Baker et al. 用 GPT-4o 當 CoT monitor）。<b>還沒做：</b>第四版沒有重新做一致性檢驗；要宣稱手冊可靠，需要在新一批論文上由至少兩位人類標註者重做。</p>')

ATTR=[
["M1","read surface（讀取面）","R 讀取的模型狀態量（複選）","input embedding · residual stream · attention (head output / pattern) · MLP / neuron activation · weights · gradients (input / activation / parameter) · logits / output distribution · generated text / CoT · other model state（frozen copy · pre/post fine-tuning version · teacher / external model）","AGD：activation + weights + logits；CAFT-PCA：residual stream + pre/post fine-tuning version"],
["M2","write surface（寫入面）","U 直接修改的狀態量（複選）。SAE、probe 只是計算修改量的工具時，標實際被改的量","training data · objective / reward · parameter gradient (mask) · model parameters · topology · add-on module · input / context · forward activation · decoding distribution · KV cache","RRR：objective；WAGLE：parameter gradient (mask)；RazorAttention：KV cache"],
["M3","controlled state（受控狀態）","迴圈中會被介入改變、又可能被再讀的狀態（複選）。時間尺度只記在 π3 的 period","forward activations · generation state (KV cache) · model parameters · add-on memory / side module · training dataset · human-in-the-loop system · frozen representation set (offline)","DoLa：generation state；Obfuscation Atlas：model parameters；LESS：training dataset"],
["R1","readout mechanism（讀出機制）","R 萃取訊號的技術類別（複選）","gradient / perturbation attribution · decomposition attribution (LRP, CD) · training data attribution · linear direction / probe · sparse dictionary (SAE, transcoder, crosscoder) · nonlinear probe · causal intervention / localization · logit lens–style · architecture-built-in · model-as-judge · internal-state uncertainty statistics · activation×weight importance · attention-score statistic · activation statistic","AGD：decomposition attribution (AttnLRP)；SeaKR：internal-state uncertainty statistics；Baker et al.：model-as-judge"],
["R2","aggregation（聚合層級）","決策用的訊號在哪個層級算出","single instance · dataset-level · cross-model contrast","CAST：single instance；CAA：dataset-level；Delta-Crosscoder：cross-model contrast"],
["R3","target specification（目標規格）","為這個迴圈額外提供的「什麼算好」：form（複選）＋producer（單選）。一般任務標籤與原本的訓練損失不算","form：annotation / score · contrastive samples · rule / knowledge · target examples · none｜producer：human · model · human + model · none","RRR：annotation、human；CAA：contrastive samples、human + model；LESS：target examples、human；DoLa：none"],
["π1","mapping（控制律）","讀數如何變成介入（可複選，標主要一項）","constant · fixed operator · threshold gate · conditional routing · selection / ranking · continuous proportional · closed-form solve · iterative search / optimization · becomes objective","CAST：threshold gate；DAC：continuous proportional；AlphaEdit：closed-form solve；OAR：becomes objective"],
["π2","agent（控制主體）","誰執行 π1。讀數由另一個模型產生時，那個模型屬於 R","fixed rule · human · learned controller · other model","CAFT、SHIFT：human；MAT-Steer：learned controller；Baker et al.：other model"],
["π3","closure（閉合度）","讀數有沒有被使用、會不會在已被介入改過的狀態上再讀（見 02 節）","L0 · L1 · L2 + period（layer · token · chunk · retrieval round · reasoning step · training step · retraining round · sequential edit round · human round）","DSG、CAST：L1；DoLa、AGD：L2-token；Lookback Lens：L2-chunk；Obfuscation Atlas：L2-training step"],
["U1","stage（介入階段）","介入在何時生效","pre-training-data · training · post-hoc one-shot · inference","LESS：pre-training-data；SPPFT：training；AlphaEdit：post-hoc one-shot；DoLa：inference"],
["U2","form（介入形式）","介入的操作型態（複選）","add / subtract vector · projection removal · overwrite / clamp · mask / reweight · delete (prune, drop data) · augment (add data, add module, re-prompt) · closed-form weight edit · gradient update · change selection · quantize · KV compress","ProjectAway：projection removal；DSG：overwrite / clamp；LieQ：quantize"],
["U3","polarity（極性）","對目標行為的作用，一律以目標行為判定","suppress · amplify · bidirectional · N/A（例如 efficiency）","KnowBias：amplify；Persona Vectors preventative steering：suppress（備註：介入方向與目標相反）"],
["U4","granularity（粒度）","作用的最細架構單元；表徵方向不是架構單元","whole model · layer / sublayer · subcomponent (head, neuron, prototype, shape function) · individual weight / feature · non-structural (data, input, decoding)","RazorAttention：subcomponent (head)；Super Weight：individual weight；LESS、DoLa：non-structural"],
["U5","scope（範圍）","U4 為結構單元時才填，否則 N/A","single location · multiple locations · all · N/A","Super Weight：single location；Precise SFT：multiple locations"],
["U6","optimization pressure（衍生）","參數優化器會不會因 R 而調整權重；是被學會規避的必要條件。由 U1＋M2＋π1 推出，可人工覆寫並註明理由","none · indirect via data · structural constraint · direct differentiable · RL / preference","AlphaEdit：none；LESS：indirect via data；CAFT：structural constraint；Atlas gradient-through-probe：direct differentiable；Baker RL：RL / preference"],
["G1","primary goal（主要目標）","單選；次要目標寫在備註","general capability · factual knowledge · shortcut / OOD · safety · fairness · privacy / unlearning · controllability · efficiency","SHIFT：shortcut / OOD；DSG：privacy / unlearning；StreamingLLM：efficiency"],
["V1","readout faithfulness","R 本身的證據；「依 R 介入後目標變好」不算","causal validation · correlational / qualitative · cites prior work · architecture guarantee · none","RazorAttention：causal validation（隨機 head 對照，Table 1）；Probe Pruning：none"],
["V2","target metric","目標指標是否獨立於 R","same signal only · independent metric · both · qualitative only","—"],
["V3","side effects","未針對的行為在介入前後是否量測","yes · no","AGD：yes（quality score 下降）；OAR：no"],
["F1","framing（論文框架）","整篇論文的主要框架，用來避免統計時高估方法型論文","method · analysis（分析為主、附帶改進實驗）· evaluation（比較或評測型）","Function vectors、#98：analysis；AxBench、#57：evaluation"],
["O1","obfuscation check","只對 training-time L2 且讀數進 loss 或 reward 的 loop 填：原文有沒有檢驗模型會不會學會騙過讀數，以及結果","yes ＋ result · no · N/A","Obfuscation Atlas、Baker et al.、Cundy & Gleave：yes；OAR、BuPO、SelfIE Reinforcement Control：no"],
["E1–E4","experiments","依原文記錄，附表或圖編號","E1 models · E2 datasets / benchmarks · E3 baselines · E4 key results","見第 05 節每列展開"],
["P1–P3","problems","依原文記錄，用自己的話改寫","P1 problem identified · P2 problem solved（只寫有實驗支持的；否則標 claim only）· P3 unresolved / new problems","見第 05 節每列展開"],
["N","nesting（巢狀）","一篇論文有多個迴圈時，各標一列並說明關係","single · outer · inner ＋ parent loop id · parallel（同一篇的另一個獨立迴圈）· variant（同一方法的另一種設定）","BuPO：outer＝L0 layer selection，inner＝L2 RL step；Obfuscation Atlas：主迴圈＋兩個 child"]]
DERIVED=[
["D1 inference overhead","U1 不是 inference 且 M2 沒有 add-on module：零開銷（剪枝、量化、KV compress 為負開銷）。M2 有 add-on module：動態開銷。U1 是 inference：π3 為 L1／L2 或 π2 不是 fixed rule，動態開銷；π3 為 L0 時，改 input 為靜態上下文開銷，改 forward activation 為輕量靜態開銷。"],
["D2 persistence","M2 含 training data、objective、parameter gradient、model parameters 或 topology：permanent。只含 add-on module：外掛存續。只改 input、forward activation、decoding distribution 或 KV cache：transient。兩類並存：mixed。"],
["D3 minimum access","讀（取 M1 最高者）：generated text 為 black-box、logits 為 gray-box、activation 或 weights 為 white-box、任一 gradient 為 white-box + gradient。寫（取 M2 最高者）：input、decoding、forward state、add-on mount、weights and training control。"],
["R4 interpretability grounding","explicit method：R1 含 attribution（gradient、perturbation、LRP、TDA）、causal localization、SAE／dictionary、logit lens、trained probe（logistic、classifier、SVM、regression、nonlinear）、architecture-built-in 概念或 CoT／model-as-judge 讀解釋；或 V1 為 causal validation。contrastive direction：只用正負樣本激活的平均差、PCA、SVD 得到方向，沒有上述成分。heuristic statistic：其餘激活或注意力統計、entropy、uncertainty、距離與相似度。依規則自動判定後，人工覆寫 9 個（例如 nearest-prototype classifier 歸 contrastive direction、HiMAP 歸 heuristic statistic）。"],
["U7 intervention locus","由 M2 推出：decoding、output（不含 output head）、generation 開頭 ⇒ output / decoding；input 開頭 ⇒ input / context；其餘（activation、weight、gradient、KV cache、topology、objective、training data、concept values、output head）⇒ model internals / training。"],
["U6 optimization pressure","U1 為 inference 或 post-hoc one-shot ⇒ none；U1 為 pre-training-data ⇒ indirect via data；U1 為 training 且 π1 為 becomes objective ⇒ direct differentiable（讀數進 loss）或 RL / preference（讀數進 reward）；U1 為 training 且讀數只決定 mask、凍結或投影 ⇒ structural constraint。"]]
RULES=[
"工具建構不計入迴圈：預先訓練一個通用 SAE 或 probe 不算讀出；針對目標任務呼叫 R 取得決策訊號才算。",
"固定算子算模型的一部分：插在前向計算裡、不含任何決策的固定算子（加固定向量、固定投影 I − vvᵀ、閉式擦除矩陣、把特徵夾成固定值）不算讀出，也不構成迴圈，所以功能等價的實作（執行時投影與 weight orthogonalization）得到相同標籤。這是本研究的約定，比控制理論的閉環定義窄（見 02 節）。",
"fixed operator 與 continuous proportional 的判準：介入式子裡的讀數若只是算子本身的一項（projection ablation h − (vᵀh)v 的 vᵀh、clamp 的 f(h)），標 fixed operator；決定強度、開關或選擇的讀數若是另外算出的（不同方向的 probe、另一次前向、分佈比較），標 continuous proportional、threshold gate 等控制律，可構成 L1 或 L2。例：DAC 每個生成步依 information gain（另外算出的分佈比較）調整強度 → continuous proportional、L2-token；ACT 預設的 steering 方向就是 probe 方向 θ，強度只是 θᵀa 的函數 → fixed operator；CAST 只在 prefill 檢查一次條件向量 → threshold gate、L1。",
"讀數「被使用」的條件：進入離散決策（要不要介入、選哪個候選、哪一層、哪個元件、哪些資料）、進入 loss 或 reward、交給人或 learned controller，或作為另外算出的連續強度。dataset-level 的一次性決定（選層、選 head、選資料子集、選權重）標 L0；L1 只用於每筆輸入或每個批次讀一次。",
"建構過程也算：介入的建構若在已介入的狀態上重讀 R（反覆訓練 probe 再投影、逐層在已擦除的激活上擬合、每輪在已剪枝網路上重算歸因、sequential editing 每輪重算），標 L2 並寫 period。兩個例外（2026-11-22 依 Gemini 重標的分歧補寫）：用可微 mask 或 gate 的梯度最佳化做定位（DuoAttention、Llama See Llama Do），最佳化迭代算在 R 的計算裡，之後固定套用的介入標 L0；單一次介入內部的最佳化迭代（Beyond CBMs 求 z′、#97 求組合係數）不算重讀，依讀取次數標 L1。這兩條是約定，改用另一種讀法時這些 loop 會變成 L2。",
"pure diagnosis 不收：只為了驗證 R 的因果性而做的介入（ablation、patching 後只量測），不拿來改進模型，不算回饋。",
"年份範圍：正式發表或首次公開，任一落在 2024–2026 就收；year 欄記首次公開年份，所以表中會有 2023（2023 年首次公開、2024 年後才正式發表）。兩者都在 2024 年以前，或只有 2023 年 arXiv 版的，不收。",
"輸入端與輸出端的回饋：讀數只用來改寫輸入（補檢索、標記證據、加 suffix）或改輸出端（解碼重加權、在候選間選擇、拒答、放棄回答、提早結束），沒有改變模型本身的計算，仍算回饋並收錄，在 U7 locus 標出；只偵測、不改變這次產生的內容的不收。",
"沿用先前研究的定位：R 沒有自己的新讀數、只沿用先前研究的定位結果（例如 MEMIT 的編輯層）時，R1 標 cites prior work，列為邊界，並在 P3 註明。",
"π1 有多個步驟時（2026-11-22 依 Gemini 重標的分歧補寫）：依讀數在這個 loop 決定的事情分類，並依優先順序只標一類，其餘步驟寫在括號：（1）要不要介入（threshold gate、conditional routing）＞（2）讀數直接成為 loss 或 reward（becomes objective）＞（3）介入哪些對象，例如元件、資料、token、候選答案（selection / ranking，用 top-k 或門檻挑對象都算這類）＞（4）介入多少，由讀數算出（continuous proportional、closed-form solve、iterative search / optimization）＞（5）固定的量（fixed operator、constant）。例如 DuoAttention 先學 gate 值再用門檻挑 head，決定的是「哪些 head」，標 selection / ranking；先讀 probe 決定要不要介入、再做最佳化的 #76 標 threshold gate。表中的 π1 family 依這個優先順序從文字自動判定。",
"G1 的 controllability 與 general capability：controllability 指讓使用者或開發者依需求指定行為屬性（風格、情緒、人格、主題、輸出語言、要不要依賴上下文等），成功標準是屬性有沒有照要求改變；general capability 指任務表現本身變好（準確率、推理、多語能力、人機合作準確率、介入後準確率、避免遺忘）；efficiency 指計算、記憶體、延遲或訓練所需步數與資料。safety、factual knowledge、fairness、privacy／unlearning、shortcut／OOD 有專屬類別，目標指標屬於其中之一時優先用專屬類別。",
"C 級不計入統計：C 級只核實機制（部分只依摘要與方法節），實驗欄未記錄；它們列在第 05 節的表中，但不進入任何交叉表、矩陣、路線卡片與統計句。",
"C4 compression 嚴格規則：attention-score 或 activation-statistic 讀數，只有在論文用 causal test、probing、attribution 或已驗證的機制說法確立了被選元件的功能意義時才收；純 heuristic 重要度分數不收。",
"拆迴圈與巢狀：兩個介入的 R、觸發時機或運作彼此獨立時，拆成兩列；有外層與內層時，各標一列並填 N（outer／inner 與 parent id）。同一列的 π 與 U 必須描述同一個迴圈。",
"LoRA：可無損合併回原權重的單一 LoRA 標 model parameters。閉式編輯：不做多步資料集梯度訓練、而用閉式解或一次性權重修改者（例如 ROME、AlphaEdit、weight orthogonalization），U6 標 none、U1 標 post-hoc one-shot。",
"C8 與 C7 的分界（2026-11-22 依使用者決定、照第 03 節的路線定義）：C8 收在訓練期使用監控器讀數的 loop，主要是把讀數放進訓練 reward 或 loss，也包括依讀數篩選訓練資料或 rollout、修補訓練環境、觸發重置；推論期（U1 為 inference）依監控讀數拒答、abstain、選答案或重問的 loop 一律歸 C7。例外：RLFR 的 probe monitor（U1 為 training + inference）在生成中依門檻觸發介入，仍留在 C8。推論期把讀數當成單一次最佳化的目標（例如以讀數為分數的 prompt 搜尋）標 iterative search / optimization，不標 becomes objective。",
"一致性檢查：U1 為 inference ⇒ U6 必為 none；U1 為 pre-training-data ⇒ U6 為 indirect via data；M2 只有 data、input、decoding ⇒ U4 為 non-structural；R3 form 為 none 若且唯若 producer 為 none；π1 為 becomes objective ⇒ U1 為 training。"]
def jsarr(name,val):
    global s
    m=re.search(r'  var '+name+r' = \[.*?\n  \];\n' if name=='DERIVED' else r'  var '+name+r' = \[.*?\];\n',s,flags=re.S)
    assert m, name
    s=s[:m.start()]+'  var '+name+' = '+json.dumps(val,ensure_ascii=False)+';\n'+s[m.end():]
jsarr('ATTR',ATTR); jsarr('DERIVED',DERIVED); jsarr('RULES',RULES)

# 5. data + papers.js
loops=open(os.path.join(B,'data','loops.json'),encoding='utf-8').read()
pre=open(os.path.join(B,'data','prelim.json'),encoding='utf-8').read()
exc='[]'
if os.path.exists(os.path.join(B,'data','r20_excluded.json')):
    _t={s['id']:s['title'] for s in json.load(open(os.path.join(B,'data','r20_screen.json'),encoding='utf-8'))}
    exc=json.dumps([dict(e,title=_t.get(e['id'],'')) for e in json.load(open(os.path.join(B,'data','r20_excluded.json'),encoding='utf-8'))],ensure_ascii=False)
rep('</main>\n\n<script>','</main>\n\n<script>window.__LOOPS = '+loops+';\nwindow.__PRELIM = '+pre+';\nwindow.__R20EXC = '+exc+';</script>\n<script>')
js=open(os.path.join(B,'papers.js'),encoding='utf-8').read()
tail='  ["all", "rel", "core"].forEach(function (k) { document.getElementById("f-" + k).addEventListener("click", function () { apply(k); }); });\n})();'
rep(tail, tail.replace('\n})();','\n'+js+'})();'))

# 6. CSS
css='''.ppfilters{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:end;font-size:.9rem}.ppfilters label{display:grid;gap:2px}.ppfilters .grow{flex:1 1 220px}
.ppfilters select,.ppfilters input{font:inherit;padding:4px 6px;border:1px solid var(--line);border-radius:6px;background:var(--surface);color:var(--ink);min-height:32px}
.pptable{font-size:.86rem}.pptable td{vertical-align:top}.pprow{cursor:pointer}.pprow:hover td,.pprow:focus td{background:var(--line)}.pprow[hidden],.ppdet[hidden]{display:none}
.ppd{display:grid;gap:6px;padding:6px 2px;font-size:.88rem;overflow-wrap:anywhere}
.xgrid{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(min(100%,420px),1fr))}.xgrid h4{margin:0 0 6px;font-size:.95rem}.xgrid table{font-size:.82rem;min-width:0}.xgrid td,.xgrid th{text-align:center;padding:4px 6px}.xgrid tbody th{text-align:left;font-weight:500}.xgrid td.hit{font-weight:700;background:var(--lp-closed-bg)}.xgrid .wide{grid-column:1/-1}.xgrid thead th{white-space:normal;vertical-align:bottom}
details.card>summary{cursor:pointer}
.matrix details.more{margin-top:4px}.matrix details.more summary{cursor:pointer;font-size:.85rem;color:var(--muted)}.mxn{font-size:.8rem;color:var(--muted);margin-bottom:2px}.loopline a{color:inherit}
main>section,main>header{min-width:0}.ppfilters label{min-width:0;max-width:100%}.ppfilters{min-width:0;max-width:100%}.ppfilters select{max-width:100%}#pf-route{max-width:300px}.pptable td{overflow-wrap:anywhere}
@media(max-width:700px){.xgrid .tbl{overflow-x:auto;-webkit-overflow-scrolling:touch}.xgrid table{min-width:max-content!important;font-size:.74rem}.xgrid td,.xgrid th{padding:3px 4px}.xgrid thead th{max-width:96px}.xgrid tbody th{position:sticky;left:0;background:var(--surface);z-index:1;max-width:140px;white-space:normal}.xgrid .card{padding:10px}}
@media(max-width:700px){.pptable{min-width:0!important}.pptable thead{display:none}.pptable tr.pprow{display:grid;grid-template-columns:1fr 1fr;gap:2px 10px;padding:8px 0;border-bottom:1px solid var(--line)}.pptable tr.pprow td{border:0;padding:1px 0}.pptable tr.pprow td:first-child{grid-column:1/-1}.pptable tr.pprow td[data-l]::before{content:attr(data-l);display:block;font-size:.72rem;color:var(--muted)}.ppdet td{display:block}}
</style>'''
rep('</style>',css)

# 7. header lead + footer
rep('<p>收錄範圍是正式發表或首次公開任一落在 2024–2026；year 欄記 arXiv 首次公開年份，正式發表處不同時另標。</p>',
    '<p>收錄範圍是正式發表或首次公開任一落在 2024–2026；year 欄記首次公開年份（通常是 arXiv；會議或 workshop 較早公開時取其年份），正式發表處不同時另標。專業術語直接用英文。第 05 節核實表全部 1,265 個 loop 的連結，以 DataCite（arXiv DOI）與 Crossref（ACL Anthology DOI）比對過題名，DOI 查不到的 11 個（OpenReview、會議頁面等）以頁面標題人工核對（2026-11-22，第十九、二十一輪；細節見頁尾）。第 05 節的實驗數字依各篇原文記錄：第二十輪以後加入的列幾乎都附表或圖編號，第二十輪以前的 288 個 A／B 級列中約 117 個只記數字、沒有 Table、Fig. 或章節出處（2026-11-22 依字樣比對）；C 級列（結果只在圖中，或全文讀不到）也記錄讀得到的實驗，但不計入統計。</p>')
open(p,'w',encoding='utf-8',newline='\n').write(s)
print('ok', len(s))
