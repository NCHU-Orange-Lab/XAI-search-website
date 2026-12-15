# XAI Survey 工作進度、待辦與歸檔（2026-12-03，臺灣時間）

> 2026-12-13 已完成 217 批、8,650 篇與 GitHub Pages 發布，無需重跑。2026-12-14 已另完成爭議裁定合併，含試辦兩題與待補證 153 篇。先看[判決實施與驗證](JUDGMENT_2026-12-14.md)，前版見[補審結案](RESUME_STATUS_2026-12-12.md)。下文保留歷史與續跑方法。

## 2026-12-05 正式資格 15 篇完成並發布 GitHub

新增 3 篇、3 個正式 loop（合計 3,344），10 篇轉候選（合計 35），2 篇待規則裁定。全量 217 批已授權，依 [目前交接](HANDOFF_KB_2026-12-05.md) 續作。[GitHub 上線回執](../kb/results/formal15/github_receipt.json)

## 2026-12-05 知識庫試辦、預覽與私有查詢

40 篇試辦已有逐篇裁決與可核對的原文定位，25 篇列已核候選、15 篇列待核正式資格。使用者已確認新版，授權先核 15 篇並發布 GitHub，再分批處理其餘 8,650 篇。遠端 ChatGPT、Claude、Gemini 需能依授權搜尋私有工作紀錄；使用者選擇稍後決定私有儲存位置，目前紀錄留在本機。接手時先讀[知識庫交接與驗收順序](HANDOFF_KB_2026-12-05.md)，下節列的是目前採用的正式發布基準。

