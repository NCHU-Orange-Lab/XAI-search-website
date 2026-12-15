# 2026-12-15 每週收錄 w20261215_b 疑義裁定

使用者於 2026-12-15 授權審查者自行決定本批 29 項疑義。原則沿用同日裁定：規定不要太死，不新增一律收錄或一律排除的硬性條文，依原文是否提供足夠證據逐案判斷。

除下列兩篇 `rule_pending` 改列 `candidate` 外，其餘各項一律採審查者在疑義中寫明的「本次暫採」讀法，判定與欄位值不變；正式列中已列入 `uncertain` 的欄位維持標記。這些裁定是個案處理，不構成通則；之後遇到同類個案仍依原文證據逐案判斷，可引用本檔作為先例。

## 2611.32227

- 疑義：G08 第三點的例示為座標 token、中介感官文字描述與 latent step logits，未直接列出「模型在同一次生成中自述的 rationale 重要度分數」。本篇依 G08 與 #021 以 read.09 正式收錄並把 R1 列入 uncertain；此類自述分數驅動解碼加權時是否一律歸 read.09，請裁定。
- 裁定：採審查者本次暫採的讀法，維持 `formal`。

## 2611.32600

- 疑義：GCA 的 concept 維度沒有 concept 標註監督，名稱為訓練後指派；本列仍依模型結構本身提供的 concept 層記 read.13。另 §5.3.3 的 gate 以最終輸出層級的公平性目標學得，沒有依讀數挑選 concept；本列依 2026-12-15 裁定第 2 項比照收錄。若使用者認為無標註的 latent concept 層不屬 read.13，或此類 gate 應依 G04／G07 處理，本篇應改列 candidate。
- 裁定：採審查者本次暫採的讀法，維持 `formal`。

## 2611.32823

- 疑義：概念瓶頸的概念機率每次推論都經固定門檻組成 plan 放入下游生成模型的 prompt，下游模型同時保有影像特徵，且原文沒有無 plan 的對照。此類「概念層經門檻後固定餵入下游生成器」的資料流，應視為合格 loop（read.13 加 mech.07，本次採用），或依 G06 排除項 (i) 視為架構內建資料流，現行條文未明示。本篇暫依前者以 formal 收錄，V1 記 architecture guarantee。
- 裁定：採審查者本次暫採的讀法，維持 `formal`。

## 2611.33037

- 疑義：S02、R27、R28 的條文以 T2I diffusion 的 noise prediction、去噪步之間的 sampled latent 與 action denoiser 為例。本篇的 denoiser 輸出是凍結 VFM（DINOv3）表徵空間中的 clean prediction，讀取工具是以標籤擬合的 linear probe，之後還要經 decoder 才成影像。本次比照上述條文視為每步輸出層級並記 criterion-1、列候選；若使用者認為 representation-space generator 的 clean prediction 應算系統內部表徵（read.05），需改判正式收錄。
- 裁定：採審查者本次暫採的讀法，維持 `candidate`。

## 2611.33358

- 疑義：oracle correction（Supp. §S9.5、Table S13）依每張影像的真實類別挑出軸並換成該類別的平均證據。第八批決定 S05 收錄 concept bottleneck 以真值模擬的概念修正，G10 (iv) 則把需要測試真值的讀數記為 criterion-2。本篇依 G10 (iv) 未立列，請確認以類別真值（非概念真值）修正軸證據的情形是否適用 S05。
- 裁定：採審查者本次暫採的讀法，維持 `formal`。

## 2611.35253

- 疑義：2611.35253：SAE 特徵抑制式 unlearning 的成效只以 forget set 與 retain set 上語言模型 loss（附錄表 5 稱 perplexity）的變化及其比值 selectivity 量測，未報生成內容或答對率。B01 末句（U06）把只量 perplexity 視為 pure diagnosis，本次據此列候選。但此處的介入是方法本身的 unlearning 操作而非讀數的因果驗證，forget set loss 上升是否可視為 unlearning 的任務指標而改為正式收錄（F1 = analysis，read.07、mech.05、L0），請使用者裁定。
- 裁定：採審查者本次暫採的讀法，維持 `candidate`。

## 2611.35273

- 疑義：T22／R41 分界：§3.3 以逐元件 mean ablation 量『creativity 分數下降』排序取 top-10，之後正式寫入也是同一元件的 mean ablation，但評的是另一行為（factual QA 的 EM）並有 200 個隨機元件對照。T22 把『試做與正式寫入相同、以任務輸出指標選設定』視為掃描（不記 read.08）；本案選元件用的指標不是被改善的目標指標，而是另一行為的元件因果效應。本次暫依 read.08 定義收錄第一列並把 R1 列入 uncertain；若裁定屬 T22 掃描，第一列應移除，論文仍以第二列（steering）正式收錄。
- 裁定：採審查者本次暫採的讀法，維持 `formal`。

