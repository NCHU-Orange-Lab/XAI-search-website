# 接續交接檔（2026-12-02，最新進度）

本檔接在 `handoff/HANDOFF_CONTINUE_2026-12-01.md` 之後，是**目前最新的接續狀態**。`AGENTS.md` 與 2026-12-01 版中的規則決定、操作紅線與路徑提醒仍然有效；本檔記錄 2026-12-01 晚間至 2026-12-02 上午完成的工作與最新磁碟／部署狀態。

---

## 1. 目前整體狀態（一句話）

OpenAlex ＋ Semantic Scholar 引用數已補齊至 **2,395 / 2,397 篇（99.92%）**（僅 2 篇 OpenReview workshop 論文查無紀錄），第 03 章搜尋器已完成整合、多層排序解耦（常駐左側上方）與桌面／手機版面修正，**2,306 列英文 `P1–P3`／`E` 已全面翻譯為繁體中文（保留英文專有名詞）**，新版網站已重建並部署至 Cloudflare Pages 正式站（`e3f08777`）。**本次 ChatGPT Site 同步已取消。** 依 2026-12-02 指示，取消 Claude Artifact 第 32 版與舊轉址頁的更新。

| 項目 | 數字／狀態（2026-12-02 實測） |
|---|---|
| `handoff/checks/r26_site/loops_v6.json` | 3,352 列（2,396 篇論文；已將 2,306 列英文 `P1–P3`／`E` 譯為繁中；原檔備份 `handoff/archive/backups/r26_site/loops_v6.json.bak_before_zh`） |
| `handoff/checks/r26_site/citations.json` | **2,395 / 2,397 篇（99.92%）**（OpenAlex 2,300 篇 ＋ Semantic Scholar 95 篇；僅 2 篇 OpenReview workshop 無紀錄） |
| `handoff/checks/r26_site/build_rank/` | 最新建置（`index.html` 434,262 chars），`integrate_v6.py` 檢查全數通過 |
| Cloudflare Pages `xai2-survey` | 最新部署 **`e3f08777`**（`main` 分支）；HTML 與 6 份 JSON 與本機 `build_rank/` 逐位元組一致 |
| GitHub Pages `XAI-search-website` | 已上線（`https://nchu-orange-lab.github.io/XAI-search-website/#ch=explorer`，`main` 分支，含 `.nojekyll`）；`index.html` 與 6 份 JSON 與本機 `build_rank/` 逐位元組一致 |
| ChatGPT Site | **第 4 版（1,328 筆）**，本次同步已取消 |

---

## 2. 本期已完成的工作（2026-12-01 20:00 至 2026-12-02 08:57）

### 2.1 OpenAlex ＋ Semantic Scholar 引用數補抓（2,394 / 2,397，99.87%）
- 更新 `xai/v6/fetch_citations.py`：支援環境變數 `OPENALEX_API_KEY`（不將金鑰寫入檔案）、每 25 篇印出進度、每 50 篇原子性增量存檔（`.tmp` + `os.replace`）、偵測 `X-RateLimit-Remaining-USD < 0.001` 時正常結束不卡休眠。
- 分階段補抓完成：OpenAlex `1,630` → `1,996`（12-01 晚）→ `2,298`（12-02 08:55）→ `title.search` 補 1 篇（`2,299`）→ Semantic Scholar 批次 API 補回全數 **95 篇** arXiv 論文 → Google 搜尋查出 `37551`（`arXiv:2406.03642`）於 OpenAlex 有 8 次引用 → 合計 **`2,395 / 2,397` 篇（99.92%）**。僅剩 2 篇純 OpenReview workshop 論文（`33347`、`forum?id=IxEMXN5hCg`）無 OpenAlex／Semantic Scholar 紀錄（Google Scholar 因觸發 reCAPTCHA 依規範停止）。

### 2.2 第 03 章搜尋器整合與版面優化
- **搜尋列與版面修正**（`xai/v6/papers_section_v6.html`、`xai/v6/integrate_v6.py`）：
  - 將搜尋範圍（`#pf-qscope`）與排序預設（`#pf-sort`）從收合折疊區拉回主搜尋列右側；手機版兩欄並排不折行。
  - 修正 `.tbl .pptable` 桌面與 375px 手機版寬度溢位（移除 `min-width:720px` 與群組標題 `white-space:nowrap`，調整內距字級，桌面 10 欄全部完整顯示、手機消滅右側空白條紋與置中錯位）。
  - 統一「複製書目」按鈕 `white-space:nowrap`、修正搜尋框原生 `×` 重複按鈕、調整手機版「↑ 頂端」不遮擋內容、修正頁尾分頁跳轉目標（`#s5-tabs` → `#s-papers`）。
