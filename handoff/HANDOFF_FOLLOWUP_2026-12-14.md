# 2026-12-14 後續工作：κ、引用數、文案、發表處等級、每週排程

接續 [HANDOFF_NEXT_AI_2026-12-14.md](HANDOFF_NEXT_AI_2026-12-14.md) 第 2 節的 ②–④。使用者指示第 ① 項（Chrome 首次載入）不做。已做的量測腳本與原始數據保存在 [kb/results/load_perf_1214](../kb/results/load_perf_1214/)，只作為參考，並未據此修改程式。

經使用者同意，已發布至 GitHub Pages，提交為 `12bf2221f2fe795b670d4d1751cc1a9461cf17b1`（基準為 `880a5be`）。[發布回執](../kb/results/site_20261214_060522/pages_receipt.json)記錄 22,359 個檔案，線上 103 項資產的雜湊全部相符。AI 搜尋的 `published` 已改指向 [site_20261214_060522](../kb/results/site_20261214_060522/production/)，N017 檢查命中 1 筆，chrome_stream_1214 轉為歷史版本。

## 結果

| 項目 | 變動 | 可核對位置 |
|---|---|---|
| ② κ | 以現行 `xai/data/loops_v6.json`（SHA-256 `daf5ff12…`）重算，依 loop ID 配對 136／150 列，14 列未配對。兩份盲標互比的結果沒有改變。舊報告已備份。 | [kappa.json](checks/r25_agree/kappa.json)、[舊版 kappa_220.json](checks/r25_agree/archive_220/kappa_220.json) |
| ② 附表 | 新附表逐列重新定位現行檔案的證據。x2601.20499（Dummy Forcing）現已收錄並配對，舊附表保持原樣。`integrate_v6.py` 改為採用 `reference_sha256` 與 kappa.json 相符的 `unpaired_review_*.json`。 | [unpaired_review_1214.json](checks/r25_agree/unpaired_review_1214.json)、[產生程式](checks/r25_agree/make_unpaired_1214.py) |
| ③ 引用數 | 現有引用數的論文由 2,396 篇增加到 3,757 篇（共 4,522 篇，依前端 dkey 計算）。OpenAlex 的既有計數已依 OpenAlex ID 更新，其中 101 篇小幅減少，依原值記錄。每筆另存查詢日期。題名比對規定 OpenAlex 結果唯一且年份差在 ±1 年內，共 79 篇，標記 `match: title`。 | [citations.json](checks/r26_site/citations.json)、[舊版](checks/r26_site/archive_1214/citations_20261204.json) |
| ③ 剩餘缺值 | 765 篇。OpenAlex 免 API key 的每日額度已經用完（回應 429）。額度重置後執行下列指令，只會補缺值。 | 見下方指令 |
| ③ 文案 | 第 08 章「在第 04 章找 CAST」與「第 04 章的收錄論文」，以及領域地圖「到第 04 章查此機制的論文」三處原誤寫為第 03 章，已更正。引用數說明改為「主要取自 OpenAlex，少數取自 Semantic Scholar 或 Google Scholar」。 | [quality_section_v6.html](../xai/v6/quality_section_v6.html)、[field_map_v6.js](../xai/v6/field_map_v6.js)、[papers_section_v6.html](../xai/v6/papers_section_v6.html) |
| ③ 發表處等級 | 舊的 venue_rank.json 以較早的資料建置，缺 461 篇。改用現行資料重建，並新增 7 個拼寫別名（ACM Web Conference→WWW、ECML-PKDD、IEEE Big Data／BigData、CIKM (oral)、ICONIP (Springer LNCS)），同時去除「（原文標示已接受）」這類全形註記。有 CORE 或 SJR 等級的論文由 1,211 篇增加到 1,570 篇。CoRL、ICASSP 在 ICORE2026 中屬 Unranked／Multiconference，COLM 不在清單內，均維持無等級。 | [venue_rank.json](checks/r26_site/venue_rank.json)、[build_venue_rank.py](../xai/v6/build_venue_rank.py) |
| ④ 每週排程 | Codex 排程 `xai2` 為 ACTIVE（每週一 09:00）。12-07 的觸發因 Codex 週額度剩 3% 而未收錄，`discovery.sqlite3` 只有 11-23 試跑的 1 筆。目前**尚無完整週期的驗收證據**，下次觸發為 12-14 09:00。 | `~/.codex/automations/xai2/automation.toml`；thread rollout 第 63601–63638 行 |

```powershell
python -X utf8 -B -u xai/v6/fetch_citations.py --loops handoff/checks/r26_site/loops_v6.json --out handoff/checks/r26_site/citations.json --resume --delay 0.5
```

## 建置與 QA

- 本機建置：[kb/results/site_20261214_060522/production](../kb/results/site_20261214_060522/production/)，build 與 `publish_pages.py` dry run 全部通過（22,357 個公開檔）。與 chrome_stream_1214 相比，8 份資料中只有 citations.json、venue_rank.json 不同，kb/manifest.json 也只有這兩項的雜湊改變。
- 瀏覽器檢查：第 08 章顯示「以相同 loop ID 配對 136／150 列，14 列無相同 ID」，附表有 14 列。第 04 章計入統計的 loop 為 7,332 個，引用數會標出查詢日期。console 沒有錯誤。
- Pages checkout `%TEMP%\xai-kb-pages-20261205-formal15` 的工作樹落後 origin/main，但 `publish_pages.py` 會先 fetch，再以 commit-tree 疊在 origin/main 上，不使用工作樹。下次發布時，`--expected-base` 填 `273766cd760c0b4a5b44e7192f6aa70c8b5e0fda`（見文末第三次發布）。

## 使用者裁定（2026-12-14，已實施）

條文記錄在 [kb/rules/intake.md](../kb/rules/intake.md) 的「2026-12-14 使用者裁定」。

1. **Backward Lens（2402.12865）維持收錄。** 正式資料不變動（`x2402.12865`）。κ 附表的 p149 去向已改為「使用者裁定維持」，κ 仍依 loop ID 配對 136／150。
2. **CVPRF 沿用 CVPR 等級。** 3 篇（2506.01274、2508.13229、2510.00635）記為 CVPR A*（Findings），有等級的論文增加到 1,573 篇。非主軌道見第 3 項。
3. **非主軌道沿用主會議等級並註明軌道。** `build_venue_rank.py` 新增 `TRACKS`（Student Abstract、Industry Track、System Demonstrations／Demo、NIER Track、Creative AI Track），`venue_rank.json` 加 `track` 欄位，網頁標籤顯示如「CORE A*（Industry Track）」。變動 7 篇：2603.26743（AAAI A*）、2508.02053、2504.15133（EMNLP A*）、2601.12812、2506.10622（EACL A）、2607.12863（ICSME A）、2611.17768（NeurIPS A*）。另修正一個對應錯誤：2502.11356 的 LNCS「Machine Learning and Knowledge Discovery in Databases. Research Track」是 ECML PKDD 主軌道論文集，原被誤判為期刊，現記 ECML PKDD A。有等級的論文 1,573 → 1,579。裁定已寫入 [intake.md](../kb/rules/intake.md)；舊檔在 `checks/r26_site/archive_1214/*_pre_track*`。

## 第二次發布（裁定實施）

提交 `6737030d42358cd61037e6ed035aee5058134157`，基準為 `12bf2221`，建置為 [site_20261214_064046](../kb/results/site_20261214_064046/production/)，另附[回執](../kb/results/site_20261214_064046/pages_receipt.json)。與前一版相比，資料只有 venue_rank.json 變動，第 08 章 p149 的附表文字也一併更新。AI 搜尋的 `published` 已改指向這版。

## 第三次發布（非主軌道裁定實施）

- 建置：[site_20261214_080621](../kb/results/site_20261214_080621/production/)，[build.log](../kb/results/site_20261214_080621/build.log)、[qa.log](../kb/results/site_20261214_080621/qa.log) 全部通過（dry run 22,357 個公開檔案）。
- 本機瀏覽器確認 4 篇標籤正確、console 無錯誤。
- 使用者同意後發布：提交 `273766cd760c0b4a5b44e7192f6aa70c8b5e0fda`，基準 `6737030d`，[回執](../kb/results/site_20261214_080621/pages_receipt.json) 線上雜湊核對通過。AI 搜尋 `published` 已改指這版並重建索引。
- 下次發布 `--expected-base` 填 `273766cd760c0b4a5b44e7192f6aa70c8b5e0fda`。

## 12-14 每週收錄

使用 xai-intake 執行 2026-11-23 至 2026-12-14 書目查詢。arXiv 七組詞共 176 筆命中（含跨詞重複），游標存於 kb/results/discovery.sqlite3。OpenAlex 兩次 HTTP 503，續跑同一日期範圍。書目仍須與正式站、候選庫及版本關係去重並查原文。尚未發布。

## 2026-12-15 後續

- **引用數續抓**：OpenAlex 免金鑰每日額度在 title 搜尋約 75 次後再度用完（HTTP 429，程式正常結束）。有引用數的論文 3,757 → 3,850，尚缺 672 篇。[紀錄](../kb/results/citations_resume_1215.log)；續抓指令不變。設定環境變數 `OPENALEX_API_KEY`（由使用者自行設定）可解除額度限制。這批新數字尚未建置發布。
- **Cloudflare 歷史部署**：使用者裁定永久刪除。`xai2-survey` 的 34 個歷史部署已全部刪除，只保留回應 410 的下架版本 `0d565679`；68 個舊網址請求全部回應 404。詳見[下架紀錄](../kb/results/formal15/retirement.md)。
- **每週收錄試跑**：`discovery.sqlite3` 已有 arXiv 7 個詞組 2026-11-23 至 2026-12-14 的 168 篇（與現有資料無重疊）；OpenAlex 來源尚未檢索。使用者同意先試跑 10 篇（批次 `kb/results/weekly/w20261215_trial/`）。新增 [weekly_review.py](../kb/weekly_review.py)（make／prep／check／status，沿用 run_backfill 的原文取得、契約與驗證，不動 backfill 清單）與 [weekly_release.py](../kb/weekly_release.py)（finish 批次 QA、trial 試合併與網站 dry run）。
- **試跑結果（10 篇，10 個 agent）**：10 篇都通過單篇驗證與批次 QA（`weekly_release.py finish`）。判定為 formal 5（x2611.29936、x2611.30117、x2611.30298、x2611.30405、x2611.31354，各 1 個 loop）、candidate 4、reference 1；規則疑義 2 項見 [RULE_ISSUES.md](../kb/results/weekly/w20261215_trial/RULE_ISSUES.md)，尚未裁定。試合併（`weekly_release.py trial`，暫存目錄，未動正式資料）：5 個 loop 併入後 7,584 列，網站建置與 `publish_pages.py` dry run 通過（22,367 個公開檔案），5 篇 formal 的 `kb/papers/<id>.json` 投影正確。
- **流程缺口（未修）**：5 篇非 formal（candidate／reference）沒有出現在網站。`xai/v6/build_candidate_search.py` 的候選清單只取第 20、24 輪檢索結果與正式排除名單，`apply_reviews` 會略過清單外的 ID；另外每筆有摘要的候選都必須有繁中摘要翻譯。每週新論文需要一個書目登錄來源與摘要翻譯步驟，才能完成整個週期。試跑結果尚未正式合併、未發布。
- **流程缺口已補（2026-12-15）**：`xai/v6/build_candidate_search.py` 多讀 `kb/results/weekly_books.json`（試合併時讀 staging 內的副本），這些書目以 status `weekly`（網站顯示「每週檢索新增」）進入候選清單；`weekly_release.py` 新增 `abstracts`（列出非 formal 論文的待譯摘要，譯文寫到批次目錄的 `abstracts_zh.jsonl`）與 `apply`（試合併檢查通過後正式合併、登錄書目、加入譯文檔）。`weekly_books.json` 目前尚不存在，正式合併第一批時建立。
- **兩項疑義已裁定**：使用者授權審查者自行決定、原則為規定不要太死，已寫入 [intake.md](../kb/rules/intake.md)「2026-12-15 裁定」並重產 RULEPACK（`build_rulepack.py --check` 回 OK；先前自 12-14 修改 intake.md 起為 STALE）。兩篇判定不變，issues 清空；原疑義存 [RULE_ISSUES_resolved_1215.md](../kb/results/weekly/w20261215_trial/RULE_ISSUES_resolved_1215.md)。
- **重跑結果**：`finish` 通過（formal 5、candidate 4、reference 1、issues 0）；`trial` 通過，10 篇全部投影正確，dry run 22,377 個公開檔案。**尚未執行 `apply`，正式資料與線上網站未變。**
- **每週流程的指令順序**：`discover.py --source arxiv|openalex` → `weekly_review.py make <batch> <ids>` → `prep` → 每篇一個 agent 依 `kb/claude_examples/BRIEF.md` 審查（驗證指令 `weekly_review.py check <batch> <id>`）→ `weekly_release.py finish` → `abstracts` 並翻譯 → `trial` → 使用者同意後 `apply` → 建置、QA、發布。
- **待辦**：其餘 158 篇 arXiv 新論文未審（清單 `kb/results/weekly_1215_new_ids.json`，前 10 篇已試跑）；OpenAlex 來源未檢索；引用數缺 672 篇。