本機第 03 章候選篩選器已改版。元件與正式對照顯示代號和中文，可切換四種目前判定或全部紀錄。由「已核候選」依序選 R、read.05，應得到 25、21、3 篇。[本機預覽](http://127.0.0.1:8876/#ch=candidates)

## 2026-12-05 R1 優先續核、Lancet 期刊版公式與正式發布

95 筆中重核 44 筆，涵蓋作者程式或模型實作及主實驗設定的全部 34 筆優先列。確認 11 筆，尚有 84 筆 uncertain。Lancet 期刊版 §4.4 式 (13)–(19) 確認 read.10；GeoSteer 補清 read.06 的前置固定非線性核映射界線，SparseRM 依輸入、隱藏與輸出維度改 read.06。一次 Gemini Neon 高共六題，ProCut、LEAPSC、Qwen 深度旋轉與 CIG 的疑義保留。正式資料配對 135 筆、盲標互比 150 筆。Cloudflare Pages 8d206c5c、GitHub Pages 5352178、ChatGPT Site 第 21 版，三站各驗證兩份 HTML 及八份 JSON。 [逐列查核、公式與發布](checks/r24_read/review_remaining_2026-12-03/r1_followup_2026-12-05/review.md)

## 2026-12-05 R1 證據缺口與三筆 U2 局部重判

將 101 筆 R1 uncertain 依主要證據缺口逐列歸類。確認 6 筆 R1，剩 95 筆。三筆同時為 U2 = other 且 U2 uncertain 的列均已定案，FastED 新增 U2 select visual region、單細胞 SAE 記 clamp / overwrite、p87a 的外層選位維持 L0 與 other。Gemini Neon 高一次覆核六題，GeoSteer 與 Lancet 保留疑義。正式更新 9 列，κ 維持正式 ID 配對 135 筆、盲標互比 150 筆。Cloudflare Pages 43710528、GitHub Pages 427003b、ChatGPT Site 第 20 版，三站各驗證兩份 HTML 與八份 JSON。 [逐列清單、依據與發布](checks/r24_read/review_remaining_2026-12-03/evidence_gap_triage_2026-12-05/review.md)

## 2026-12-05 R1 uncertain 逐列覆核與正式發布

129 筆建立逐列來源與處置紀錄。確定 28 筆 R1（24 筆原類別確認、另 4 筆合批對回原文），保留 101 筆 uncertain。Gemini 4 Neon 高一次回覆 10 題，rMuscle 維持候選。新增 U2 KV recompute and overwrite 並套用 LongLive 和 CacheClip 的兩筆推論列。合計 30 筆更新，批次檢查零錯誤、零警告。Cloudflare Pages 3495bce9、GitHub Pages 3339b9c、ChatGPT Site 第 19 版，三站各驗證兩份 HTML 和八份 JSON。 [查核與發布](checks/r24_read/review_remaining_2026-12-03/r1_recheck_2026-12-05/review.md)

## 2026-12-05 Loop 區塊局部重判與正式發布

重查 44 筆 U2＝other 的來源與理由，確認 LunarLander 連續動作修正及三筆 AttWarp 原始影像重採樣。130 筆 R1 uncertain 已建來源定位，TruthX 原文確認 read.04 並清除該欄 uncertain。rMuscle 及其他邊界同批送 Gemini 4 Neon 高，無可讀回覆，保留待查。已將確認的更新與前次本機四筆同份建置發布。Cloudflare Pages d898a886、GitHub Pages f15455a、ChatGPT Site 第 18 版。三站各驗證兩份 HTML 及八份 JSON。 [查核與發布](checks/r24_read/review_remaining_2026-12-03/targeted_recheck_2026-12-05/review.md)

## 2026-12-04 Loop 各區塊分類可擴充

在原文證實讀數驅動介入且有實驗效果時，按各區塊定義檢查，超出現有定義可增類。已更新設計、標註規則包及 codebook，並將四筆既有 loop 的 U2 更新為 continuous output correction。正式來源與本機測試建置通過驗證。候選初篩、排除與待裁定重查、三道 Gemini 覆核均見查核紀錄。 [查核紀錄](checks/r24_read/review_remaining_2026-12-03/classification_expansion_review/review.md)

## 2026-12-04 DSPA 附錄與 Rep2Act 舊 ID 正式更新

DSPA 保留列 `x2603.21461` 補上 Appendix G 在 PersonalLLM 的個人化結果與基線比較。Rep2Act 推論列 `x2609.32653` 移除已撤下的 `-3` 引用，僅保留與訓練列 `x2609.32653-2` 的關係。原 Gemini 對話無可讀回覆。ActAdd 保留疑義，CrystalBoost 依 T12 維持附錄補充，兩篇均未另增 loop。Cloudflare Pages `8fc225bf`、GitHub Pages `38fd754`、ChatGPT Site 第 17 版已發布，三站各核對兩份 HTML 與八份 JSON。 [正式驗證](checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_220/release_preview/dspa_rep2act_update/release_verification.json)

## 2026-12-04 第 220 版其餘未對應列追查

第 220 版 coverage 檔沿用了舊合併報告的 33 個 `unresolved_missing` ID。扣掉 κ 附表已追查的 4 個後，本次 29 個均找到歷史處置。6 列合併、17 列有不另列紀錄、4 列以新 ID 收錄、2 列屬同篇內排除。ActAdd 和 CrystalBoost 的獨立收錄門檻已合批交 Gemini 覆核；DSPA 附錄變體說明與 Rep2Act 舊 ID 引用另記為文案事項。 [逐筆追查與來源](checks/r24_read/review_remaining_2026-12-03/unresolved_missing_220_review.json)

## 2026-12-04 TSV、κ 附表與引用來源正式更新

保留列 `x2603.18353-3` 已補 Arm 4 結果與隨機方向對照限制。第 08 章 κ 附表收錄 15 個舊 loop ID 的去向，正式資料比較維持 135／150 個相同 ID，原盲標互比維持 150 列。Hegde 記 Google Scholar 5 次、`2509.23366` 記 Semantic Scholar 4 次，`2504.04994` 與 LLM Neurosurgeon 留空。Cloudflare Pages `7120311c`、GitHub Pages `fcd5549`、ChatGPT Site 第 16 版均已發布，三站各核對兩份 HTML 和八份 JSON。 [正式驗證](checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_220/release_preview/tsv_agreement_appendix/release_verification.json)

## 2026-12-04 第 220 版 κ 未配對列追查

15 個未配對 loop ID 皆有可追溯去向。4 列合併，其中 1 列存於第 220 版退役檔。11 列有排除決定，包含 7 列整篇排除、3 列單獨排除、1 列依 T16 沒有獨立公開排除列。另確認 `x2603.18353-4` 的 TSV 實驗方法已併入 `x2603.18353-3`，Arm 4 的主結果數字與對照限制已補進實驗說明。引用數複核、Gemini 批次回覆及建議文字都已存入[逐列追查紀錄](checks/r25_agree/unpaired_review_220.json)。

## 2026-12-04 引用數補查與第 220 版 κ

以正式資料的 2,387 個引用索引鍵計，26 個缺值經查證後補上 24 筆，OpenAlex 22 筆、alphaXiv 2 筆，現有 2,385 筆有引用數。兩篇 OpenReview 有可確認的引用文獻，目前仍無可核對的索引總數，站上顯示「—」。保留兩份原始盲標，150 列可互比，與第 220 版有 135 列按相同 loop ID 配對。四道疑義合批送 Gemini Neon 高，未取得裁定。Cloudflare Pages `14df1c92`、GitHub Pages `628e219`、ChatGPT Site 第 15 版均已發布，三站各核對兩份 HTML 與八份 JSON。 [正式驗證](checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_220/release_preview/bibliography_update/release_verification.json) · [κ 報告](checks/r25_agree/kappa.json)

## 2026-12-04 中低信心重判正式發布

1,244 篇均已核定並正式合併至第 220 版；MODE-RAG 保留待補證狀態。正式資料包含 3,341 筆 loop、653 篇整篇排除、97 筆 loop 排除。網站有 8,690 篇候選，8,688 篇有原文摘要且已提供繁中譯文。Cloudflare Pages `4e03ee5a`、GitHub Pages `714687c`、ChatGPT Site 第 14 版皆已發布，兩份 HTML 與八份 JSON 均對回同份正式建置。下文保留 12-03 當日狀態。 [正式驗證](checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_220/release_preview/release_verification.json) · [逐篇進度帳](checks/r24_read/review_remaining_2026-12-03/confidence_merge_ledger.json)

本快照接續 [12-02 進度快照](WORK_STATUS_2026-12-02.md)。12-03 已重新核算批次成果、重判與證據核對進度、候選摘要和規則議題。同日已補完候選摘要與發布，其他待辦仍依下表續接。網站發布及歸檔以本頁所列驗證紀錄為準。

## 5% 稽核修正發布

現行正式建置為 [稽核修正版](checks/r26_site/build_audit15_2026-12-03/)。正式資料有 3,353 筆 loop、642 篇整篇排除、81 筆排除 loop、8,679 篇候選及 8,679 篇繁中摘要。三站發布為 Cloudflare Pages `a2c19e79`、GitHub Pages `9ef2ec2`、ChatGPT Site 第 13 版。三站均核對兩份 HTML 與八份 JSON。 [正式驗證](checks/r24_read/review_remaining_2026-12-03/audit15_verification.json)

## 2026-12-03 歸檔與驗證

| 要找的資料 | 現行位置 |
|---|---|
| 待續作的逐輪資料、正式資料與網站建置 | `handoff/checks/` 各輪目錄、`xai/data/`、`xai/v6/` 與 [現行正式建置](checks/r26_site/build_loop_review_178_2026-12-03/) |
| 修改前、重判前、合併前的備份 | [按輪歸檔](archive/backups/) |
| 試跑、推導比較與誤合併結果 | [試跑歸檔](archive/trials/) |
| 舊分類設計、v4 匯出與歷史發布包 | [舊分類設計](archive/design/) · [v4 匯出](archive/legacy-v4/exports/) · [歷史發布](archive/releases/) |
| 舊版資料、排名改動前的源碼與 Sites 舊發布包 | [xai/archive](../xai/archive/) |

- 先清理 102 份可重建或重複檔案及 15 個空資料夾，後續依用途將 1,034 份檔案歸位，另將 4 份有相同副本的試跑輸出移至資源回收筒。搬移清單列出舊路徑、新路徑及重複檔的保留副本。 [清理清單](../ai_search/cleanup_2026-12-03.json) · [搬移清單](../ai_search/organization_2026-12-03.json)
- 現行建置仍讀取 `xai/index.v3.html` 和 `xai/data/loops.json`。論文原文與附件留在 `handoff/fulltext_cache/`。原始歸檔內容保留當時文字，遇到舊路徑可查搬移清單。 [工作區歸檔索引](ORGANIZATION.md)
- 歸檔後當次清冊 24,087 份實體檔全數通過 SHA-256 核對。實測 AI 索引能找到新路徑的舊版資料、Excel、試跑報告及 ZIP 成員，也能回到規則、裁定、論文原文和正式資料。 [AI 搜尋入口](../ai_search/README.md)
- 規則包 `--check` 通過。網站重建通過，候選頁和七份 JSON 對上正式基準，首頁只有建置日期差異。三個公開站的兩份 HTML 與七份 JSON 核對相符，ChatGPT Site 比對時排除平台插入的 script。Playwright 已測正式搜尋、排序、候選概念搜尋、375 px 版面與深色模式。 [驗證紀錄](../ai_search/VERIFICATION.md)

## 已完成

| 工作 | 磁碟狀態與來源 |
|---|---|
| 第 24 輪閱讀、核對、裁定及正式合併 | 356 批、1,723 篇有 final，前次全量 QA 為 0 error、121 warnings。獨立 5% 稽核 86 篇已做。第八至十批規則已套用，分類版號 `v6.0-draft5`。見 [12-01 交接](HANDOFF_CONTINUE_2026-12-01.md)、[批次索引](checks/r24_read/batches/index.json)、[裁定紀錄](checks/r24_read/RULE_DECISIONS_R24.md)、[規則包](round24_tools/RULEPACK_V6.md)。 |
| 工作 B、R2、R11 | 工作 B 有 164 組重標及核對輸出。`2610.23421` 的 R2 補審已併入。R11 的 13 列已逐原文核對，修訂紀錄見 [R11 核查](checks/r25_recode/R11_REVIEW_2026-11-26.md)。 |
| 工作 C 一致性檢驗 | 30 批、150 列已盲標，`a00–a27` 為 Claude Opus，`a28–a29` 為 Gemini Pro 補齊。現行 [κ 報告](checks/r25_agree/kappa.json)以第 220 版為正式比對基準。 |
| 正式及網站資料 | 分類合併來源 [xai/data/loops_v6.json](../xai/data/loops_v6.json) 有 3,352 列。網站專用 [loops_v6.json](checks/r26_site/loops_v6.json) 保留 1,060 列既有文案並整合新文案，2,306 列的 `P1–P3`／`E` 已譯為繁中，有 [翻譯前備份](archive/backups/r26_site/loops_v6.json.bak_before_zh)。公開資料有 3,352 loop、644 篇整篇排除、81 個排除 loop、0 篇 prelim、8,681 篇候選。 |
| 引用數與發布處分級 | 引用數 2,395／2,397，含 OpenAlex 2,300、Semantic Scholar 95。CORE 與 SJR 分開排序。見 [12-02 交接](HANDOFF_CONTINUE_2026-12-02.md) §2 及 [正式資料](checks/r26_site/build_candidate_expansion/data/)。 |
| 網站功能及最新基準 | 正式論文搜尋保有查詢範圍、卡片／表格、篩選、最多五層排序、書目、引用數、CORE／SJR。候選搜尋有同頁章節、舊獨立入口、主題／狀態／年份、相關性、命中片段、查詢詞的概念展開和書目。現行基準為 [新增 loop 原文修訂正式建置](checks/r26_site/build_loop_review_178_2026-12-03/)。Cloudflare Pages 部署 `ca6bf4d1`、GitHub Pages commit `98a3776`、ChatGPT Site 第 12 版。三站均核對兩份 HTML 與八份 JSON，ChatGPT Site 的 HTML 比對排除平台插入的 script。 |
| 候選摘要繁中化 | 已補譯 2,335 篇，44 篇數值差異逐篇對照封存 arXiv 原文並修訂。8,681／8,681 篇通過覆蓋率與數值 token 檢查。章內及獨立候選頁已實測繁中摘要、英文原文和雙語搜尋。 [44 篇核對紀錄](checks/r26_site/candidate_translation_review_2026-12-03/number_source_review.json) |
| 已取消的發布 | Claude Artifact 第 32 版及舊轉址頁更新已取消。舊交接的 ChatGPT Site 暫停紀錄已由後續第 5–7 版與最新建置取代。 |

## 接續工作

| 工作 | 磁碟進度 | 還需要做 |
|---|---|---|
| 5% 稽核修正 | 15 項已有正式處理。13 筆修訂列通過檢查，零錯誤、零警告。六道疑義由 Gemini Neon 高一次裁定。 | 已合併及同步三站。保留 DiT 精確去噪寫入位置／頻率，以及 SelfAware 與 CREPE 離線門檻未有實際受控輸出的證據限制。 [逐項紀錄](checks/r24_read/review_remaining_2026-12-03/AUDIT15_CLOSURE.md) |
| 中低信心重判 | 原清單 1,244 篇。1,056 篇已逐篇核原文並落盤，Gemini 裁定共 401 件（本輪新增 388 件），待送清單為 0。兩篇已補核，2607.14280 取得完整方法，2508.09190 保留實作證據限制。詳見[工作紀錄](checks/r24_read/review_remaining_2026-12-03/RUNNING.md)及[補證](checks/r24_read/review_remaining_2026-12-03/source_followup.json)。 | 先前 188 篇已完成[來源清冊複核](checks/r24_read/review_remaining_2026-12-03/legacy188_source_review.json)。需查欄位的 129 篇已逐篇[存檔](checks/r24_read/review_remaining_2026-12-03/legacy188_field_followup.json)，65 篇有原文支持的本輪候選判定，41 篇部分待證，23 篇保留待證。正式標註與網站尚未合併。 |
| 新增列原文核對 | [核對檔](checks/r24_read/review_evidence_2026-12-02.jsonl) 有 977／2,065 個唯一 loop ID，含 880 `approved`、97 `revise`。 | [97 項候選修訂](checks/r24_read/review_remaining_2026-12-03/new_loop_revise_followup.json)已逐筆初查來源，85 項本輪有原文支持，12 項已記錄證據限制。另保留數字字串索引供查原表。[1,088 筆新增列清單](checks/r24_read/review_remaining_2026-12-03/new_loop_pending_queue.json)已核對正式列 ID、論文 ID 和本機原文位置，其中 1,088 筆均有原文欄位紀錄（951 筆已核欄位有原文支持、42 筆已記錄證據限制、95 筆歸為需修訂），待逐筆初核為 0。Lancet 的 Tables 6–7 數字已對回出版商索引。[首批 6 道疑義題](checks/r24_read/review_remaining_2026-12-03/new_loop_gemini_batch_01.json)已一次送 Gemini Neon 高，6 題均已回覆並落盤。[第二批疑義](checks/r24_read/review_remaining_2026-12-03/new_loop_gemini_batch_02.json)以一則訊息送 Gemini Neon 高，6 題已回覆。裁定寫入 7 筆候選修訂，批次檢查為 0 error、0 warning。[第三批疑義](checks/r24_read/review_remaining_2026-12-03/new_loop_gemini_batch_03.json)首次送 6 題後，Gemini Neon 高因找不到全文而均保留未知。在原對話一次補上六題原文後，六題均已裁定並寫入 5 筆候選修訂（0 error、0 warning）。[第四批疑義](checks/r24_read/review_remaining_2026-12-03/new_loop_gemini_batch_04.json)6 題與原文摘錄已一次送 Gemini Neon 高，六題均回覆並寫入 5 筆候選修訂。[第五批疑義](checks/r24_read/review_remaining_2026-12-03/new_loop_gemini_batch_05.json)6 題含原文摘錄已一次送 Gemini Neon 高，均已裁定並寫入候選修訂。[第六批疑義](checks/r24_read/review_remaining_2026-12-03/new_loop_gemini_batch_06.json)六題已附原文一次送出，Gemini Neon 高均已裁定，寫入 8 筆候選修訂。[第七批疑義](checks/r24_read/review_remaining_2026-12-03/new_loop_gemini_batch_07.json)六題已附原文一次送出，Gemini Neon 高均已裁定，更新 2 筆初核候選與 4 筆舊補核候選。[第八批疑義](checks/r24_read/review_remaining_2026-12-03/new_loop_gemini_batch_08.json)6 題已附原文一次送出，Gemini Neon 高已全數回覆並寫入 7 筆候選修訂，保留原文未能釐清的差異。[第九批疑義](checks/r24_read/review_remaining_2026-12-03/new_loop_gemini_batch_09.json)六題附原文一次送出，Gemini Neon 高均已裁定，7 筆證據限制落盤，其中 3 筆補候選修訂。2,065 筆新增列原文核對均已有判定，共 54 筆保留證據限制。178 筆候選修訂整批檢查為 0 error，7 項 U4/U5 warning 與同批原資料一致。178 筆、205 個欄位試合併並核對原文後，已正式寫入兩份資料。51 個英文文案欄位轉為繁中，兩道發布前疑義已合批送 Gemini Neon 高且裁定落盤。同份建置已發布 Cloudflare Pages `ca6bf4d1`、GitHub Pages `98a3776`、ChatGPT Site 第 12 版。正式三站各核對兩份 HTML 與八份 JSON。[發布驗證](checks/r24_read/review_remaining_2026-12-03/merge_review_178/merge_verification.json) |
| 規則議題 | [議題檔](checks/r24_read/review_rule_issues_2026-12-02.jsonl) 66／66，61 `resolved`、3 `user_decided`、2 `source_limits`。AUD-02／21／22 已寫入設計、CODE_V6 與規則包。O／C 類維持既有暫判。 | AUD-35（`2509.06596`）和 AUD-52（`2607.08456`）缺直接來源。遇到規則歧義照專案要求交使用者決定。確認有無需要把首輪彙整結果套用到候選列。 |
| κ 與正式資料比對 | 原兩份盲標 150 列與第 220 版正式資料已重算，135 列的 loop ID 相符。 | 已同步三站。[κ 報告](checks/r25_agree/kappa.json)列出 15 個無相同 ID 的 loop。 |
| 兩篇 OpenReview 引用數 | `33347`、`IxEMXN5hCg` 查無 OpenAlex／Semantic Scholar 資料，Google Scholar 曾出現人機驗證。 | 有允許的一手來源才補。網頁照現況顯示 `—`。 |
| 舊版文案及探索工作 | 舊 1,328 列已做 112 批原文與稽核核對，ASMR Table 1／2 各模型數字仍待全文。舊分類疑點與進一步系統檢索曾暫緩。2026-11-23 時使用者已停止舊 D 類全量重讀與頁面審查，後續另有 v6 建置與第 24 輪原文核對。 | 尚未重啟的事項可追溯 [11-23 原始待辦](archive/design/open_items_2026-11-23.md)、[11-25 交接](HANDOFF_CONTINUE_2026-11-25.md)、[舊版檢核](checks/site_evidence_review/RECONCILIATION.md) 和 [專案交接](HANDOFF.md)。舊 `loops.csv`、`loops_v4.xlsx` 與 `patch31.py` 屬舊 schema。現行正式資料由 v6 流程讀寫。 |

## 從哪裡接手

1. 候選摘要已完成。後續若新增候選論文，以已驗證的繁中 JSONL 為基準，先跑覆蓋率與數值檢查，再重建和發布。 [譯文續作紀錄](checks/r26_site/candidate_translation_review_2026-12-03/CONTINUE.md)
2. 論文重判及原文核對以待核清單與既有 JSONL 的 ID 交集續接。用 AI 搜尋的 `papers` 範圍找原文，再對照現行規則與裁定。補審、規則修改及大型工作流程依 `AGENTS.md` 的授權條件處理。 [待核清單](checks/r24_read/review_queue_2026-12-02.json) · [專案規範](../AGENTS.md)
3. 稽核候選修訂和有歧義的案例先完成證據複核與裁定，才進入暫存合併、建置和驗證。正式合併的資料來源是 `xai/data/loops_v6.json`，網站以 `handoff/checks/r26_site/loops_v6.json` 及同目錄書目資料建置。網站更新時依專案規範用同一份建置同步三站。

## 續作入口

- 現行準則以 [分類標準](design_v6_2026-11-23.md)、[CODE_V6](checks/r23_code/CODE_V6.md)、[第 24 輪規則包](round24_tools/RULEPACK_V6.md) 與裁定紀錄互相核對。標註批次、候選修正和歷史備份各自保存。
- 正式網頁由 [integrate_v6.py](../xai/v6/integrate_v6.py) 讀網站專用資料建置。三站以同一份驗證後建置發布。現有 `xai/build_v6` 是另一個本機建置目錄。
- 候選摘要已發布。翻譯前待辦與修訂證據分別保存在 [12-02 歷史清單](../ai_search/translation_pending_2026-12-02.json) 和 [12-03 核對紀錄](checks/r26_site/candidate_translation_review_2026-12-03/number_source_review.json)。
- 整理和查詢索引的操作說明見 [ai_search/README.md](../ai_search/README.md)。