## 2611.36367

- 疑義：G08 的 read.12 列有「工具軌跡」與「同一模型以獨立呼叫扮演評審／反思角色」。本篇 reflection agent 以獨立呼叫評讀的是外部力場模擬器對候選結構的計算光譜與目標光譜的差異（exploitation 另附 design agent 的理由），其輸出再驅動 router 與下一輪提案。此類「LLM 反思外部模擬／工具回饋、診斷對象為外部候選解而非模型推理」是否算 read.12，G08 與 G04／G05 的分界未明示；本次依 G04／G05 判為無合格讀數並列 candidate，請使用者裁定。
- 裁定：採審查者本次暫採的讀法，維持 `candidate`。

## 2611.38668

- 疑義：2026-12-15 裁定第 2 項規定「凍結特徵上新訓練的分類器本身是主結果中交付任務預測的被評估模型時依 R09 正式收錄」，該個案另有學得的 gate 篩選輸入特徵。本篇的 probe 式 reward model 同樣是主表中交付排序預測的被評估模型，但沒有 gate 或其他寫入，讀數的平均值就是模型輸出，被排序的是 benchmark 既有回答。本次依 T21 句與 G05 推論階段句列候選；若該裁定也涵蓋「probe 輸出本身即任務預測、無其他寫入」的模型，本篇應改為正式收錄（read.05、候選選擇）。請使用者裁定此分界。
- 裁定：採審查者本次暫採的讀法，維持 `candidate`。

## 2611.39487

- 疑義：G05 適用範圍：Transplant 的 tumour locator 是 CONCH 的 zero-shot 文字提示打分，而 CONCH 同時是 PathSleuth 的凍結 patch 特徵抽取器。G05「同一系統」第 (ii) 項（多模態模型自身內建的凍結模態編碼器）寫在推論階段條文下；訓練階段條文與 R16 則把現成外部模型的 pseudo-label 一律記 criterion-1。本篇依訓練階段條文列候選。若第 (ii) 項也適用於資料與訓練階段，Transplant 設定（表 4 Donor 欄、表 E1 的 C、D 兩列）須重查是否立正式列。
- 裁定：採審查者本次暫採的讀法，維持 `candidate`。

## 2611.39710

- 疑義：閉式 Gaussian optimal transport 的歸類：寫入映射由來源與目標類別的平均、covariance 以閉式算出（式 2、式 3），沒有以 loss 擬合。本次依第九批決定 R21（對比統計直接構成寫入值）與 T32 句記 read.04 正式收錄。S07 句把 affine transport 列為擬合寫入映射的例子並記 criterion-4，閉式 covariance transport 是否仍屬 R21 的範圍需確認。另 ERASE 的目標位置由 head 權重列推估而非實際類別統計，是否影響 read.04 的認定亦請一併裁定。
- 裁定：採審查者本次暫採的讀法，維持 `formal`。

## 2611.40293

- 疑義：π3 判定：frame 或 clip 在推論前以梯度步最佳化，loss 由 read.04 方向上的投影差構成，每步在含當前擾動的輸入上重算 activation。4.2 STEP 2「推論期校準依序建構」是否涵蓋這類以讀數定義 loss 的梯度最佳化步驟（記 L2、iteration），或應視為事先決定的固定輸入（L0），條文未明示。本列暫依字面記 L2 並列 uncertain。
- 裁定：採審查者本次暫採的讀法，維持 `formal`。

## 2611.40604

- 疑義：relevance 分數是在被控模型內建 text encoder 的 embedding 上，對來源 caption 與固定參考提示兩組樣本計算的 kernel density 比值。現行條文有「kNN 等非參數分類器記 read.06」與「對兩個以上有標籤群組只算相似度記 read.04」兩句可對應，本次依前者記 read.06 並把 R1 列入 uncertain；此類以 prompt embedding 對各 adapter 訓練 caption 打分的路由是否一律視為合格讀數，請裁定。
- 裁定：採審查者本次暫採的讀法，維持 `formal`。

## 2611.41772

- 疑義：R1 類別：joint ridge regression 是把嵌入對概念標籤回歸（Z 對 Y），取係數列為概念方向。read.05 定義為「在激活上以標籤擬合分類或回歸參數的線性方法」（含閉式 ridge），read.04 為有標籤群組對比且未擬合分類參數。本列暫記 read.05 並列 uncertain，請裁定此類「激活對標籤回歸」的方向估計歸 read.05 或 read.04。
- 裁定：採審查者本次暫採的讀法，維持 `formal`。

## 2612.00787