## 第四次發布（2026-12-15，每週收錄第一批）

- 使用者同意後執行 `weekly_release.py apply w20261215_trial`：正式 loop 7,579 → 7,584，`kb/results/weekly_books.json` 建立（10 筆），譯文檔 `candidate_abstracts_zh_weekly_w20261215_trial.jsonl` 加入翻譯目錄。合併前的資料備份在 `checks/r26_site/archive_1214/pre_weekly_apply/`。
- 重建 venue_rank.json（4,527 篇）；建置 [site_20261215_004130](../kb/results/site_20261215_004130/production/)，QA 通過。發布提交 `6ef2df5e3f0b1f3ecb6371cc17a2463a00832181`（基準 `273766cd`），[回執](../kb/results/site_20261215_004130/pages_receipt.json) 線上雜湊核對通過；同時帶上 12-15 補抓的 93 筆引用數。AI 搜尋 `published` 已改指這版。
- 下次發布 `--expected-base` 填 `6ef2df5e3f0b1f3ecb6371cc17a2463a00832181`。
- 使用者同意其餘 158 篇以每篇一個 agent 審查，批次 `kb/results/weekly/w20261215_b/`。

## 每週收錄第二批 w20261215_b（2026-12-15，尚未合併）

- 158 篇原文全數取得；158 個 agent 各審一篇，全部通過單篇驗證。`finish` 通過：formal 62（82 個 loop）、candidate 80、excluded 13、rule_pending 2、reference 1。
- 96 篇非 formal 摘要由 8 個 agent 翻譯，以 [weekly_abstract_check.py](../kb/weekly_abstract_check.py) 核對數字後合併為 `abstracts_zh.jsonl`。
- `trial` 通過：全部 158 篇投影正確，dry run 22,696 個公開檔案。**尚未執行 `apply`，正式資料與線上網站未變。**
- 規則疑義 29 項（28 項在輸出檔 issues，另 1 項 2612.03059 只在審查者回報中）見 [RULE_ISSUES.md](../kb/results/weekly/w20261215_b/RULE_ISSUES.md)，尚未裁定；每篇已有暫採判定。
- 下一步：使用者決定疑義處理方式與是否合併 → `python -X utf8 -B kb/weekly_release.py apply w20261215_b` → 重建 venue_rank.json → 建置、QA → 使用者同意後發布（`--expected-base 6ef2df5e3f0b1f3ecb6371cc17a2463a00832181`）。
- arXiv 檢索游標已到 2026-12-14；OpenAlex 來源尚未檢索；引用數缺 672 篇，另外本週新增論文尚未抓引用數。

## 第五次發布（2026-12-15，每週收錄第二批）

- **疑義裁定**：使用者授權審查者自行決定。29 項逐案裁定見 [RULINGS_2026-12-15_weekly.md](../kb/rules/RULINGS_2026-12-15_weekly.md)，intake.md「2026-12-15 裁定」第 3 項指向該檔，RULEPACK 已重產（`--check` 回 OK）。2612.01445、2612.09835 由 rule_pending 改列 candidate；其餘採審查者暫採讀法，判定不變。25 篇輸出檔清空 issues 後重新驗證通過；原疑義存 `kb/results/weekly/w20261215_b/RULE_ISSUES_resolved_1215.md`。
- **合併**：`weekly_release.py apply w20261215_b`。最終判定 formal 62（82 個 loop）、candidate 82、excluded 13、reference 1。正式 loop 7,584 → 7,666；`weekly_books.json` 168 筆；譯文檔 `candidate_abstracts_zh_weekly_w20261215_b.jsonl`（96 筆）。合併前備份在 `checks/r26_site/archive_1214/pre_weekly_apply_b/`。
- **發布**：重建 venue_rank.json（4,589 篇）；建置 [site_20261215_014845](../kb/results/site_20261215_014845/production/)，QA 通過（22,695 個公開檔案）。提交 `e13ebcb7b2137c4038c70b4db2e72541ff5e29bf`（基準 `6ef2df5e`），[回執](../kb/results/site_20261215_014845/pages_receipt.json) 線上雜湊核對通過。AI 搜尋 `published` 已改指這版。
- 下次發布 `--expected-base` 填 `e13ebcb7b2137c4038c70b4db2e72541ff5e29bf`。
- **待辦**：OpenAlex 來源檢索（`python -X utf8 -B kb/discover.py --source openalex`，受每日額度限制）；引用數缺 672 篇，另本週新增 67 篇尚未抓引用數（`fetch_citations.py --resume`）；下次每週檢索 arXiv 游標自 2026-12-14 起。

## 2026-12-15 使用者設定 OPENALEX_API_KEY 後的執行結果

- 金鑰由使用者以 `setx` 存入使用者層級環境變數；指令以 `[Environment]::GetEnvironmentVariable('OPENALEX_API_KEY','User')` 讀入，金鑰內容不寫入任何檔案。
- 引用數：`fetch_citations.py --resume` 由 3,850 增至 4,140（共 4,589 篇，尚缺 449），在 title pass 約第 300／695 筆遇 HTTP 429 後正常停止。備份 `handoff/checks/r26_site/archive_1214/citations_pre_key_1215.json`。尚未重新建置與發布。
- OpenAlex 檢索：`kb/discover.py --source openalex` 七個詞組 2026-11-23 → 2026-12-14 全部 done，但 `search` 參數未加引號（非片語搜尋），寫入 53,595 筆，標題含檢索詞組者僅 87 筆；約 540 次分頁請求與引用數續抓同時進行，共用同一額度。這批結果未進入審查。
- 待使用者決定：是否把 OpenAlex 查詢改為片語搜尋（與 arXiv 的 `all:"詞組"` 一致）後清掉這批、重設 checkpoint 重跑。

## 2026-12-15 OpenAlex 金鑰檔

- `.secrets/openalex_keys.txt`：一行一把，由使用者自行貼上；`kb/openalex_keys.py` 讀取（另含環境變數 `OPENALEX_API_KEY`），不印出金鑰內容。
- `xai/v6/fetch_citations.py`、`kb/discover.py`：某把 key 每日額度用完（HTTP 429）時自動換下一把；備份 `archive_1214/fetch_citations_pre_keys.py.bak`、`discover_pre_keys.py.bak`。
- `ai_search/search.py` 的 `physical_files()` 跳過 `.secrets/`，金鑰不進索引。

## 2026-12-15 OpenAlex 改片語搜尋後重跑

- `kb/discover.py` 的 OpenAlex 查詢改為 `search="詞組"`（加引號）。舊資料庫備份 `handoff/checks/r26_site/archive_1214/discovery_pre_phrase_1215.sqlite3`，已刪除舊的 53,595 筆 OpenAlex works、67,222 筆 matches、7 個 checkpoint。
- 重跑結果（2026-11-23 → 2026-12-14，七個詞組皆 done）：2,089 筆。各詞組：linear probing 1,078、mechanistic interpretability 632、sparse autoencoder 440、activation steering 224、concept bottleneck 105、training data attribution 15、interpretability readout 11。
- 與線上 `candidates.json`（6,656 筆）依 arXiv ID 與標題比對後，未出現過的有 1,920 筆：arXiv 783 筆（標題皆不含檢索詞組；OpenAlex 比對全文，arXiv API 的 `all:` 只比對書目欄位）、非 arXiv 1,137 筆（標題含檢索詞組者 45 筆；來源以 Zenodo、Research Square、bioRxiv 為多）。清單：`kb/results/openalex_1215_new.json`。
- 這 1,920 筆尚未審查；`kb/rules/intake.md` 沒有 OpenAlex 結果的初篩條文，處理方式待使用者決定。

## 2026-12-15 使用者裁定：OpenAlex 1,920 筆的處理方式

- 使用者選定「先用摘要做一輪初篩，明顯無關者列為排除，其餘再審全文」。
- **尚未開始，須等使用者明確說要做才啟動**；啟動前仍須先告知預估 agent 數量並取得同意。
- 清單：`kb/results/openalex_1215_new.json`（arXiv 783、非 arXiv 1,137）。摘要尚未抓取。

## 2026-12-15 引用數續抓完成（金鑰檔）

- `fetch_citations.py --resume` 跑完全部 title pass，無 429。結果見下方回報數字；備份 `archive_1214/citations_pre_keyfile_1215.json`。
- 尚未重新建置與發布，線上仍是舊的引用數。

## 第六次發布（2026-12-15，補引用數）

- 引用數 4,387／4,589 篇（尚缺 202 篇，DOI 與標題皆對不到或標題對到多筆）。
- 建置 [site_20261215_154614](../kb/results/site_20261215_154614/production/)，build 與 QA 通過（22,695 個公開檔案）；與上一版相比 data/ 只有 citations.json 不同。
- 提交 `b07def4abe4d7d996f5c311b7d20b1a98ef2f582`（基準 `e13ebcb7`），[回執](../kb/results/site_20261215_154614/pages_receipt.json) 線上雜湊核對通過。AI 搜尋 `published` 與 `.claude/launch.json` 的 `xai-site-1214` 已改指這版。
- 下次發布 `--expected-base` 填 `b07def4abe4d7d996f5c311b7d20b1a98ef2f582`。

## 2026-12-15 核對 Codex 排程與瀏覽器補引用數

- **Codex 排程 `xai2`**（`~/.codex/automations/xai2/automation.toml`，每週一 09:00，ACTIVE）：prompt 指向專案 `xai-intake` skill，未寫死指令，故沿用 skill 內容。skill 已補一段：OpenAlex 為片語搜尋、新結果依 2026-12-15 裁定先摘要初篩、啟動前須取得使用者同意、金鑰讀取位置。排程 prompt 寫「通過 QA 後發布」，skill 寫「使用者同意後才執行 apply 與發布」，兩者不一致，未改動排程檔，待使用者決定。
- **引用數**：實際缺的是 225 篇（先前腳本回報 202，因 `matched` 計入 23 筆已不在 loops 的舊鍵）。清單 `checks/r26_site/citations_missing_1215.json`。以 Chrome 開 Semantic Scholar Graph API（`/graph/v1/paper/batch`、`DOI:`）補 223 篇：arXiv 222 篇（2502.12527、2509.21801 在 S2 併入另一 arXiv 編號的同題紀錄，標題與本專案相符）＋ ACM DOI 10.1145/3696410.3714642。Google Scholar 補 2 篇：2509.22230 被引用 6 次；`33347`（LLM Neurosurgeon）搜尋結果無「被引用」連結，記 0。Google Scholar 只查 2 次，未出現人機驗證。
- 現況 4,589／4,589 篇皆有引用數（OpenAlex 4,290、Semantic Scholar 319、Google Scholar 3，含 23 筆舊鍵）。備份 `archive_1214/citations_pre_s2_1215.json`。**尚未重新建置與發布。**

## 第七次發布（2026-12-15，引用數補齊）

