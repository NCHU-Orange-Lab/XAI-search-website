# 交接文件：可解釋性訊號回饋給模型（2024–2026 論文 survey）

最後更新：2026-11-26（Asia/Taipei）

> **接續時先讀 `handoff/HANDOFF_CONTINUE_2026-11-25.md`**，該檔記錄目前進度與發布待辦。本檔 §2、§2.1 保留使用者要求與決定，§3.0 記錄正式合併的數字。
狀態：第 32 版本機正式建置已完成，資料使用 `v6.0-draft5`。目前線上發布紀錄見 §11。各輪收錄細節見網頁第 05 章。

---

## 1. 這個專案在做什麼

本專案是一份 survey，對象是 2024–2026 年的論文。收錄條件是：論文把**可解釋性讀數（interpretability readout）回饋給模型、改變模型本身、它的訓練、輸入或這一次的輸出**。

每一個回饋迴圈（loop）用四個部分標註：R 讀數（readout）、π 控制器（controller）、U 介入（intervention）、M 模型狀態（model state）。迴圈寫成 `s_t = R(M_t, x_t)`；`u_t = π(s_t)`；`M_{t+1} = U(M_t, u_t)`。每個 loop 另外記錄實驗（E）、問題（P1–P3）、驗證（V1–V3）。

**主要成果：** 一個網頁 artifact（第 05 節是 survey 主體，其餘各節是背景脈絡）。

- 網址：https://claude.ai/artifact/AdvpathYKJZpgNTf1pSprj （artifact id `4e0a3111-6947-4c05-a268-fb2bea3d9e38`）
- 目前版本：見第 11 節「發布紀錄」。更新時用 Artifact 工具的 `url` 參數；更新前必須先 `action: "read"` 並逐行讀完它存下的整份 HTML（規則），否則發布會被拒。

---

## 2. 使用者的固定要求（原文）

- 「以後你想調用gemini不用問我自行調用即可」
- 「調完gemini後你也要自行搜索」／「你要記得你自己也要搜尋」
- 「資訊全部要有來源，最後弄成網頁」
- 「專業術語請直接用英文」
- 「解釋要淺顯易懂，不要跳步驟，要用該領域精確的詞」
- 「我要的是事實不是有沒有新意的話」
- 「依你建議做，且不用Research，你用一般對話慢慢做」
- 呼叫 Gemini 時一律用當下最強的模型（2026-11-22 仍是 Gemini 4 Neon「高」；Carbon 上鎖、思考程度沒有比「高」更高的選項）。Gemini 的回答要自己再查證。
- 「絕對不要自己輸入帳號密碼」：Google 登入由使用者自己做。不要代使用者核准 Antigravity agent 的動作。
- 「有問題一定要問我」（本次 /goal）。
- 「你去讀數百篇，我claude額度夠」（2026-11-22，回答 2026 年擴大範圍的問題；之後 Ultracode 開啟）。

### 2.1 本次使用者做的決定（2026-11-22）

