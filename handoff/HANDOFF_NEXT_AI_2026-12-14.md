# XAI2 跨 AI 工作交接｜2026-12-14

**判決實施與 Chrome 修正已完成，沒有待續跑的補審批次。** 若使用者要按建議順序繼續，從第 2 節的 Chrome 首次載入量測開始。這份交接列出後續建議，本次沒有啟動新一輪補審、改判或發布。

工作區為 `<WORKSPACE>`，環境為 Windows PowerShell，日期以臺灣時間為準。快照核對於 2026-12-14 05:17，當日 09:00 的每週排程尚未到時。跨日接手先查磁碟、遠端 main 與更新的交接紀錄。

[正式網站](https://nchu-orange-lab.github.io/XAI-search-website/) · [候選搜尋 03](https://nchu-orange-lab.github.io/XAI-search-website/#ch=candidates) · [正式論文庫 04](https://nchu-orange-lab.github.io/XAI-search-website/#ch=explorer) · [知識庫](https://nchu-orange-lab.github.io/XAI-search-website/kb/) · [部署紀錄](https://github.com/NCHU-Orange-Lab/XAI-search-website/actions/runs/49163017284)

## 1. 先核對工作基準

- 遵循 [AGENTS.md](../AGENTS.md) 的閱讀順序。舊交接的暫停點與待辦屬歷史快照。另讀 [判決實施](JUDGMENT_2026-12-14.md)、[Chrome 實測](HANDOFF_CHROME_2026-12-14.md)、[現行收錄規則](../kb/rules/intake.md) 與 [AI 搜尋說明](../ai_search/README.md)。涉及爭議時回查[使用者判決書](XAI2_爭議與裁定判決書_2026-12-13.md) 及對應原文。
- 正式站使用 GitHub Pages 的 `NCHU-Orange-Lab/XAI-search-website`。本次最後驗證的 main 為 `880a5be90314579217b41afd91c7ca68dd07554c`。[本機正式建置](../kb/results/chrome_stream_1214/production/)與[發布回執](../kb/results/chrome_stream_1214/pages_receipt.json)對應同一版，線上比對 103 項資產，含全部 64 個分檔。舊失敗 run `49158822614` 已有後續成功版本。
- 先執行下列唯讀檢查。若 main 已變動，先找新回執、排程與交接檔，避免拿本次版本覆蓋後續工作。

```powershell
Set-Location -LiteralPath '<WORKSPACE>'
$receipt = Get-Content -Raw -Encoding UTF8 'kb/results/chrome_stream_1214/pages_receipt.json' | ConvertFrom-Json
$receipt.commit
git ls-remote https://github.com/NCHU-Orange-Lab/XAI-search-website.git refs/heads/main
python -X utf8 -B ai_search/search.py files --scope published --limit 15
python -X utf8 -B ai_search/search.py query --scope published --path /loops.json --id 2405.14917 N017 --limit 1
node kb/results/chrome_stream_1214/check_parts.cjs
```

| 已結案範圍 | 可核對結果 |
|---|---|
| [歷史補審](../kb/results/resume_20261212/final_verification.json) | b001–b217 共 8,650 篇。不要重啟 `kb/resume_backfill_driver.py` 或舊 reader、queue、publisher。 |
| [判決逐題對照](../kb/results/judgment_1213/ledger.json) | 2,603 個題號已處理。P01、P02 均轉候選。N001–153 有 11 篇正式、135 篇候選、7 篇排除。待裁定與待補證各 0 篇。 |
| [正式公開資料](../kb/results/chrome_stream_1214/production/kb/manifest.json) | 4,520 篇正式論文，7,579 個 loop，7,332 個計入統計。另有 4,264 篇已核候選、2,079 篇排除、167 篇背景參考、45 篇撤稿，合計 6,555 筆，繁中摘要已核對。 |
| [仍保留的證據限制](../kb/results/judgment_1213/checked.json) | 1,842 個 loop 有 `uncertain`，其中 1,605 個含非書目欄位、237 個僅書目欄位。依判決第柒、捌節保留，勿把這些標記轉成待重審清單。AUD-35、AUD-52、E048 等例外見判決實施紀錄。 |

## 2. 建議優先順序與驗收條件

### ① Chrome 首次載入仍慢

使用者遇到的「網址變了，頁面還在第 00 章，搜尋沒反應」已在原 Chrome 分頁修正並驗證。首次同時載入第 03、04 章仍可能花數分鐘。快取可用時單次測得第 04 章約 4.4 秒顯示總數，再搜尋約 0.9 秒。延遲成因尚未定位。

1. 分別量測無快取及有快取時的首頁、直接進入 03、直接進入 04、下載期間換章。用獨立測試環境保留使用者現有快取。分開記錄傳輸、JSON 解析、建立索引、首批結果顯示所需時間，再決定調整哪個環節。
2. 來源為 [papers_v6.js](../xai/v6/papers_v6.js)、[candidate_search.html](../xai/v6/candidate_search.html)、[json_loader.js](../xai/v6/json_loader.js)、[json_parts.py](../xai/v6/json_parts.py) 和 [integrate_v6.py](../xai/v6/integrate_v6.py)。現行做法先啟用導覽，正式 loop、候選、摘要分別為 28、30、6 段。跨章合計最多三個資料請求，閒置 90 秒才中斷，單段失敗自動重試一次。舊版固定 20 秒總時限曾中斷正常下載。
3. 先在本機測試。舊版 8791–8794 預覽服務已停止。直接指定要驗收的建置資料夾啟動 HTTP 服務，避免 `file://`。現有 `check_parts.cjs` 固定讀同目錄下的 production，驗新版時複製到新建置的上一層並檢查其讀取路徑。

| 同版回歸測試 | 預期 |
|---|---|
| 首頁按鈕、Enter、側欄 00–08、上一頁與下一頁 | 網址、章標與畫面相符，載入中能換章，查詢詞保留 |
| 第 03 章「已核候選」搜尋 `steering` | 376 篇。全紀錄範圍為 520 篇，測試前核對範圍。另測獨立頁 `candidates.html` |
| 第 04 章搜尋 `ReDiverse`、`2405.14917`，再清空 | 依序為 1 篇 2 個 loop、1 篇 1 個 loop、4,520 篇 7,579 個 loop |
| 第 05、06、08 章及網路失敗 | 切章後圖表使用最新篩選，書目可搜尋與展開。模擬分段失敗後可重試。桌面、375 px、深淺色皆可用，無水平溢出與非預期 console error |

### ② 第 08 章 κ 與現版正式資料的比較尚未重算

[舊報告](checks/r25_agree/kappa.json)以第 220 版為基準，兩份盲標皆有 150 筆，當時 135 筆可與正式資料配對。[樣本](checks/r25_agree/sample.json)對目前正式檔按 loop ID 交集為 **136 筆，缺 14 筆**。差異為 `x2601.20499`（Dummy Forcing），[舊附表](checks/r25_agree/unpaired_review_220.json)記為整篇排除，現版已收錄。先核對 [a06 樣本](checks/r25_agree/batches/a06.json)的 `/items/2` 和現版實驗設定。136 是 ID 比對結果，尚未計算新版 κ。

- 保留舊版報告與兩份原始盲標。核對 [kappa_agree.py](round25_tools/kappa_agree.py)後再執行，程式直接寫入 `handoff/checks/r25_agree/kappa.json`，先備份。指定 `--reference-label` 說明比對版本。原始盲標互比與各自對正式資料的比較分開呈現。
- 新附表逐筆說明缺少的 ID，核對 `reference_sha256` 及 `missing_final` 的順序。`integrate_v6.py` 目前固定讀 `unpaired_review_220.json`，需同步調整附表來源，否則雜湊不同會略過附表。確認網站第 08 章顯示的版本、配對數與附表一致。此項沿用原盲標，另做盲標或換模型須遵守 D7。

### ③ 更新引用數、網站文案與發表處等級

- **更新引用數**時，先確認 [citations.json](../handoff/checks/r26_site/citations.json) 的主要擷取日為 12/02，最後補查日為 12/04。按前端 `dkey` 取值、`paperKey` 去重，4,520 篇中2,394 篇有引用數紀錄，**2,126 篇缺值**。已查得 0 次引用的論文也計入已覆蓋數。檢查 [fetch_citations.py](../xai/v6/fetch_citations.py) 的比對方式，保留來源與日期，勿以同名誤配。`--resume` 只補缺，既有計數另行更新。缺值仍顯示「—」。
- **修正章節文案**時，先看 [quality_section_v6.html](../xai/v6/quality_section_v6.html) 第 33、70 行仍寫第 03 章。CAST 連結本身已導向 explorer，文字及書目說明應對應第 04 章。再檢查全站章號、跨章連結、圖表口徑、說明及舊版數字，保留原本正確指向候選搜尋的第 03 章連結。
- **發表處等級**目前涵蓋 1,206 篇有 CORE 或 SJR 紀錄的論文。依 [build_venue_rank.py](../xai/v6/build_venue_rank.py) 和 [ICORE 2026、SCImago 2025 清單](checks/r26_site/rankings/)核對正式發表處別名及適用範圍。其餘可能是預印本或不在清單中，不能一律算成缺漏。

### ④ 週期作業與需使用者決定的項目

| 項目 | 接續方式 |
|---|---|
| 每週收錄 | 既有 Codex 排程 `xai2` 已啟用，週一 09:00（臺灣）。先查該次執行與 [discovery.sqlite3](../kb/results/discovery.sqlite3) 的實際紀錄，勿重複建排程。尚未找到完整週期驗收證據。核對增量去重、版本、撤稿、中斷續跑、批次 QA 與發布回執。 |
| [遠端私有查詢](HANDOFF_KB_2026-12-05.md#遠端私有搜尋) | 使用者先前保留儲存位置與授權對象的決定。資料留本機，等指定範圍再提供 ChatGPT、Claude、Gemini 存取。 |
| [舊站退場](../kb/results/formal15/retirement.md) | 舊 Cloudflare 與 ChatGPT Site 正式網址分別回應 410、401。抽查 Cloudflare 歷史部署 `8d206c5c` 仍回應 200。限制歷史預覽需 Cloudflare Access 管理權限，不刪歷史部署，不代為登入。 |

## 3. 續作時的來源與操作

**正式分類**用 [xai/data/loops_v6.json](../xai/data/loops_v6.json)。**網站文案**用 [handoff/checks/r26_site/loops_v6.json](checks/r26_site/loops_v6.json)，與同目錄的 citations.json、venue_rank.json 配套。兩份 loops 都是 7,579 列，各自保留文案。候選判定取自 [kb/results](../kb/results/)，繁中摘要取自[現用翻譯目錄](checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_220/release_preview/translations/)。修改來源後建立新輸出目錄，避免舊分檔混入。網站互動或文字更新無需重新合併論文。

以下是**後續要建置時**可用的 PowerShell 範例。在工作區根目錄執行，只會產生新的本機建置與發布前驗證。先確認暫存 Git checkout 仍存在且 origin 正確，該路徑可能在系統清理後消失。

```powershell
$release = 'kb/results/site_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$site = "$release/production"
$checkout = Join-Path $env:TEMP 'xai-kb-pages-20261205-formal15'
$translations = 'handoff/checks/r24_read/review_remaining_2026-12-03/confidence_merge_trial_220/release_preview/translations'
if (Test-Path -LiteralPath $release) { throw '改用新的輸出目錄' }
git -C $checkout remote get-url origin
if ($LASTEXITCODE -ne 0) { throw '請核對 Pages checkout' }
python -X utf8 -B -u xai/v6/integrate_v6.py --data handoff/checks/r26_site/loops_v6.json --exc xai/data/excluded_v6.json --loop-exc xai/data/excluded_loops_v6.json --candidate-results kb/results --candidate-translations $translations --out $site
if ($LASTEXITCODE -ne 0) { throw '建置失敗' }
python -X utf8 -B kb/publish_pages.py --site $site --checkout $checkout
if ($LASTEXITCODE -ne 0) { throw '發布前驗證失敗' }
python -X utf8 -B -m http.server 8765 --bind 127.0.0.1 --directory $site
```

1. 預覽 `http://127.0.0.1:8765/`。只改前端時，比對八份原始 JSON 與知識庫 manifest 的 SHA-256。建置提示 3,394 列來自第 22 輪歷史閱讀紀錄。若資料變動則另外核對預期差異及原因。
2. 依使用者授權與現行規則發布時，用 [publish_pages.py](../kb/publish_pages.py) 加 `--push`、`--expected-base`、繁中 `--message` 和 `--receipt "$release/pages_receipt.json"`。先比對遠端 main 與已驗證基準。已推送但缺回執時先查 Actions，若 main 仍為該提交，使用 `--verify-commit` 搭配同一建置、checkout 與回執位置驗證。不要重推、強推或覆蓋舊回執。
3. 上線後核對正式網址、搜尋與線上雜湊。查閱 [本機索引工具](../ai_search/update_judgment_index.py) 的 N017 檢查與路徑假設。適用時以 `python -X utf8 -B ai_search/update_judgment_index.py --release $release` 更新，再同步 [search.py](../ai_search/search.py) 的 `PUBLISHED` 以及說明文件，保留舊版歷史。記錄提交、QA、回執與新待辦。

## 4. 專案限制

- 繁體中文回覆，專業詞保留英文，譯名不確定時先查國家教育研究院樂詞網。使用者裁定優先，規則歧義集中寫 Markdown，工作結束後一次提問。
- 先確認大型流程的代理數量並取得同意。前次共 4 位的授權用於已完成的判決工作。現行收錄每篇一位審查者直接查原文，保留引文、來源版本、編碼與批次 QA。
- Python 一律加 `-X utf8`。禁止 `import merge_v6`。涉及分類資料合併時按專案規範先指定 `--dest` 試跑並檢查 merge_report.json。批次 `check_batch.py` 須 0 ERROR，逐項說明 warning。請勿用早期預設輸入重建現版，亦勿重套判決。
- `handoff/fulltext_cache/` 只新增。arXiv 請求至少相隔 3 秒。不得繞過人機驗證，勿輸入帳密、揭露 email、API key 或把私有工作紀錄放進公開站。