- 建置 [site_20261215_194127](../kb/results/site_20261215_194127/production/)，build 與 QA 通過（22,695 個公開檔案）；與上一版相比 data/ 只有 citations.json 不同。
- 提交 `7f646b8399f30216c1cfad11bb8d1188b61ddf96`（基準 `b07def4a`），[回執](../kb/results/site_20261215_194127/pages_receipt.json) 線上雜湊核對通過。引用數 4,589／4,589 篇。AI 搜尋 `published` 與 `.claude/launch.json` 已改指這版。
- 下次發布 `--expected-base` 填 `7f646b8399f30216c1cfad11bb8d1188b61ddf96`。
- **待辦**：OpenAlex 1,920 筆摘要初篩（等使用者指示才開始）；Codex 排程 prompt 與 skill 對「發布是否需使用者同意」不一致，待使用者決定；遠端私有查詢待使用者決定。

## 2026-12-15 使用者裁定：每週收錄通過 QA 後發布

- 每週收錄在 trial 與網站 QA 全部通過後直接 apply、建置、發布，不需另問使用者；`xai-intake` skill 已改為與 Codex 排程 prompt 一致。任一檢查未通過就停下回報。
- 不變：大型批次（含 OpenAlex 摘要初篩）啟動前仍須先告知 agent 數量並取得同意；規則歧義仍彙整交使用者裁定。

## 2026-12-16 每週收錄改由 Claude 排程執行

- 使用者指示改用 Claude 排程。已建立排程 `xai2-weekly-intake`（每週一 09:00 本機時間；定義檔 `~/.claude/scheduled-tasks/xai2-weekly-intake/SKILL.md`；以 Bypass permissions 模式儲存）。App 開著且電腦未休眠時才會執行，錯過時於下次開啟 App 補跑。
- 排程內容：依 `xai-intake` skill 與本檔執行；通過 QA 後直接發布；arXiv 新論文超過 60 篇時只存清單等使用者同意（60 為建立排程時設的門檻，非使用者裁定）；OpenAlex 新結果只存清單、不啟動初篩。
- Codex 排程 `xai2`（`~/.codex/automations/xai2/automation.toml`）仍為 ACTIVE，未改動；兩者同時執行會重複收錄，待使用者決定是否停用。
- 2026-12-16 使用者指示停用 Codex 排程：`~/.codex/automations/xai2/automation.toml` 的 `status` 由 `ACTIVE` 改為 `PAUSED`（原檔備份 `checks/r26_site/archive_1214/codex_automation_xai2_pre_pause_1216.toml`）。`PAUSED` 這個值未能由檔案或文件驗證，Codex App 是否認得須由使用者在 App 內確認。
- 2026-12-16 使用者裁定：Claude 排程 `xai2-weekly-intake` 的 arXiv 自動審查門檻由 60 篇改為 200 篇（200 篇以內直接逐篇審查並發布，超過才只存清單等同意）。

## 2026-12-16 研究用知識庫：階段一完成

使用者目標：開新研究專案時，AI 能在研究過程中適時查詢本知識庫。GitHub 上傳整理暫停，排在這項功能之後。使用者會用 Claude Code 以外的 AI 工具，所以核心做成命令列工具。

- **規劃的四個階段**：一、精簡知識庫檔與查詢（本次完成）；二、讓各種 AI 工具呼叫（命令列為核心，另包 MCP server；網頁版 AI 讀隨網站發布的預先計算 JSON；「研究到哪一步該查什麼」的說明分別放進 Claude skill、`AGENTS.md`、`GEMINI.md`）；三、語意搜尋與專案追蹤；四、換機器可用（與 GitHub 上傳一起做）。階段二以後尚未開始，動手前須使用者同意。
- **檔案**：[kb/research/](../kb/research/) 的 `build_kb.py`、`xkb.py`、`test_xkb.py`、[README.md](../kb/research/README.md)、`xai_kb.sqlite3`（219 MB，schema 2，取自 site_20261215_194127／commit `7f646b83`；loops 7,666、papers 4,586、candidates 6,656、components 15,376）。只讀正式建置的七份 JSON，不含私有紀錄與全文。
- **查詢指令**：`info`、`fields`（含 `--search`）、`find`（`-w`、`-t`、`--phrase`、`--by paper`、`--show`）、`cross`（`--empty`）、`similar`（`--loop` 或 `-w`）、`paper`、`components`、`candidates`。
- **資料上的發現**（由審查 agent 核對，已反映在工具中）：
  - 20 個 loop 的頂層 `pi3` 與 `derived.pi3` 不同，網站採 `derived.pi3`，工具的 `pi3` 也採此值。
  - 論文分組：以連結中的 arXiv ID 為鍵，否則取該列的 arXiv `paper_id`，否則取連結末段；共 4,586 篇。`citations.json` 記 4,589 是因為兩篇 ACL Anthology 論文各有兩個 loop、連結以 `/` 結尾而各算兩篇，另 `2025.emnlp-main.1781` 與 `2506.04250` 為同一篇（SafeSteer，兩個連結），工具以明列的對照合併。
  - `excluded.json` 的 416 篇都在 `candidates.json`，其中 312 篇現行判定為 candidate、101 篇 excluded、3 篇 withdrawn；工具以 `decision` 為現行狀態，舊排除紀錄標為歷史。
  - 元件的 `missing` 有 5,007 個記有代號（含 148 個「代號＋說明文字」）、10,202 個只有文字說明、167 個為空陣列。
  - 候選 `mapping[].target` 有 210 種寫法（`read.10`、`R1/read.10`、`R1:read.10` 等），工具去除欄位前綴後比對。
- **驗證**：`test_xkb.py` 從原始 JSON 重算 456 項，全部相符。兩輪審查 workflow（第一輪 5 個 agent、67 項；第二輪 2 個 agent、19 項）指出的問題皆已修正；第二輪的獨立重算確認 find 72 組、cross 7 張表、similar 9 組的數字與排序一致。
- **維護**：每次正式發布後重建並跑測試，已寫入 `xai-intake` skill。

## 2026-12-16 研究用知識庫：階段二完成（尚未發布網站）

- **新檔案**（[kb/research/](../kb/research/)）：`GUIDE.md`（給 AI 的使用說明，單一來源）、`install.py`（裝進研究專案的 `AGENTS.md`／`CLAUDE.md`／`GEMINI.md` 與 `.mcp.json`，或裝成 Claude 全域 skill）、`xkb_mcp.py`（stdlib 的 MCP stdio server，八個工具）、`build_web.py`（產生網站 `kb/api/`：`guide.md`、`index.json`、124 個 `by-<欄位>-<值>.json`、14 個 `cross-<a>-<b>.json`，共 140 檔、約 8 MB）。
- **已安裝**：Claude 全域 skill `~/.claude/skills/xai-kb/SKILL.md`。未改動 Codex、Gemini、Antigravity 的使用者層級設定；`install.py mcp-config` 印出要加的設定。
- **動到正式流程的兩處**（備份在 `checks/r26_site/archive_1214/pre_kb_api/`）：`kb/publish_pages.py` 的允許清單加入目錄 `kb/api` 與檔名規則 `kb/api/[a-z0-9][a-z0-9_.-]*.(json|md)`；`xai/v6/integrate_v6.py` 在 `build_catalog` 之後呼叫 `build_web`，失敗時只印 warning、不中斷建置。
- **試建置**：[site_20261216_015950](../kb/results/site_20261216_015950/production/)，build 與 `publish_pages.py` dry run 通過（22,835 個公開檔案）；八份資料檔與線上版 `7f646b83` 相同，差異只有新增的 `kb/api/`。**尚未發布**，發布須使用者同意，`--expected-base` 用 `7f646b8399f30216c1cfad11bb8d1188b61ddf96`。
- **xkb.py 新增**：`--clip`、`--show <欄位>_detail`、`paper --brief`、`candidates --phrase`、文字條件支援詞內 `A|B`、列出數少於符合數時的提示、`paper` 查無紀錄時結束碼 3。
- **實測**：workflow 7 個 agent。三個 agent 在只裝了說明的空白專案回答研究問題（各跑 19–28 次查詢），三個 agent 逐項核對其回答（共 216 項主張），一個 agent 審查新程式（17 項）。三個受測 agent 都主動查詢；筆數與書目大致正確，錯誤集中在 AI 自行延伸的解讀（把代碼寫成方法描述、把 loop 數說成論文數、自排先後因果、清單項目未標來源、只看預設前 10 筆）。對應的規則已寫進 `GUIDE.md`，工具也加了提示。
- **Codex 實測**（codex-cli 0.169.0，`codex exec -s read-only`，空白專案只有 `AGENTS.md`）：Codex 主動依說明查詢，回報資料版本與「R=read.05 且文字含 jailbreak 或越獄：46 個 loop、39 篇」（與 `xkb.py` 相符），並把跨篇構想標為待驗證。但它的指令執行在本機失敗（`orchestrator_helper_launch_failed`，Codex 沙箱啟動問題），改用自己的 `node_repl` 工具直接讀 SQLite。要讓 Codex 穩定使用，需在 `~/.codex/config.toml` 登記 MCP server，待使用者決定。
- **已知限制**：安裝後再移除，檔尾換行可能與原檔差一個；網頁版資料只含單欄位清單與雙欄位交叉表；說明區塊中的筆數是安裝當時的數字，重建後要重跑安裝。
- **未做**：階段三（語意搜尋、專案描述檔與每週相關新論文）、階段四（換機器可用，與 GitHub 上傳整理一起做）。

## 第八次發布（2026-12-16，新增 kb/api）

- 發布 [site_20261216_015950](../kb/results/site_20261216_015950/production/)：提交 `63875e4dacc6a5cadb11b33fe49ff409302410cf`（基準 `7f646b83`），[回執](../kb/results/site_20261216_015950/pages_receipt.json) 線上雜湊核對通過。八份資料檔與上一版相同，新增 `kb/api/` 140 檔（22,835 個公開檔案）。
- 線上抽查 `kb/api/guide.md`、`index.json`、`by-r1-read-07.json`、`cross-r1-u2.json` 與 `kb/papers/2505.16146.json`，皆回 200 且與本機建置逐位元相同。
- AI 搜尋 `published`、`.claude/launch.json` 改指這版；`kb/research/xai_kb.sqlite3` 依這版重建，`test_xkb.py` 全部相符，Claude 全域 skill 已更新。
- 網頁版 AI 的入口：`https://nchu-orange-lab.github.io/XAI-search-website/kb/api/guide.md`。
- 下次發布 `--expected-base` 填 `63875e4dacc6a5cadb11b33fe49ff409302410cf`。
- 2026-12-16 使用者同意後，在 `~/.codex/config.toml` 加入 `[mcp_servers.xai_kb]`（原檔備份 `checks/r26_site/archive_1214/codex_config_pre_mcp_1216.toml`）。`codex mcp list` 顯示 xai_kb 為 enabled；實測結果見對話回報。

## 2026-12-16 研究用知識庫：階段三完成（語意搜尋與專案追蹤）