| 問題 | 決定 |
|---|---|
| 第 9 節第 1 項擴大搜尋 | 先選「A：只補 2026」；發現候選遠多於估計後改為「讀數百篇」，最後讀完全部 1,053 篇候選 |
| 未讀候選要不要列在頁面 | 列出（最後全部讀完，清單為 0 篇；其中 1 筆初篩 ID 記錯，第二十一輪已補讀正確的 2607.28590） |
| 發布方式 | 更新同一個網址 |
| 選做項目 | Gemini 獨立重標、附錄抽樣核對、xlsx v4 全做 |
| Gemini 網頁卡住 | 其餘 15 個改用盲標的 Claude 子代理 |
| C8 的範圍 | 照第 03 節定義：推論期（U1＝inference）的監控閘門一律歸 C7；C8 收訓練期使用監控讀數的 loop（23 個中 17 個進 reward／loss，5 個篩資料、修環境、觸發重置或改重試提示，rlfr-m 為 training＋inference 例外） |
| 第二十二輪：檢查深度 | 1,265 個 loop 全部逐篇重讀原文；267 篇排除逐篇確認（進行中途使用者要求暫停） |
| 第二十二輪：survey 用途 | 主要用途是分析機制（→ 主分類改以機制為主軸，見 `handoff/design_v6_2026-11-23.md`） |
| 第二十二輪：閉合度 | 照控制理論定義（取消 fixed-operator 約定） |
| 第二十二輪：路線 | C1–C8 改成可複選；第六版改為由欄位推出的社群視圖 view.01–09，不算分類面向 |
| 第二十二輪：分類標準的目標（2026-11-23） | 「一個優良的分類標準能分類這塊現有的論文」，不以投稿為目的 |
| 第二十二輪：第六版（2026-11-23） | 第五版審查建議「全都照你建議來改」；「所有代號的定義都要寫清楚」；同意代號草案的 4 點修正；寫成 `design_v6_2026-11-23.md`，再依三位獨立檢查者的 84 項意見修正（`handoff/checks/v6check_r22/issues.txt`） |
| 第二十二輪：重讀（2026-11-23） | 使用者決定 D 類（loop 重讀、排除論文重讀、頁面審查、邊界清單重讀）「不用做了」，其他未完成事項都做；已完成的部分結果備份在 `handoff/checks/r22_scratch/` |
| 第二十二輪：閉合度三條規則（2026-11-23） | 使用者逐條確認照第六版定稿：(1) STEP 1 單一讀取判準，依實作判定、另公布依功能計數；(2) post-hoc 在被編輯模型上讀一次 → L1；(3) 資料階段逐項打分取 top-k → L1 |
| 第二十二輪：要判斷的列（2026-11-23） | 邊界清單標重讀的列、C 表閉合度候選、新欄位推不出的列：讀原文判定（不做全面重讀）；推論期方法的校準（在校準資料上建構）9 個推論期列也補進來讀原文（逐層重估 3 個、依序建構 6 個；後者依第五批 P2 估計 L2（iteration），其中 x2605.01699-2、x2608.29458 執行時另有同一次前向的逐層路徑，依 4.4 period 取 layer） |
| 第二十二輪：撤稿論文（2026-11-23） | asa、x2606.22886 移到排除清單，理由「作者撤稿」；收錄條件加第 6 條 |
| 第二十二輪：擴大檢索（2026-11-23） | 2026 年剩下的部分與 2024–2025 年都做；先發布第六版網頁，再分批補檢索並再發布 |
| 第二十二輪：一致性檢驗（2026-11-23） | 沒有人類標註者：只做模型間盲標一致性，寫明限制，版本維持 draft（第四批 D7 改為同一模型的兩個獨立代理，不是跨模型一致性） |
| 第二十二輪：分類欄位（2026-11-23） | 新增 modality 與 behavior（可複選），U4 的 layer／sublayer 細分為 layer、residual stream、attention sublayer、MLP sublayer；G1 仍單選 |
| 第二十二輪：網頁（2026-11-23） | 舊轉址頁「可解釋性的開環與閉環」改寫成第六版說法；資料拆成 artifact 附屬檔 |
| 第二十二輪：規則細節（2026-11-23） | B20 含激活回歸目標（Palette、ConceptACP）；R1 對方向、probe、特徵的歸因值歸被歸因對象，R1b 記 read.01；依功能計數由 M1 推出 |
| 第二十二輪：引用與書目（2026-11-23） | IEC 60050-351 與 Nickerson 2013 原文等 Claude in Chrome 連上後讀；2026-11-23 已用使用者的 Chrome 讀到 IEC 351-47-01／02 全文並寫進設計檔 §4.5 與網頁第 02 節；Nickerson 2013 在 Taylor & Francis 只提供付費購買，使用者機構的權限不含；使用者決定改寫為依 Kundisch et al. 2022 與 Montgomery 2025（arXiv 2507.06704 §2.4）的二手轉述，不引用原文字句；GA2M 方法引 Lou et al. KDD 2013、保留 Caruana 2015 當應用；Zhang et al. 主引 Computer Science Review 62、另註 Findings of ACL 2026；DBLP 有機器人驗證，接受官方論文集與 Crossref 的替代結果；NeurIPS 2026 錄取的寫 NeurIPS 2026；標題跟正式發表版；x2607.00572 近似配對不採用；venue 寫法統一 |
| 第二十二輪：全文快取（2026-11-23） | 1.1 GB 全文快取複製到 `handoff/fulltext_cache/` 並保留 |
| 第二十二輪：draft5 第三批 posthoc-in-operation-reread（2026-11-23） | post-hoc 一次編輯請求或一次剪枝、量化作業之內，寫入之後在已部分編輯的模型上重讀讀數並據以決定後續寫入 → L2（依 STEP 2 字面；逐層 → layer，迭代 → iteration）（設計檔 §4.1、§4.2 STEP 2、§4.3、§4.4、§4.5） |
| 第二十二輪：draft5 第三批 unsplit-setting-values-M3（2026-11-23） | 不拆列時，閉合度等欄位依主要實驗（第一個主結果表中作者提出的預設設定）取值，不依方法定義；STEP 0 (2) 的 generation state／forward activations 依該表的評測判定（設計檔 §1「未拆設定的取值」、§4.2 STEP 0） |
| 第二十二輪：draft5 第三批 missing-info-defaults（2026-11-23） | 原文推不出時取原文支持的最低閉合度；資訊來源先後為實作描述 ＞ 公開程式碼 ＞ 附錄 ＞ 正文概述；boundary 記「assumed：<事實>」、欄位列入 uncertain；讀數是否真的進入訓練或改變輸出無法確認 → 送人工（設計檔 §1「資訊不足時的預設」） |
| 第二十二輪：draft5 第三批 other-model-per-unit-read（2026-11-23） | 推論時在另一個模型的內部計算上對每筆輸入各讀一次、再決定寫入 → 對該單位的讀取（非 L2 時 L1，R2 = single instance）（設計檔 §4.2 STEP 1、§1 收錄條件第 1 條、§6 R2） |
| 第二十二輪：draft5 第三批 behavior-vocabulary（2026-11-23） | behavior 新增 repetition／degeneration、calibration／confidence、content／topic control、other 4 值與對照表；reasoning length／overthinking 擴為推理長度與推理策略（代碼不變）；none 只用於沒有指名行為（設計檔 §6 behavior） |
| 第二十二輪：draft5 第三批 G1-multi-goal（2026-11-23） | 取論文主旨（選項 1，不是推薦的選項 0）：G1 = 摘要與方法節所述、主結果表所評的主要目標；並採用選項 0 中與多目標讀法無關、也和選項 1 不衝突的子規則（能力保留或副作用的一般 benchmark 欄不算目標、只降低讀數本身的計算成本不算 efficiency、清單外目標的對照）（設計檔 §6 G1） |
| 第二十二輪：draft5 第三批 G1-behavior-mapping（2026-11-23） | G1 對應表與 R5 safety monitor 一致（sycophancy、over-refusal、backdoor／Trojan 移除、prompt injection 防禦、抹除危險知識 → safety；抹除個人資料、版權或指定事實 → privacy／unlearning；非欺騙的 truthfulness、hallucination、calibration、知識 QA → factual knowledge 等）（設計檔 §6 G1 (3)、§3 R5） |
| 第二十二輪：draft5 第三批 sweep-task-output-not-readout（2026-11-23） | 以任務或驗證集的輸出指標逐一試做層、方向或強度再選設定的掃描不算讀數；read.08 只限量測內部元件因果貢獻的 patching、ablation、causal tracing（設計檔 §3「讀數界線」、§1 收錄條件第 1 條、§6 π1 (7)） |
| 第二十二輪：draft5 第三批 read04-contrast-scope（2026-11-23） | read.04 限有標籤群組之間的對比、沒有擬合分類參數；單一組資料上的統計 → read.10；以標籤擬合分類或回歸參數 → read.05（原為「限兩組」，第四批 D1 改為兩組或以上）（設計檔 §3） |
| 第二十二輪：draft5 第三批 R3-readout-training-labels（2026-11-23） | 訓練讀數工具（probe 等）的標籤也記入 R3（標籤 → annotation／score，比對用的標準答案 → target examples）（設計檔 §6 R3、§1「工具建構不計入」） |
| 第二十二輪：draft5 第四批 D1 read.04 的範圍（2026-11-23） | read.04 = 兩個以上有標籤群組之間的對比（沒有擬合分類參數）：以有標籤類別平均為中心的最近中心距離（不論類別數）、多類 LDA 只取方向寫入 → read.04；LDA 當分類器（bias 與門檻驅動決定）→ read.05；只在單一組資料上的統計 → read.10；現有資料 dial-filt、x2608.22363 重標時記 read.04，不改資料檔（設計檔 §3、§6 R3） |
| 第二十二輪：draft5 第四批 D2 單一方向 encoder（2026-11-23） | 單一學得方向接單調函數的 encoder：只以重建誤差訓練（沒有標籤、沒有正負對比）→ read.10（等同單一組資料上的主成分）；以對比 loss 訓練 → read.04；以標籤訓練 → read.05；read.10 定義改為「不依 read.04–read.07 所得方向、probe 或特徵」（設計檔 §3） |
| 第二十二輪：draft5 第四批 D3 machine unlearning 的階段（2026-11-23） | 對已訓練好的模型為一個待遺忘集合做多步梯度更新、同時用 retain set 或一般資料正則化以保住能力、之後凍結部署 → post-hoc（mech.04）；retain set 或一般資料只當正則項時不改變階段；WAGLE 的例子改放 mech.04（設計檔 §8 B15、§2.1、§2.4） |
| 第二十二輪：draft5 第四批 D4 沿用方法的逐層程序（2026-11-23） | 確認：論文沿用某方法的更新、剪枝或量化程序時，被沿用方法本身規定的逐層程序（MEMIT 多層更新、SparseGPT、GPTQ 把校準輸入傳過已處理的前層）視為原文已寫明 → L2（layer）（設計檔 §4.2 STEP 2） |
| 第二十二輪：draft5 第四批 D5 推論期校準的逐層重估（2026-11-23） | 推論期方法在校準資料上逐層重估、後層的讀數在已套用前層算子的激活上重算（例如逐層算 steering 向量或投影）→ L2（layer），與 post-hoc 作業內重讀同理；只在原模型上一次算好各層者不是 L2，依推論期算子判定；§4.5 (a) 的 9 個依此（設計檔 §4.2 STEP 1／STEP 2、§4.3、§4.4、§4.5）。寫入後核對發現 9 個中只有 3 個是逐層重估，其餘 6 個是依序建構的輪次，交使用者決定，已由第五批 P2 定案 |
| 第二十二輪：draft5 第四批 D6 可訓練範圍不明（2026-11-23） | 確認：訓練期算子或讀數的上游可訓練範圍不明時取最低閉合度（STEP 2 (b) 的算子 → L1；(c) 的讀數值每筆樣本 → L1、共用 → L0），boundary 記「assumed：可訓練範圍不明」，π3 列入 uncertain（設計檔 §1、§4.2 STEP 2） |
| 第二十二輪：draft5 第四批 D7 一致性檢驗的做法（2026-11-23） | 用兩個獨立的 Opus 代理（同一模型、各自獨立的 context，只讀手冊與原文），另報兩者各自與現有資料的一致度；網頁與設計檔寫「同一模型的兩個獨立代理」，說明量的是規則本身的歧義，不是人類信度，也不是跨模型一致性（設計檔 §10） |
| 第二十二輪：draft5 第五批 P1 遺忘作業的待遺忘集合（2026-11-23） | 選 (b)：B15 寫明例外：讀數只決定待遺忘集合的成員或內容（含 B20 的蒸餾目標）時，依 B19（整筆樣本 0／1 → training data）、B20 與 2.2 維持 mech.01，U1 依資料產生的時間；只有讀數直接決定對已訓練模型的梯度更新（讀數進遺忘 loss、決定更新哪些參數等）時才依 B15 記 post-hoc；x2606.26036、x2606.22700、x2610.32059 依此維持 mech.01（設計檔 §2.2、§5 remove_target、§8 B15、B19、B20） |
| 第二十二輪：draft5 第五批 P2 推論期校準的依序建構（2026-11-23） | 涵蓋：推論期方法在校準資料上依序建構、每輪在已套用先前寫入的模型或 context 上重算讀數並決定下一輪寫入 → L2，含只改 context 的列；period 記 iteration，4.4 iteration 的定義擴充為也包含「建構階段依序、每輪在已套用先前寫入的模型或 context 上重算讀數」；x2603.03326、x2605.01699-2、x2608.29458、x2609.20722-2、x2610.07996、x2610.07996-2 估計 L2（iteration）（設計檔 §4.1、§4.2 STEP 1／STEP 2、§4.3、§4.4、§4.5、§11）。寫入後核對：執行時另有其他 L2 路徑（含同一次前向的逐層路徑）時 period 依 §4.4 取該時間軸（iteration 只在沒有其他路徑時記），x2605.01699-2、x2608.29458 因此估計 L2（layer）；依序建構的輪次記 iteration，不記 retrieval round 或 context round |
| 第二十二輪：draft5 第五批 P3 post-hoc 的 ⚠（2026-11-23） | 選 (a)：⚠ 的條件擴大為 π3 = L2，且 M3 ∈ {model parameters, add-on memory}，且 M2 含 loss term 或 reward／preference signal，且 U1 ∈ {training, post-hoc}（U1 = training 時仍要求 U6 為 direct differentiable 或 RL／preference）；derive.py 的 derive_warn 同步，loops_v6.json 的 warn 由 127 列變 129 列（selfie-rc、r3-rm）（設計檔 §6 U6、O1、§7 ⚠、§8 B15） |
| 第二十二輪：draft5 第五批 P4 依功能計數保留建構階段的 L2（2026-11-23） | 選 (a)：依功能計數時，建構階段的重讀（post-hoc 作業內重讀、沿用方法的逐層程序、推論期方法的校準重估或依序建構）造成的 L2 保留為 L2，不依 M1 改成 L1／L0；標註者在 boundary 記「建構階段的重讀：<種類>」（種類：post-hoc 作業內、沿用方法的逐層程序、推論期校準逐層重估、推論期校準依序建構），derive.py 的 functional_pi3 依此標記保留 L2（設計檔 §4.2 STEP 2、§4.5、§6 boundary；CODE_V6 第 31 條）。寫入後核對：建構階段的重讀本身就足以使 π3 = L2 時就記標記，不論 π3 是否另因執行時路徑為 L2；標記要寫成「建構階段的重讀：<種類>」且種類與 U1 相符才採計，格式或種類不符時 checks 警告 |
| 第二十二輪：draft5 第五批 P5 read.04 的範圍（2026-11-23） | (1) 確認 read.04 的「標籤」含模型產生的 pseudo-label（群組由標籤界定即可，不論來源），R3 form 記 contrastive samples、producer 依標籤來源；(2) 對有標籤群組中心只算相似度或距離、沒有最近中心決策：用到兩個以上有標籤群組的中心 → read.04，只用單一有標籤群組的中心 → read.10，以擬合的高斯模型 posterior 當分類器 → read.05；(3) 在有標籤群組內做無監督分群（K-means 等）再取最近中心 → read.04；邊界清單 E 表 x2602.04925、x2609.02089-2-s2 → read.04，x2603.03163、x2606.00011 重讀（設計檔 §3、§6 R3）。寫入後核對：(2) 的高斯 posterior 限以標籤擬合（每個有標籤群組各擬合一個高斯，不論 covariance 是否共用），無標籤擬合的 GMM 的 component posterior 仍屬 read.10；最近中心距離限兩類或以上 |
| 第二十四輪試做稽核：第六批決定 R1–R22（2026-11-24） | R1–R9 由使用者逐題決定，R10–R22 採第 24 輪試做仲裁暫定值定案（詳見 `design_v6_2026-11-23.md` 附錄與 `handoff/checks/r24_pilot/audit/SUMMARY.md`）：**R1 (b)** 外部 encoder 僅執行時同系統讀取才收，訓練／資料階段當 pseudo-label 或篩選分數者屬外部標註（`criterion-1`）；**R2 (a)** CBM 概念層即 `read.13`，隨機＋真值模擬修正皆收，訓練期 Stage 2 依 B12 另拆一列（需重審排除 `2610.23421`）；**R3 (a)** 讀另一模型僅用輸出的 Shapley/LIME 歸因不算（`criterion-1`）；**R4 (a)** 模型前向無參數算子（如 decoupled GNN 圖傳播）算內部激活，外部另模仿者不算；**R5 (a)** `read.04` 選出的既有單元在執行時讀其激活大小記 `R1=read.10`、`R1b=read.04`；**R6 (b)** 維持 P1 僅限待遺忘集合，決定樣本套用哪些 loss 項依 M2 (1) 與 B15 記 `loss term`／`post-hoc`（`mech.04`）；**R7 (a)+(c)** 僅經固定 `clip` 飽和依賴被訓練參數且每步重算仍為下游 `L2 (training step)`，逐參數縮放更新量記 `gradient / freeze mask`（`mech.03`）；**R8 (a)** 靜態 KV policy 的 `L2 (token)` 限生成 token，prompt token 離開視窗延後量化不構成 L2（→ `L1`）；**R9 (a)** 設計階段層／集合分析實際決定寫入位置與集合且與執行時不重疊時另拆 `parallel` 列（`R1=read.10`、`R2=dataset-level`，依 B06 移出）；**R10–R22** 採仲裁暫定（訓練期模擬人 `human (simulated)`、專名任務現象 `behavior=other`（需重審既有 13 個持續學習列）、`π1` 字面 `threshold gate`/`closed-form solve`、post-hoc 多樣本彙總 `R2=dataset-level`、介入後神經元人評 `V1=none`、`behavior=none` 時 `U3=N/A`、同讀數變體同預算對照 `V1=causal validation`、功能命名統計單元 `remove_target=yes`、`repetition`→`controllability`/逐 loop `G1`/剪枝準確率→`general capability`、壓制問題行為強化正確屬性時 `U3=suppress`、原 `id` 需明寫 `default/ours` 或第一個有讀數者、標題相同且作者為子集之非存檔 workshop 採用、逐可訓練權重加權 `U4=individual weight / feature`、`U5=all`） |
| 第二十五輪一致性檢驗：r25_agree a28–a29 補跑（2026-11-24） | `r25_agree` 前 28 批（`a00–a27`）為 Claude Opus 標註；使用者決定剩下的 `a28`、`a29`（4 檔）在 Antigravity 以 Gemini Pro 獨立補跑完成（共 30/30），並於檔案與報告註明最後 2 批為跨模型補跑 |
| 第二十四輪再試做稽核（flash_v2）：第七批決定 R24-1–R24-3（2026-11-24） | 均採推薦選項（見 `design_v6_2026-11-23.md` 附錄與 `flash_v2/audit/SUMMARY_flash_v2.md`）：**R24-1**（`2402.11750`）凍結本地模型嵌入另訓外部代理分類器離線算影響力挑 ICL 範例不適用 STEP 1 跨模型讀取 → `criterion-1` 排除；**R24-2**（`2402.12921`）明定 `O1 = yes` 僅限明確檢驗欺騙／繞過該讀數卻保留底層依賴之規避測試（僅測去捷徑表現、定性歸因或 t-SNE 圖記 `no`）；**R24-3**（`2402.14792`）擴充 `π1 (5)` 將 `U1 = inference` 潛在變數／隱藏狀態梯度導引步（含去噪步）歸 `iterative search / optimization` |