- **卡片與篩選增強**（`xai/v6/papers_v6.js`）：
  - 預設「依論文」卡片顯示 `問題：`（`P1`）與 `結果：`（`P2`）摘要。
  - 「逐 loop」卡片補上 `bibExtra(x)`（引用數／CORE／SJR 標籤）並統一按鈕為「複製書目」。
  - 左側「風險・模態與書目」新增 `CORE`（`#pf-core`）與 `SJR`（`#pf-sjr`）篩選，並支援 `core:`、`sjr:` 搜尋前綴；收合群組標題旁顯示 `（已選 N）`。
- **解耦多層排序（常駐左側上方）**：
  - 將 `cmpByKey()` 解耦為 11 個正交單維度比較器（`rel`、`cite`、`core`、`sjr`、`year`、`grade`、`pi3`、`pub`、`warn`、`name`、`orig`）＋ `compareByChain()`，缺值（`cite`/`core`/`sjr`）一律排最後。
  - 「**多層排序組合**（`#pf-sort-builder`）」與「**篩選條件**（`#pf-sidebar`）」並置於左側常駐欄（上排序、下篩選；手機版由「排序與篩選 ▾」統一展開），支援最多 5 層不重複組合、`↓`/`↑` 切換、無純文字關鍵字時 `搜尋相關性` 顯示 `（需有搜尋字詞）` 提示、URL 參數同步（`sort=core:desc,year:asc`）、以及表格欄頭 `Shift + 點擊` 追加次排序。

### 2.3 2,306 列英文 `P1–P3`／`E` 繁體中文化
- 備份 `handoff/checks/r26_site/loops_v6.json` 至 `handoff/archive/backups/r26_site/loops_v6.json.bak_before_zh`。
- 以 `run_workflow` 分 47 批（每批 50 列，4 波並行 `flash` 代理，JSON Schema 驗證 `idx`）將全部 **2,306 列**英文 `P1`、`P2`、`P3`、`E` 譯為繁體中文，保留所有英文專有名詞、模型／資料集／指標名稱、數字與圖表編號（如 `Table 1`、`Fig. 2`）。
- 合併驗證：全部 3,352 列中，非 `P1–P3`/`E` 欄位變動數為 **`0`**，僅剩 6 筆純專有名詞／數值欄位不含中文。

### 2.4 文件同步與部署
- 已同步更新 `AGENTS.md`（§1、§2-4）與 `handoff/HANDOFF.md`（§9、§10、§11），移除過時的「第 24 輪暫停」描述。
- 已重建 `handoff/checks/r26_site/build_rank/`（`integrate_v6.py` + `stage_cloudflare.py`）並部署至 Cloudflare Pages `xai2-survey`（`e3f08777`）。
- 已將 `build_rank/` 靜態成品（排除 `_headers`、加入 `.nojekyll`）推送至 `https://github.com/NCHU-Orange-Lab/XAI-search-website.git`（`main` 分支）並啟用 GitHub Pages（`https://nchu-orange-lab.github.io/XAI-search-website/#ch=explorer`）。

---

## 3. 剩餘待辦（沿用優先序）

1. **先前暫緩／視需要處理項目**（見 `HANDOFF_CONTINUE_2026-12-01.md` §5）：
   - 5% 稽核發現的 15 項錯誤（含 2 篇判定錯 `2510.01228`、`2609.35210` 與 13 項欄位錯，先不修）。
   - 中、低信心篩檢 1,244 篇（`rejudge_2026-12/screen/flagged_all.json`，先不重判）。
   - 第 24 輪約 2,065 列原文逐列核對（已完成 `P1–P3`／`E` 繁中化，尚未比照 Codex 舊列逐列回原文核對）。
   - `O`/`C` 類單篇議題維持暫判；稽核 66 則 `rule_issues` 尚未彙整裁定。
   - 最後 2 篇純 OpenReview workshop 引用數（`33347` `neurosurg`、`forum?id=IxEMXN5hCg` `hegde`）：因 OpenAlex／Semantic Scholar 無紀錄且 Google Scholar 觸發 reCAPTCHA，網頁維持顯示「`—`」（其餘 `2,395 / 2,397` 篇、99.92% 已補齊）。

## 4. 稽核、重判與原文核對重啟（2026-12-02）

- 使用者已同意啟動大型批次並可使用超過 3 個子代理。本輪由主代理核對稽核錯誤，3 個子代理分別處理重判、逐列文案與規則議題。
- 四項範圍與來源見 `handoff/checks/r24_read/review_queue_2026-12-02.json`。稽核發現、候選列分別記於 `review_audit_findings_2026-12-02.json` 與 `review_audit_candidate_2026-12-02.json`。三份持續新增的 JSONL 為同資料夾的 `review_screen_2026-12-02.jsonl`、`review_evidence_2026-12-02.jsonl`、`review_rule_issues_2026-12-02.jsonl`。續作時以各檔唯一 ID 核算進度。
- 新裁定已寫入設計檔與 CODE_V6，並重新產生規則包。AUD-02：讀數同時選入無標籤樣本並為其首次指派標籤時，依 R73 記 `augment data`（候選列 `review_rule_candidate_2026-12-02.json`）。AUD-21：有基線對照的正文主要量化圖可作 U07 的正文主要比較。AUD-22：將單層 attention 輸出按來源 token 分解，再取指定 token 貢獻範數，記 `read.02`。
- 候選資料尚未正式合併。續作時先讀各項稽核或重判與原文證據，再確定連動欄位；仍有規則歧義的項目保留待使用者裁定。
- 66 則規則議題已完成首輪彙整；其中 2 則仍缺直接來源。重判已分為清單索引 0–621 與 622–1243，第二份結果在 `review_screen_shard2_2026-12-02.jsonl`。排除名單候選變更見 `review_audit_exclusions_2026-12-02.json`。