- **使用者選定的模型**：`intfloat/multilingual-e5-base`（ONNX，CPU）。下載 `onnx/model.onnx`（1,110,059,084 bytes，sha256 `84a4d426f7e87a6bf5bf195f0bae2c4a7d15f675b23ca96f42fab8326d7a77aa`）、`tokenizer.json` 等到 `kb/research/models/multilingual-e5-base/`；以 `pip install --user` 安裝 numpy 2.4.6、onnxruntime 1.32.0、tokenizers 0.23.3。
- **新檔案**（[kb/research/](../kb/research/)）：`embed.py`（embedding 與 `xai_kb_vectors.npz`；`build` 只重算文字有變的紀錄，中斷時由 `.partial.npz` 接續）、`watch.py`（專案描述檔 `.xai-kb/profile.json`、基準 `seen.json`、摘要 `new_<版本>.md`；登記檔 `projects.json`，目前為空）。`xkb.py` 新增 `semantic` 指令，`xkb_mcp.py` 新增 `xkb_semantic` 工具。
- **向量索引**：14,322 筆（loop 7,666、候選 6,656），首次建立 66 分鐘。loop 的文字為名稱、題名、P1–P3；候選為題名、研究目的、元件、缺口、摘要。
- **排序方式**：z 分數化的 cosine 相似度，加上 5 倍的「查詢詞在紀錄全文出現的 idf 加權比例」。英文詞整詞比對、連字號詞拆開、兩個字母的詞限大寫；中文取相鄰兩字且不跨虛詞；idf 設下限 50 筆。查詢中的否定片段（不使用 X、without X 等）會從比對中移除並註記。
- **量測**：12 題以欄位條件定義相關集合的測試題，hits@10 合計由 31（純 embedding）升到 49（共 120）。審查 agent 另以 28 題、17 個真值集合量得 hits@8 由 120 升到 139，並測過 10 種變體皆落在 132–141，未建議更動權重。人工判讀的 top-8 切題數依題目從 2/8 到 8/8 不等。
- **防誤用**：輸出列出每筆命中的詞、沒有任何結果命中的查詢詞；前幾筆命中詞的加權比例最高者不到一半時加警告。四個範圍外查詢（訓練小狗、sourdough、股價 LSTM、巧克力蛋糕）皆出現警告。`GUIDE.md` 規定筆數須用 `find` 回報、不報分數絕對值、查詢句中英並寫、否定用 `-w "欄位!=值"`。
- **審查**：workflow 2 個 agent，共 24 項（程式 14、品質 10），皆已修正。主要項目：輸出的查詢句被 `-t` 欄位覆蓋；常駐的 MCP server 不會重新載入更新後的向量檔；沒有向量的紀錄被無聲略過；`watch.py check --mark` 會把未比對的紀錄標為已看過；一個壞掉的專案會中斷 `check --all`；登記檔損毀時會被覆寫。
- **每週流程**：`xai-intake` skill 已加入 `embed.py build`、`watch.py check --all --mark`、`install.py claude-user` 三步。
- **限制**：`semantic` 是找用詞與代碼的第一步，精確度靠後續的 `-w` 提高；摘述只有一兩句的舊紀錄（P1–P3 合計不到 100 字者 1,108 個）可能排不進前面；純英文或純中文查詢各會漏掉另一種語言寫的紀錄；CLI 每次呼叫載入模型約 3–4 秒，MCP server 只有第一次需要。已在執行中的 MCP server 要重啟才會載入新程式。
- **未做**：階段四（換機器可用，與 GitHub 上傳整理一起做）。

## 2026-12-16 階段四：工作層匯出與新機器安裝（已在本機試包，尚未上傳）

- **使用者裁定**：採「AI 在本機跑查詢工具」；這次只上傳工作層到同一個專案的新分支 `workspace`；本機使用者路徑與 email 一律替換；這台為主機（每週排程與上傳），其他電腦只查詢與做研究。
- **新檔案**：[kb/export_workspace.py](../kb/export_workspace.py)（挑工作層、替換路徑與 email、外洩檢查，輸出到工作區外的資料夾）、[kb/export_build_inputs.json](../kb/export_build_inputs.json)（以 audit hook 記錄的網站建置輸入 54 個檔案與 2 個資料夾）、[kb/research/bootstrap.py](../kb/research/bootstrap.py)（新機器：下載公開資料、建知識庫檔、下載向量檔、列出後續安裝指令）。
- **路徑可攜**：5 支使用中的程式改為自動偵測（`workflow_r24.js`、`resume_backfill_driver.py`、三支 `claude_*.sh`；原檔備份 `checks/r26_site/archive_1214/pre_portable/`）。`build_kb.py` 找不到 `PUBLISHED` 建置時改用 `site_cache`；`install.py` 在非 Windows 用 `python3`。
- **匯出結果**：`<桌面>/XAI2_workspace_export`，739 個檔案、539.6 MB，git 打包後 69 MB，單一提交、未設遠端。61 個檔案有替換。不含：歷史快照、舊建置、全文快取、`claude_inputs`（含論文全文）、壓縮檔、CORE 與 SCImago 原始分級表、`.claude/launch.json`、搜尋索引、知識庫檔、向量檔、模型、金鑰。
- **驗證**：從匯出資料夾 `git clone` 後執行 `bootstrap.py`，查詢結果與主機逐位元相同；在複本內執行完整網站建置，六份資料檔與正式建置相同；複本 `git status` 乾淨、無使用者標記。
- **稽核**（workflow 2 個 agent，21 項）：必修項為一個 `.tar.gz` 的 tar 檔頭含 Windows 使用者名稱（外洩檢查未解壓縮而漏掉；已改為不匯出壓縮檔，且遇壓縮資料即判為無法檢查）、向量檔下載網址尚不存在（須建立 release `kb-vectors`）、`AGENTS.md` 的第一步指令在複本上會失敗（匯出時在 `AGENTS.md` 開頭加註記）、`build_rulepack.py --check` 在複本上回 STALE（路徑替換改變雜湊；已在 README 說明）。其餘已修或寫入 README。
- **稽核提出、未處理、待使用者知悉**：交接文件含內部工作細節（用量百分比、PID、設定檔位置、排程的權限模式），且 `HANDOFF_KB_2026-12-05.md` 與 `xai-intake` skill 寫有「內部工作紀錄留在本機」的字句，與公開發布不一致；使用者先前表示除金鑰與帳密外皆可公開。
- **完整工作區掃描**（452,362 個檔案）：OpenAlex 金鑰只在 `.secrets/`；使用者 email 只在 `.wrangler/`；`handoff/checks/r24_read/codex_logs/r059-verify-1.log` 有一個符合 Hugging Face token 格式的字串（不在工作層；封存歷史快照前須處理，建議使用者撤銷）。
- **全文快取**：15,283 個檔案、3.8 GB，11,445 篇（arXiv 編號 11,284）。使用者表示學術性質、附引用、要放進公開專案；處理方式見對話，尚未執行。
- **待使用者同意後才做**：推送 `workspace` 分支；建立 release `kb-vectors` 並上傳 `xai_kb_vectors.npz`。

## 2026-12-16 階段四上傳完成

- 使用者同意後推送：分支 `workspace` 提交 `9dd316a6b33f6e92fed118125a9785a6029c6ce3`（743 個追蹤檔，單一提交）；release `kb-vectors`（目標 `workspace`）含 `xai_kb_vectors.npz`（25,781,736 bytes，sha256 `513d2c3fe15834183fed9bc944501cbc911b57ab6564dcb7cb8dbd504244cb32`，與本機檔逐位元相同）。
- 驗證：自 GitHub `git clone --branch workspace --single-branch` 後執行 `bootstrap.py`，資料下載、建庫、向量檔下載皆成功；三組查詢與主機逐位元相同；以主機的模型檔測試語意搜尋可用；複本 `git status` 乾淨。`main` 仍為 `63875e4d`，Pages 來源仍是 `main` 根目錄，網站與 `kb/api/index.json` 皆回 200。
- 每週更新：`xai-intake` skill 與 Claude 排程 `xai2-weekly-intake` 已加入「匯出、推送 workspace、更新 release」的步驟；匯出須為「leak check: clean」才推送。擁有者 email 存於本機 `.secrets/owner_email.txt`（不匯出、不進搜尋索引），匯出程式自行讀取。
- 匯出資料夾為工作區的同層資料夾 `../XAI2_workspace_export`（git 工作目錄，遠端 `origin`）。
- 未做：歷史快照的封存（Releases）、論文全文快取（依授權分開處理，尚未查授權）。

## 2026-12-16 給其他使用者的快速上手說明

- 使用者要求：做給別人用，並讓對方的 AI 能看懂。新增 [kb/research/QUICKSTART.md](../kb/research/QUICKSTART.md)，匯出時成為 `workspace` 分支 `README.md` 的開頭：中、英文各一段給人看（把一句話貼給 AI），主體「Setup steps for an AI assistant」為七個步驟（找 Python、clone、bootstrap、驗證查詢、接上 AI 工具、選用的語意搜尋、告知使用者），含規則、預期輸出、失敗處理、更新方式與疑難排解表。
- 實測（workflow 2 個 agent）：一個只憑 README 在全新複本上完成七個步驟並查詢成功；兩者共提出 25 項，3 項在特定環境會使安裝中斷（成功判準是中文字串而終端機編碼不對時會誤判失敗；`install.py` 寫死 `python`／`python3` 而與使用者實際的直譯器不符；`pip --user` 在 venv 或 externally-managed 的 Python 會被拒絕）。皆已修正：`install.py` 改用執行它的直譯器，說明改以結束碼與連結為判準並列出替代做法。
- 推送：`workspace` 分支 `b44c178`（未 force push；`main` 仍為 `63875e4d`）。
- 未驗證：macOS 與 Linux 上的實際安裝。

## 第九次發布（2026-12-16，main 分支 README）

- 使用者要求為 `main` 寫 README 並發布。範本 [xai/v6/README_main.md](../xai/v6/README_main.md)，由 `xai/v6/integrate_v6.py` 在建置時填入網址、筆數與版本後寫成站台根目錄的 `README.md`；`kb/publish_pages.py` 的 `TOP` 加入 `README.md`（因此每次建置都必須產生它）。原檔備份 `checks/r26_site/archive_1214/pre_main_readme/`。內容：專案說明（中英）、網站連結、筆數與版本、貼給 AI 的安裝句、兩個分支的用途、資料檔位置、使用資料的注意事項。未放引用方式與聯絡方式（使用者未提供）。
- 建置 [site_20261216_072456](../kb/results/site_20261216_072456/production/)，build 與 QA 通過（22,836 個公開檔案；八份資料檔與上一版相同）。提交 `4935cb09cfd2e7e7b5885b83f876a23535878a7b`（基準 `63875e4d`），[回執](../kb/results/site_20261216_072456/pages_receipt.json) 線上雜湊核對通過。
- 同步：AI 搜尋 `published`、`.claude/launch.json`、研究用知識庫檔、向量檔、Claude skill、`workspace` 分支與 release `kb-vectors`（結果見下一行指令輸出之回報）。
- 下次發布 `--expected-base` 填 `4935cb09cfd2e7e7b5885b83f876a23535878a7b`。
- GitHub 專案頁的 About（描述與網站連結）未更動，待使用者同意。
- 2026-12-16 使用者同意後更新 GitHub 專案頁 About：網站連結填入 Pages 網址，描述改為英文一句（survey 網站與可供 AI 查詢的知識庫），並加上 7 個 topics（interpretability、explainable-ai、mechanistic-interpretability、activation-steering、sparse-autoencoders、survey、knowledge-base）。原描述為「XAI search website」，原本無網站連結與 topics。

## 2026-12-16 工作區整理：歷史資料壓縮（使用者選定等級三）