#### 第二十五輪核對新增決定（2026-11-26）

- `π2`、`read.12` 的「另一個模型」以模型實例為準。同一實例換 prompt 或任務角色仍視為同一模型。首個適用例是 `b022` 的 Skill-RAG。
- KTS（2406.15518）的 KL LoRA 訓練依 activation-derived steering vector 改寫訓練前向。依 B12 增列 training loop，保留 inference loop。原文見 Figure 1、§3.2 Algorithm 1，對應 `b030`。
- WUMI Aware Security 依 SAE feature 的相對活化缺口分配更新量，`U2` 記 `scale / mask / reweight`，固定的範數還原寫 `U2_detail`。依作者程式 `autoencoder.py` 的 `edit_generate`，對應 `b028`。
- §1(iii) 對互斥主要設定的拆列判定。LMSM 的 Checkpoint 和 Anytime 各有獨立訓練的 probe 和觸發流程，兩列記 `variant`（`b121`）。IDEEA 的 min-perp 和 nearest-cluster 共用候選方向池及寫入流程，合併並在 `detail.N` 說明選向量的差異（`b126`）。
- 正式合併須為 0 ERROR，並核對 `merge_report.json` 的每項 warning，在對應列的 `notes` 逐項說明。核對完成的 warning 保留在報告中。