## 5. 候選論文搜尋頁（2026-12-02）

- 新增獨立 `candidates.html`。原第 03 章旁有入口，頁面沿用上方搜尋與桌面左側篩選，手機可展開主題、狀態與年份選單。
- `data/candidates.json` 有 8,681 篇。主題由原 arXiv 查詢標籤推得。第 24 輪 s123 批中未保留的 12 篇標為初篩狀態待核對。
- 建置為 `handoff/checks/r26_site/build_candidates/`。Cloudflare Pages 部署 `2a7351d3`，GitHub Pages main commit `292b48f`。兩站均已與本機比對兩個 HTML 及 7 份 JSON，內容逐位元組一致。ChatGPT Site 依先前取消同步的指示未更新。

## 6. 候選論文摘要繁體中文化（2026-12-02）

- 使用者已同意全數翻譯，最多 3 個並行工作程序，每批 50 篇。公開候選頁 8,681 篇中原有 8,678 份摘要，另 3 篇的 arXiv 原文已從本機 HTML 快取補入 `handoff/checks/r26_site/candidate_abstracts_supplement.json`。
- 譯文逐批寫到 `handoff/checks/r26_site/candidate_abstracts_zh_*.jsonl`。續作命令為 `python -X utf8 xai/v6/translate_candidate_abstracts.py handoff/checks/r26_site/build_candidates_zh_preview/data/candidates.json handoff/checks/r26_site --workers 3 --batch-size 50`，會按 ID 跳過已完成的摘要。若工作程序還在執行，先監看原程序。
- 發布時用 `integrate_v6.py --candidate-translations handoff/checks/r26_site` 搭配既有正式資料與新輸出目錄。建置會拒絕未全數覆蓋的譯文。繁中摘要優先顯示，英文原文可展開，兩種語言均可搜尋。本機預覽目錄有部分譯文供介面測試，禁止直接發布這份預覽。
- 本輪檢查點有 246／8,681 篇譯文通過 ID 與數值檢查。較早的工作程序遇到模型容量限制已重啟，目前新的三路工作程序仍在執行，尚未發布。

## 7. 候選論文搜尋整合正式發布（2026-12-02）

- 第 03 章共用查詢並分開顯示正式收錄與候選論文的命中篇數。候選結果新增中英術語對照、標題與摘要相關性排序、命中片段、排除理由搜尋範圍，以及書目複製。正式收錄卡片可開啟相關候選。
- 同一份建置位於 `handoff/archive/releases/r26_site/build_candidate_search_local/`。正式部署為 Cloudflare Pages `e19e8b0b`、GitHub Pages `1f82a31` 及原有 ChatGPT Site 第 5 版。兩份 HTML 及七份 JSON 已與三站公開內容核對。ChatGPT Site 的 HTML 比對排除平台插入的 script。
- 本版已上線英文摘要與中英術語對照。全量繁中摘要翻譯另循 §6 的完整覆蓋建置流程發布。

## 8. 候選搜尋限獨立頁（2026-12-02）

- 依使用者更正，取消第 03 章共用搜尋與相關候選按鈕。原有導覽入口連到獨立候選搜尋頁，搜尋強化留在該頁。
- 正式建置 `handoff/archive/releases/r26_site/build_candidate_standalone/` 的 `index.html` 與 §5 版逐位元組一致。Cloudflare Pages `1d81f5d3`、GitHub Pages `ce123d0`、原有 ChatGPT Site 第 6 版均已核對兩份 HTML 與七份 JSON。

## 9. 候選論文搜尋移入第 08 章（2026-12-02）

- 目錄與章節上下頁使用既有 `#ch=candidates` 路由。開啟第 08 章時才載入候選資料，原獨立網址仍可開啟。第 03 章搜尋區與 §8 版一致。
- 正式建置 `handoff/archive/releases/r26_site/build_candidate_ch08/`。Cloudflare Pages `46daab84`、GitHub Pages `2adf70c`、原有 ChatGPT Site 第 7 版。已核對三站兩份 HTML 與七份 JSON，並在 Cloudflare 正式站驗證同頁切換、搜尋、瀏覽器上一頁／下一頁及 375 px 版面。
