# XAI Survey 本機 AI 搜尋

先讀 [2026-12-14 後續工作紀錄](../handoff/HANDOFF_FOLLOWUP_2026-12-14.md)、[2026-12-14 跨 AI 工作交接](../handoff/HANDOFF_NEXT_AI_2026-12-14.md) 與 [判決實施紀錄](../handoff/JUDGMENT_2026-12-14.md)。本目錄提供本機 SQLite 全文索引與查詢工具。原文、程式、工作紀錄、網站成品及備份都能透過清冊定位。

## 先找哪一份資料

| 要查的內容 | 來源 | 查詢範圍 |
|---|---|---|
| 每週收錄及個案裁定 | [現行收錄規則](../kb/rules/intake.md) 與 [w20261221 的 13 項裁定](../kb/rules/RULINGS_2026-12-22_weekly.md)，另見 [w20261228 逐篇裁定](../kb/results/weekly/w20261228/RULINGS.md)（source） | `rules` |
| 現行分類、欄位、邊界規則 | [正式分類設計](../handoff/design_v6_2026-11-23.md) §1–§8、[標註說明](../handoff/checks/r23_code/CODE_V6.md)、[規則包](../handoff/round24_tools/RULEPACK_V6.md)、[裁定紀錄](../handoff/checks/r24_read/RULE_DECISIONS_R24.md) | `rules` |
| 工作進度、歷次決定及續作 | [最新跨 AI 交接](../handoff/HANDOFF_NEXT_AI_2026-12-14.md)、[12-03 快照](../handoff/WORK_STATUS_2026-12-03.md)、[12-02 交接](../handoff/HANDOFF_CONTINUE_2026-12-02.md)、[專案交接](../handoff/HANDOFF.md) | `progress` |
| 網站上現在看得到的內容 | [正式建置](../kb/results/site_20261228_092755/production/) 中的兩份 HTML、八份完整資料 JSON 與知識庫 manifest。`loops` 是收錄 loop，`excluded` 是整篇排除，`excluded_loops` 是個別排除，`prelim` 是待定，`candidates` 是候選，`citations` 和 `venue_rank` 分別是引用數與發布處分級，`candidate_abstracts_zh` 是已驗證的繁中摘要。網頁使用的 `data/parts/` 為相同資料的分段副本，查詢時不重複計算。[Chrome 修正與驗收](../handoff/HANDOFF_CHROME_2026-12-14.md)、[κ 與引用數更新](../handoff/HANDOFF_FOLLOWUP_2026-12-14.md) | `published` |
| 原始資料、網站和分類實作 | [資料目錄](../xai/data/)、[網站與分類程式](../xai/v6/)。`loops_v6.json` 是正式分類合併來源，網站使用 [整合過文案的來源](../handoff/checks/r26_site/loops_v6.json)。 | `source`、`rules`、`review` |
| 篩檢、重判、稽核、譯文、原文核對 | [第 24 輪工作資料](../handoff/checks/r24_read/)、[網站與譯文工作資料](../handoff/checks/r26_site/)、[其他輪次檢查](../handoff/checks/)。候選修訂的狀態以相應工作檔為準。 | `review` |
| 論文原文與附件 | [全文快取](../handoff/fulltext_cache/)，依論文 ID 核對來源、章節、頁碼及圖表。 | `papers` |
| 歷史版本、輸出、備份、封存 | 各工作目錄中的原位置。相同內容有共同 SHA-256，所有路徑與封存成員各自保留。 | `history`、`runtime` |

使用者已裁定的現行規則以設計檔、裁定紀錄及規則包為準。CODE_V6 的 H 節依專案規定只供允許閱讀的角色使用。一致性檢驗角色須依各自 brief 選取允許的原文與檔案。索引是導航工具，查到歷史規則、候選分類、現行分類或論文片段時，先對照結果回傳的來源路徑與位置。

### 工作區實體位置