---

## 3. 目前數字

### 3.0 正式合併（2026-11-26，第二十五輪後）

| 項目 | 數值 |
|---|---:|
| 收錄 | 1,328 個 loop，1,014 篇論文（網頁依書目連結分組） |
| 等級 | A 648、B 647、C 33 |
| 計入統計 | 1,295 個 A／B loop |
| A／B 閉合度，依實作 | L0 285、L1 415、L2 595 |
| 排除 | 303 篇論文，另有 9 個同篇仍有收錄列的排除 loop |
| 工作 B | 164 批全數核對與裁判，1,372 列，0 ERROR |

正式合併移出 46 個 loop。有 19 個原 ID 已併入其他列，皆可由 notes 或欄位說明追溯。共 23 個列有 25 則 warning，均已逐項核對並在 notes 說明。`2610.23421` 的推論、訓練兩列已收錄，舊的篇級排除項已移除。

兩份獨立盲標共比對 150 個 loop，機制 κ = 0.981、R1 κ = 0.962、推導閉合度 κ = 0.969。各代理與正式收錄資料的機制、R1、推導閉合度各配對 144 個 loop。各欄完整結果見 `handoff/checks/r25_agree/kappa.json`。正式資料在 `xai/data/loops_v6.json`，合併報告在 `handoff/checks/r23_code/merge_report.json`，本機網站在 `xai/build_v6/`。

### 第二十一輪歷史數字（2026-11-22）

| 項目 | 數值 |
|---|---|
| loop 總數 | 1,265 個（1,045 篇論文） |
| 等級 | A 630、B 607、C 28 |
| 計入統計 | 1,237 個（A＋B） |
| 第二十輪新增 | 976 個 loop、786 篇論文（全為 2026 年送件的 arXiv 論文；其中 4 篇先在 2025 年會議／workshop 發表，依首次公開年改為 2025：x2601.13018、x2601.18939、x2602.13286、x2608.27504） |

計入統計的 1,237 個 loop：

| 維度 | 分布 |
|---|---|
| π3 closure | L0 628、L1 254、L2 355（L2 中 202 個在 inference；其餘 153 個：training 140、post-hoc one-shot 11、pre-training-data 2） |
| R4 grounding | explicit method 871、contrastive direction 170、heuristic statistic 196 |
| 路線 | C1 163、C2 27、C3 65、C4 64、C5 65、C6 111、C7 719、C8 23 |
| 年份 | 2023 10、2024 123、2025 115、2026 989 |
| 年份 × π3（L0／L1／L2） | 2024：79／22／22；2025：70／25／20；2026：472／206／311 |
| F1 framing | method 942、analysis 232、evaluation 63 |
| U7 locus | 模型內部或訓練 1,051、輸入端 66、輸出端或解碼 120 |
| obfuscation | training-time L2 且讀數進 loss／reward 的 loop 117 個，其中 32 個做過檢驗 |

**注意：** 2026 年做了系統檢索、2024–2025 沒有，整體比例主要反映 2026 年（網頁已註明）。

### 3.1 第二十輪（2026 系統檢索）

- arXiv API 26 組查詢（`handoff/round20_tools/arxiv_search.py`），限 cs.CL／LG／AI／CV／stat.ML／CR、2026-01-01～11-22 送件；去重 3,432 篇（23 篇已在表中、5 篇在頁面其他段落）。
- 題名＋摘要高召回初篩（子代理）：likely 508、maybe 545、其餘 2,351 判為明顯不符（初篩只記錄保留的候選，沒有逐篇記錄不符的理由）。maybe 中有 1 筆 ID 記錯（2607.28590 記成 2607.28700，讀到無關論文），第二十一輪已補讀正確的那篇。
- 1,053 篇全部讀原文：likely 收 481、maybe 收 305，共 786 篇；排除 267 篇（readout 不是 interpretability 78、pure diagnosis 72、C4 嚴格規則 47、沒有改進實驗 17、只偵測 17、學出的介入 16、攻擊 8、其他 12）。
- 每篇由第二位子代理獨立核對；92 篇有「error」級分歧，交第三位子代理回原文裁定：改 116 個欄位，8 篇排除→收錄、2 篇收錄→排除。核對時抽查 4,793 個 E 欄數字，4,755 個相符（99.2%）。
- 規模估計（Chapman capture–recapture）：表中原有 34 篇 2026 年 arXiv 論文，22 篇被查詢找到（召回約 65%）；2026 年合格論文約 1,230 篇（95% CI 946–1,514），表中 2026 年的 arXiv 論文 816 篇（加 ACL Anthology 共 819 篇），覆蓋約 2/3。兩次取樣都靠關鍵字、彼此正相關，實際可能更多。上一版網頁第 05 節（第十八輪）寫的「全期約 630 篇」明顯偏低：目前表中全期已有 1,045 篇。