- 疑義：R1b 分界：PCA 作用在 harmful 與 safe 兩個有標籤群組的 covariance 之和（原文稱激活差 X_harm − X_safe 的 covariance，§3.3 式 9），不含兩組平均差。這類方向應歸 read.04（在對比資料上算出的 PCA）或 read.10（covariance、PCA 類內部統計）？本列暫記 R1b = read.10 並列入 uncertain；R1 主值 read.04 與收錄判定不受影響。
- 裁定：採審查者本次暫採的讀法，維持 `formal`。

## 2612.01377

- 疑義：G06 收錄 (ii) 的但書列舉「常規 sim-to-real 領域適應 MMD/DANN」，排除 (iv) 列舉等向／多樣性等通用正則，均未明列 domain generalization 的類別條件 centroid 對齊與 center-loss 式類內緊緻化；RULEPACK 的 T11／R22 句則稱直接訓練被評估模型的 loss 中的內部統計算讀數（單一類別中心距離可對 read.10）。本篇依 G06 比照常規 domain alignment 判 criterion-1、列候選；若使用者認為此類以任務類別 centroid 進 loss 的正則應依 T11 正式收錄，需改判。
- 裁定：採審查者本次暫採的讀法，維持 `candidate`。

## 2612.01445

- 疑義：domain 標籤的群組位移是否屬 read.04：G06 收錄 (ii) 只列「有標籤受保護群組／偏見方向之去偏統計」並排除「常規 sim-to-real 領域適應 MMD/DANN」。本文為 domain generalization，以來源 domain 標籤計算 tangent-space 閉式平均位移（式 6–7），再用於 null projection 與 head 的不變性懲罰；既非受保護屬性，也非 MMD/DANN 式分布對齊 loss。請裁定此類 domain 位移方向是否算合格 read.04。
- 裁定：列 `candidate`。以 domain 標籤算出的位移先經閉式 SVD 初始化，再以 200 步 Adam 在 erasure 型約束下精修成每個 chart 的 null basis，屬學得映射（S07）；原文沒有單獨驗證位移方向，也沒有 tangent penalty 的單獨結果。與同批 2612.01377、2612.10541 的 domain alignment 個案處理一致。

## 2612.01445

- 疑義：S07 句與 R21 句／G07 例外的分界：null basis 由位移矩陣的閉式 SVD 初始化（式 15），再以 200 步 Adam 在 range／null 約束（位移能量比例屬 erasure 型 loss）與 smoothness 下精修，部署為固定的逐 chart projector，推論時依 query 的 quotient distance 混合。應依 S07 句記 criterion-4，或比照「閉式平均差」「讀數初始化並精修後固定部署」記 read.04、L0？G07 的例外原文限於單一固定 steering vector。
- 裁定：同上。

## 2612.01445

- 疑義：若前兩題裁定可收：head 的 tangent penalty（式 22）依 R22 句屬差異統計進入被評估模型的 loss，但 γ 搜尋格點含 0（表 4），原文未報告選中組態的 γ，亦無單獨結果；是否與 null projection 合為一列（依 T06 預設啟用元件）或僅記 detail，請一併裁定。審查者建議：若收錄，合為一列，R1 = read.04、π3 = L0，head 懲罰記 detail。
- 裁定：同上。

## 2612.06690

- 疑義：寫入方向 Ĝ 是對 edit 參數的 reward gradient，以一次 backward pass 在 scored completions 上估計後存成固定向量部署（RGS-1），未做迭代最佳化。RULEPACK「讀數界線」R52 稱梯度只當作對任務或輸出目標做最佳化的下降方向時不是讀數，R53 稱下降方向被儲存並在之後檢索重用時依 read.01 算讀數。一次算好、固定部署且未經檢索的單步 reward gradient 向量屬哪一句，條文未明。本篇另有 gate（read.05）與 leverage（read.01）兩個合格讀數，收錄與 R1、R1b 取值不受影響，僅 R1b 的依據待裁定。
- 裁定：採審查者本次暫採的讀法，維持 `formal`。

## 2612.07648

- 疑義：持續學習的 task router 以任務分類標籤在凍結特徵上擬合 LDA（read.05 明列「當分類器用的 LDA」），再由最高分類別推得任務歸屬並分流到各任務模組。本篇依 G07、U01、R47 把分類標籤視為任務目標，記 criterion-4、列候選。若使用者認為「任務歸屬」可算讀數目標性質，則 RouteDumb（表 1、表 3）可改立正式列。
- 裁定：採審查者本次暫採的讀法，維持 `candidate`。

## 2612.08237

- 疑義：remove_target 旗標：條文寫「以 unlearning 抹除（G1 為 privacy／unlearning）且對象有語意名稱」記 yes。本文屬 behavioral unlearning，只以推論期拒答控制輸出，原文寫明不從權重移除資訊。這類只拒答的 unlearning 是否算「以 unlearning 抹除」未見條文，暫記 no 並列入 uncertain，請裁定。
- 裁定：採審查者本次暫採的讀法，維持 `formal`。