- **找出必須留在原位的路徑**：workflow 4 個 agent 分別從每週收錄與建置發布鏈、查詢與匯出工具、規則與各輪工具、全工作區字面路徑掃描四個角度，列出所有現行程式、排程與指令會讀寫的路徑。隱蔽的依賴：`build_candidate_search.py` 以 `is_file()` 檢查 `r24_read/final/<id>.json` 與讀取 `r24_read/rows/`（缺了不報錯但候選名單會改變）；`fetch_arxiv_serial.py` 每次下載都 touch `r24_read/codex_logs/arxiv.lock`（不建上層資料夾）；`build_catalog.py` 讀 `kb/results/baseline/excluded.json`（缺了靜默略過）。結果寫在 [kb/archive_history.py](../kb/archive_history.py) 的 `KEEP`（29 個路徑），`plan` 會拒絕任何與它重疊的壓縮單位。
- **壓縮**：48 個 zip、403,973 個檔案，24.24 GB 壓成 7.45 GB，放在原資料夾的位置；每個檔案的大小、SHA-256 與修改時間記在 `handoff/archive_manifests/*.tsv.gz`，狀態在 `index.json`。清單與還原方式見 [ARCHIVE_INDEX.md](ARCHIVE_INDEX.md)。`handoff/fulltext_cache/` 未動。
- **驗證**：每個 zip 的每個成員讀回後與清單及原檔逐一比對 SHA-256，48 個全部通過後，原檔才搬到工作區外的 `<桌面>/XAI2_quarantine_20261216`（同磁碟改名，未刪除）。在原檔不在的情況下重跑：網站完整建置（22,836 個檔案與正式建置逐位元相同）、發布前檢查、分級表重建、規則包檢查、知識庫 456 項重算與 12 組查詢（含語意搜尋）、MCP、安裝說明、匯出選檔、AI 搜尋查詢、每週收錄狀態，全部與整理前的基準相同；匯出選檔只多出新增的 `kb/archive_history.py`。預覽設定的 5 個路徑都還在。
- **過程中的錯誤與處理**：第一次測試 `restore` 時，選擇條件寫錯，指定單一 zip 卻開始還原全部。發現後立即停止，已寫出 11 個單位共 44,257 個副本；逐檔確認隔離資料夾內原檔的 SHA-256 與清單相符後才刪除這些副本，其中沒有不完整的檔案。條件已修正並重測（只還原指定的 zip，內容與原檔相同），之後再跑一次全部功能比對。被中斷的索引建置暫存檔已刪除，原索引未受影響。
- **文件**：重寫 [ORGANIZATION.md](ORGANIZATION.md)（舊版備份 `checks/r26_site/archive_1214/ORGANIZATION_pre_1216.md`）；新增 [ARCHIVE_INDEX.md](ARCHIVE_INDEX.md)；`kb/claude_examples/BRIEF.md` 補上每週批次用 `kb/weekly_review.py check`（原只寫歷史補審的 `claude_review.py check`）。
- **刻意保留未壓縮**：最新兩份正式建置、`kb/results/chrome_stream_1214`（`HANDOFF_NEXT_AI_2026-12-14.md` 的啟動檢查仍讀它的回執並執行其 `check_parts.cjs`）、`checks/r26_site/build` 與 `build_rank`（預覽設定）、`checks/r26_site/archive_1214`（每週流程在此新增備份）、小型輪次資料夾。
- **AI 搜尋索引重建**（09:05–13:14）：`search.py build` 結束碼 0；`verify` 回報 `{"equal": 112518}`。`stats`：7,092,577 個 chunk、144,909 份不重複內容；zip 成員以 `<zip>!<成員>` 列出，例如 `query --scope history --path 'design.zip!' 'codebook'` 可查到 `handoff/archive/design.zip!design/...`。舊索引（2026-12-03 前建置，24,860 條路徑）沒有涵蓋之後新增的正式建置與 `r24_read` 等資料；新索引涵蓋全部，`corpus.sqlite3` 由 10.74 GB 增為 56.79 GB。
- **隔離資料夾已刪除**（使用者 2026-12-16 指示）：刪除前重算 48 個 zip 的 SHA-256，與驗證時紀錄全部相同；之後刪除 `XAI2_quarantine_20261216`（24 GB）。zip 現在是這些歷史資料在本機的唯一一份；`index.json` 各單位狀態改為 `originals_deleted`，`unquarantine` 會拒絕執行並提示改用 `restore`。
- **索引**：使用者決定先保留 56.79 GB 的完整索引，不縮小。
- **整理後的實際連線測試**（使用者要求）：`publish_pages.py --push --expected-base 4935cb09…` 用 `site_20261216_072456/production`：內容與線上相同，所以未產生新 commit；fetch、建樹比對、線上 105 個檔案逐一比對 SHA-256 全部通過（main 仍為 `4935cb09cfd2e7e7b5885b83f876a23535878a7b`）。`export_workspace.py` 743 個檔案、leak check clean，推送 `workspace` 為 `4a50fe29594a5e85cbb767d87c85943cf9057b71`；`kb-vectors` 重新上傳，release 上的 SHA-256 與本機相同。連外抓取：`discover.arxiv`、`discover.openalex`（2 把 key 皆載入）、`fetch_citations.get`、`fetch_arxiv_serial.py` 各實際呼叫一次，全部回傳正確資料；測試未寫入工作區。下次發布 `--expected-base` 仍為 `4935cb09…`。
- **搬到 LAB06（<LAB06_IP>）**（使用者 2026-12-16 指示，之後改在那台更新）：本機產生專用金鑰 `~/.ssh/id_ed25519_lab06`，SSH 設定別名 `lab06`（帳號 <user>，系統管理員）；公鑰由使用者自行登入一次裝到 `C:\ProgramData\ssh\administrators_authorized_keys`。主機指紋 `SHA256:0Q4YMgYI0++KuXUP6+9758bRjpf6Bm24c1xw7uGfeV0`。整個工作區（含 `ai_search/corpus.sqlite3` 與 `.secrets`）以 tar 經 ssh 傳到 `<WORKSPACE>`（16:02–17:34，71.76 GB，約 13 MB/s）；兩邊逐檔 SHA-256 比對 112,534 個相同，傳輸後才修改的 4 個 `handoff/lab06/` 小檔補傳後也相同。工具在 [handoff/lab06](lab06/)（`rps.py` 在 LAB06 執行 PowerShell、`transfer.cmd`、`progress.py`、兩支雜湊腳本）。LAB06 尚未安裝 Python（只有 Microsoft Store 捷徑）；每週排程仍設在原電腦。
- **LAB06 環境建置**（使用者指示 1–3 項都做、不換密碼）：以 winget 安裝 Python 3.11.9（`C:\Program Files\Python311`，與原電腦同版）、套件 numpy 2.4.6、onnxruntime 1.32.0、openpyxl 3.1.5、pypdf 7.1.1、tokenizers 0.23.3（與原電腦同版）、Git 2.56.1、GitHub CLI 2.106.1、Node.js v26.15.0（原電腦 v24.20.0）、Microsoft Visual C++ 執行階段（onnxruntime 載入 DLL 需要）。在 LAB06 跑完整功能比對（`handoff/lab06/verify_functions.py`）：網站重建與正式建置 0 個檔案不同、發布 dry run、分級表、規則包、知識庫 456 項、12 組查詢含語意搜尋、MCP、AI 搜尋、每週狀態全部與原電腦相同；`install.py show` 只差在路徑。修正一處：`kb/build_catalog.py` 產生 `kb/loops.md` 時只刪掉本機工作區路徑，在 LAB06 會留下 `<HOME>/...` 而被發布檢查擋下；改為刪去任何 `<磁碟>:/Users/<名稱>/Desktop/XAI2/` 前綴（備份 `checks/r26_site/archive_1214/pre_lab06/`），原電腦重跑結果不變。LAB06 上 `kb/claude_examples/BRIEF.md`、`.claude/launch.json`、`AGENTS.md` 的工作區路徑改為 LAB06 路徑（`handoff/lab06/repath_lab06.py`，原電腦的檔案未改）；已執行 `install.py claude-user`。Pages checkout `%TEMP%\xai-kb-pages-20261205-formal15`（main `4935cb09`）與 `Desktop\XAI2_workspace_export`（workspace `4a50fe29`）已建立，提交者身分與原電腦相同。每週排程的 LAB06 版指示在 `handoff/lab06/weekly_task_SKILL.md`，須在 LAB06 的 Claude 建立排程後，再暫停原電腦的 `xai2-weekly-intake`，避免兩台各跑一次。
- **已知**：`r24_read/codex_logs/r059-verify-1.log` 中疑似 Hugging Face token 的字串現在位於 `codex_logs_archived.zip` 內（仍只在本機）。

## 2026-12-16 LAB06 第一個對話（依 HANDOFF_LAB06 第 2 節）