### 3.2 獨立重標（第十輪與第二十一輪）

| 欄位 | 第十輪 Gemini（20）κ | 第二十一輪合併（20）κ 核對前 | 改正後 |
|---|---|---|---|
| route | 0.83 | 0.76 | 0.87 |
| R1 | 0.53 | 0.88 | 0.88 |
| R2 | 0.90 | 0.81 | 0.91 |
| π1 | 0.45 | 0.78 | 0.85 |
| π2 | 0.36 | 0.65 | 0.65 |
| π3 | 0.61 | 0.92 | 0.92 |
| U1 | 0.85 | 1.00 | 1.00 |
| U6 | 0.71 | 0.84 | 0.92 |
| G1 | 0.81 | 0.94 | 0.94 |

第二十一輪：抽樣範圍是第十輪重標抽樣之後、到第十九輪加入的 102 個 A／B 級 loop（不含第二十輪的 loop）；5 個由 Gemini（上傳全文 PDF）、15 個由盲標的 Claude Sonnet 標註。16 個分歧中本表錯 5 個（已改：BLOCK-EM 的 route 與 R2、SafeSwitch 的 route、SSPU 的 π1 與 U6）、對 7 個、皆可 4 個。「改正後」只計這 5 個改正；MI-CoT 的 R1 另有措辭改寫（皆可），若計入 R1 會升到 0.94。限制：第二位標註者都是語言模型，盲標與標註者同系列，一致率偏樂觀。

---

## 4. Codebook 重點（細節在網頁第 07 節「邊界規則」，原始碼在 `xai/integrate.py` 的 ATTR／DERIVED／RULES）

本節是第 31 版資料與網頁現行的規則。第二十二輪的新標準見 `handoff/design_v6_2026-11-23.md`（機制 mech.01–08、讀數 read.01–13、閉合度判定程序、社群視圖、代碼欄、邊界規則 B01–B20）與逐列的 `handoff/boundary_list_v6_2026-11-23.md`；實作前資料仍照本節。

### 收錄規則

- **年份：** 正式發表或首次公開任一落在 2024–2026 就收；year 欄記首次公開年份（會議早於 arXiv 時取會議年份）。
- **讀數來源：** R 必須讀模型自己的計算。
- **排除：** pure diagnosis；只偵測不改變產生內容；攻擊或移除安全；沒有改進實驗。
- **相鄰、不收：** 學出的介入、沒有 interpretability 讀數（ReFT、BiPO、LoFiT、REMEDI、CRL、FSRL）。
- **收錄：** 只改輸入端或輸出端的回饋也收（U7 locus 標出）。
- **C4 嚴格規則：** attention／activation 統計量必須有 causal、probing、attribution 驗證才收。

### π3 closure

- L0：dataset-level 讀數、固定算子，或只讀一次。L1：每個輸入讀一次。L2：介入後在被改過的狀態上重讀，有固定週期。
- fixed-operator 規則：強度只是「同一方向投影」的函數時算固定算子，標 L0。
- 在資料集上學一次 mask 再固定標 L0；單一介入內部的迭代最佳化標 L1；讀數在可微或 RL objective 裡每步重讀標 L2（training step）。
- 例外（保留）：17 個 L2 的讀數是 dataset-level，每一輪在已介入的狀態上重算（ctune、AlphaEdit、CRISP、ReFAT 與第二十輪的 13 個）；p97 是 L1、讀數 dataset-level 但係數逐樣本計算。

### π1 優先規則

要不要介入（threshold gate、conditional routing）＞讀數變成 objective（只用於 U1＝training）＞選哪些目標（selection / ranking）＞介入多少（continuous proportional、closed-form solve、iterative search / optimization）＞固定量（fixed operator、constant）。推論期把讀數當成單一次最佳化的目標標 iterative search / optimization。

### 路線分界（第二十一輪新增）

- **C8：** 收監控器讀數在**訓練期**回饋給模型的 loop：23 個中 17 個把讀數放進訓練 reward 或 loss，另 5 個用讀數篩資料或 rollout、修補環境、觸發重置、改重試提示（baker-patch、x2604.16242、x2611.09828-2、x2603.15655-2、x2609.24243-2）。推論期（U1 以 inference 開頭）依監控讀數拒答、abstain、選答案或重問的 loop 歸 **C7**（2026-11-22 使用者決定；共 24 個 loop 由 C8 改 C7：SafeSwitch 由重標裁定、其餘 23 個由 patch29 依規則）。例外：rlfr-m 的 U1 為 training＋inference，在生成中依 probe 門檻觸發介入，仍留在 C8。

### R1、U2 的寫法（網頁分類函數要認得）

- R1 以 family 字首開頭，細節放括號：`linear direction (difference-in-means …)`、`linear direction / probe (trained probe: …)`、`sparse dictionary (SAE …)`、`gradient / perturbation attribution (…)`、`decomposition attribution (LRP …)`、`training data attribution (…)`、`causal intervention / localization (…)`、`logit lens–style (…)`、`internal statistics (…)`、`internal-state uncertainty statistics (…)`、`nonlinear probe (…)`、`model-as-judge (…)`、`architecture-built-in (…)`。
- U2 family 第十九輪新增 `affine map / adapter / flow`。
- R4 一律由 `handoff/checks/audit.py` 的 `r4rule` 從 R1、V1 決定（合併腳本會自動重算）。

### G1、等級

- G1：safety、factual（含幻覺）、fairness、privacy / unlearning、shortcut / OOD 優先；否則 controllability（屬性控制）、general capability（任務表現）、efficiency。
- A：method 與全部實驗表讀完；B：method 加主表；C：只核實機制、數字只在圖中或全文讀不到，不計入統計。

---

## 5. 檔案位置（本機：<OLD_WORKSPACE>）

