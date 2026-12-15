# 整理與網站相容性驗證（2026-12-02 至 12-03，臺灣時間）

## 網站相容性

以 `xai/v6/integrate_v6.py --data handoff/checks/r26_site/loops_v6.json` 在暫存目錄重建，`check_build_v6.py` 全部通過。兩份 HTML（`index.html`、`candidates.html`）與七份 JSON（`loops`、`excluded`、`excluded_loops`、`prelim`、`candidates`、`citations`、`venue_rank`）逐位元組符合 [正式建置](../handoff/checks/r26_site/build_candidate_expansion/)。

公開讀回驗證取得以下結果。

| 平台 | 兩份 HTML | 七份 JSON |
|---|---|---|
| [Cloudflare Pages](https://xai2-survey.pages.dev/) | 逐位元組相同 | 逐位元組相同 |
| [GitHub Pages](https://nchu-orange-lab.github.io/XAI-search-website/) | 逐位元組相同 | 逐位元組相同 |
| [ChatGPT Site](https://xai-survey-v6.<owner>.chatgpt.site/) | 各移除平台插入的 1,114 bytes script 後逐位元組相同 | 逐位元組相同 |

Cloudflare Pages 的瀏覽器檢查結果如下。

- 正式搜尋初始 2,396 篇、3,352 loop。搜尋 `2405.14117` 命中 1 篇、2 loop。切到表格及逐 loop 後顯示 2 列。以引用數排序並 Shift 點年份欄，網址寫入 `sort=cite:desc,year:desc`，多層排序區可見 5 層。
- 章內候選搜尋及舊獨立入口均成功載入 8,681 篇。輸入「注意力歸因 稀疏自編碼器」後顯示兩組概念用詞，命中 351 篇，其中 1 篇完整符合、350 篇部分符合。關閉部分符合後只顯示 1 篇。
- 候選搜尋、正式搜尋及逐 loop 表格在 375 px 視窗的文件寬度均為 375 px。手機版排序與篩選可展開，深色切換可用。這些操作未出現頁面 JavaScript exception。
- 索引位於工作區根目錄 `ai_search/`。網站原始碼、資料、正式建置及發布來源均保留原路徑。此次沒有執行發布。

## PDF 與圖檔擷取

- 284 份 `.pdf` 原檔經兩種引擎檢查。280 份有文字頁索引。另有一份包含兩個純圖片頁，頁面圖說據原檔手動補入。全工作區唯一一份 PNG 也附上手動圖說。兩者均以 SHA-256 對回原檔。 [圖說資料](source_notes.json)
- `2607.20473.pdf` 曾被轉碼成含替代字元的 UTF-16，現有同篇 HTML 與 TXT 可檢索。`speith2022/paper.pdf`、`paper2.pdf` 的內容是網站驗證回應，另有落盤的 Semantic Scholar 書目與摘要。 [同篇 TXT](../handoff/fulltext_cache/papers/2607.20473.txt) · [Speith 書目與摘要](../handoff/fulltext_cache/papers_review/speith2022/s2.json)

## 檔案完整性與搜尋

- 清冊有 24,192 份實體檔案（含本次工作進度快照）和 100 個封存成員，共 24,292 條來源路徑。相同內容以 SHA-256 關聯至各原路徑。`verify` 逐檔重讀並比對，24,192 份全數相符。檢查涵蓋隱藏檔、資料來源、研究原文、歷史版本、備份與網站建置。
- 資料庫有 993,098 個可搜尋片段，約 8.79 GiB。SQLite 快速完整性檢查和 FTS5 來源一致性檢查通過。覆蓋包含正式資料中的 3,352 個 loop ID、8,681 個候選論文 ID、644 篇整篇排除、81 個排除 loop 記錄和 2,395 個引用數記錄。
- 以中文規則術語、`AUD-52`、arXiv ID、PDF 頁內文字、PNG 圖說、舊 Excel 內容、封存網站和進度檔做查詢。各類結果均可定位至來源路徑與對應的行、列、頁或 JSON Pointer。22 份含 PDF 換頁符或其他控制字元的 TXT 經修正擷取後也已加入索引。
- 24,292 條來源路徑包含 23,979 條有文字索引、1 條圖說索引、2 條部分擷取、55 條空資料、10 個外層壓縮包，以及 245 條僅清冊記錄。僅清冊記錄含 201 條版本控制或平台內部檔、41 條 Python bytecode 和上述三份有問題的 `.pdf`。兩條部分擷取分別是上述兩個圖片頁所在 PDF 和名稱為 `bioc.json` 的錯誤回應。可用 `files --gaps --limit 500` 逐條核對。 [索引操作](README.md)

## 2026-12-03 工作區清理

- 102 份確認可重建或有保留副本的檔案移至 Windows 資源回收筒，合計 134,733,035 bytes。另移除 15 個空資料夾。逐檔清單附原路徑、SHA-256、原因及保留副本位置。 [清理清單](cleanup_2026-12-03.json)
- 兩個已清除的中間展開目錄是 `build_candidate_ch08_count/` 與 `build_candidate_order/`。其 HTML 和 JSON 等資料可從各自發布包的 `dist/` 找回。Cloudflare `_headers` 由 `stage_cloudflare.py` 和同版 HTML 重建，已先核對逐位元組一致。
- r25 `_dryrun/` 的四份輸出逐位元組對應 `r26_merge_trial/backup_data_before_merge/`。r26 `trial/` 的三份資料對應 `xai/data/`，合併報告對應 `r23_code/merge_report.json`。原交接文件仍可用於重跑試跑。根目錄 SJR 表格的同一份內容保存在 `r26_site/rankings/scimagojr_2025.csv`。
- 規則包檢查及正式網站重建通過。候選頁 HTML 和七份 JSON 與正式基準逐位元組相符。首頁 HTML 唯一差異是內嵌 `BUILD.built` 日期。論文全文快取、仍被引用的建置與獨有的研究、稽核和 runner 紀錄維持原路徑。
- AI 索引已移除失效路徑。保留的 24,090 份檔案全數通過 SHA-256 比對。已重測現行規則、裁定、論文原文、正式網站資料，以及保留發布包內的 JSON 路徑。

## 2026-12-03 依用途歸檔

- 33 組來源共 1,038 份檔案重新歸位。搬移後共保留 1,034 份原檔，另外 4 份試跑輸出經位元組比對有相同副本，移至 Windows 資源回收筒。現行路徑、歷史資料分類與還原對照見 [工作區歸檔索引](../handoff/ORGANIZATION.md)。
- 現行手冊、規則附錄的路徑、舊版匯出及備份腳本指向新位置。規則包已依現行來源重新產生，`--check` 為 `OK`。第 20 輪統計腳本可從新位置讀取 `loops.r19.json`。
- 現行網站以暫存目錄重建並通過建置檢查。候選頁及七份 JSON 比對正式基準一致，首頁差異僅建置日期。Cloudflare Pages、GitHub Pages、ChatGPT Site 各比對兩份 HTML 與七份 JSON，全數相符。ChatGPT Site HTML 的比對移除平台插入的 script。
- Playwright 驗證正式論文搜尋、逐 loop 表格、引用數加年份排序、候選概念展開與部分符合切換。375 px 候選版面沒有水平溢位，深色模式與舊獨立候選入口可用，測試操作中沒有 JavaScript exception。
- 整理後的 24,087 份實體檔全數通過清冊與 SHA-256 比對，100 個封存成員有有效的外層檔案。實測依新路徑搜尋舊版 JSON、Excel、誤合併報告、ZIP 成員，以及現行規則、裁定、論文原文和正式網站資料。各結果均能對回來源及 SHA-256。

## 2026-12-03 候選摘要繁中發布

- 2,335 篇補譯完成，44 篇回查封存 arXiv 原文並修訂。8,681／8,681 篇通過覆蓋率與現行數值 token 檢查，缺漏為 0。章內與獨立候選頁可查看雙語摘要並各自搜尋。 [核對紀錄](../handoff/checks/r26_site/candidate_translation_review_2026-12-03/CONTINUE.md)
- 正式站逐檔比對兩份 HTML 與八份 JSON。Cloudflare Pages 部署 `1a82abef`、GitHub Pages commit `db825cc`、ChatGPT Site 第 11 版均通過。ChatGPT Site 的 HTML 比對排除平台插入的 script。三站繁中摘要檔的 SHA-256 為 `77378710ab9e7d5fe13b3c171d57516dac20dfd5b3550fd49a13cf8df53c29ba`。 [同份正式建置](../handoff/checks/r26_site/build_candidate_zh_2026-12-03/)
