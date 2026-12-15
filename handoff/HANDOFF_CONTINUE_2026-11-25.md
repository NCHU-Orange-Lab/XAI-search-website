# 接續交接檔（2026-11-25，最新進度）

- **工作區根目錄**：`<WORKSPACE>`
- **必讀順序**：本檔（最新進度與待辦） → `AGENTS.md`（專案操作規範與技術防雷） → `handoff/HANDOFF.md`（§1 專案總覽、§2 使用者固定要求原文、§2.1 歷次決定） → `handoff/design_v6_2026-11-23.md`（`v6.0-draft5` 正式條文）。
- **本檔目的**：讓任何接手的 AI（Claude / Gemini / Antigravity / Codex）不需猜測、不重做已完成工作、不漏掉任何待辦項目。

---

## 0. 使用者固定要求與紅線（務必嚴格遵守）

1. **語言與風格**：一律用**繁體中文**回覆，**專業術語直接用英文**（如 interpretability readout、steering、closed-loop、probe）；解釋淺顯不跳步驟；**只寫事實、所有數字與引文須有原文或工具輸出依據**，不寫主觀評價。
   - 2026-11-26 使用者補充：專有名詞的台灣譯名不確定時，先查國家教育研究院樂詞網，查不到就保留英文。
2. **決策與提問**：遇規則歧義一律交使用者決定，**絕不自創規則**；先查資料夾內檔案，解決不了務必詢問使用者。
3. **用量管制**：使用者額度有限，**啟動大型 workflow 或大量子代理（尤其是工作 B 剩餘 149 批）前，必須先告知預估代理數與分批節奏，取得使用者同意後再執行**。
4. **第 24 輪範圍紅線**：**1,723 篇新論文（356 批）不要執行正式閱讀**（使用者已明示只交付驗證過的手冊與工具，手冊已於 `flash_v3` 通過全數關卡）。
5. **安全與防爬紅線**：絕不代為輸入帳號密碼；絕不繞過 OpenReview / ACM DL / AAAI / Wayback / DBLP 的人機驗證或 bot 防護；不外洩使用者 email；arXiv 請求間隔 ≥ 3 秒。
6. **技術紅線**：
   - Windows 主控台預設 `cp950`，**所有 Python 指令一律加 `-X utf8`**。
   - **絕對不可在 Python 中 `import merge_v6`**（模組頂層就會執行合併並寫檔）；只能由 CLI 執行，且正式合併前必先加 `--dest <暫存路徑>` 試跑並檢視 `merge_report.json`。
   - **不可覆寫原始檔案**（直到工作 B 全部核對並確認無誤才正式合併覆寫 `xai/data/`）：`xai/index.v3.html`、`xai/data/loops.json`、`xai/papers.js`、`xai/papers_section.html`、`xai/integrate.py` 永遠不改，所有第六版網頁改動皆在 `xai/v6/` 並建置至 `xai/build_v6/`。
   - `handoff/fulltext_cache/`（含 `papers/`）只新增、不刪改既有檔案。

---

## 1. 全局進度總表（2026-11-25 磁碟實測狀態）

2026-11-26 更新。工作 B 已完成 164／164 批，1,372 列的 `check_batch.py` 為 0 ERROR。正式資料已合併、κ 已重算，並以正式資料重建 `xai/build_v6/`。線上 Claude Artifact 與舊轉址頁等待發布。

### 2026-11-25 交接快照

| 工作項目 | 目前狀態 | 剩餘待辦 |
|---|---|---|
| **A. 分類標準 `v6.0-draft5`** | **已完成並定稿**（51 條缺口＋第 3–7 批決定皆已入檔；`build_rulepack.py --check` = `OK`） | 無（除非工作 B 發現新規則歧義） |
| **B. 1,339 列依 draft5 重標・核對・裁判** | 重標 `out/` **164/164** 完成（0 ERROR）；核對 `verify/` **18/164**（`b000–b017`）；裁判 `judge/` **7 批**（`b000, b001, b004, b005, b007, b008, b010`）。**已完全結案 15/164 批**（`b000–b010`, `b013–b016`） | **剩餘 3 批只待裁判**（`b011, b012, b017`）＋ **146 批待核對與條件式裁判**（`b018–b163`）→ 見 §2.1 |
| **C. 模型間一致性檢驗（§10）** | **30/30 批（150/150 列）完成**（`a00–a27` Opus、`a28–a29` Gemini Pro 跨模型補齊）；初步 `kappa.json` 已產出（`mech` 0.981、`U1` 0.985、`R1` 0.962、`pi3_L2` 0.987、`pi3_derived` 0.958） | **等工作 B 正式合併後重跑 `kappa_agree.py`** 更新 `coder1_vs_data` / `coder2_vs_data` → 見 §2.4 |
| **R2 `2610.23421` 重判** | **已完成**（`include`，2 個平行 loop：`x2610.23421` inference `mech.05` `L1`、`x2610.23421-s2` training `mech.03` `L2`，已輸出至 `handoff/checks/r25_r2_recheck/merge_in/`） | 正式合併時加 `--extra-in` 併入，並確認從 `excluded_v6.json` 移除舊排除項 → 見 §2.3 |
| **R11 13 個持續學習列核查** | **待辦**（第六批 R11 決定核對 `behavior` 欄） | 正式合併前核對並視需要修訂 → 見 §2.2 |
| **D. 網頁重建（Google M3＋8 章一頁一章）** | **程式與設計已全面完成並通過靜態檢查＋桌面／375px 手機版瀏覽器驗證**（目前 `xai/build_v6/` 使用非破壞性預覽資料建置） | 等工作 B 正式合併＋重跑 `kappa_agree.py` 後，**以正式資料重跑 `integrate_v6.py` 建置最終版並驗證** → 見 §2.5 |
| **D-4. 線上發布與更新紀錄** | **待辦**（須等最終資料建置完成後於 Claude 端執行） | 發布第 32 版至 Claude Artifact、改寫舊轉址頁、更新 `handoff/HANDOFF.md` §3–§11 → 見 §2.6 |
| **E. 第 24 輪執行手冊（交付物）** | **已完成並通過 `flash_v3` 全數關卡**（`cause = instruction` 0、核心 16 欄 80/80、0 `rule_issues`） | **已完成；1,723 篇正式閱讀不執行** |

---

## 2. 尚未完成工作清單（請嚴格按順序執行，勿遺漏）

### §2.1 【最高優先】工作 B：`r25_recode` 剩餘批次核對與裁判

