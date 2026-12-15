# 2026-12-12 補審續作（臺灣時間）

> 2026-12-13 已完成 217 批、8,650 篇與 GitHub Pages 發布，無需重跑。2026-12-14 已另完成爭議裁定合併，含試辦兩題與待補證 153 篇。先看[判決實施與驗證](JUDGMENT_2026-12-14.md)，前版見[補審結案](RESUME_STATUS_2026-12-12.md)。下文保留歷史與續跑方法。

接手先看[即時進度與暫停點](RESUME_STATUS_2026-12-12.md)、[已驗證發布紀錄](HANDOFF_KB_2026-12-05.md)文末，以及 [12-07 交接](HANDOFF_CLAUDE_2026-12-07.md)的未結事項。下列各路徑均相對於工作區根目錄。

## 本次授權與起點

- 使用者同意合計約 1,473 個逐篇 medium 任務，最多同時 12 位，依可用資源調整。每篇只由一位審查者查原文、填判定和處理 QA 回饋，不做獨立核對。規則疑義集中到工作最後一次詢問。Codex 額度剩 3% 暫停並寫交接，勿沿用舊的 5% 或 40%。
- 12-12 接手時 b001–b188 已有 188 份回執和 7,520 篇與清單相符的逐篇判定。GitHub main 與 b188 回執同為 `c7eeb679ccc85e63045da0b26127e9afde9c0d08`。b189–b216 各 40 篇，b217 為 10 篇，新審共 1,130 篇。
- 依 12-07 交接先套用 [396 題裁定](../kb/rules/RULINGS_2026-12-07_396.md)，涵蓋 332 篇。另外 b185–188 的 11 篇依 G01–G12 審查。總共修訂 141 個舊批次。批次按數字順序發布，無疑義的既有批次保留原回執，舊批修訂不增加累計篇數。第 189 批起依同規則新審。只發布至現有 GitHub Pages。
- G01–G12 已依原文收入 intake.md、BRIEF.md，build_rulepack.py 同步納入 intake.md 與其 SHA-256，重產兩份規則包並通過 --check。原先列出的 criterion-1 顯示名稱實際已有 388 篇 mapping 參照，未直接刪除，後續審查不將排除條件拿來當元件。
- b033 的 2502.18522 歷史 PDF 指紋少 4 碼。由同一保存原 PDF 重抽完整 130,605 字元的原文，與原已鎖定來源逐字及 SHA-256 完全相符（c38da68e067a4b13930ea3806f77bb898b380b78019a51adb3e24875ad3296c7）。原 PDF 完整指紋為 97ab6acaf18ab3c904a00f6c7f9d9c8d9a94537b8db08a701fe9fb5ada67ffea，8/8 段引文相符。舊交接原文保留。

## 目錄與檢查點

2026-12-12 22:34 核對全部 1,473 個 medium 任務與輸出指紋，141 個修訂批次及 29 個新批次都已通過整批 QA。[審查統計和七篇待補證](BACKFILL_QA_2026-12-12.md)。b200 已由原審查者續讀 2610.23670v3 與 v2、v3 書目頁，保留版本歷程，改列候選，v1 舊輸出與 QA 存於續作目錄 sources/b200_v1，b200 其餘 39 篇不變。顯示名稱衝突依第一個登錄的中文名處理，claude_register_labels.py 的 --revisions 可納入 QA 已通過的修訂。後續只需按[即時進度](RESUME_STATUS_2026-12-12.md)續接尚未完成的發布。

2026-12-12 17:29 確認 343 篇修訂均已通過逐篇與 141 批整批 QA。[逐題與設定對照](../kb/results/resume_20261212/ruling_audit.json)確認第 001–396 題無缺漏、無重複，另含 11 篇通則回查。修訂對象的判定為 180 正式、154 候選、8 排除、1 待補證。規則疑義 0 項。2503.13356 原文不足以確認診斷時同時讀取行為樹結構及失敗回放，保留待補證。2605.16360 的 R1 依 #239 改為 read.10，僅 V1 證據仍不足，B06 保留 uncertain。重算 B06 的九題見同份對照。實際已發布批次另見[最新進度](RESUME_STATUS_2026-12-12.md)。

