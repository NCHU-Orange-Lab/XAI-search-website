# XAI2 工作區歸檔索引

2026-12-16 更新。工作區最上層只有 `AGENTS.md` 與四個資料夾：`handoff/`（交接、規則、各輪工作資料、全文快取）、`kb/`（收錄、發布與研究用知識庫的程式與結果）、`xai/`（網站程式與正式分類資料）、`ai_search/`（本機全文索引）。

## 接手與現行資料

- 最新進度與待辦見 [後續工作紀錄](HANDOFF_FOLLOWUP_2026-12-14.md) 與 [跨 AI 工作交接](HANDOFF_NEXT_AI_2026-12-14.md)。另見 [專案工作規範](../AGENTS.md)。
- 分類規則、使用者裁定與程式分別在 [現行設計](design_v6_2026-11-23.md)、[收錄規則](../kb/rules/intake.md)、[第 24 輪裁定紀錄](checks/r24_read/RULE_DECISIONS_R24.md) 和 [v6 程式](../xai/v6/)。
- 正式分類資料在 [xai/data](../xai/data/) 與 [r26_site](checks/r26_site/)（`loops_v6.json`、`citations.json`、`venue_rank.json`）。現行正式建置是 `ai_search/search.py` 的 `PUBLISHED` 所指的 `kb/results/site_<時間>/production/`。
- 每週收錄的批次在 [kb/results/weekly](../kb/results/weekly/)，流程見 [xai-intake skill](../.agents/skills/xai-intake/SKILL.md)。
- 研究用知識庫（查詢工具、MCP server、語意搜尋、給 AI 的使用說明）在 [kb/research](../kb/research/README.md)。GitHub 的 `workspace` 分支由 [kb/export_workspace.py](../kb/export_workspace.py) 匯出。
- 論文全文快取在 `handoff/fulltext_cache/`，只新增、不刪改。

## 歷史資料

2026-12-16 把不再被任何現行流程讀寫的歷史資料夾壓成 48 個 zip（約 40 萬個檔案，24.2 GB 壓成 7.5 GB），放在原資料夾的位置。逐一清單、還原方式與仍留在原位的路徑見 [歷史資料壓縮索引](ARCHIVE_INDEX.md)。交接文件中指向這些資料夾的連結，對應到同位置 zip 內的同名路徑。

| 用途 | 位置 |
|---|---|
| 第 24 輪補審的試合併快照、稽核、裁判與核對 | `checks/r24_read/*.zip`、`checks/r24_read/review_remaining_2026-12-03/*.zip` |
| 12-03 前後的網站試建置與候選頁發布包 | `checks/r26_site/*.zip` |
| 已被取代的正式建置、補審與裁定紀錄 | `../kb/results/*.zip` |
| 各輪規則修訂前、重判前、合併前備份；試跑；舊設計；v4 匯出；舊發布包 | `archive/*.zip` |
| 已下架的 ChatGPT Site 專案 | `../xai/sites-xai-v6.zip` |
| patch 前資料、排序功能前的程式備份 | [xai/archive](../xai/archive/)（未壓縮） |
| 本次之後的修改前備份 | [checks/r26_site/archive_1214](checks/r26_site/archive_1214/)（未壓縮，每週流程會在此新增子資料夾） |

仍留在原位、未壓縮的歷史資料：最新兩份正式建置與 `chrome_stream_1214`（舊交接的啟動檢查仍指向它）、`checks/r23_code`、`checks/r24_search`、`checks/r25_agree`、`checks/r25_recode` 與其他小型輪次資料夾。原始備份、試跑輸出與發布包保留當時內容，歷史試跑腳本可能指向舊 `Desktop/XAI`，使用前依專案規範核對。使用本機全文索引時，zip 內的檔案以 `<zip 路徑>!<成員路徑>` 表示，可用 `--path` 搜尋。 [AI 搜尋入口](../ai_search/README.md) · [12-03 逐檔搬移與重複副本清單](../ai_search/organization_2026-12-03.json)
