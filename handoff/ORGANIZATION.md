# XAI2 工作區歸檔索引

## 接手與現行資料

- 最新進度與待辦見 [2026-12-14 跨 AI 工作交接](HANDOFF_NEXT_AI_2026-12-14.md)。另見 [專案工作規範](../AGENTS.md) 與 [12-03 歷史快照](WORK_STATUS_2026-12-03.md)。
- 分類規則、使用者裁定與程式分別在 [現行設計](design_v6_2026-11-23.md)、[第 24 輪裁定紀錄](checks/r24_read/RULE_DECISIONS_R24.md) 和 [v6 程式](../xai/v6/)。
- `handoff/checks/` 各輪目錄放待續作的輸入、批次結果和稽核。`handoff/fulltext_cache/` 放論文原文與附件。正式網站資料見 [現行正式建置](../kb/results/chrome_stream_1214/production/)，正式分類資料見 [xai/data](../xai/data/)。歷史檔 `xai/index.v3.html` 和 `xai/data/loops.json` 仍供網站建置使用，保留原路徑。

## 依用途找歷史資料

| 用途 | 位置 |
|---|---|
| 各輪的規則修訂前、重判前、合併前備份 | [handoff/archive/backups](archive/backups/) |
| 合成測試、推導比較、誤合併輸出 | [handoff/archive/trials](archive/trials/) |
| 舊分類設計、代號草案和當期待辦 | [handoff/archive/design](archive/design/) |
| v4 CSV 與 Excel 匯出 | [handoff/archive/legacy-v4/exports](archive/legacy-v4/exports/) |
| 歷史網站建置與第 32 版發布包 | [handoff/archive/releases](archive/releases/) |
| patch 前資料、排序功能前的程式備份、Sites 舊發布包 | [xai/archive](../xai/archive/) |

原始備份、試跑輸出與發布包保留當時內容，內部提到的歷史路徑可用搬移清單換算。歷史試跑腳本可能指向舊 `Desktop/XAI`，使用前依專案規範核對。使用本機全文索引時，可用 `--scope history` 及 `--path` 找到歸檔後的原始資料。 [AI 搜尋入口](../ai_search/README.md) · [逐檔搬移與重複副本清單](../ai_search/organization_2026-12-03.json)