| 檔案 | 用途 |
|---|---|
| `xai/data/loops.json` | **主資料**：1,265 個 loop，每個 36 欄 |
| `xai/archive/data/loops.r18.json`、`loops.r19a.json`、`loops.r19.json`、`loops.r20.json`、`loops.r21a.json` | patch26、27、28、29、30 執行前的備份（r1–r17 的備份在舊環境，沒有帶過來） |
| `xai/data/patch2.py`～`patch30.py`（沒有 patch8.py） | 每一輪的資料修改腳本；patch26（第十九輪）、27（附錄核對與題名）、28（第二十輪合併）、29（第二十一輪重標修正與 C8）、30（FiNE 升 A、MNEME 移出） |
| `xai/data/r20_rows.json`、`r20_excluded.json`、`r20_screen.json`、`r20_review.json` | 第二十輪：收錄列、排除清單、全部初篩候選、核對與裁定統計 |
| `xai/data/gemini_all.txt`、`agree.py`、`agree_out.json` | 第十輪 Gemini 重標 |
| `xai/data/gemini2_all.txt`、`blind2_all.txt`、`gemini2_blind_prompt.md`、`gemini2_sample.json`、`agree2_out.json`、`agree2_adjudication.json` | 第二十一輪重標：原始輸出、提示、樣本、κ、分歧裁定 |
| `xai/papers_section.html` | 第 05 節原始碼（進度、排除、篩選、交叉表卡片） |
| `xai/papers.js` | 第 05 節的表格、篩選、交叉表、統計句、排除清單；分類函數 pfam、rfam、u2f、g1f、locf |
| `xai/index.v3.html` | 網頁其他各節的原始碼 |
| `xai/integrate.py` | 組裝腳本：讀 index.v3.html，注入第 05 節、loops.json、prelim.json、r20_excluded.json、papers.js，輸出 index.html（LF 換行） |
| `xai/index.html` | 組裝後的完整網頁（約 5.3 MB，就是 artifact 的內容） |
| `handoff/archive/legacy-v4/exports/loops.csv` | 全部 loop，UTF-8 BOM，可直接用 Excel 開 |
| `handoff/archive/legacy-v4/exports/loops_v4.xlsx` | Excel 版：README、loops、fields、excluded_r20、screened_r20、agreement |
| `handoff/export_tables.py` | 產生上面兩個檔（需要 openpyxl；本機已安裝） |
| `handoff/checks/audit.py` | 資料一致性檢查（第 8 節） |
| `handoff/checks/linkcheck.py` | 連結／題名核對（DataCite、Crossref） |
| `handoff/checks/chk_browser.js` | 瀏覽器內的渲染與篩選檢查（取代舊的 Playwright 腳本） |
| `handoff/checks/r20_stats.py` | 頁面文字與本文件用到的統計數字 |
| `handoff/checks/appendix_check_r19/` | 第十九輪附錄核對的 15 個結果檔 |
| `handoff/checks/regrade_r21/` | 第二十一輪 FiNE、MNEME 重讀結果 |
| `handoff/checks/claims_review_r21.json` | 發布前對頁面文字與本文件的對抗式核對：39 個發現、32 個經反駁後成立（已全部處理） |
| `handoff/checks/audit_after_r21.txt`、`linkcheck_r19.txt`、`linkcheck_manual_r19.txt`、`linkcheck_r21.txt`、`patch29_log.txt` | 本次檢查與修正的輸出 |
| `handoff/round20_tools/` | 第二十輪的工具（檢索、去重、下載、HTML 轉文字、manifest、驗證、合併）、給子代理的說明（`briefs/`：BRIEF、READ、SCREEN、APPX、VERIFY、JUDGE、BLIND_PROMPT）與檢索結果（`search/`） |
| `.claude/launch.json` | 本機靜態伺服器 `xai-static`（port 8765），內建瀏覽器開 `http://localhost:8765/index.html` 預覽；`xai-dump`（port 8766）是第二十二輪讀取原文用的暫存伺服器 |
| `handoff/design_v6_2026-11-23.md` | **第六版分類標準**（設計定稿草案，尚未實作） |
| `handoff/boundary_list_v6_2026-11-23.md` | 第六版逐列邊界清單：機制邊界 110 個 loop、閉合度邊界 50 列、閉合度重判候選 300 列（由 `handoff/checks/v6check_r22/make_boundary.py` 產生：`python -X utf8 make_boundary.py . ../../boundary_list_v6_2026-11-23.md boundary_summary.json`，在該資料夾執行） |
| `handoff/archive/design/taxonomy_review_2026-11-22.md`、`taxonomy_references_2026-11-23.md` | 舊分類的評估；分類法標準與各社群分類的文獻搜尋 |
| `handoff/archive/design/design_v5_2026-11-22.md`、`archive/design/design_v5_review_2026-11-23.md`、`archive/design/codebook_v6_codes_draft_2026-11-23.md` | 第五版草案、第五版盲測與審查、代號草案（都已被第六版取代，保留作紀錄） |
| `handoff/checks/refs_r22/`、`taxo_r22/`、`v5test_r22/`、`v6check_r22/` | 第二十二輪的原始輸出：文獻查核、分類評估、第五版盲測與三方審查、第六版三方檢查（84 項意見與試算程式） |
| `xai/data/patch31.py` | 第二十二輪重讀結果的套用腳本（已寫好、**尚未執行**；依第四版 36 欄格式寫的，實作第六版時要改寫）。備份會寫成 `loops.r21.json`、`r20_excluded.r21.json` |

注意：第二十輪讀過的原文（HTML／文字檔）與每篇的 rows／verify／judge JSON 放在 session scratchpad（暫存，重開機可能消失）；合併後的結果已寫進 `xai/data/r20_*.json` 與 loops.json。要重跑合併，需要這些暫存檔或重新產生。

---

## 6. 修改流程（照這個順序，本機 Windows）

1. **改資料：** 寫一支新的 `xai/data/patchNN.py`，開頭先備份 `loops.rNN.json`；新 loop 必須有 36 欄（用 assert 檢查）；R4 用 `r4rule` 算。
2. **改文字：** 第 05 節改 `xai/papers_section.html`（「核實進度」加新的一輪、更新「還沒做的部分」與排除段）；其他節改 `xai/index.v3.html`；改到 integrate.py `rep()` 比對的文字要同步改 integrate.py。
3. **組裝：** `python xai/integrate.py`（直接讀 index.v3.html，不必先複製）。
4. **檢查：**
   - `python handoff/checks/audit.py`（第 8 節）。
   - 預覽：內建瀏覽器 `preview_start` 名稱 `xai-static`，開 `http://localhost:8765/index.html`，把 `handoff/checks/chk_browser.js` 貼到 javascript 工具執行，並讀 console 錯誤；再用 mobile（375）寬度看 `scrollWidth` 是否等於視窗寬。
   - `python -X utf8 handoff/checks/linkcheck.py > handoff/checks/linkcheck_rNN.txt`（約一小時；一定要加 `-X utf8` 或 `PYTHONIOENCODING=utf-8`，否則本機 Python 在輸出導向檔案時用 cp950，遇到「SchröMind」等題名會中斷）。
5. **匯出：** `python handoff/export_tables.py`。
6. **發布：** Artifact 工具 `action: "read"` 線上版本並逐行讀完存下的 HTML，再以 `url`＋`file_path: xai/index.html` 發布。
7. **寫死的句子：** papers.js 的 obfuscation 句已改成由資料自動列出做過檢驗的 loop；第 05 節「最常見 pipeline」的說明文字與各輪進度條目仍是手寫，資料變動後要重看。

### 6.1 第二十輪的流程（可重跑）

