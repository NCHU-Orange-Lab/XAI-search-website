# XAI Survey 工作進度與待辦（2026-12-02，臺灣時間）

本快照先於全工作區 AI 索引建立。進度以磁碟檔案與正式站讀回資料為準。前版交接的完成數、取消與暫緩紀錄依各節時間解讀。

## 已完成

| 工作 | 磁碟狀態與來源 |
|---|---|
| 第 24 輪閱讀、核對、裁定及正式合併 | 356 批、1,723 篇有 final，前次全量 QA 為 0 error、121 warnings。獨立 5% 稽核 86 篇已做。第八至十批規則已套用，分類版號 `v6.0-draft5`。見 [12-01 交接](HANDOFF_CONTINUE_2026-12-01.md)、[批次索引](checks/r24_read/batches/index.json)、[裁定紀錄](checks/r24_read/RULE_DECISIONS_R24.md)、[規則包](round24_tools/RULEPACK_V6.md)。 |
| 工作 B、R2、R11 | 工作 B 有 164 組重標及核對輸出。`2610.23421` 的 R2 補審已併入。R11 的 13 列已逐原文核對，修訂紀錄見 [R11 核查](checks/r25_recode/R11_REVIEW_2026-11-26.md)。 |
| 工作 C 一致性檢驗 | 30 批、150 列已盲標，`a00–a27` 為 Claude Opus、`a28–a29` 為 Gemini Pro 補齊。現存 [κ 報告](checks/r25_agree/kappa.json) 對應 11-26 合併基準。正式資料已在 12-01 再合併，見下方待辦。 |
| 正式及網站資料 | 分類合併來源 [xai/data/loops_v6.json](../xai/data/loops_v6.json) 有 3,352 列。網站專用 [loops_v6.json](checks/r26_site/loops_v6.json) 保留 1,060 列既有文案並整合新文案，2,306 列的 `P1–P3`／`E` 已譯為繁中，有 [翻譯前備份](archive/backups/r26_site/loops_v6.json.bak_before_zh)。公開資料有 3,352 loop、644 篇整篇排除、81 個排除 loop、0 篇 prelim、8,681 篇候選。 |
| 引用數與發布處分級 | 引用數 2,395／2,397，含 OpenAlex 2,300、Semantic Scholar 95。CORE 與 SJR 分開排序。見 [12-02 交接](HANDOFF_CONTINUE_2026-12-02.md) §2 及 [正式資料](checks/r26_site/build_candidate_expansion/data/)。 |
| 網站功能及最新基準 | 正式論文搜尋保有查詢範圍、卡片／表格、篩選、最多五層排序、書目、引用數、CORE／SJR。候選搜尋有同頁章節、舊獨立入口、主題／狀態／年份、相關性、命中片段、查詢詞的概念展開和書目。現行基準為 [build_candidate_expansion](checks/r26_site/build_candidate_expansion/)，GitHub Pages `41d8540`，晚於舊交接最後的 `build_candidate_ch08`。由現行原始碼重建的兩份 HTML 及七份 JSON 和 Cloudflare Pages、GitHub Pages 逐位元組相同。ChatGPT Site 七份 JSON 也相同，兩份 HTML 只多出平台插入的 script。 |
| 已取消的發布 | Claude Artifact 第 32 版及舊轉址頁更新已取消。舊交接的 ChatGPT Site 暫停紀錄已由後續第 5–7 版與最新建置取代。 |

## 接續工作