- 2026-11-26 接續進度：`b011`、`b012`、`b017` 已裁判，`b018` 的 8 筆亦已獨立核對與裁判。5 項 error 全數修正，4 項 debatable 依裁判手冊保留。磁碟現有核對檔 19 份、裁判檔 11 份。接下來從 `b019` 繼續，尚有 145 批待核對。
- 2026-11-26 額度斷點：5 小時額度已用 61%，預計台灣時間 05:01 刷新。依使用者指示停止 `b019–b021` 的核對代理，三批均未寫出核對檔。`b018` 為最後完整結案批次。刷新後先接續 `b019–b021`，優先讓原代理續做各自的批次。每小輪記錄實際用量，保留短期額度 40% 與週額度 25%。
- 2026-11-26 續跑進度：帳戶改為單一 7 天額度，這輪從已用 0% 到 1%，以較保守的 40% 剩餘額度作保留線。`b019–b021` 已核對及裁判，分別修正 10、5、7 項，`b019` 新增 `cirm-s2`。三批皆 0 error，`b020` 有 1 個既有 warning 已在 notes 說明。目前核對檔 22 份，裁判檔 14 份，從 `b022` 接續，尚有 142 批待核對。
- 2026-11-26 使用者取消 40% 額度保留線，要求繼續分批執行。若平台實際限制本輪工作，再以已寫入的核對與裁判檔記錄斷點。
- 2026-11-26 使用者確認 `π2` 和 `read.12` 的「另一個模型」以模型實例為準。同一實例更換 prompt 或任務角色仍屬同一模型。已同步設計檔、CODE_V6 與規則包，規則包檢查通過。適用案例為 `b022` 的 Skill-RAG。
- 2026-11-26 工作 B 接續：`b022–b025` 均已核對與裁判，四批合計 27 項修正、1 項維持原值，批次檢查均為 0 error、0 warning。Skill-RAG 補裁記 `π2 = fixed rule`、`R1b = none`。最後連續結案批次為 `b025`，後續批次以各自的核對與裁判檔為準。
- 2026-11-26 工作 B 接續：`b026–b029` 已核對與裁判，共 18 項修正，四批均通過 0 error、0 warning，連續結案至 `b029`。
- 2026-11-26 使用者確認 KTS（2406.15518）依 B12 增列 training loop，保留 inference loop。已同步設計檔、A 表、逐列索引與規則包，規則包檢查為 `OK`。`b030` 原 7 項及補核後 8 項均已裁判。新增 `kts-s3`（training、mech.03、L2、training step），保留固定 steering `kts` 與 probe 閘控 `kts-s2`。三列的實驗和限制有各自的合併資料，避免沿用舊 P2/P3。
- 2026-11-26 工作 B 接續：`b030–b033` 均已核對與裁判，共 35 項修正及 5 項維持原值，四批均為 0 error、0 warning。目前連續結案至 `b033`。`b031` 的 ASMR 非必讀，已查一手摘要，V1、V3 仍待全文確認。
- 2026-11-26 工作 B 接續：`b034–b035` 已各修正 5、8 項，均為 0 error、0 warning，連續結案至 `b035`。
- 2026-11-26 使用者確認 `b028` 的 WUMI Aware Security 依 SAE feature 的相對活化缺口分配更新量，`U2` 記 `scale / mask / reweight`，固定的範數還原寫 `U2_detail`。已同步設計檔、CODE_V6 與規則包，規則包檢查為 `OK`。`b028` 的附核及補裁另行完成後重新結案。
- 2026-11-26 工作 B 接續：`b036`、`b037`、`b039` 已各裁判並修正 13、15、7 項，皆 0 error；`b036` 的排除列 `x2601.03066` 有 1 warning，已於 notes 說明。`b038` 已核對，16 項 error 待裁。`b036` 的 LRP 依第一個主結果讓 `lrp-corr` 記 IOI circuit discovery，`lrp-corr-s2` 記 contrastive correction。
- 2026-11-26 合併程式已支援既有 `detail.name`，用暫存輸出確認 KTS 三列與 LRP 兩列的顯示名稱各自可辨，並維持舊資料的名稱回退。這次試跑尚見 16 筆 `problems`、20 筆 `missing`，需於工作 B 全數結案後依 §2.3 逐筆複核。已結案批次的 `b020:p42a` 與 `b036:x2601.03066` 都是已有 notes 的 warning。正式資料仍等待完整批次核對。
- 2026-11-26 `b038` 已裁判，修正 16 項，批次檢查 0 error、0 warning。另以 CLI 檢查全部 164 個 out 檔的結構，全部 0 error，有 14 批仍有 warning。此檢查涵蓋格式及推導，原文核對與裁判仍依批次另計。
- 2026-11-26 `b028` 的 WUMI Aware Security 已補裁並同步讀數、寫入步驟的說明，維持 `L2 / token`。9 項裁判全數與核對檔相符，批次檢查 0 error、0 warning。連續結案至 `b039`（40／164 批），後續由 `b040` 接續。
- 2026-11-26 `b040–b043` 均已結案，共修正 34 項、維持 2 項。`b042` 的 FIT filtering 已同步 `π1`、`π3` 說明，保留 selection / ranking、L2 round。`b043` 的 ANS 各自記外層 L0、內層 L1。`derive.py` 已同步 §4.2 的巢狀規則，讓 draft5 外層依自己的讀數推導閉合度；前後比對既有 1,339 列 draft4 結果均相同，draft5 有兩個外層列由 L1 改為 L0。
- 2026-11-26 `b044–b048` 已結案，各修正 11、6、12、7、2 項，均為 0 error、0 warning。連續結案至 `b048`（49／164）。
- 2026-11-26 `b049–b052` 已結案，共 25 項修正、3 項維持原值，皆為 0 error、0 warning。`b051` 已補裁 Personality 動態選層 `detail.R1` 的實作說明，依定稿及上游方法補上逐 prompt 的 logits L2 比較，保留 `read.08` 資格待議。
- 2026-11-26 `b053–b057` 已結案，共 51 項修正、3 項維持原值，皆為 0 error、0 warning。`b053` CASG+SAFREE 的官方實作補裁已完成。`b054` 的 HiCEM 已補 inference 與 RandInt training 兩列，兩列各有顯示名稱及 E／P 說明。目前連續結案至 `b057`（58／164），`b058` 已核對 10 項 error，等待裁判。
- 2026-11-26 `b058–b061` 已結案，各修正 10、15、9、8 項，批次檢查均 0 error、0 warning。`b058` 的 Deep-HiCEM 已補 RandInt 訓練及測試期概念修正兩列，保留 MLCS 概念監督原列。連續結案至 `b061`（62／164），接續 `b062`。
- 2026-11-26 `b062–b065` 已結案，各修正 8、8、18、16 項，皆 0 error。`b062` 的兩筆 Counting Circuits warning 已於各列 notes 說明，其餘三批 0 warning。`b064` 的 SafeSeek 依作者 code 記 inference／`ablate`／`L2 (token)`；`b065` 的 VisionToM 依兩路獨立讀寫記 parallel。連續結案至 `b065`（66／164）。
- 2026-11-26 `b066–b069` 已結案，共 30 項修正、1 項維持原值，四批皆為 0 error、0 warning。`b066` 保留 ROME 詞義編輯的原文不確定標記，arXiv 稿與公開匿名投稿稿的實驗層數不同。連續結案至 `b069`（70／164），接續 `b070`。
- 2026-11-26 `b070–b072` 已結案，各修正 8、14、8 項，皆 0 error。`b071` 的 CoSToM warning 已依作者程式更新 notes，分清 LoRA 掛載與實際梯度更新範圍。`b070` 已補 DACO 訓練初始化與 SHIFT pooled CLIP 兩列。`b072` 的 Disposition Distillation Arc3 依公開實作僅有模擬統計，按 criterion-2 排除。連續結案至 `b072`（73／164）。
- 2026-11-26 `b073–b076` 已結案，各修正 6、9、13、13 項，均為 0 error、0 warning。`b074` 已補 PGCM 的 RandInt training loop，`b075` 依標準 DPS 實作更正 attention 寫入、`ablate` 與 `L2 (token)`，`b076` 依 MASCing 逐步重算 router logits 的標準差改記 `L2 (token)`。連續結案至 `b076`（77／164）。
- 2026-11-26 `b077–b079` 已結案，各修正 15、17、16 項，批次檢查均 0 error、0 warning。`b077` 的 Counting 拆列 id 改為 `x2605.03258-s3` 並同步父列指向。`b079` 的四個變體名稱已與原文對應，暫存合併已確認能讀取 `detail.name`。連續結案至 `b079`（80／164）。
- 2026-11-26 `b080`、`b082` 已各修正 6、8 項並結案，批次檢查均為 0 error、0 warning。`b082` 的 Qwen-Scope Table 4 已追溯至 SASFT 正式版 Table 1，並註明來源歸屬。累計 82／164 批結案，`b081`、`b083` 已核對，裁判尚未落檔。
- 2026-11-26 `b081`、`b083`、`b084` 已結案，共 26 項修正、2 項維持原值，皆為 0 error、0 warning。`b081` 的 RAPO 依作者程式將獨立的 veil loss 判為 `loss term`。連續結案至 `b084`（85／164）；`b085` 已核對 9 項 error，等待裁判。
- 2026-11-26 `b085–b087` 已結案，共 27 項修正、1 項維持原值，皆為 0 error、0 warning。`b087` 依拆列規則保留 PCST／Top-25 的合併紀錄，`x2605.21994-2` 已併入原列並註明來源。連續結案至 `b087`（88／164）。
- 2026-11-26 `b088–b089` 各修正 7 項並結案，兩批均 0 error。VISTA 與 SAE-FD 各 1 warning，已逐列核對原文及現有 notes。連續結案至 `b089`（90／164）。
- 2026-11-26 `b090–b092` 已結案，各修正 7、14、10 項，批次檢查均為 0 error、0 warning。`b090` 的 EASE 依作者 verifier 程式補上標準答案和模型證據框的來源，`b092` 的 AnyEdit++ 區分決定選址的 surprisal 和直接用於權重寫入的 anchor key。連續結案至 `b092`（93／164）。
- 2026-11-26 `b093–b096` 已結案，各修正 7、9、11、7 項，皆 0 error。`b093` 的排除列及 `b095` 的 EDIT-RL 各 1 warning，逐列理由已在 notes 說明。`b096` 依正文判 TimpaTeks 無合格讀數，TimpaSteer 以設計消融附記。連續結案至 `b096`（97／164）。
- 2026-11-26 `b097–b099` 已結案，各修正 5、2、4 項，皆 0 error。`b099` 排除列 `x2606.14243` 的 warning 及原 notes 保留。連續結案至 `b099`（100／164）。`b100` 已核對 7 項待裁，並查得 Spatial PID 是已收錄 PID-AcT 的領域驗證，原 id 的合併有文獻與 notes 支持。
- 2026-11-26 `b100–b102` 已結案，各修正 7、2、10 項，批次檢查均為 0 error、0 warning。`b100` 直接核對 NV-Reason Figure 5 的等預算對照。`b101` 的 ORE 依作者程式確認在編輯作業中重讀更新後的表徵。CompressKV 主索引只收 `2606.24467`，`2508.02401` 是 arXiv 註明內容重疊的早期紀錄，保留在原來源說明。連續結案至 `b102`（103／164）。
- 2026-11-26 `b103–b107` 已結案，各修正 6、10、7、4、12 項，皆 0 error。`b104` 已增 TRACE 訓練概念介入列並在 P3 說明論文與程式差異。`b105` 的 HARC LoRA 更新範圍仍有 1 項已在 notes 說明的 warning。`b107` 已補裁 Bernoulli steering 的 `realization` 及 `static_equivalent` 為 `n/a`，warning 已消除，guard 對閉合度的影響保留待議。連續結案至 `b107`（108／164）。
- 2026-11-26 `b108–b110` 已結案，各修正 7、2、6 項，批次檢查均為 0 error、0 warning。`b110` 的 LB-Edit 已將 ACP 與 MAA 分列，保留各自名稱與 E／P。連續結案至 `b110`（111／164）。
- 2026-11-26 `b111–b114` 已結案，各修正 9、5、6、5 項，皆 0 error。`b112` 已恢復單一 MLP neuron 變體的原 ID `x2607.25907-s2`。`b113` 的 TLoRA 各列已補獨立 E／P，兩項 LoRA 更新範圍的 warning 逐列保留原文說明。連續結案至 `b114`（115／164）。
- 2026-11-26 `b115`、`b117` 各修正 5、3 項並結案，兩批皆為 0 error、0 warning。`b117` 保留 `x2608.15687-2` 的合規併入紀錄，已更正 gate 的適用範圍。累計 117／164 批結案；`b116`（24 errors）裁判中，`b118`（17 errors）已核對待裁。
- 2026-11-26 `b116`、`b118–b121` 已結案，各修正 24、17、9、15、5 項，皆為 0 error、0 warning。`b116` 拆 ReCBM 自動與模擬回饋，`b118` 拆 BabelSteering，`b120` 拆 Gated Steering 的 H（L1）與 S（L2 context round）。`b119` 的 WnW 內層觸發 B06，外層維持收錄。連續結案至 `b121`（122／164）。
- 2026-11-26 `b122–b124` 已結案，各修正 9、8、13 項，皆為 0 error、0 warning。`b123` 已拆 DuoSteer 的 safety 與 correctness 路徑；`b124` 依正式版以離線 profiling 說明 RaDiCal 外層 L0，已更新舊警告。連續結案至 `b124`（125／164）。
- 2026-11-26 `b125–b127` 的原裁判各修正 7、9、4 項，皆為 0 error、0 warning。`b125` 拆 RISA 的拒答與再生成，並將 StateSwap 固定方向另列。
- 2026-11-26 使用者確認依 §1(iii) 拆 LMSM、合併 IDEEA。LMSM 的兩套 probe 各自訓練且觸發流程獨立，拆為 `variant`。IDEEA 共用候選方向池與寫入流程，保留合併。判例已同步設計、CODE_V6 與規則包，規則包檢查為 `OK`。`b121` 已補裁並恢復原 Anytime 列 ID `x2608.25697-2`，`b126` 已補裁 IDEEA 合併說明，兩批均為 0 error、0 warning。
- 2026-11-26 `b128–b133` 已結案，各修正 6、10、11、7、14、9 項，皆 0 error。`b129` 新增 Residual-SAE reconstruction hook，`b130`、`b131` 分別增 AURA、AEGIS 訓練期列。`b131` 的兩項 LoRA warning 和 `b133` 的 Rep2Act warning 已逐列說明。連續結案至 `b133`（134／164）。
- 2026-11-26 `b134–b137` 已結案，各修正 5、8、5、11 項，皆 0 error。`b136` 已補 HARISSA 末端轉交列；`b137` 兩個 LoRA 變體的 warning 已依各自官方設定逐列註明更新範圍。連續結案至 `b137`（138／164）。
- 2026-11-26 `b138–b141` 已結案，各修正 6、15、14、5 項，皆 0 error。`b140` 的兩項 LoRA warning 已在 notes 說明，hard DCG 因無梯度或依讀數改動的決策，判 criterion-2，soft safety mass 另列保留。連續結案至 `b141`（142／164）。
- 2026-11-26 `b142–b148` 已結案，各修正 11、8、8、9、12、9、10 項，皆 0 error。`b142` 的 AXIS LoRA warning 已在 notes 說明。`b147` 分別確認 WAQS、Concept Vector Scaling、CLAS 拆列，`b148` 依外部 teacher 終端機率判 VAG criterion-1。連續結案至 `b148`（149／164）。
- 2026-11-26 `b149–b153` 已結案，各修正 23、12、15、14、6 項，皆 0 error。`b149` 的 CausalAlign inner LoRA warning 已依公開程式及官方模型設定逐項說明。`b155` 也已修正 6 項並結案，0 error、0 warning。累計 155／164 批，連續結案至 `b153`，`b154` 裁判中。
- 2026-11-26 `b154–b157` 已結案，各修正 5、6、13、11 項，皆 0 error。`b156` 的 Monitor screening 仍有 KL 梯度，改記 mech.02，LoRA warning 已以作者設定寫入 notes。連續結案至 `b157`（158／164）。
- 2026-11-26 `b158–b163` 已結案，含 `b163` 補裁。全部 164 批核對與所需裁判均完成，批次檢查 0 ERROR。

