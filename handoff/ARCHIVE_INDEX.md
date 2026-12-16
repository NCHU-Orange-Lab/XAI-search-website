# 歷史資料壓縮索引（2026-12-16）

下列資料夾已壓成 zip，放在原資料夾所在的位置。zip 內的路徑相對於 zip 所在的資料夾，所以交接文件中的連結 `<資料夾>/<路徑>` 對應到 `<資料夾>.zip` 內的同名成員（AI 搜尋以 `<zip 路徑>!<成員路徑>` 表示）。每個檔案的大小、SHA-256 與修改時間記在 `handoff/archive_manifests/` 的 `.tsv.gz`。

還原單一 zip：`python -X utf8 -B kb/archive_history.py restore <zip 路徑>`；全部還原：`... restore all`。還原時逐檔核對 SHA-256，遇到內容不同的既有檔案會停下。

仍被網站建置、每週收錄、發布、引用數與分級、規則檢查、知識庫、匯出、AI 搜尋或現行交接指令讀寫的路徑都留在原位，清單見 `kb/archive_history.py` 的 `KEEP`。論文全文快取 `handoff/fulltext_cache/` 依專案規範只新增、不刪改，未壓縮。

| zip | 內容 | 檔案數 | 原始大小 | zip 大小 |
|---|---|---:|---:|---:|
| `handoff/checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_001-020.zip` | 第 24 輪補審的信心合併試跑快照（每份為一次完整試合併的輸入、輸出與報告） | 4,041 | 1.46 GB | 0.40 GB |
| `handoff/checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_021-040.zip` | 第 24 輪補審的信心合併試跑快照（每份為一次完整試合併的輸入、輸出與報告） | 4,400 | 1.50 GB | 0.41 GB |
| `handoff/checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_041-060.zip` | 第 24 輪補審的信心合併試跑快照（每份為一次完整試合併的輸入、輸出與報告） | 4,400 | 1.51 GB | 0.41 GB |
| `handoff/checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_061-080.zip` | 第 24 輪補審的信心合併試跑快照（每份為一次完整試合併的輸入、輸出與報告） | 4,400 | 1.52 GB | 0.41 GB |
| `handoff/checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_081-100.zip` | 第 24 輪補審的信心合併試跑快照（每份為一次完整試合併的輸入、輸出與報告） | 4,400 | 1.53 GB | 0.41 GB |
| `handoff/checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_101-120.zip` | 第 24 輪補審的信心合併試跑快照（每份為一次完整試合併的輸入、輸出與報告） | 4,400 | 1.53 GB | 0.42 GB |
| `handoff/checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_121-140.zip` | 第 24 輪補審的信心合併試跑快照（每份為一次完整試合併的輸入、輸出與報告） | 4,400 | 1.54 GB | 0.42 GB |
| `handoff/checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_141-160.zip` | 第 24 輪補審的信心合併試跑快照（每份為一次完整試合併的輸入、輸出與報告） | 4,400 | 1.55 GB | 0.42 GB |
| `handoff/checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_161-180.zip` | 第 24 輪補審的信心合併試跑快照（每份為一次完整試合併的輸入、輸出與報告） | 4,400 | 1.55 GB | 0.42 GB |
| `handoff/checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_181-200.zip` | 第 24 輪補審的信心合併試跑快照（每份為一次完整試合併的輸入、輸出與報告） | 4,411 | 1.56 GB | 0.42 GB |
| `handoff/checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_201-219.zip` | 第 24 輪補審的信心合併試跑快照（每份為一次完整試合併的輸入、輸出與報告） | 4,199 | 1.49 GB | 0.41 GB |
| `handoff/checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_220_except_translations.zip` | 第 24 輪補審的信心合併試跑快照（每份為一次完整試合併的輸入、輸出與報告） | 322 | 0.50 GB | 0.19 GB |
| `handoff/checks/r24_read/review_remaining_2026-12-03/review_remaining_other_items.zip` | 補審期間的其他試跑、稽核、追蹤與腳本 | 991 | 0.20 GB | 0.07 GB |
| `handoff/checks/r24_read/rejudge_2026-12.zip` | 第八至十批規則重判的逐篇工作檔 | 5,136 | 0.11 GB | 0.03 GB |
| `handoff/checks/r24_read/judge.zip` | 第 24 輪裁判輸出 | 1,403 | 0.01 GB | 0.00 GB |
| `handoff/checks/r24_read/verify.zip` | 第 24 輪核對輸出 | 1,723 | 0.01 GB | 0.00 GB |
| `handoff/checks/r24_read/batches.zip` | 第 24 輪批次定義 | 357 | 0.00 GB | 0.00 GB |
| `handoff/checks/r24_read/merge_in.zip` | 第 24 輪合併輸入 | 46 | 0.03 GB | 0.01 GB |
| `handoff/checks/r24_read/audit_2026-12.zip` | 第 24 輪 5% 稽核 | 88 | 0.00 GB | 0.00 GB |
| `handoff/checks/r24_read/codex_logs/codex_logs_archived.zip` | 第 24 輪 Codex 執行紀錄（arxiv.lock 留在原位） | 978 | 0.96 GB | 0.33 GB |
| `handoff/checks/r26_site/build_audit15_2026-12-03.zip` | 12-03 前後的網站試建置 | 12 | 0.05 GB | 0.02 GB |
| `handoff/checks/r26_site/build_candidate_expansion.zip` | 12-03 前後的網站試建置 | 11 | 0.04 GB | 0.01 GB |
| `handoff/checks/r26_site/build_candidate_zh_2026-12-03.zip` | 12-03 前後的網站試建置 | 12 | 0.05 GB | 0.02 GB |
| `handoff/checks/r26_site/build_candidates.zip` | 12-03 前後的網站試建置 | 11 | 0.04 GB | 0.01 GB |
| `handoff/checks/r26_site/build_candidates_zh_preview.zip` | 12-03 前後的網站試建置 | 10 | 0.04 GB | 0.01 GB |
| `handoff/checks/r26_site/build_loop_review_178_2026-12-03.zip` | 12-03 前後的網站試建置 | 12 | 0.05 GB | 0.02 GB |
| `handoff/checks/r26_site/candidate_translation_review_2026-12-03.zip` | 候選摘要譯文審查 | 53 | 0.03 GB | 0.01 GB |
| `handoff/checks/r26_site/github_candidate_release_710de4d385c1411aa98d8da0bdcabb32.zip` | 候選頁的 GitHub 發布包 | 111 | 0.13 GB | 0.10 GB |
| `handoff/checks/r26_site/site_candidate_release.zip` | 候選頁的發布包 | 117 | 0.15 GB | 0.12 GB |
| `kb/results/site_20261214_060522.zip` | 已被取代的正式建置（每份含 production/ 與發布紀錄） | 22,361 | 0.31 GB | 0.12 GB |
| `kb/results/site_20261214_064046.zip` | 已被取代的正式建置（每份含 production/ 與發布紀錄） | 22,361 | 0.31 GB | 0.12 GB |
| `kb/results/site_20261214_080621.zip` | 已被取代的正式建置（每份含 production/ 與發布紀錄） | 22,361 | 0.31 GB | 0.12 GB |
| `kb/results/site_20261215_004130.zip` | 已被取代的正式建置（每份含 production/ 與發布紀錄） | 22,381 | 0.31 GB | 0.12 GB |
| `kb/results/site_20261215_014845.zip` | 已被取代的正式建置（每份含 production/ 與發布紀錄） | 22,699 | 0.32 GB | 0.12 GB |
| `kb/results/site_20261215_154614.zip` | 已被取代的正式建置（每份含 production/ 與發布紀錄） | 22,699 | 0.32 GB | 0.12 GB |
| `kb/results/site_20261215_194127.zip` | 已被取代的正式建置（每份含 production/ 與發布紀錄） | 22,699 | 0.32 GB | 0.12 GB |
| `kb/results/chrome_1214.zip` | 12-14 Chrome 實測時的建置 | 22,365 | 0.31 GB | 0.12 GB |
| `kb/results/judgment_1213.zip` | 12-13 爭議裁定的逐題紀錄與建置 | 44,687 | 0.80 GB | 0.28 GB |
| `kb/results/backfill_parallel.zip` | 歷史補審（b001–b217）平行批次的輸入、輸出與紀錄 | 69,208 | 0.72 GB | 0.29 GB |
| `kb/results/backfill.zip` | 歷史補審的批次紀錄 | 14,978 | 0.24 GB | 0.08 GB |
| `kb/results/resume_20261212.zip` | 補審續跑的檢查點與最終驗證 | 12,394 | 0.23 GB | 0.08 GB |
| `kb/results/formal15.zip` | 首批 15 篇正式資格試辦與舊站下架紀錄 | 22,313 | 0.11 GB | 0.04 GB |
| `handoff/archive/backups.zip` | 各輪規則修訂前、重判前、合併前備份 | 984 | 0.22 GB | 0.06 GB |
| `handoff/archive/releases.zip` | 歷史網站建置與第 32 版發布包 | 34 | 0.11 GB | 0.04 GB |
| `handoff/archive/trials.zip` | 合成測試、推導比較、誤合併輸出 | 13 | 0.01 GB | 0.00 GB |
| `handoff/archive/legacy-v4.zip` | v4 CSV 與 Excel 匯出 | 2 | 0.01 GB | 0.00 GB |
| `handoff/archive/design.zip` | 舊分類設計、代號草案和當期待辦 | 5 | 0.00 GB | 0.00 GB |
| `xai/sites-xai-v6.zip` | 已下架的 ChatGPT Site 專案 | 185 | 0.16 GB | 0.13 GB |

合計 48 個 zip、403,973 個檔案，原始 24.24 GB，壓縮後 7.45 GB。