| 工作 | 磁碟進度 | 還需要做 |
|---|---|---|
| 候選摘要繁中化 | 8,681 篇皆有英文摘要。繁中 JSONL 有 6,346 個唯一 ID 通過 ID 與中文文字檢查，其中 44 篇未通過完整建置的數值 token 檢查，6,302 篇通過這兩項檢查。進度快照時未查到該翻譯 runner 命令行。 | 補譯 2,335 篇、核對 44 篇數值差異和對應英文摘要版本，完成全量覆蓋和數值檢查。翻譯 runner 按已存在的 ID 跳過，修補前先保留原 JSONL 和錯誤報告。完成後用 `--candidate-translations` 正式試建並驗證三站。公開基準目前只有英文摘要。見 [續作指令](HANDOFF_CONTINUE_2026-12-02.md) §6 與 [數值檢查](../xai/v6/build_candidate_search.py)。 |
| 5% 稽核修正 | 15 項均有 [findings](checks/r24_read/review_audit_findings_2026-12-02.json)。[候選列](checks/r24_read/review_audit_candidate_2026-12-02.json)、[排除候選](checks/r24_read/review_audit_exclusions_2026-12-02.json)、[規則相關候選](checks/r24_read/review_rule_candidate_2026-12-02.json) 已落盤。 | 確認待裁項與連動欄位，核對 patch 後做 QA、暫存合併、試建及發布。候選修訂尚未正式合併。 |
| 中低信心重判 | 1,244 篇的 [待核清單](checks/r24_read/review_queue_2026-12-02.json)。兩個工作檔有 128＋60＝188 個唯一論文 ID，含 partial、uncertain 及其他候選判定。 | 續核尚無紀錄的 1,056 篇，對 188 篇內的部分證據、歧義與候選變更完成複核，再依使用者裁定及規則處理。工作檔為 [第一份](checks/r24_read/review_screen_2026-12-02.jsonl)、[第二份](checks/r24_read/review_screen_shard2_2026-12-02.jsonl)。 |
| 新增列原文核對 | [核對檔](checks/r24_read/review_evidence_2026-12-02.jsonl) 有 977／2,065 個唯一 loop ID，含 880 `approved`、97 `revise`。 | 補讀 1,088 列，複核 97 項修訂。其後做欄位差異、引文及數字檢查，確認後才試合併、重建。 |
| 規則議題 | [議題檔](checks/r24_read/review_rule_issues_2026-12-02.jsonl) 66／66，61 `resolved`、3 `user_decided`、2 `source_limits`。AUD-02／21／22 已寫入設計、CODE_V6 與規則包。O／C 類維持既有暫判。 | AUD-35（`2509.06596`）和 AUD-52（`2607.08456`）缺直接來源。遇到規則歧義照專案要求交使用者決定。確認有無需要把首輪彙整結果套用到候選列。 |
| κ 與正式資料比對 | 原 150 列的雙人資料與報告已在磁碟。 | 如需更新對 formal data 的配對，先以 12-01 合併資料另存新報告，比對漏配。涉及換模型或補跑盲標前依 D7 取得同意。 |
| 兩篇 OpenReview 引用數 | `33347`、`IxEMXN5hCg` 查無 OpenAlex／Semantic Scholar 資料，Google Scholar 曾出現人機驗證。 | 有允許的一手來源才補。網頁照現況顯示 `—`。 |
| 舊版文案及探索工作 | 舊 1,328 列已做 112 批原文與稽核核對，ASMR Table 1／2 各模型數字仍待全文。舊分類疑點與進一步系統檢索曾暫緩。2026-11-23 時使用者已停止舊 D 類全量重讀與頁面審查，後續另有 v6 建置與第 24 輪原文核對。 | 尚未重啟的事項可追溯 [11-23 原始待辦](archive/design/open_items_2026-11-23.md)、[11-25 交接](HANDOFF_CONTINUE_2026-11-25.md)、[舊版檢核](checks/site_evidence_review/RECONCILIATION.md) 和 [專案交接](HANDOFF.md)。舊 `loops.csv`、`loops_v4.xlsx` 與 `patch31.py` 屬舊 schema。現行正式資料由 v6 流程讀寫。 |

## 續作入口

- 現行準則以 [分類標準](design_v6_2026-11-23.md)、[CODE_V6](checks/r23_code/CODE_V6.md)、[第 24 輪規則包](round24_tools/RULEPACK_V6.md) 與裁定紀錄互相核對。標註批次、候選修正和歷史備份各自保存。
- 正式網頁由 [integrate_v6.py](../xai/v6/integrate_v6.py) 讀網站專用資料建置。三站以同一份驗證後建置發布。現有 `xai/build_v6` 是另一個本機建置目錄。
- 候選摘要的待譯 ID、數值差異和譯文檔位置見 [逐篇待辦](../ai_search/translation_pending_2026-12-02.json)。
- 整理和查詢索引的操作說明見 [ai_search/README.md](../ai_search/README.md)。