2026-11-25 交接快照（`handoff/checks/r25_recode/`）：
- `out/b000.json` – `out/b163.json`：共 **164 檔**（重標已完成）。
- **已完全結案（15 批，勿重跑）**：
  - 核對 0 error 免裁判（8 批）：`b002`, `b003`, `b006`, `b009`, `b013`, `b014`, `b015`, `b016`
  - 已核對且已完成裁判並更新 `out/`（7 批）：`b000`, `b001`, `b004`, `b005`, `b007`, `b008`, `b010`
- **待裁判（已有 `verify/` 檔且 `errors > 0`，只需跑 Judge，3 批）**：
  - `b011`（8 errors, 4 debatable）
  - `b012`（9 errors, 9 debatable）
  - `b017`（2 errors, 2 debatable）
- **待核對＋條件式裁判（尚未有 `verify/` 檔，146 批）**：
  - `b018` – `b163`

**執行規範與防雷**：
1. **先詢問使用者同意**：估計需約 146 位核對者 + 預估 50–80 位裁判者（合計約 200–225 次子代理呼叫）。建議分批執行（例如每輪 15–20 批，避免 429 `RESOURCE_EXHAUSTED`）。
2. **核對者（Verifier）**：
   - 依 `handoff/round25_tools/VERIFY_RECODE.md` 執行；輸入為 `handoff/checks/r25_recode/batches/bNNN.json` 與 `out/bNNN.json`，輸出寫入 `handoff/checks/r25_recode/verify/bNNN.json`。
   - **模型**：使用者先前同意核對者用輕量模型（如 Flash / Sonnet），裁判者用高階模型（如 Pro / Opus）；接手時可先向使用者確認目前配額要用的模型。