- **資料夾位置**：開始時 `XAI2_workspace_export` 與 `XAI2_transcripts` 在 18:55 被移進了工作區（`Desktop\XAI2\` 內），`export_workspace.py` 會拒絕（`--out must be outside the workspace`），`ai_search` 重建索引也會掃到對話紀錄。使用者選擇移回桌面；已移回 `Desktop\XAI2_workspace_export`（774 個檔案，git 狀態乾淨，HEAD `4a50fe2`）與 `Desktop\XAI2_transcripts`。
- **第 1 步 GitHub 登入**：`gh auth status` 回報 `You are not logged into any GitHub hosts`。須由使用者在 LAB06 本機執行 `gh auth login --hostname github.com --git-protocol https --web` 與 `gh auth setup-git`。
- **第 2 步發布流程實測**：`publish_pages.py --site kb/results/site_20261216_072456/production --push --expected-base 4935cb09…`，內容與線上相同，未產生新 commit、未 push（fetch 公開 repo 不需登入）；最後一行 `Verified 4935cb09cfd2e7e7b5885b83f876a23535878a7b receipt …\pages_receipt_lab06_test.json`，回執 `tree_files` 22,838、線上逐一比對 105 個檔案。用時 1 分 25 秒。下次發布仍用 `--expected-base 4935cb09cfd2e7e7b5885b83f876a23535878a7b`。
- **第 3 步發現的問題與修正**：`export_workspace.py` 的路徑與名稱遮蔽、leak check 只用本機 `USERNAME`。在 LAB06 匯出時，原電腦的使用者名稱不會被遮蔽也不會被檢查：暫存匯出中出現在 60 個檔案（222 處），leak check 仍為 clean；而 GitHub 上現有 `workspace` 分支（`4a50fe2`）中為 0 處。修正（備份 `checks/r26_site/archive_1214/pre_lab06_export/export_workspace.py`）：
  - 另讀 `.secrets/other_user_names.txt`（每行一個其他機器的使用者名稱，目前一個），與本機名稱一起做路徑／名稱遮蔽，並各自加入 leak check（報告只顯示編號，不顯示名稱）。
  - 另讀 `.secrets/redact_terms.txt`（每行 `<佔位字> 字串`），匯出時替換並加入 leak check。使用者決定只遮蔽 LAB06 的 IP（`<LAB06_IP>`）；原電腦名稱與 GitHub 帳號名保留原文。
  - 兩個檔案在 `.secrets/`，不會匯出。修正後暫存匯出：744 個檔案、539.7 MB、63 個檔案有替換、`leak check: clean`；原電腦使用者名稱、`<user>`、LAB06 IP 皆 0 處。與 `workspace` 分支逐檔比對只有 6 個檔案不同：`AGENTS.md`、`EXPORT_MANIFEST.json`、本檔、`HANDOFF_LAB06_2026-12-16.md`（新增）、`kb/build_catalog.py`、`kb/export_workspace.py`。正式匯出與推送等 GitHub 登入後執行。
- **第 4 步每週排程**：已在 LAB06 的 Claude 建立排程 `xai2-weekly-intake`（標題「XAI2 每週論文收錄」，cron `0 9 * * 1`，每週一 09:00；首次 2026-12-21），內容與 `handoff/lab06/weekly_task_SKILL.md` 本文逐字相同（`<HOME>\.claude\scheduled-tasks\xai2-weekly-intake\SKILL.md`），以 Auto 權限模式儲存。**原電腦的 `xai2-weekly-intake` 尚未停用**，須使用者回原電腦的對話停用，否則 12-21 兩台各跑一次。排程要在 LAB06 的 Claude 開著且電腦醒著時才會執行；發布前也需要 GitHub 已登入。
- **GitHub 登入與 workspace 推送**（使用者在 LAB06 本機登入後）：`gh auth status` 為 `Logged in to github.com account nchumisaia (keyring)`，git 認證走 `gh auth git-credential`。正式匯出 `kb/export_workspace.py --out ../XAI2_workspace_export --date 2026-12-16`：744 個檔案、539.7 MB、63 個檔案有替換、`leak check: clean`。提交 `daa9d34f19080770ce4356a258bbf65cb90327dd`（6 個檔案：上述 5 個修改加 `HANDOFF_LAB06_2026-12-16.md` 新增），`git push origin workspace` 為 `4a50fe2..daa9d34`（非 force）。`git ls-remote` 核對：`workspace` = `daa9d34…`，`main` 仍為 `4935cb09cfd2e7e7b5885b83f876a23535878a7b`。release `kb-vectors` 未更新（向量檔未變）。本段紀錄在推送之後寫入，下次匯出時才會上傳。
- **原電腦排程停用**：使用者 2026-12-16 回報已在原電腦停用 `xai2-weekly-intake`（由使用者在原電腦操作，LAB06 無法連到原電腦核對）。之後每週收錄只由 LAB06 的排程執行，首次 2026-12-21 09:00。
- **舊 Codex 排程停用**：使用者 2026-12-16 回報舊 Codex 排程 `xai2` 已停用（使用者自行操作，本機無法核對）。HANDOFF_LAB06 第 4 節的三項待辦剩：更換 OpenAlex API key、撤銷疑似外洩的 Hugging Face token。
- **金鑰與 token 結案**（使用者 2026-12-16 決定）：OpenAlex API key 不更換，沿用 `.secrets/openalex_keys.txt` 現有的 key；`codex_logs_archived.zip` 內 `r059-verify-1.log` 的 Hugging Face token 經使用者確認沒有外洩，不需撤銷。HANDOFF_LAB06 第 4 節「仍待使用者決定或自行處理」三項全部結案。

## 2026-12-16 LAB06 全面功能測試（使用者要求：確認現有全部功能正常為止）

測試寫入的步驟都在暫存區的工作區副本（5.75 GB，不含 zip、搜尋索引、模型、`.secrets`，一般複製非 hardlink）執行；正式工作區只改了下列「修正」所列檔案，修改前都備份在 `checks/r26_site/archive_1214/pre_lab06_tests/`。

- **功能比對**（`handoff/lab06/verify_functions.py lab06c`，與下午 `lab06b` 比對）：15 項中 14 項相同；網站完整重建與正式建置 0 個檔案不同。唯一差異 `export_selection` 743 → 744 個檔案，原因是今天新增 `HANDOFF_LAB06_2026-12-16.md`，另有幾個交接檔與腳本內容變更，屬預期差異。
- **單元測試** `kb/test_revision_merge.py`：原本 7 個全部 error，因為 fixture `kb/results/backfill/b001/release/{final.jsonl,accepted_rows.json}` 在 12-16 整理時已壓進 `kb/results/backfill.zip`（依賴掃描漏了測試檔）。修正：資料夾不在時改從 zip 讀同一成員；兩個成員的 SHA-256 與 `archive_manifests/kb__results__backfill.zip.tsv.gz` 相符。修正後 7 個 OK。每週流程用到的 `backfill_batches.json` 等仍在原位，不受影響。
- **歷史 zip**：`archive_history.py verify` 48 個全部 ok（30 秒）。此指令會以 LF 重寫 `archive_manifests/index.json`（原檔為 CRLF，解析後內容相同），已用備份還原成原檔位元組。
- **AI 搜尋**：AGENTS.md 的 4 組查詢與 xai-search skill 的查詢正常。`search.py verify`（12 分鐘）：112,509 相符、9 變更、17 新增、0 遺失，全部是索引建好（13:14）之後才改或新增的檔案。更新方式見本節最後一項。
- **連外**：arXiv API（`export.arxiv.org`）19:59–20:10 回 HTTP 429 `Rate exceeded.`。從外部網路抓同一網址也是 429，所以不是 LAB06 的 IP 被封；arXiv API Google Group 自 2025-11 起有同類回報，屬 arXiv 伺服器端的容量限制。20:34 已恢復，第一次請求就成功（10 筆）。這 10 筆中 3 筆已在 `discovery.sqlite3`、1 筆是新版本（2612.13364 v2，存的是 v1）、6 筆是 12-15 之後才公開；下次檢索會從上次結束日往前 6 天重查（`discover.py`），能補到。OpenAlex 檢索 70 筆（2 把 key 皆載入）；引用數查詢 2405.14117 回 22，與網站顯示一致；`fetch_arxiv_serial.py` 抓 abs 頁正常；`run_backfill.get_source` 從 arXiv 下載 PDF 並抽出全文 85,320 字（在副本執行）。
- **GitHub**：release `kb-vectors` 的 `xai_kb_vectors.npz` digest 與本機 SHA-256 相同。重新 clone 公開的 `workspace` 分支（`daa9d34`）後執行 `kb/research/bootstrap.py`：知識庫 loops 7,666、papers 4,586、candidates 6,656，`test_xkb` 456/456；3 組查詢輸出與本機相同，向量檔也相同。
- **其他工具**：`chrome_stream_1214/check_parts.cjs`（Node v26）全部 OK；`HANDOFF_NEXT_AI_2026-12-14.md` 的啟動檢查（PowerShell）正常；`install.py claude-user` 重裝後 skill 內容不變；`mcp-config` 指向 LAB06 路徑；`watch.py check --all --mark` 回報沒有登記的專案；`check_batch.py` 對第二批 82 個正式列 0 ERROR、1 warn；`weekly_review.py check` 第二批 158 篇與試跑批次 10 篇全部 OK；`weekly_abstract_check.py` 第二批 8 段全部 OK。
- **瀏覽器**：本機正式建置（`xai-site-1214`，port 8795）9 章都能載入；搜尋 `2405.14117` 得到 1 篇論文、2 個 loop；375 px 手機版各章頁寬 375、無水平捲動；深色模式正常；console 沒有錯誤；`candidates.html`、`kb/manifest.json`、`kb/papers/*.json|html`、`data/loops.json` 都回 200。線上 GitHub Pages 結果相同，資料檔大小與本機一致，載入時沒有 console 錯誤。
- **每週流程重放**（副本退回 `pre_weekly_apply_b` 備份狀態，重跑 `w20261215_b`）：`finish` 與 `abstracts` 的 7 個輸出檔和當時逐位元相同（formal 62／82 個 loop、candidate 82、excluded 13、reference 1）；`trial` 通過（22,836 個公開檔案，dry run 通過）；`apply` 後合併結果、`merge_manifest.json`、書目、譯文檔與當時 `release/staging` 快照共 18 個檔案逐位元相同。`make`／`prep` 新建 2 篇測試批次：`paper.txt` 相同；`meta.json` 的 `source_url` 當時是第一次抓取時記錄的不含版本網址，這次從快取讀取，記為 `v1`，和當時審查者輸出檔記錄的 `v1` 相同，差異來自程式的兩條路徑，與 LAB06 無關。
- **發布後步驟**（副本）：`build_kb.py` 8 秒、`test_xkb` 456/456；`embed.py build` 沿用 14,322 個向量，與正式檔逐位元相同；刪掉 20 個向量讓模型重算，20/20 與原值逐位元相同。`update_judgment_index.py --release kb/results/site_20261216_072456`（57 GB 索引的副本）3 秒完成，回報 `Indexed 1 N017 hits in verified release 4935cb09…`。
- **修正 1** `kb/discover.py`：arXiv 遇到 429／503 時等待 30、60、120、240、480 秒後重試（最多約 15 分鐘），其他錯誤照舊立即中止；中止時游標不前進，下次從同一頁續跑。以模擬回應測 5 種情況：先 429 兩次後成功、先 503 後成功、連續 429 六次後中止、404 不重試、第一次就成功，結果都符合預期；之後連線實測正常。
- **修正 2** `kb/test_revision_merge.py`：同上述單元測試。
- **修正 3** `handoff/HANDOFF_NEXT_AI_2026-12-14.md` 第 16 行的 `Set-Location` 改為 LAB06 路徑。
- **未改、待使用者決定**：`kb/rules/RULEPACK_V6.md` 第 653 行要審查者用原電腦路徑 `<WORKSPACE>/xai/v6/check_batch.py` 自我檢查。這行是從規則來源 `handoff/checks/r23_code/CODE_V6.md` 第 153 行照抄的（規則包「條文原封不動取自上列來源」），要改須修改規則來源檔並重產規則包。BRIEF 已指示每週批次改用 `weekly_review.py check`，所以不會擋住審查，但審查者可能白跑一次失敗的指令。曾在 LAB06 重產規則包測試，只有標頭 3 行路徑改變、第 653 行不變，已還原原檔（`--check` OK）。
- **AI 搜尋索引更新**：只重建有變動的 34 個檔案，寫法與 `ai_search/update_judgment_index.py` 相同（`search.Builder`，再把新 chunk 寫入 `words`；一次性腳本放在暫存區，未加入工作區）。先在索引副本上依序跑 verify、更新、再 verify，得到 `{"equal": 112537}` 後，才和正式索引對調（同一磁碟改名）。對調後正式索引 `verify` 為 `{"equal": 112539}`、exit 0（21:22–21:36），舊索引的備份已刪除。之後本行寫入交接檔，再單獨更新這個檔案的索引內容。
- **附註**：`weekly_review.py check` 驗證後會用 `rb.dump` 重寫 `outputs/<id>.json`。內容不變（抽查 3 個檔案與 `workspace` 分支上的副本 SHA-256 相同，verify 也顯示相符），只有修改時間改變。
- **規則包舊路徑已處理**（使用者 2026-12-16 同意）：`handoff/checks/r23_code/CODE_V6.md` 第 153 行 `<WORKSPACE>/xai/v6/check_batch.py` 改為相對路徑 `xai/v6/check_batch.py`（只改這一行；備份 `checks/r26_site/archive_1214/pre_lab06_rulepack_path/`）。CODE_V6 的 SHA-256 由 `a0e357de…` 變為 `4a04ae5719a2ffd15d44c3474135b937dc52836b1ce7061be73aa56405056e41`。以 `build_rulepack.py` 重產兩份 RULEPACK（內容相同，`--check` OK），與舊版只差 4 行：標頭 3 行路徑改為 LAB06（由程式依工作區位置產生），以及 CODE_V6 雜湊和第 653 行改為相對路徑；規則包內不再有原電腦路徑。CODE_V6 另有 3 處原電腦路徑（第 75、100、101 行），不在規則包內，未改。每週流程的工具不比對規則檔雜湊。功能比對 `lab06d`：建置與發布前檢查通過，公開檔案只有 `kb/loops.md` 一個不同，且只差 CODE_V6 雜湊這一行（網站本來就會去掉路徑前綴），會在下次每週發布時上線。
- **workspace 分支推送**（使用者同意）：匯出 744 個檔案、`leak check: clean`（原電腦使用者名稱、`<user>`、LAB06 IP 皆 0 處），8 個檔案有變更；提交 `c6a25de6351225814339ad7be6622a2b9561348e`，`git push origin workspace` 為 `daa9d34..c6a25de`（非 force）。`git ls-remote` 核對：`workspace` = `c6a25de…`，`main` 仍為 `4935cb09cfd2e7e7b5885b83f876a23535878a7b`。向量檔未變，`kb-vectors` 未重傳。
- **AI 搜尋 `refresh` 指令**（使用者同意加入每週流程）：`ai_search/search.py refresh` 會重讀全工作區，把 `verify` 會列為新增或變更的檔案重新收錄（壓縮檔連同成員）、刪除已遺失的檔案，全部在同一個交易內完成。已收錄過的位元組不再切段；變更的檔案保留原 scope（`update_judgment_index.py` 指定的 published／history／rules），新檔案依 `scope_for()` 判定；`add_source_notes` 加上 `paths` 參數，只處理這次重新收錄的檔案，且不重複附加。寫法與今天的一次性更新相同（`search.Builder`，新 chunk 寫入 `words`）。每週流程在最後（交接紀錄寫完後）執行一次，已加入 `.agents/skills/xai-intake/SKILL.md`、`handoff/lab06/weekly_task_SKILL.md` 第 7 步與排程指示（三者一致），也寫進 `ai_search/README.md`。修改前備份在 `checks/r26_site/archive_1214/pre_lab06_refresh/`。
- **`refresh` 實測**（2026-12-16 23:20–12-17）：先在索引副本上執行 `refresh`：3 個變更、5 個新增（剛改的 3 份說明與 5 份備份），新增 29 個 chunk，exit 0。之後對副本 `verify` 為 `{"equal": 112547}`；新內容查得到；scope 正確（交接檔 progress、備份 history、`intake.md` 仍為 rules）；`PRAGMA quick_check` 為 ok。確認後才和正式索引對調，之後再對正式索引執行一次 `refresh` 收錄本行。
- **workspace 分支推送**（2026-12-17，使用者同意）：匯出 744 個檔案、`leak check: clean`（原電腦使用者名稱、`<user>`、LAB06 IP、email 帳號名稱皆 0 處），7 個檔案有變更（`ai_search/search.py`、`ai_search/README.md`、`.agents/skills/xai-intake/SKILL.md`、兩份交接檔、`README.md` 與 `EXPORT_MANIFEST.json` 的匯出日期）。`handoff/lab06/weekly_task_SKILL.md` 不在匯出範圍內（之前的推送也沒有）。提交 `ce32442ef58f38c46a8af43dad0c768470361c5b`，`git push origin workspace` 為 `c6a25de..ce32442`（非 force）。`git ls-remote` 核對：`workspace` = `ce32442…`，`main` 仍為 `4935cb09cfd2e7e7b5885b83f876a23535878a7b`。向量檔未變，`kb-vectors` 未重傳。
- **clone 上的 `refresh` 實測**（2026-12-17 07:34–07:42，使用者要求驗證）：在暫存區 `git clone --depth 3 -b workspace` 後退回上一版 `c6a25de`（該版 `search.py` 沒有 `refresh`），用它 `build`（768 個檔案，2 分 33 秒，`verify` 全部相符）。`git pull` 到 `ce32442` 後執行新版 `refresh`：10 個變更（5 個工作區檔案與 5 個只記指紋的 `.git` 檔案；`ai_search/` 本身不收錄）、1 個新增（`.git/FETCH_HEAD`）、新增 28 個 chunk，2 秒完成，exit 0，`verify` 為 `{"equal": 769}`；只在新版出現的 `pre_lab06_refresh` 查得到。另測刪除檔案（missing 1，查不到）、還原（不重切段，new_chunks 0，查得回）、修改加新增檔（查得到）、再復原（查不到），每次 `verify` 都全部相符。最後與同一狀態重新 `build` 的索引比對：files 769 列、content 751 列、查詢可及的 chunk 169,747 段完全相同，FTS5 integrity-check 與 `quick_check` 皆 ok，7 組查詢的結果與順序相同。差別只有 refresh 過的索引多留 34 段舊版內容（已無檔案對應，查詢不會回傳，但仍計入 bm25 的統計）。clone 與比對腳本放在暫存區，已刪除。
- **QUICKSTART 加入 `refresh`**（2026-12-17，使用者同意）：[kb/research/QUICKSTART.md](../kb/research/QUICKSTART.md) 的 Updating later 段末加一句：若使用者建過全文索引（`ai_search/corpus.sqlite3` 存在），最後執行 `search.py refresh`，不必重新 `build`。QUICKSTART 也是匯出時 clone 根目錄 `README.md` 的開頭，兩處都有這句。備份在 `checks/r26_site/archive_1214/pre_lab06_quickstart_1217/`。
- **匯出時 leak check 擋下 SQLite 暫存檔**（2026-12-17 07:45）：第一次匯出時，LAB06 的 `refresh` 正在背景執行，`ai_search/corpus.sqlite3-journal`（交易紀錄檔，含索引頁面）被當成 `ai_search/` 資料夾的一般檔案複製到匯出資料夾，leak check 在其中找到原電腦使用者名稱與 LAB06 IP，輸出 `3 possible leaks`，依規則未推送（匯出的 `.gitignore` 也會排除它）。使用者同意修改 [kb/export_workspace.py](../kb/export_workspace.py)（備份 `checks/r26_site/archive_1214/pre_lab06_export_sqlite_1217/`）：`EXCLUDE` 加入 `\.(sqlite3?|db)-(journal|wal|shm)$`（任何 SQLite 資料庫寫入中的暫存檔）與 `^ai_search/\.build-`（`search.py build` 寫入中的新索引），docstring 同步說明。測試：修改前後的選檔清單只差這個 journal 檔（745 → 744）；14 個測試路徑判定全對（暫存檔、`.build-*` 排除；`kb/results/discovery.sqlite3`、`ai_search/search.py` 等照常匯出）。
- **workspace 分支推送**（2026-12-17，使用者同意）：重新匯出 744 個檔案，`leak check: clean`（journal 仍在工作區但未匯出，匯出資料夾裡的舊副本被鏡像刪除，`1 stale files removed`），原電腦使用者名稱、`<user>`、LAB06 IP、email 帳號名稱皆 0 處；6 個檔案有變更（QUICKSTART、`README.md`、`kb/export_workspace.py`、兩份交接檔、`EXPORT_MANIFEST.json`）。提交 `3297512a6524d7895fc538f04011f73158e098e7`，`git push origin workspace` 為 `ce32442..3297512`（非 force）。`git ls-remote` 核對：`workspace` = `3297512…`，`main` 仍為 `4935cb09cfd2e7e7b5885b83f876a23535878a7b`。向量檔未變，`kb-vectors` 未重傳。
- **原電腦刪除前的檔案評估與搬移**（2026-12-18，使用者指示「需要的再搬，不需要的話就不用」）：原電腦的舊 `Desktop\XAI` 資料夾已由使用者刪除。用 `ai_search/search.py query` 找工作區提到原電腦工作區外路徑的地方：`.claude/projects` 只有 2 個檔案引用（`HANDOFF_CONTINUE_2026-11-24.md` 第 27 行、`checks/r22_scratch/open_items.json` 的 `/134` 與 `/163`），都指向舊 XAI 專案 session `d8013a1e-07be-4133-b324-296e98a97e94` 的 workflow 腳本、3 個狀態檔與 1 個 journal；`AppData/Local/Temp` 的引用都是當時的暫存工作路徑（Pages checkout、scratchpad、暫存圖檔）；Codex 紀錄讀過 `.codex/memories/MEMORY.md`。12-16 對話紀錄顯示原電腦 XAI2 專案的 Claude `memory` 資料夾是空的。決定只搬這 6 個檔案；XAI2 專案的其他 Claude 對話紀錄不搬（工作區沒有引用，原始紀錄含密碼與 key）。使用者在原電腦執行複製指令後：5 個 Claude 檔案在原電腦已不存在，沒有傳來，上述 3 筆紀錄的來源已無法查閱；Codex 的 `MEMORY.md`（62,166 bytes、616 行，16 個 task group 中 11 個是 XAI2）傳到 LAB06 的 `Desktop\XAI2_transcripts\old_pc\`，SHA-256 `998fc37b00322d28aae3d1bad2b011e5fa832ff26a1d4249ef0982e35d664b63` 與原電腦算出的相同（清單 `old_pc_sha256.txt` 同資料夾）；以 Hugging Face／OpenAI／GitHub token、password、api key、gmail、LAB06 IP 樣式掃描皆 0 處。該檔不放進工作區、不匯出，也沒有裝進 LAB06 的 Codex。使用者表示原電腦的 GitHub 登出、移除 LAB06 上原電腦的 SSH 公鑰都不用做。備份 `checks/r26_site/archive_1214/pre_lab06_oldpc_1218/`。

## 第十次發布（2026-12-21，每週收錄 w20261221，LAB06 排程自動執行）

- **檢索**：`discover.py --source arxiv` 七個詞組 2026-12-08 → 2026-12-20 全部 done，命中 91 筆（含跨詞重複）；`discovery.sqlite3` 的 arXiv works 190 → 232。執行期間多次遇 HTTP 429，`discover.py` 的退避重試都在次數內成功（mechanistic interpretability 一度等到第 4 次重試）。`--source openalex` 同區間七詞組 done，命中 1,443 筆，OpenAlex works 2,089 → 2,754。
- **去重**：與 `weekly_books.json`、`candidates.jsonl`、`reviewed_other.jsonl`、`needs_review.jsonl`、`eligibility_review.jsonl`、`xai/data/loops_v6.json`、線上 `data/candidates.json`、各週批次 `batch.json` 依 arXiv ID 與正規化標題比對；另以 difflib（門檻 0.85）找近似標題，0 筆。arXiv 新論文 61 篇（清單 `kb/results/weekly_1221_new_ids.json`）。
- **OpenAlex 新結果（只保存清單，未初篩、未審查）**：[kb/results/openalex_1221_new.json](../kb/results/openalex_1221_new.json) 共 608 筆（arXiv 243、非 arXiv 365，撤稿 0）。排除：已在 `openalex_1215_new.json` 1,920 筆、已知資料 168 筆、與本週 arXiv 批次重疊 56 筆、同次重複標題 2 筆。摘要初篩與審查仍待使用者明確指示（啟動前須告知 agent 數量）。
- **審查**：批次 [w20261221](../kb/results/weekly/w20261221/)，61 篇全文都取得（`prep` 5 分鐘），61 個 agent 各審一篇，`weekly_review.py check` 全部 OK。`finish` 通過：formal 15（23 個 loop：2612.17915、18312、18498、18756、19760、20485×2、21216×2、21562、21710、24462、25911、27282×2、27328×5、27847、28745×2）、candidate 30、excluded 11、rule_pending 2（2612.18975、2612.20996）、reference 3。
- **規則疑義**：13 項、12 篇，見 [RULE_ISSUES.md](../kb/results/weekly/w20261221/RULE_ISSUES.md)，尚未裁定；每篇已有暫採判定，其餘論文照常合併發布。暫採判定為 formal 5 篇（2612.18312、24462、25911、27282、27328）、candidate 5 篇（2612.20405、23060、27330、28526、29416）、rule_pending 2 篇。
- **摘要翻譯**：46 篇非 formal 摘要由 4 個 agent 翻譯，`weekly_abstract_check.py` 4 段全部 OK，合併為 `abstracts_zh.jsonl`（46 筆）。
- **trial／apply**：`trial` 通過（7,689 列、全部判定投影正確、dry run 22,961 個公開檔案）。合併前備份在 `checks/r26_site/archive_1214/pre_weekly_apply_w20261221/`（兩份 loops、excluded、candidates／reviewed_other／needs_review、weekly_books、citations、venue_rank，另含 `.claude/launch.json` 與 `ai_search/search.py`、`README.md` 的修改前版本）。`apply` 後正式 loop 7,666 → 7,689；`weekly_books.json` 229 筆；譯文檔 `candidate_abstracts_zh_weekly_w20261221.jsonl`（46 筆）。
- **發布前資料**：`build_venue_rank.py` 重建（4,604 篇；ranked 1,459、journal_ranked 122、track 7）；`fetch_citations.py --resume`（修改前備份 `citations_pre_fetch_1221.json`）。
- **建置與 QA**：[site_20261221_093810](../kb/results/site_20261221_093810/production/)，`integrate_v6.py` 的 check「全部通過」（唯一 warning 為既有的 3,394 列歷史閱讀紀錄提示，沒有 `kb/api was not built`），候選 6,656 → 6,702；`publish_pages.py` dry run 通過（22,961 個公開檔案）。另以檔案核對：61 篇都有 `kb/papers/<id>.json`，46 篇譯文都在 `data/candidate_abstracts_zh.json`。**瀏覽器檢查未做**：排程執行時 `preview_start` 需要有人核准，無人可核准；`.claude/launch.json` 的 `xai-site-1214` 已改指這版，可供之後預覽。
- **發布**：先以 `git ls-remote` 確認遠端 main 為 `4935cb09…`。提交 `c7a07847a0ca405b377d57a2b70d2dbf7a18245b`（基準 `4935cb09`），[回執](../kb/results/site_20261221_093810/pages_receipt.json) `tree_files` 22,963、線上 105 個檔案雜湊核對通過；`git ls-remote` main = `c7a07847…`。提交訊息寫「46 篇候選／參考書目」，實際 46 篇非 formal 含 candidate 30、reference 3、excluded 11、rule_pending 2（訊息用詞不精確，已推送不修改）。
- **AI 搜尋**：`update_judgment_index.py --release kb/results/site_20261221_093810` 回報 `Indexed 1 N017 hits in verified release c7a07847…`；`ai_search/search.py`、`ai_search/README.md` 的 `PUBLISHED` 改指這版，查得到新 loop `x2612.17915`。
- **研究用知識庫**：`build_kb.py`（loops 7,689、papers 4,601、candidates 6,702）、`test_xkb.py` 456/456、`embed.py build` 新算 69 個向量（共 14,391）、`watch.py check --all --mark` 回報沒有登記的專案、`install.py claude-user` 已寫入。
- **workspace 分支**：`export_workspace.py --date 2026-12-21` 匯出 837 個檔案、678.8 MB，`leak check: clean`；新增的主要是本週批次資料夾（含 `release/staging`，與上週批次相同做法，最大檔 49.5 MB）。提交 `5ed0d0910bf0d10697173b0ac030d73edf995463`，`git push origin workspace` 為 `3297512..5ed0d09`（非 force）；`git ls-remote`：workspace = `5ed0d09…`、main = `c7a07847…`。release `kb-vectors` 已重傳，digest `sha256:1a812531…` 與本機相同。本段在推送之後寫入，下次匯出時才會上傳。
- **附註**：本次為查參數執行 `xai/v6/integrate_v6.py --help`，該程式不處理 `--help`，以預設輸入重建了 `xai/build_v6/`（當時的現行資料，check 全部通過），未影響發布用建置。
- 下次發布 `--expected-base` 填 `c7a07847a0ca405b377d57a2b70d2dbf7a18245b`。下次 arXiv／OpenAlex 檢索游標自 2026-12-20 起（`discover.py` 自動往前重疊）。
- **待使用者決定**：RULE_ISSUES.md 13 項疑義；OpenAlex 新清單 608 筆（加上 12-15 的 1,920 筆）是否啟動摘要初篩。

## 2026-12-22（LAB06）每週更新由 Codex 接手，w20261221 補正

**下次發布基準** 為 `0472be9af176175f949e86a3a625a827e65a9a82`。先核實最新回執及遠端 main。正式建置 `kb/results/site_20261222_022302/production`，同層 `pages_receipt.json`。原基準 `c7a07847a0ca405b377d57a2b70d2dbf7a18245b`。

### 分工和執行入口

- 依使用者本次授權，Codex 執行每週更新並自行裁定所有收錄疑義，包括舊批次留下的疑義。以原文、既有條文與逐案證據為準。用量與隱私限制保持有效。本次 0 個子代理，沒有重抓本週已完成的檢索區間。
- Codex 從 LAB06 的原生排程直接依 `AGENTS.md`、`.agents/skills/xai-intake/SKILL.md` 及主機 `handoff/lab06/CODEX_WEEKLY.md` 完成任務。最初的外部轉交設計已撤下。舊排程、其他執行端和 `weekly_codex.py run` 均不再啟動收錄。
- 2026-12-22（台灣時間）改用 Codex App 的「XAI2 每週論文更新與裁定」。本機任務已啟用，每週一 09:00（Asia/Taipei）。下次預定 2026-12-28 09:00，尚未到首次執行時間。原 Claude 排程介面未顯示開關，無法證實已暫停。依 [Claude 官方文件](https://code.claude.com/docs/en/desktop-scheduled-tasks) 備份並改寫該任務的本機指令，若觸發即直接結束。

### 逐篇與建置證據

- [13 項逐案裁定與補級](../kb/rules/RULINGS_2026-12-22_weekly.md)。2612.18975 及 2612.20996 從 rule_pending 轉為 candidate。2612.24462 新增訓練列 `x2612.24462-s2`。其他原有判定與限制見裁定紀錄。原始 `w20261221` 的 progress、RULE_ISSUES 和 outputs 保留當時結果。依更正後判定在隔離目錄重放 61 篇，正式 15 篇 24 列，candidate 32 篇、excluded 11 篇、reference 3 篇。46 份譯文、逐篇證據與正式投影全數通過。
- b016 的 5 列補 3 個 B 和 2 個 C。網站版另補舊有 3 列的高階 behavior 及 modality 說明。兩份主檔的試合併均新增 1 列，無缺列、版本錯誤、移出或 problems。修訂部分 check_batch 為 0 ERROR，ConFD 唯一警告在 notes 逐字記錄並解釋。完整合併報告中現有 354 列有警告，與原主檔相較新增該 1 列。舊版第 22 輪的標註覆蓋紀錄仍只有 3,394 列。規則包重產及 --check 通過。修訂合併測試 7 項通過。
- 正式網站 4,602 篇、7,690 個 loop。grade A 1,702、B 5,738、C 250，第 05–06 章統計明確限當前 codebook A／B 共 7,440 列。非正式判定 6,702 筆，含 candidate 4,382、excluded 2,103、reference 172、withdrawn 45、rule_pending 0。書目識別碼未增，重建分級結果相同，保留原引用數。正式資料備份在主機 `handoff/checks/r26_site/archive_1214/pre_codex_weekly_20261222/`，補正驗證紀錄在 `kb/results/codex_w20261221_20261222/`。
- 兩次 dry run 均為 22,960 個公開檔案。試建和正式建置僅 README 與 140 個 API 檔的建置名稱不同。瀏覽器測試 9 章 × 1440 與 375 px × 深淺兩色，36 組無整頁橫向溢位，6 個搜尋情境相符，console 無錯誤。Pages 回執 22,962 個檔案（含保留的 2 個檔案），線上驗證 105 個檔案，中途一次 HTTP 503 後自動重試成功。另核對 21 個檔案含本次 15 篇卡片，SHA-256 都相符。
- `ai_search` 正式指標與主機預覽已切換。`kb/rules/RULINGS_*.md` 可由 rules 範圍查詢。研究庫 7,690 個 loop、4,601 個 paper ID（沿用跨版本合併口徑）、6,702 筆非正式判定，456/456 測試相符。向量 14,392 筆，新增計算 6 筆，缺漏 0。watch 無登記專案，全域查詢 skill 已更新。

- 匯出前核對換行，修訂合併程式現以 LF 寫入 JSON。從原始備份以兩份修訂計畫分別重建，內容與兩份 merge_report 逐項相同。主檔只將 CRLF 還原為原有 LF，未更動公開建置。

### 下次檢索

arXiv、OpenAlex 各 7 組查詢完成至 2026-12-20。依 discovery.sqlite3 的 checkpoint 從重疊區間續查。OpenAlex 兩份清單原始 1,920 與 608 筆均保留。`kb/results/openalex_1222_reconciliation.json` 保存 3 筆既有書目對照及其餘 2,525 個待初篩 ID。2612.17915 及 2612.18312 為相同 arXiv ID。MechAudit 的 [Crossref 登錄](https://api.crossref.org/works/10.21203/rs.3.rs-10256950/v1) 與 [2612.18756v1](https://arxiv.org/abs/2612.18756v1) 首頁 L3–6 題名及 3 位作者一致，按同一研究的不同預印版本連結，兩個來源 ID 均保留。本次只核對書目，未啟動需額外用量授權的 OpenAlex 大批初篩。

### 同步完成（主機補記）

匯出 840 個檔案、678,882,545 bytes，隱私檢查 `leak check: clean`。workspace 已推送並核實 `240315a84d71491ca3708932322892075e5dac59`，變更 26 個檔案。兩份主檔與匯出檔雜湊相同。已上傳 kb-vectors，GitHub 回傳的 SHA-256 與本機一致，為 `650ab9abd14ee51551eff225f219921a1dc827c52401b93fca060caf963380b3`。正式主站與補充查核合計 121 個不重複線上檔案相符。主機摘要見 `kb/results/codex_w20261221_20261222/verified_release.json`。下次發布 `--expected-base 0472be9af176175f949e86a3a625a827e65a9a82`，發布前須再核對遠端 main。

### 2026-12-22 主機排程與每週索引補記

- 原生任務已核對名稱、主機工作區與週期。主機查核入口 `python -X utf8 -B kb/weekly_codex.py check` 已驗證 Codex CLI 0.179.0、登入、排程與本機回執 11 份檔案。單元測試 `kb/test_weekly_codex.py` 8 項通過，涵蓋錯誤目錄與日期、停用與重複任務、舊入口不會啟動第二份工作、回執和批次檢查。舊指令與變更前的檔案備份在主機 `handoff/checks/r26_site/archive_1214/pre_native_weekly_20261222/`。
- 下次若要確定是否已自動執行，查當週執行紀錄、檢索游標及回執。無新資料時依當次查核紀錄判讀，不以舊週回執或 ACTIVE 代替執行證據。
- `ai_search/search.py` 的 `refresh` 會在交易內為現有資料庫補 `files_parent` partial index。既有的路徑與封存成員刪除查詢可用主鍵及 parent 索引。新建資料庫一併建立。保留原來的 SHA-256、scope、查詢與原文核對規則。測試 `python -X utf8 -B ai_search/test_refresh.py` 3 項通過。以記憶體內 50,000 列、200 筆未命中路徑做 3 輪獨立測試，該查詢的中位時間由 1,753.04 ms 降為 0.24 ms。另移除指向同一個封存檔的 5,000 列，兩組剩餘 45,000 列的 SHA-256 一致。
- 本次只切換主機排程、更新交接與索引程式。網站及向量內容同前，Pages 基準仍為 `0472be9af176175f949e86a3a625a827e65a9a82`，發布前重新核實遠端。
- 切換排程後重新匯出 841 份檔案，`leak check: clean`，workspace 更新至 `2145fc7d467aded160063d5d5a691e4089d4b008`。已複核遠端 main、workspace、正式資料與向量的雜湊。主機 `kb/results/codex_w20261221_20261222/verified_release.json` 已補記排程。先前尚未啟用的狀態保留於備份。舊版索引更新在切換期間中斷，SQLite 已回復至上次提交，整庫 `quick_check` 通過後才執行新版更新。

## 2026-12-28 LAB06 首次原生週更 w20261228

- 09:00（Asia/Taipei）Codex 直接執行。一位審查者，無另派代理，未改排程。前次回執、遠端 main `0472be9af176175f949e86a3a625a827e65a9a82` 與資料雜湊一致。工作紀錄在主機 `kb/results/codex_w20261228/`。保留先前批次、原文與主檔備份 `handoff/checks/r26_site/archive_1214/pre_w20261228/`。
- arXiv 和 OpenAlex 各 7 組查詢，皆完成 12/14–12/27（含 12/14–20 重疊）。含重複的詞組命中分別為 100、1,440。14 個 checkpoint 見 `discovery_qa.json`，下次從 discovery.sqlite3 續查。arXiv 新增 64 筆版本，61 篇新研究（重疊期 19、本週 42），3 篇 v2 維持舊批原判。見主機 `VERSIONS.md` 的原文與行號。2612.27328 改題並新增比較，既有 5 列仍引 v1，未將 v2 數字回填。續查舊批依已存 source_path 和 SHA-256 核對版次。
- OpenAlex 新增 661 筆，連結 61 筆（59 筆對應本週 arXiv、1 筆 OSF 版本、1 筆 TU Delft 同題且作者相符），其餘 600 加上舊 2,525，共 3,125 個 ID 待初篩。主機 `kb/results/openalex_1228_new.json` 與 `kb/results/openalex_1228_reconciliation.json` 保留來源與關聯，未將相關的 Lean 4 成果併為同篇。新紀錄中未見撤稿標記。僅完成書目去重，待大型用量授權後才初篩，預計 Codex 單人、額外代理 0，屆時按最新書目再去重。
- [逐篇裁定](../kb/results/weekly/w20261228/RULINGS.md) 共 61 篇，53 項疑義已裁定，33 正式（49 列 B）、20 候選、7 排除、1 背景參考。無 rule_pending 或 needs_evidence。Glassbox 的固定投票與動態停止分列。CoTWatch 僅監測、2612.40730 僅觀察到 logit margin 變化，未證實回答翻轉，列候選。B 級核對方法與主結果，未逐表覆核附錄。2612.32765 的來源摘要含未展開的 LaTeX macro，未自行補造內容。
- rulepack OK，61 件逐篇通過，28 份繁中譯文通過，check_batch 49 列零 ERROR、零 warn。trial、apply、6 份 SHA-256 比對、投影、建置與發布 dry run 皆通過。舊 7,690 列及 6,702 筆非正式資料未變。舊版 merge_report 僅涵蓋 3,394 / 7,739 列，第二十二輪統計仍限該範圍。重建 venue_rank、補齊新增 33 篇引用數。修正 fetch_citations.py 的 matched 計數，僅算當前 4,637 個 key，排除另存的 23 個歷史 key，原 4,660 筆引用內容不變。
- [發布回執](../kb/results/site_20261228_092755/pages_receipt.json) 與 [線上網站](https://nchu-orange-lab.github.io/XAI-search-website/) 對應 main `c7febd8af0713ec10ce9ba0a4f05b93b94028369`。23,084 個公開檔，回執 106 份加上 61 篇 JSON 與 kb/api/index.json 共 168 份線上雜湊一致，見主機 online.json。桌機、375 px、深淺模式共 36 組及 6 次搜尋檢查通過。網站 4,635 篇、7,739 loops，其中 7,489 筆計入統計。非正式 6,730 篇。研究 API 依 build_kb.py 的 PAPER_ALIAS 將 2025.emnlp-main.1781 併入 2506.04250，故計 4,634 篇。
- 更新 PUBLISHED、README、預覽與發布索引，11 個檔案與回執相符，N017 命中 1 筆。研究庫 15,511 components，test_xkb 456 / 456 相符。向量 14,469 筆（新增 77、沿用 14,392），watch 無登記專案，全域查詢 skill 已更新。下次發布以本次回執為基準，先重新核對遠端 main，已套用的批次不可重跑。