## 2612.08664

- 疑義：post-hoc 權重合併的 edit_read：讀數在合併前的各 source specialist 上、以本次目標 partition 的資料算出，並決定本次合併的寫入量。條文的 per-unit 要求讀取發生在「被編輯的模型或同一作業中由它衍生的模型」，shared 限於「作業開始前就存在的其他模型」；被合併的原料模型屬哪一邊未明寫。本列暫記 per-unit、L1，並把 edit_read 與 pi3 列入 uncertain。
- 裁定：採審查者本次暫採的讀法，維持 `formal`。

## 2612.09098

- 疑義：跨模型轉移的讀數是否算同一系統：§4.3.3 的 model held out 設定（字典只在另外五個獨立訓練的模型上擬合，被 steer 的模型只以自己的激活擬合一個 orthogonal map）與 written-example／DoM transferred 設定（方向在另一個不同家族的模型上算出，再經共用座標系寫入）。§1 第 1 條與 G05 的同一系統清單未列「不同家族、經擬合的對齊映射連接」的模型，本次依現行條文未立列，只記於主列 notes。若裁定此類算同系統讀數，需補立 held out（read.07）與 transferred（read.04）兩列。
- 裁定：採審查者本次暫採的讀法，維持 `formal`。

## 2612.09298

- 疑義：G01 與 speculative decoding 的 drafter 路由（x2612.09298-s2）：probe 讀數決定每次呼叫使用哪個 drafter，原文明示 speculation 為 lossless、目標模型的 decode 輸出不變，只改變 decode 速度。G01 將「不改變模型輸出與參數之硬體排程／無損儲存重編碼」列為不納入正式迴路；RULEPACK §6 U2 則把「在生成前或生成中切換到另一個輸出頭、生成者或解碼器」列為 select candidate。drafter 選擇既非硬體排程也非儲存重編碼，但同樣不改變最終輸出。本次依 2026-12-15「逐案判斷」原則，因原文有獨立讀數、獨立消融與加速結果而暫立 s2 列；請裁定此類「輸出無損、只改計算路徑」的讀數驅動路由是否收錄。若裁定不收，s2 列改記於主列 notes。
- 裁定：採審查者本次暫採的讀法，維持 `formal`。

## 2612.09835

- 疑義：G10 忠實度評測排除與 T01 的分界：2612.09835 §3.3 以具名字典 code 的 donor–recipient swap 及梯度排序的 Top-K swap／deletion 介入凍結模型的 residual stream，報告資料集層級、雙向的 flip 數（表 8–11），但作者定位為 causal verification，主要指標是 code swap 重現 true-residual swap flip 的 recall／precision，並與 SAE 字典比較 flip 數。此類「以字典分解做 interchange swap 並統計 flip」應依 G10 第一點視為保真度檢驗（列 candidate），或依 G10 (ii) 的 T01 句正式收錄？
- 裁定：列 `candidate`。全文主體是字典建構（G02 第一點）；§3.3 的 swap／deletion 由作者定位為 causal verification，主指標是重現 true-residual flip 的 recall／precision，依 G10 第一點視為保真度檢驗。flip 以兩組預設答案 token 的平均 logit 差變號定義，未報全詞表 argmax 或生成指標，不另依 T01 立列。

## 2612.09835

- 疑義：G10 (ii) 的「離散預測翻轉率（argmax flip rate）」是否涵蓋本篇的 flip 定義：兩組預設單 token 答案集合的平均 logit 差（own-sense 減 opposite-sense）由正轉負即計一次 flip，未報全詞表 argmax 或生成結果。此定義算離散答案翻轉，或屬未解碼的 margin 位移（U06）？
- 裁定：同上。

## 2612.10541

- 疑義：per-device centring（推論時以裝置別平均 embedding 平移凍結 encoder 的輸出特徵，再交給分類頭）是否可算 read.04 加 add / subtract vector 的 loop：G06 收錄 (ii) 只就「去偏統計進入 loss」排除常規 domain adaptation（MMD/DANN），未明文涵蓋推論期、特徵層的裝置別平均／共變異數對齊（centring、CORAL）。本篇暫依 G06 與 G11 的精神列候選，請裁定此類設定的歸屬。
- 裁定：採審查者本次暫採的讀法，維持 `candidate`。

## 2612.03059

- 疑義：（審查者回報，未寫入輸出檔）主方法的訓練訊號是 CBM classifier head 權重算出的 per-concept importance（跨成員 cosine diversity 正則＋proximal-L1）；依 G06 排除 (iv) 判 criterion-1 列 candidate，或視為 read.13 讀數進入 loss 而正式收錄。
- 裁定：採審查者本次暫採的讀法，維持 `candidate`。