3. **裁判者（Judge）**：
   - 僅針對 `verify/bNNN.json` 中 `errors` 非空的批次執行（`errors == 0` 即使有 `debatable` 也不必跑裁判，或依 `JUDGE_RECODE.md` 規定處理）。
   - 依 `handoff/round25_tools/JUDGE_RECODE.md` 執行，**直接修改 `out/bNNN.json` 並寫出 `judge/bNNN.json`**。
   - **防雷**：務必在提示詞一開始就要求子代理**直接寫檔**，且不要讓帶 plan-mode 的主代理卡在等待核准。
4. **批次品質驗證**：每批裁判修改完 `out/bNNN.json` 後，一律執行：
   ```powershell
   python -X utf8 <WORKSPACE>/xai/v6/check_batch.py <WORKSPACE>/handoff/checks/r25_recode/out/bNNN.json
   ```
   確認 **0 ERROR**（全部 164 批完成後建議寫一行迴圈驗證全部 164 個 `out/b*.json` 皆為 0 ERROR）。

---

### §2.2 核查第六批 R11（13 個持續學習列之 `behavior` 欄）

- 2026-11-26 已核查 13 筆，其中 4 筆原值符合、9 筆已修正並同步至本機預覽。8 個受影響批次全部通過 0 error。同日，PKE（`p27`）經使用者定案為 `L1 / once per edit request`，保留 `R2 = mixed` 及不確定標記，已同步至 `b012` 及預覽。逐筆出處、SAE-FD warning 說明與 PKE 判定依據見 [R11_REVIEW_2026-11-26.md](checks/r25_recode/R11_REVIEW_2026-11-26.md)。

- 依 `handoff/HANDOFF.md` §2.1 第六批決定 R11：在正式合併前，檢查既有的 13 個持續學習相關列，確認 `behavior` 是否正確標註（避免漏標或誤標）。
- 檢查範圍：在 `handoff/checks/r25_recode/out/b*.json` 中搜尋 continual learning / catastrophic forgetting / lifelong learning 相關列，對照 `handoff/HANDOFF.md` §2.1 R11 紀錄確認並修訂（修訂後跑 `check_batch.py` 0 ERROR）。

---

### §2.3 工作 D-1：正式合併（含併入 `2610.23421`）

- 2026-11-26 已完成。暫存及正式輸出逐位元組一致。正式收錄 1,328 個 loop，其中 A／B 1,295 個。移出 46 個 loop，篇級排除清單共 303 篇，另有同篇保留其他 loop 的排除列 9 個。19 個原 ID 有明確併入去向，無資料版本不一致或收錄／篇級排除重疊。23 列共 25 則 warning 均有逐項 notes，0 ERROR。
- 2026-11-26 實測 `--extra-in` 的兩種情況。併入已完成的 R2 結果時，合併程式收錄 `2610.23421` 的兩列並移除舊排除項。單獨合併工作 B 時，程式保留原排除項。正式建置已收錄該篇兩個 loop。
- 2026-11-26 使用者確認正式合併門檻為 0 ERROR，且所有 warning 都已核對原文並逐項說明於對應列的 notes。`merge_report.json` 的 `problems` 同時列出 ERROR 與 warning，保留其中的 warning 紀錄，正式合併前以全部結案資料重跑並逐項查核。