- `handoff/` 根目錄放接手狀態、分類設計、研究決定與歷史交接。`handoff/checks/` 依輪次保存批次輸入、核對、裁判、稽核、候選修訂和網站建置。`handoff/fulltext_cache/` 放原文和附件。各 `round*_tools/` 放該輪操作程式及說明。
- `xai/data/` 放正式分類資料與舊版資料源。`xai/v6/` 放網站與分類程式。`xai/build_v6/`、`xai/cloudflare-preview/`、`xai/sites-xai-v6/` 分別有本機建置、Cloudflare 封裝範本與 Sites 專案資料。對照實際公開內容時使用上表的正式建置。
- 暫存建置、重複輸出和可重建快取的實體清理紀錄附有保留副本位置。 [清理與驗證紀錄](VERIFICATION.md)

備份、試跑和舊版發布的搬移對照見 [工作區歸檔索引](../handoff/ORGANIZATION.md)。

## 查詢指令

從工作區根目錄執行。每行輸出為一筆 JSON，可由 AI 或程式直接讀取。

```powershell
python -X utf8 -B ai_search/search.py query --scope rules '閉合度' 'L2'
python -X utf8 -B ai_search/search.py query --scope rules 'AUD-22'
python -X utf8 -B ai_search/search.py query --scope published --id 2405.14117
python -X utf8 -B ai_search/search.py query 'catastrophic forgetting' --scope papers --limit 5
python -X utf8 -B ai_search/search.py query 'draft5' --path 'RULE_DECISIONS_R24.md'
python -X utf8 -B ai_search/search.py files --contains 'r25_agree' --limit 20
python -X utf8 -B ai_search/search.py files --scope papers --gaps
python -X utf8 -B ai_search/search.py stats
```

用引號包住詞組，數個詞組會一起比對同一段文字。`query` 回傳片段、來源相對路徑、`locator`、SHA-256、原始記錄 ID 及可辨識的 arXiv ID。`locator` 對應 PDF 頁碼、文字或 JSONL 行號、JSON Pointer、試算表工作表／列號或 HTML 行範圍。公開資料的 JSON 位置可直接對回網站同名檔案。`files` 可用資料夾名或檔名查清冊，也列出空檔、尚有擷取缺口的檔案及可讀的壓縮檔成員。壓縮包內的檔案路徑使用 `壓縮檔!成員路徑`。

## 重新產生與驗證

```powershell
python -X utf8 -B ai_search/search.py build
python -X utf8 -B ai_search/search.py verify
python -X utf8 -B ai_search/search.py refresh
```

`refresh` 不必完整重建（完整 `build` 約 4 小時）就能讓索引跟上工作區：它重讀全工作區，把 `verify` 會列為新增或變更的檔案重新收錄（壓縮檔連同成員），刪除已遺失的檔案，全部在同一個交易內完成。已收錄過的位元組不會再切段；變更的檔案保留原本的 scope（`update_judgment_index.py` 指定的 published、history、rules），新檔案依路徑判定 scope。每週收錄在全部步驟與交接紀錄完成後執行一次（[xai-intake skill](../.agents/skills/xai-intake/SKILL.md)）。

需要 Python 3.11 以上的 SQLite FTS5（trigram）、`openpyxl` 與 PDF 擷取程式。PDF 優先用 `pypdfium2`，也支援 `pypdf`。`build` 在同目錄建立暫存資料庫，通過完整性檢查才取代舊索引。依下一次正式發布更新 `search.py` 的 `PUBLISHED` 路徑後可重建。`verify` 重讀全工作區非 `ai_search/` 檔案，依路徑、檔案大小及 SHA-256 比對，列出新增、變更與遺失。索引範圍涵蓋當時工作區所有原始檔案，包含隱藏檔。`.git`、平台快取、憑證檔和不能擷取文字的二進位檔仍有清冊與指紋。郵件地址與可辨識的憑證字串會從索引文字遮蔽。原檔提供原始排版、圖表與完整內容。手動圖說附在 [source_notes.json](source_notes.json)，以原始 SHA-256 核對後收錄。索引含未發布研究工作資料，存放在工作區根目錄的 `ai_search/`。網站建置和發布流程使用原有目錄。查閱 [驗證紀錄](VERIFICATION.md) 可核對這次的建置和索引覆蓋。