`arxiv_search.py`（查詢）→ `dedupe.py`（和現有資料去重）→ 子代理依 `briefs/SCREEN.md` 初篩 → `fetch_papers.py`（arXiv HTML → `h2t.py` 轉文字；設環境變數 `MAYBE=1` 才會納入 maybe）→ `manifest.py`（每 4 篇一組；同樣用 `MAYBE`）→ 子代理依 `briefs/READ.md` 標註（寫 rows/<id>.json）→ 依 `VERIFY.md` 獨立核對（verify/<id>.json）→ 有 error 才依 `JUDGE.md` 裁定（judge/<id>.json）→ `validate_rows.py` → `collect_rows.py`（套用裁定、正規化 R1 寫法、重算 R4、人工一致性修正）→ `patch28.py` → `patch29.py` → `patch30.py`。標註、核對、裁定用 Workflow 工具並行（每個工作流程最多 10 個代理）。重跑合併前先 `cp xai/archive/data/loops.r19.json xai/data/loops.json`（patch28 會重新備份）。中間檔（rows、verify、judge、papers）在 session scratchpad，重開機可能消失；第二十輪的最終結果已在 `xai/data/r20_*.json`。

---

## 7. 工具與限制（本機環境，2026-11-22 實測）

- **網路：** shell 可以直接連 arXiv（HTML、PDF、API）、Crossref、DataCite（舊環境不行）。arXiv 請保持每次請求間隔約 3 秒。
- **OpenReview：** API 要求人機驗證（`ChallengeRequiredError`），不要繞過；在使用者的 Chrome（Claude in Chrome）可以直接開 forum 頁讀題名與 venue。
- **內建瀏覽器：** 不能開 `file://`；用 `.claude/launch.json` 的本機伺服器。
- **Gemini：** 在網頁自行開 arXiv 連結讀不到全文（HTML 失敗、PDF 只讀前 4 頁），會拒絕標註。可行做法：在使用者的 Chrome 用 `file_upload` 把 PDF（每次合計 < 10 MB）附到 Gemini，再用 JavaScript `document.execCommand('insertText', …)` 填入提示（Chrome 的 form_input 不支援它的 contenteditable）。第二批上傳後頁面曾停止回應；送出前要等上傳完成。內建瀏覽器的 Gemini 在窗格隱藏時曾無聲失敗。
- **子代理：** Sonnet 曾因「請把剛才的輸出原樣寫進檔案」觸發安全機制誤判（reasoning_extraction）；做法是一開始就叫子代理直接寫檔。
- **Python：** 沒有 Playwright；pypdf 第二十二輪已安裝；有 `pdftotext`（Git Bash）。openpyxl 已裝。
- **ACM DL、AAAI、Wayback：** 與上一版相同（不要繞過 bot 防護）。

---

## 8. 自動檢查：現行結果

`python handoff/checks/audit.py` → `handoff/checks/audit_after_r21.txt`：

- 1,265 個 loop；`pi3-vs-R2` 18 個（17 個 L2＋p97，第 4 節「例外」，已逐一確認保留）、`grade-vs-text` 6 個（p97、x2604.09364-2、x2605.24977、x2610.15227-2 是論文本身沒給部分數字；blockem、x2606.08454 只缺部分次要數字；主結果都有數字）。先前同類的 p145 與 fine 已在第二十一輪重讀處理。
- 其餘類別（dup-id、fields、empty、enum、year、period、venue-year、link、vocab-*、obf-missing、N-field）都是 0；R4 規則不一致 0。
- audit.py 本次的變更：預設讀本機路徑；u2f 加 `aff` 類。

連結核對：見 `handoff/checks/linkcheck_r21.txt`（全部 1,265 個 loop）與 `linkcheck_manual_r19.txt`。結果摘要：1,246 個題名相符；8 個不符逐一以 arXiv API 確認——GSS、DRIFT 是 arXiv 改版改題名（列中已記兩種題名），另 3 篇（6 列）原記的是論文內文題名，已改用 arXiv 登記題名並註明內文題名；11 個沒有 DOI 的連結（OpenReview 4 個連結、6 列經 Chrome；其餘 5 個以 curl 取頁面標題）都相符。第二十一輪補讀的 x2607.28590 另外單獨核對，相符。第十九輪的 290 列：264 個以 DataCite、14 個以 Crossref、1 個以 ACL Anthology 頁面、11 個人工。

瀏覽器檢查（2026-11-22）：無 console 錯誤；`#pp-n` 1265、`#pp-nstat` 1237、`#pp-nc` 28、`#pf-count` 1265／1265；R4＝contrastive 篩選 176 個（含 C 級 6 個；A／B 為 170），再加 U7＝output 為 5 個；桌面與 375 px 寬都沒有水平溢出；第二十輪排除清單 8 類 267 篇；obfuscation 表 117 列。

---

## 9. 還沒做的事（依優先順序）

> **最新接續狀態請見 `handoff/HANDOFF_CONTINUE_2026-12-02.md`（及 `2026-12-01` 版）**：第 24 輪 1,723 篇論文已於 2026-12-01 全數完成並正式合併入 `xai/data/loops_v6.json`（3,352 列），亦已完成 5% 稽核、引用數／CORE／SJR 排序、第 03 章常駐多層排序與 2,306 列 `P1–P3`／`E` 繁體中文化。下方為 2026-11-26 前之歷史待辦紀錄，供追溯參考。

### 第二十一輪歷史待辦

0. **第二十二輪（進行中）：** 依 `design_v6_2026-11-23.md` 第 14 節的工作順序：(1) 實作第六版手冊與推導程式（使用者第五批決定 P1–P5 已寫入設計檔、CODE_V6、codebook.py、derive.py、make_boundary.py 並重跑，寫入後核對（1 個代理）的修正也已寫入並重跑；批次檔用修正後的 `xai/v6/prep_batches.py` 重產；merge_v6.py 仍未正式重跑：核對時曾誤觸發一次，`xai/data/loops_v6.json`、`excluded_v6.json` 已還原、`excluded_loops_v6.json` 已移出，`handoff/checks/r23_code/merge_report.json` 是誤觸發的輸出，見設計檔附錄「第五批決定寫入後核對」）；(2) 資料遷移：自動填代碼欄，套用邊界清單 A、B、E 表不需重讀的判定；(3) 讀原文：只讀邊界清單標重讀的列、C 表候選、E 表標重讀的列與新欄位推不出的列（不做全面重讀，也不恢復排除論文重讀與頁面審查，使用者 2026-11-23 決定）；(4) 一致性檢驗：同一模型的兩個獨立代理（第四批 D7）；(5) 重建網頁並發布；(6) 擴大檢索。下列暫停中的工作流程依使用者決定不再續跑，只留作紀錄（同一 session 才能用 resumeFromRunId 續跑；換 session 要依說明檔重開）：loop 重讀 `wf_ef03dd8a-4b3`（355 批完成 18 批）、排除論文重讀 `wf_fa039b9c-ed9`（67 批完成 40 批）、頁面審查 `wf_674dcaff-3ef`（18 個單位完成 11 個）。重讀說明 RECHECK.md、RECHECK_JUDGE.md、EXCL_RECHECK.md 與已完成的批次結果在 session scratchpad（暫存），說明檔依第四版 36 欄與 C1–C8 寫。網頁另有待修：淺色主題對比（`xai/index.v3.html` 已改色、未組裝）、papers.js 分箱錯誤、13 個 venue、2 個題名、GA2M 引用、3 篇可能漏收（見設計檔第 13 節）。
1. **2026 年剩下約 1/3：** 需要新的查詢詞或其他來源（OpenReview、ACL Anthology、CVF、會議論文集）。停止規則沿用：新一批合格論文中已在表的比例達約 80%、一批 4 次搜尋新增不超過 1 篇。
2. **2024–2025 年的系統檢索（已決定做，見 2.1「擴大檢索」）：** 先發布第六版網頁，再分批補檢索並再發布（設計檔第 14 節第 6 步）。目前 2026 年佔 80%（989／1,237），2024–2025 只依四份綜述（Zhang、Cai、Lee、Wehner）與先前各輪搜尋，跨年份比較受取樣差異影響。用同一套 `round20_tools` 改日期範圍即可；規模估計 2024–2025 可能各有數百篇。
3. **一致性檢驗：** 使用者表示沒有人類標註者，依第四批決定 D7 用同一模型的兩個獨立代理（設計檔第 10 節）；量的是規則本身的歧義，不是人類信度，也不是跨模型一致性，版本維持 draft。
4. **C 級 28 個：** 結果只在圖中或全文讀不到，可從圖讀數或找作者版本。另外，第二十輪以前的 288 個 A／B 列中約 117 個只記數字、沒標表或圖編號，可補。
5. **附錄：** 第十九輪只抽 15 個 B 級 loop 核對附錄；第二十輪的核對以主表數字為主。
6. **venue：** 第二十輪新收論文的 venue 只依 arXiv comment 或論文自述，沒有查正式發表版本（之後可用 Crossref／DBLP 補）。
7. **網頁大小：** index.html 約 5.3 MB（資料內嵌），手機載入較慢；若再擴充，考慮把 loops.json 改成 artifact 的附屬檔案。