1. **先試跑（不可略過）**：
   ```powershell
   cd <WORKSPACE>/xai
   python -X utf8 v6/merge_v6.py --outdir ../handoff/checks/r25_recode/out --allow-missing --extra-in <WORKSPACE>/handoff/checks/r25_r2_recheck/merge_in --dest <WORKSPACE>/handoff/checks/r25_recode/_dryrun/loops_v6.json
   ```
2. **檢查 `_dryrun/merge_report.json`**：
   - 確認 `check_batch.py` 為 0 ERROR，並逐筆核對 `problems` 中的每項 warning 是否有原文依據與相符的 notes。核對完成的 warning 可留在報告中。
   - `codebook_version_not_current` 須為空（所有 A/B 級列皆為 `v6.0-draft5`）。
   - 逐一確認 `moved_to_excluded`（`exclude != none` 與 B06 移出）與 `missing`（因拆列／併列造成的 ID 變動）。
   - **特別注意 `2610.23421` 去重**：`2610.23421` 原本在舊的 `xai/data/r20_excluded.json` 中；確認合併後的 `excluded_v6.json` 已移除 `2610.23421`（避免同一篇論文同時出現在 `loops_v6.json` 與 `excluded_v6.json`）。若 `merge_v6.py` 未自動去重，先修補或於去重確認後再正式執行。
3. **正式合併**：確認試跑報告完全無誤後，不加 `--dest` 正式執行（正式覆寫 `xai/data/loops_v6.json`、`excluded_v6.json`、`excluded_loops_v6.json`）。

---

### §2.4 工作 D-2：重跑工作 C 的 `kappa_agree.py`

2026-11-26 已完成。150 個 loop 皆有兩份盲標，機制 κ = 0.981、R1 κ = 0.962、推導閉合度 κ = 0.969。上述三欄的各代理對正式資料比較配對數均為 144，六個 κ 值介於 0.903–0.951。正式收錄資料的 `exclude` 固定為 `none`，排除判定的一致性查看兩份盲標的 `exclude` 欄。

正式合併完成後，立即重跑一致性檢驗腳本以更新 `coder1_vs_data` 與 `coder2_vs_data`：
```powershell
python -X utf8 <WORKSPACE>/handoff/round25_tools/kappa_agree.py
```
確認 `handoff/checks/r25_agree/kappa.json` 已更新，並檢查各主欄位 κ 是否維持 ≥ 0.80。

---

### §2.5 工作 D-3：以正式資料重建網頁並驗證

2026-11-26 正式建置已完成，`check_build_v6.py` 全數通過。第 07 章已更新為正式資料的 κ 比較範圍，並註明 `exclude` 的取值條件。

1280×800 桌面驗證通過。已測試八章導覽、深淺主題、首頁搜尋、分類規則五分頁及 `#read.01`、論文詳情與同篇 loop 切換、第 04 章圖表跳轉、第 05 章三分頁、第 07 章 κ 與文獻搜尋。瀏覽器 console 無錯誤或警告，四個本機 JSON 皆回傳 HTTP 200。

驗證時修正第 04 章的鍵盤操作及「依實作 × 依功能」交叉表的跳轉條件。重建後以 Tab、Enter 和 Space 確認可跳回第 03 章且焦點移至搜尋框。非對角的 L1 × L0 格同時傳入兩個條件，顯示的 1 個 loop 與論文庫結果一致。

375×812 手機驗證通過。深色與淺色模式下，八章的文件及頁身寬度均為 375 px。章節導覽與上下章按鈕、論文庫篩選抽屜、搜尋與詳情抽屜正常，`2610.23421` 可在兩個 loop 間切換。修正第 04 章後以觸控環境重測，展開交叉表仍無水平溢位，觸碰長條及表格可正確帶條件至第 03 章。Console 與本機網路請求均通過。

1. **重建正式版網頁**（不加 `--data` 與 `--preview-note`，自動讀取 `xai/data/loops_v6.json`、`excluded_v6.json`、`excluded_loops_v6.json` 與最新 `kappa.json`）：
   ```powershell
   cd <WORKSPACE>/xai
   python -X utf8 v6/integrate_v6.py
   ```
   確認內建執行的 `check_build_v6.py` 輸出 `結果：全部通過`（0 ERROR、0 缺漏 ID、0 舊版代號殘留、3 段 script `node --check` 通過）。
2. **本機瀏覽器驗證**：
   - 啟動本機伺服器：`python -m http.server 8765 --bind 127.0.0.1 --directory <WORKSPACE>/xai/build_v6`
   - 開啟 `http://127.0.0.1:8765/` 驗證：
     - 桌面版 1280×800（淺色與深色模式）：8 章（`00`–`07`）切換正常、頁首 Hero 搜尋跳轉 `03` 論文庫、`02` 規則指南 5 分頁與跨章錨點（如 `#read.01`）自動切分頁、`03` 左側動態計數與右側詳情抽屜（含 `2610.23421` 雙 loop 切換）、`04` 3 張 SVG 圖與熱力表點擊跳轉 `03`、`05` 3 子分頁、`07` 最新 `v6-kappa` 與文獻清單、0 console/network error。
     - 手機版 375×812：`scrollWidth <= innerWidth`（0 水平溢位）、水平膠囊導覽列、篩選抽屜與詳情抽屜正常。
   - **選做拋光（若使用者想要）**：目前部分既有內文段落仍以舊編號提及「第 05 節」「第 07 節」（不影響連結跳轉，因錨點 `#s-papers` / `#s-attr` 會自動導向正確新章節），可視需要統一文案編號。

---

### §2.6 工作 D-4 & D-5：線上發布與更新總交接紀錄