2405.03144 第 359 行的上下標與不等式已回到原 PDF 第 4 頁式 (6) 檢查，[手動核實紀錄](../kb/results/resume_20261212/pdf/visual.json)同時鎖定原 PDF、頁面影像與原字引文，b008 兩種核實方法合計 28/28 通過。Windows 曾因 active.json 被短暫占用而中斷派工，已加原子寫入重試，當時 12 篇全數留存，接續從 b103 開始。

- 私有續作目錄為 `kb/results/resume_20261212`，下稱「續作目錄」。plan.json 由原有判定、逐題裁定及 backfill_batches.json 構成，original 保留舊決定與回執，work/<批號>/<ID> 留存單一 session、輸入雜湊、回覆及錯誤。不得上傳私有紀錄。
- 舊批修訂的逐篇輸出在續作目錄下 `revisions/bNNN/native/reader/outputs`。新審沿用 `kb/results/backfill_parallel/bNNN/bNNN/native/reader/outputs`。每篇通過 run_backfill.validate 才輸出。qa/ 是整批驗證，pdf/ 是原 PDF 引文核對。verified/ 需有線上回執以及交接更新才列入。原文快取只新增，所有 arXiv 請求至少間隔 3 秒。此批已有本機原文。
- 原始 407 題清單保存在續作目錄的 original/RULE_ISSUES_ALL.md。[目前仍有歧義](../kb/results/resume_20261212/REMAINING_ISSUES.md) 隨進度更新，完成全量後執行 claude_collect_issues.py 再核對。篩選、候選、舊版及網站輸出位置見 [歸檔索引](ORGANIZATION.md)。
- 每批採獨立 staging，先試合併、檢查舊投影與來源指紋、跑 check_batch、驗證完整網站和隱私，再合併、推送及比對線上檔案。若已推送而未取得回執，重跑原發布命令會先比對遠端樹。遇到遠端異動、資料不符、PDF 引文錯誤須先釐清，勿強推或改寫舊回執。b001–188 以原 release 為基準使用 --supersedes；發布驗證完成後才同步舊批次的判定和回執。

## 續跑

先查執行中 python.exe 的命令列、續作目錄的 active.json、quota.json、最近的 read*.log、publish*.log、同名 .err、STOPPED.md、PAUSE、以及 kb/results/backfill_release_pending.json。檢查實際額度與程序，已在執行的工作勿重開。保留舊 DRIVER_STOP，不啟用舊 resume_backfill_driver.py。

```powershell
python -X utf8 -B kb/backfill_quota.py
python -X utf8 -B handoff/round24_tools/build_rulepack.py --check
python -X utf8 -B kb/resume_publish.py --status
```

若因剩 3% 而暫停，依使用者指示等候續跑。續跑前先核對額度和暫停原因，再將續作目錄下的 PAUSE、STOPPED.md（如有）保存為帶時間的歷史紀錄。兩個命令分別執行並各自保留新的日誌，禁止同一命令重複執行。Windows 背景執行使用 Start-Process -WindowStyle Hidden，指定工作區根目錄。逐篇程式略過已完成檢查點；發布程式僅處理順序中第一個尚無驗證回執的批次。

```powershell
python -X utf8 -B kb/resume_readers.py --workers 12
python -X utf8 -B kb/resume_publish.py
python -X utf8 -B kb/resume_queue.py
```

第三個程序是整批預檢及進度更新。只處理已有全批逐篇輸出的後續批次，避免占用正在發布與緊接的批次；預檢失敗留在 qa_errors，修復後以 qa/ 同批次的新回執為準。每批線上發布仍由 resume_publish.py 依序完成。三個程序各有獨立鎖。所有逐篇任務完成後無須再啟動 resume_readers.py。

若遇到個別 CLI 中斷或 QA 失敗，查對應 work 目錄的 error.txt、最後一輪 .err 及 .jsonl，沿用原 session 更正。正在發布的批次須先核對 release/inputs.json、pending、GitHub main 與回執，使用相同資料續跑。不得將不完整或僅通過逐篇 QA 的結果視為已發布。