---

## 10. 各輪摘要

| 輪 | 內容 |
|---|---|
| 1–4 | 建立 codebook，逐篇讀原文，新增 F1 framing 欄 |
| 5 | 專門補收 L1／L2 閉環論文 |
| 6–7 | 複核只依題名與摘要排除的論文；讀前兩輪讀不到的原文 |
| 9 | 補實驗數字 |
| 10 | Lee et al. 候選；Gemini 獨立重標、算 κ |
| 11–12 | Lee et al. 剩餘候選；Wehner et al. 的 adaptive 方法 |
| 13 | 年份規則；新增 R4、U7；C 級不計入統計 |
| 14 | Arditi et al. 移出本表 |
| 15 | 13 個 C 級升為 B 級 |
| 16–17 | 讀完兩篇綜述剩下的候選；自行搜尋，新收 16 個 B 級 |
| 18 | 全面複查（audit.py） |
| 19 | 交接後第一輪：本機組裝流程；R1 字首與 U2 新類；SARM（C）、Explanation Regularisation（A）、LRP pruning（C3 C 級＋C4 B 級）；PRISM 升 B 並加 variant；Persona Features 移出（pure diagnosis）；附錄抽樣 15 個（106 項 E 主張中 104 項相符，14 個升 A）；290 個連結核對題名（DataCite 264、Crossref 14、ACL 頁面 1、人工 11） |
| 20 | 2026 系統檢索：3,432 篇 → 初篩 1,053 篇 → 全部讀原文，新收 786 篇、976 個 loop（含第二十一輪補讀的 1 篇）、排除 267 篇；每篇獨立核對、92 篇裁定 |
| 21 | 第十輪重標之後到第十九輪的 loop 抽 20 個獨立重標（Gemini 5、盲標 Claude 15），改正 5 個欄位；推論期監控閘門改 C7（共 24 個）；發布前對抗式核對頁面與交接文件（32 項修正）；FiNE 升 A、MNEME 移出；補讀 2607.28590；全部連結再核對 |
| 22（進行中） | 全部 loop 與排除論文重讀（暫停）；評估舊分類；查分類法標準與各社群分類；第五版設計與盲測（機制 κ 0.97、閉合度 0.89）；第六版設計（`v6.0-draft5`）寫入 51 條缺口、第三～五批 22 項、第六批 R1–R22 與第七批 R24-1/2/3 決定；`r25_recode` 164/164 批重標完成（核對 0/164）；`r25_agree` 30/30 批補齊（`a00–a27` Opus、`a28–a29` Gemini Pro），初步 κ：`mech` 0.981、`R1` 0.962、`π3_L2` 0.987、`π3_derived` 0.958 |
| 24（手冊完成交付） | 交付並通過第 24 輪執行手冊與工具驗證（未執行 1,723 篇正式閱讀）：完成第一次試做（`r015`、`r022`、`r230` 14 篇）仲裁彙整 `audit/SUMMARY.md`、依 R1–R22 與 10 項 `instruction_issues` 修訂手冊／`RULEPACK_V6.md`／程式並產出 `examples_v6.json`；再以 `flash` 試做 `flash_v2`（`r002`、`r206` 10 篇，收錄 10/10、書目 35/35、引文 7/7、`E` 48/48）找出 1 項 `instruction_issue` 與 R24-1/2/3；寫入第七批決定 R24-1/2/3、重產 `RULEPACK_V6.md`（`--check` = `OK`）並補入查閱公開程式碼指示後，以 `flash` 重驗 `flash_v3`（`r001` 4 篇／5 loop）＋稽核（`audit_flash_v3.json`、`SUMMARY_flash_v3.md`）：**收錄 4/4、拆列 4/4、核心 80/80（`mech`/`R1`/`π3` 0 誤）、書目 25/25、引文 4/4、`E` 24/24、`qa_r24` 0 ERROR、`cause = instruction` 0 處、`rule_issues` 0 項，全數通過 §4.2 門檻** |

| 24（已完成合併） | 完成 356 批（1,723 篇：收錄 1,424、排除 299）閱讀／核對／裁定、第八至十批規則修訂（`T01–T45`、`S01–S30`、`Q01–Q17`、`R01–R89`、`X01–X17`、`U01–U25`）、高信心重判（第 24 輪 736 篇＋舊輪次 201 篇）、5% 稽核（86 篇，收錄正確率 97.7%）與正式合併（`loops_v6.json` 3,352 列） |
| 26（網站排序與繁中化） | 整合 Codex 文案（1,060 列）＋第 24 輪新列；第 03 章新增引用數／CORE／SJR 排序篩選、解耦 11 維度 5 層常駐多層排序、卡片摘要與桌面／手機表格修正；將 2,306 列英文 `P1–P3`／`E` 譯為繁體中文（保留英文專有名詞） |

---

## 11. 發布紀錄

| 日期 | 版本 | 內容 |
|---|---|---|
| 2026-11-22（舊環境） | `1795318620-b308` | 第十八輪 |
| 2026-11-22 | `1795349220-bd62`（第 31 版） | 第十九～二十一輪 |
| 2026-11-26 | `3ad11b50`（Cloudflare Pages） | 第 32 版（1,328 列、Codex 逐列核對） |
| 2026-12-01 | `3e4dd35c`（Cloudflare Pages） | 合併第 24 輪（3,352 列）、引用數／CORE／SJR 排序 |
| 2026-12-02 | `e3f08777`（Cloudflare Pages）＋ [GitHub Pages](https://nchu-orange-lab.github.io/XAI-search-website/#ch=explorer) | 2,306 列 `P1–P3`／`E` 繁中化、常駐 5 層解耦排序、2,395／2,397（99.92%）引用數 |

2026-12-02 最新網站建置（`handoff/checks/r26_site/build_rank/`）與詳細驗證紀錄見 `HANDOFF_CONTINUE_2026-12-02.md`。ChatGPT Site（`xai-survey-v6`）與 Claude Artifact 第 32 版仍待對應端同步更新。