目前對外預覽改由 Codex 維護，網址為 [Cloudflare Pages 預覽](https://xai2-survey.pages.dev/#ch=explorer)。本輪開始前的線上快照有 1,298 個 loop，含 9 筆已發布的原文修訂。本機正式合併有 1,328 個 loop。兩份資料的 50 個差異 ID 已追溯到工作 B 的裁判結果，9 筆文案已同步到通過建置檢查的候選版。詳見 [版次核對](checks/site_evidence_review/RECONCILIATION.md)。

2026-11-26 使用者確認採正式 1,328 列，啟動原文核對。按 [正式核對順序](checks/site_evidence_review/queue_formal.json) 分 112 批核對剩餘的 1,319 個 loop。同篇各列同批讀取，以候選資料為底，批次原文定位與文案放在 `evidence-NNN.json`，獨立核驗放在 `evidence-NNN-audit.json`。使用 `build_review_data.py` 統計及合成已核驗的文案，再以網站建置工具重建。歧義另依規範處理。

第一個檢查點。 `evidence-001` 至 `evidence-004` 共 48 列已完成原文核對及獨立核驗，加上原先發布的 9 列，本機已有 57 列。已合成在 `checks/site_evidence_review/working/`，正式建置檢查通過，線上仍為原預覽。

2026-11-26 第二個檢查點已發布。 `evidence-001` 至 `evidence-017` 完成，共新增 200 列的原文核對與文案修訂。累計 209／1,328，尚有 1,119 列。Cloudflare Pages 專案 `xai2-survey` 的 `main` 部署為 [9890df2e](https://9890df2e.xai2-survey.pages.dev/)，正式公開網址已切至這次的建置。公開 HTML 和四份 JSON 與 staged 輸出內容一致，375 px 的八章導覽、Static CEI 搜尋及詳情通過，console 無錯誤。 `loops.json` SHA-256 為 `A2DF0B9C572DD16F20446EBC1D2385D71BCD086AED49A55E952A6C1FDF22B67C`。發布時以 `stage_cloudflare.py` 依重建後的 HTML 產生 CSP 雜湊，並保留既有 Pages header 與 404 設定。

2026-11-26 第三個檢查點已發布。 `evidence-001` 至 `evidence-035` 全數通過原文核對與獨立複核，累計 424／1,328，尚有 904 列。部署 [7c7a6a6c](https://7c7a6a6c.xai2-survey.pages.dev/) 與公開網站均比對 HTML、四份 JSON 與 CSP。375 px 逐章導覽、1440 px 的 Whisper 雙層設定文案與深淺色切換均通過。 `loops.json` SHA-256 為 `B49DC1180BEEB938F8A4EC6183522ED121C44B5585D340EC57FB8B1CD6B6A847`。後續從 `evidence-036` 接續。

2026-11-26 第四個檢查點已發布。累計 716／1,328；`evidence-001` 至 `evidence-061` 已完成 60 批，當時 `evidence-058` 尚待審核，總共還有 612 列。部署 [84cd6813](https://84cd6813.xai2-survey.pages.dev/) 與公開網站均比對 HTML、四份 JSON 與 CSP。375 px 八章導覽及 SN-Tune、SOUL 詳情確認修改已上線。 `loops.json` SHA-256 為 `9AB0D6FE5C7D2BBA82C6E01DD6F1B1A32BC9A37E3C9F155146994D0CB1EE8F0E`。SN-Tune 的 OpenReview 網址要求驗證，已改用 ICLR 2025 發布的正式論文作為原文證據。

2026-11-26 第五個檢查點已發布。 `evidence-001` 至 `evidence-078` 全數完成原文核對與獨立複核，共 930／1,328，尚有 398 列。部署 [da3a797d](https://da3a797d.xai2-survey.pages.dev/) 的 HTML、四份 JSON 與 CSP 與公開版本及本地輸出相符。Playwright 核對 SEMbi、SafeThink 詳情，以及 375 px 的八章導覽與資料載入，console 無錯誤。 `loops.json` SHA-256 為 `637D8DADAE3979B06D70B49178D0809F44D37E857CEC3C71EAD0D57B5D03D34F`。後續從 `evidence-079` 接續。

2026-11-26 第六個檢查點已發布。前 101 批中 100 批已通過獨立複核，建置發布 1,189／1,328 列，當時尚有 139 列。部署 [89ef6443](https://89ef6443.xai2-survey.pages.dev/) 與公開入口的 HTML、四份 JSON 與 CSP 皆和本地相符，375 px 八章導覽、Static CEI 詳情與 console 檢查通過。 `loops.json` SHA-256 為 `281C3FDF9A1DE35D8D05C0AE81EC3DD3A94A6BC523F6808969880B84CD478909`。

2026-11-26 網站文案已在 Cloudflare Pages 發布。正式名單 1,328 列全部進入公開版，原有 9 筆修訂已同步，新增 1,319 筆文案經 112 批核對及獨立複核。不可直接取得全文的 ASMR 只保留[作者摘要](https://pure.bit.edu.cn/zh/publications/steering-large-language-models-for-cross-lingual-information-retr/)可支持的方法、benchmark 與結果範圍。原表 1、2 各模型分數尚待可讀全文。分類上的待裁事項記在各批 `issues`，未據此改動正式分類。

部署 [3ad11b50](https://3ad11b50.xai2-survey.pages.dev/)。公開入口與部署版的 HTML、四份 JSON、CSP 都與本地一致。375 px 測八章導覽、資料載入與 Static CEI 詳情。1440 px 測 p53、ASMR、COAST 詳情與深淺色設定保留。瀏覽器無 console 錯誤。`data/loops.json` SHA-256 為 `6DCD32F37D5D3E00AA3C920D3D487D59438CD3B3A21007A3E2406323297A5BDF`。

網站發布資料在 `checks/site_evidence_review/working/site/`。重建先用 `build_review_data.py --out working/loops.json`（從該檢查目錄執行），再用 `integrate_v6.py --data ... --out ...` 及 `stage_cloudflare.py`。四個生物或分子研究的公開說明以評估結果與限制為範圍，沿用正式分類代碼。第 24 輪新論文閱讀仍暫停。

2026-11-26 使用者指定，往後每次正式更新同步部署至 [Cloudflare Pages](https://xai2-survey.pages.dev/#ch=explorer) 與原有的 [ChatGPT Site](https://xai-survey-v6.<owner>.chatgpt.site/#ch=explorer)。本次以部署 `3ad11b50` 的同一份靜態建置發布 ChatGPT Site 第 4 版。兩站的 HTML 應用內容及四份 JSON 均已比對一致，兩站皆載入 1,328 筆。ChatGPT Site 的原始碼 checkout 在 `xai/sites-xai-v6/`，將驗證過的建置同步至 `dist/`，再以 Sites 的既有專案流程封裝、儲存並發布。

以下為原 Claude Artifact 發布紀錄及舊發布途徑。

第 32 版發布包為 `handoff/archive/releases/XAI-Survey-v32-release.zip`。已核對 ZIP 內的 `index.html` 和 `data/` 四個 JSON 都與本機正式建置逐位元組一致。Claude 端須解壓並保留相對路徑，發布後從公開頁開啟第 03 章，確認資料載入與論文搜尋正常。

1. **發布第 32 版到 Claude Artifact**（須在 Claude 端或由使用者透過 Artifact 工具操作）：
   - 更新同一個 artifact：`https://claude.ai/artifact/AdvpathYKJZpgNTf1pSprj`（目前第 31 版）
   - 改寫舊轉址頁：`https://claude.ai/artifact/GBjvY842i4E6HYw8jrc5Mp`（「可解釋性的開環與閉環」）為第六版說法
2. **更新總交接紀錄**：本機正式合併數字、檔案位置與版本已寫入 `handoff/HANDOFF.md`。線上更新後，在 §11 補上第 32 版發布紀錄。

---

## 3. 本輪（2026-11-25）已完成工作與可重現指令（勿重做）

### 3.1 `2610.23421` R2 重判（已完成）
- 全流程跑完：`r24_reader` → `r24_verifier`（`verdict: ok | errors: 0 | debatable: 0 | E: 6/6`）→ `apply_judge_r24.py` → `qa_r24.py --stage final`（唯一 error 為預期的 `E6`，因尚在舊 `r20_excluded.json` 中）→ `r24_to_merge.py --force`。
- 產出位置：`handoff/checks/r25_r2_recheck/merge_in/`（`rows: 2, excluded: 0`）。

### 3.2 網頁全面改版（Google Material Design 3 ＋ 8 章一頁一章 SPA，已完成並驗證）
- **已修改檔案**（皆在 `xai/v6/`）：
  - `xai/v6/page_text_v6.py`：同步 `v6.0-draft5` 條文（P3 `⚠` 擴大到 `post-hoc` 與 `add-on memory`、P4 `pi3_functional` 建構重讀例外、D5/P2 `PID Steering` 更新為 `L2 (layer)`、D7 一致性描述）。
  - `xai/v6/check_build_v6.py`：新增 `data/excluded_loops.json` 檢查。
  - `xai/v6/papers_section_v6.html`：拆為 `03` 論文檢索、`04` 視覺圖表與熱力表、`05` 風險／規律／排除 3 子分頁，以及獨立的右側詳情閱讀抽屜（`#pp-drawer`）。
  - `xai/v6/papers_v6.js`：8 章 SPA 路由（`#ch=overview`..`#ch=codebook`）、跨章錨點自動切換章節與子分頁並自動關閉抽屜、左側 Faceted Filter 即時動態計數、Google Scholar 降噪卡片與單鍵引用、右側 600px 閱讀抽屜（`↑`/`↓`、`Esc`、`/`、多 loop 兄弟切換器）、Zero-Result Rescue 零結果救援、3 張零依賴純 SVG 互動圖表、14 張連續熱力交叉表。
  - `xai/v6/integrate_v6.py`：Material Design 3 深淺雙色 Token、左側 8 章常駐導覽欄（窄螢幕收合為水平膠囊列）、頁底上下章按鈕、第 `02` 章結構化 5 分頁判定規則與所有代號指南（含 `STEP 1–4` 流程卡、6 大代號家族速查卡、`mech.01–08`、`read.01–13`、`L0–L2` 與測驗、48 欄位表、12 衍生欄、`B01–B20`、`view.01–09`）、375px 嚴格零水平溢位樣式。
- **8 章結構（`00`–`07`，一頁一章）**：
  - `00`（`overview`，預設首頁）：導覽與核心迴圈（主標題、Hero 搜尋列、`§00` 互動迴圈圖）
  - `01`（`scope`）：收錄定義與標記（`§01` 6 條收錄條件、四級標記與統計瓷磚）
  - `02`（`closure`）：判定規則與所有代號指南（5 大結構化子分頁）
  - `03`（`explorer`）：論文檢索資料庫（Survey 主體＋右側閱讀抽屜）
  - `04`（`landscape`）：全局圖表與分布矩陣（3 張 SVG 圖＋14 熱力表＋機制×閉合矩陣）
  - `05`（`insights`）：規避風險、主要規律與排除清單（3 子分頁）
  - `06`（`field`）：XAI 領域定位與既有綜述（三層路線＋相鄰不收錄＋既有綜述對照）
  - `07`（`codebook`）：信度檢驗、歷史沿革與參考文獻（第 25 輪 `κ`＋舊版紀錄摺疊＋文獻＋來源核對）
- **目前 `xai/build_v6/` 狀態**：已以預覽資料（`1,298` loops、`1,019` 篇論文、`298` 排除、`6` 單一 loop 排除）建置完成並通過 `check_build_v6.py`（68/68 ID）與桌面／375px 手機版瀏覽器實測（0 console error、0 failed network request、0 水平溢位）。
- **如何隨時重新啟動本機預覽**：
  ```powershell
  python -m http.server 8765 --bind 127.0.0.1 --directory <WORKSPACE>/xai/build_v6
  ```
  打開 `http://127.0.0.1:8765/` 即可檢視。

---

## 4. 關鍵路徑速查表

| 用途 | 路徑（相對於 `<WORKSPACE>`） |
|---|---|
| 本交接檔（最新） | `handoff/HANDOFF_CONTINUE_2026-11-25.md` |
| 專案規範與防雷 | `AGENTS.md` |
| 專案總覽與歷次決定 | `handoff/HANDOFF.md` |
| 第六版正式設計檔 | `handoff/design_v6_2026-11-23.md` |
| 規則包（須 `--check` = `OK`） | `handoff/round24_tools/RULEPACK_V6.md`、`build_rulepack.py` |
| 工作 B 核對／裁判說明與資料 | `handoff/round25_tools/{VERIFY_RECODE.md,JUDGE_RECODE.md}`、`handoff/checks/r25_recode/{batches,out,verify,judge}/` |
| 工作 C 一致性檢驗 | `handoff/round25_tools/kappa_agree.py`、`handoff/checks/r25_agree/kappa.json` |
| R2 `2610.23421` 併入包 | `handoff/checks/r25_r2_recheck/merge_in/` |
| 合併與品質檢查腳本 | `xai/v6/{codebook.py,derive.py,check_batch.py,merge_v6.py}` |
| 網頁原始檔與建置輸出 | `xai/v6/{integrate_v6.py,page_text_v6.py,papers_section_v6.html,papers_v6.js,check_build_v6.py}` → `xai/build_v6/` |


## 5. 2026-11-30 追記：第 24 輪規則疑義裁定與條文套用

- 第 24 輪（Codex 流程）磁碟實測：356 批中 343 批已有 final（1,647 篇），唯讀 QA 0 ERROR；剩 r343–r355。
- Verifier／Judge 提出的 499 則 `rule_questions` 歸納為 T01–T45、S01–S30，使用者已全部裁定（T01–T09 逐題，其餘以表單）；起草時另有 Q01–Q17 與定稿前補充決定。紀錄：`handoff/checks/r24_read/RULE_DECISIONS_R24.md`。
- 條文修改 139 筆已套用到設計檔、CODE_V6、READ_V6、codebook.py、derive.py、check_batch.py（設計檔附錄新增「使用者 2026-11-30 第八批決定」），版號維持 `v6.0-draft5`（使用者決定）；RULEPACK_V6.md 已重產，`--check` OK。草案與核對：`handoff/checks/r24_read/DESIGN_AMENDMENT_DRAFT_R24_2026-11-30.{md,json}`；備份：`handoff/archive/backups/r24_read/backup_before_amend_2026-11-30/`。
- 下一步（執行前先告知代理數並取得同意）：依裁定重判受影響論文並重跑 final QA（0 ERROR）；r343–r355；§4.8 5% 稽核；合併試跑（`--dest` 暫存，檢查 merge_report）；網頁重建；Cloudflare Pages 與 ChatGPT Site 同步發布。
- 已知文件不一致：`AGENTS.md` §2-4 與 `handoff/HANDOFF.md` §9 仍寫第 24 輪暫停／不正式閱讀，與磁碟實況不符，待使用者確認後更新。


## 6. 2026-12-01 追記：重判與第九批決定

- 依第八批決定重判：第 24 輪已裁定議題 444 篇＋篩檢高信心 270 篇，舊輪次篩檢高信心 180 篇；每篇重判→獨立核對→仲裁，minor 另經仲裁。篩檢共看 2,217 篇（第 24 輪其餘 1,203 篇與舊輪次 1,014 篇），標出 1,694 篇，只重判高信心 450 篇。
- 重判留下的新規則疑義 R01–R89（86 題）與起草時的 X01–X17 由使用者以表單裁定（第九批決定），已寫入設計檔、CODE_V6、READ_V6、codebook.py、derive.py；RULEPACK 重產 OK。
- 第 24 輪 final 已更新（736 篇；備份 `handoff/archive/backups/r24_read/backup_final_before_rejudge_2026-12-01/`），全部 1,647 篇 QA 0 ERROR。舊輪次新列在 `handoff/checks/r24_read/rejudge_2026-12/legacy/final_new/`，待正式合併。
- 紀錄：`handoff/checks/r24_read/RULE_DECISIONS_R24.md`（〈R01–R89〉〈X01–X17〉〈第九批決定的條文套用與重判結果套用〉）。
- 下一步（先告知代理數並取得同意）：是否重判中、低信心的篩檢標記；r343–r355；5% 稽核；合併試跑（舊輪次 final_new 取代舊列）；網頁重建與兩站發布。

- 使用者 2026-12-01 決定：篩檢標出的中、低信心 1,244 篇先不重判（清單保留在 `handoff/checks/r24_read/rejudge_2026-12/screen/flagged_all.json`）。

- 2026-12-01：r343–r355 已完成（76 篇），第 24 輪 356 批全部有 final，1,723 篇 QA 0 ERROR。尾段 36 篇有 47 則規則疑義待使用者決定（`rejudge_2026-12/tail_rule_questions.json`）。下一步：合併試跑（舊輪次 final_new 取代舊列，需先寫轉換工具）、5% 稽核、網頁重建與發布。

- 2026-12-01：尾段 U01–U25 已套用（條文與 25 篇 final，第 24 輪 356 批 1,723 篇 QA 0 ERROR）。下一步：寫舊輪次新列轉換工具→合併試跑（`--dest` 暫存）→5% 稽核→網頁重建與兩站發布。

- 2026-12-01：正式合併完成（loops_v6.json 3,352 列、excluded_v6.json 644 篇、excluded_loops_v6.json 81 列；試跑與備份在 `handoff/checks/r26_merge_trial/`，轉換工具 `handoff/round26_rejudge/legacy_to_merge.py`；merge_v6.py 的 pub_year 小修正：venue 無 4 位數年份時改用該列的 pub_year，不影響舊資料）。5% 稽核達標（見 RULE_DECISIONS_R24.md）。網頁已重建（`xai/build_v6/`，check_build_v6 全部通過）。尚未完成：瀏覽器桌面／手機版驗證（瀏覽器窗格拒絕本機網址，需使用者允許）、Cloudflare Pages 與 ChatGPT Site 兩站發布（發布前須使用者確認）；稽核發現的 2 篇判定錯與 13 項欄位錯尚未回頭修正 final。

- 2026-12-01（網站）：發現 Codex 已完成全部 1,328 列原文核對（`handoff/checks/site_evidence_review/working/`，線上兩站為該版本）。改以其資料為底：代碼未被重判改動的 1,060 列帶入 Codex 文案；被重判改動的 227 列與第 24 輪新列 2,065 列沿用重判／讀者文案。合併資料 `handoff/checks/r26_site/loops_v6.json`，建置 `handoff/checks/r26_site/build/`（check_build_v6 全部通過，已加 _headers 與 404.html）。尚待：瀏覽器畫面驗證（窗格拒絕本機網址）、兩站發布。

- 2026-12-01 Cloudflare Pages 已更新（使用者在本機完成 wrangler 登入並指示先更新正式站）：專案 `xai2-survey` 的 `main` 部署為 [e5e436ac](https://e5e436ac.xai2-survey.pages.dev/)，公開網址 https://xai2-survey.pages.dev/ 已切到這次的建置（3,352 loop、644 篇排除、81 列個別排除）。公開 HTML 與四份 JSON 的 SHA-256 與 `handoff/checks/r26_site/DEPLOY_MANIFEST.json` 一致；本機桌面版與 375×812 手機版驗證通過，console 無錯誤。上一版部署 3ad11b50 仍在 Cloudflare 部署清單中，可回復。
- **ChatGPT Site 尚未更新（使用者指示先記下、暫不做）**：仍為 1,328 筆的第 4 版（https://xai-survey-v6.<owner>.chatgpt.site/#ch=explorer）。依 AGENTS.md，每次發布須兩站同步，待使用者指示後以同一份建置（`handoff/checks/r26_site/build/`，部署包 `xai-survey-r26-deploy.tar.gz`）更新並比對 HTML 與四份 JSON。
- 網站目前仍含稽核發現、尚未修正的 2 篇判定錯與 13 項欄位錯；第 24 輪新增列的 E／P1–P3 未經 Codex 逐列核對。

- 使用者 2026-12-01 決定：稽核發現的 2 篇判定錯與 13 項欄位錯先不修（明細在 `checks/r24_read/audit_2026-12/_agg.json`），Cloudflare 現行版維持不動。

- 2026-12-01（第 03 章排序）：論文庫新增「引用數」「會議等級（CORE ICORE2026 的 A*/A/B/C）」「期刊分區（SCImago 2025 的 Q1–Q4）」三種排序與標籤；表格新增可排序的「引用」欄。資料與工具：`xai/v6/fetch_citations.py`（OpenAlex，無金鑰、不送 email）、`xai/v6/build_venue_rank.py`、`handoff/checks/r26_site/{citations.json,venue_rank.json,rankings/}`（`core_ICORE2026.csv` 取自 portal.core.edu.au 公開匯出；`scimagojr_2025.csv` 由使用者下載）；頁面程式 `papers_v6.js`、`papers_section_v6.html`、`integrate_v6.py`（備份 `*.bak_r26`）。Findings 沿用所屬會議的 CORE 等級並註明。已部署 Cloudflare `3e4dd35c`（`handoff/checks/r26_site/build_rank/`，`DEPLOY_MANIFEST_rank.json`），公開網址與本機建置七個檔案逐位元組一致；ChatGPT Site 仍未更新。
- **未完成：引用數只對應到 1,630／2,397 篇**。OpenAlex 無金鑰的每日免費額度已用完（台灣時間約 08:00 重置）；其餘 767 篇（含標題搜尋被限流者）需重置後執行 `python -X utf8 xai/v6/fetch_citations.py --loops handoff/checks/r26_site/loops_v6.json --out handoff/checks/r26_site/citations.json --delay 1.5 --resume`，再重建並部署。頁面已標示覆蓋率。
