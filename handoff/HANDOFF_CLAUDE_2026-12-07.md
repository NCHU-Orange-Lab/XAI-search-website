# XAI2 補審交接（2026-12-07，臺灣時間，Claude Code）

> 接手請先看 [2026-12-14 跨 AI 工作交接](HANDOFF_NEXT_AI_2026-12-14.md)，內含最新正式版本、剩餘工作及驗收方式。

> 2026-12-13 已完成 217 批、8,650 篇與 GitHub Pages 發布，無需重跑。2026-12-14 已另完成爭議裁定合併，含試辦兩題與待補證 153 篇。先看[判決實施與驗證](JUDGMENT_2026-12-14.md)，前版見[補審結案](RESUME_STATUS_2026-12-12.md)。下文保留歷史與續跑方法。

> 2026-12-12 續作先看[即時檢查點](RESUME_STATUS_2026-12-12.md)與[本次交接](HANDOFF_CODEX_2026-12-12.md)。下列舊進度保留供追溯。

接手先讀本檔；細節與逐批紀錄在 [HANDOFF_KB_2026-12-05.md](HANDOFF_KB_2026-12-05.md) 文末。

## 1. 現況一句話

使用者指示「所有 Codex 任務由 Claude 做、不做獨立核對」。b075–b188 已由 Claude 單人審查完成；GitHub Pages 已驗證發布到 b140（提交 `2dbf962`），b141–b188 由背景程序依序發布中。Claude 每週額度達 97%（重置 2026-12-13 20:00 UTC），依使用者指示暫停新審查。使用者已交 396 題規則裁定，尚未套用。

## 2. 進度數字

| 項目 | 狀態 |
|---|---|
| 批次總數 | 217 批、8,650 篇 |
| 已審查 | b001–b188（b001–b074 Codex；b075 部分、b077–b188 Claude） |
| 未審查 | b189–b217，29 批、1,160 篇 |
| 已發布 GitHub Pages | b001–b140（`kb/results/backfill/bNNN/release/pages_receipt.json` 為準） |
| 發布中 | b141–b188：`kb/claude_release_resume.sh 141 188`（日誌 TEMP `xai-chain-141-188.log`）。b141 已推送 `e8c7463`，首次因 GitHub API 403 rate limit 驗證失敗，程序每 15 分鐘重試、每批最多 8 次 |
| 規則疑義 | 截至 b188 共 407 項、343 篇（`kb/results/backfill/RULE_ISSUES_ALL.md`） |
| 使用者裁定 | 396 題＋通則 G01–G12：`kb/rules/RULINGS_2026-12-07_396.md`（未套用） |

## 3. Claude 審查流程（取代 Codex）

1. `python -X utf8 -B kb/claude_review.py prep bNNN` → 寫出 `kb/results/backfill_parallel/bNNN/bNNN/claude_inputs/<id>/{paper.txt,meta.json}`，印出待審 ID。
2. Workflow（每篇一個 agent），prompt：「依 `kb/claude_examples/BRIEF.md` 審查一篇論文。批次 X，論文 Y。輸入目錄 …/claude_inputs/Y/。」agent 把判定寫到 `<批>/native/reader/outputs/<id>.json`，並以 `python -X utf8 -B kb/claude_review.py check bNNN <id>` 自檢至 OK（與 run_backfill.validate 相同）。腳本範本：session 目錄 `workflows/scripts/xai-backfill-claude-wave-*.js`；每波 10 批約 400 篇、約 9% 週額度、約 32 分鐘。
3. `python -X utf8 -B kb/claude_review.py status bNNN` 應回 `[]`。
4. 發布：`bash kb/claude_release_resume.sh FIRST LAST`（依序、含重試）。單批步驟在 `kb/claude_finalize.sh`：run_backfill 整批 QA（`--codex NONE`，只讀 native 檢查點）→ `kb/claude_register_labels.py`（非正式代號同碼多名時登錄首用中文名，僅顯示）→ TEMP `xai-backfill-release-bNNN.ps1`（原 PDF 引文查核、handoff、release、Pages 回執）→ 本交接主檔追加一行。
5. 規則疑義：`python -X utf8 -B kb/claude_collect_issues.py` 重產 RULE_ISSUES_ALL.md。

## 4. 額度重置後的順序

1. 確認發布程序：最後一個回執批次；若停在某批，看 TEMP `xai-bNNN-release-claude.log`，再以 `bash kb/claude_release_resume.sh NNN 188` 接續。
2. 套用使用者裁定（`kb/rules/RULINGS_2026-12-07_396.md`）：
   - 通則 G01–G12 原文逐字併入 `kb/rules/intake.md`，重產規則包並跑 `build_rulepack.py --check`。
   - 依逐題「我的選擇」改寫 332 篇判定（status、exclude、R1/R1b/U1/U2/M2/M3/π/L/V1/B06_status/G1），清除因規則未決的 uncertain；依 G05、G12 改 R1 或 V1 者重算 B06（檔末列 #134、#239、#292、#309、#131、#191、#192、#272、#330）。每篇通過 check。
   - 已發布批次的判定在 `kb/results/backfill/bNNN/decisions.jsonl`；改寫後需重跑整批 QA 與重新發布（release 目錄的 staging 會鎖定輸入位元組，需先移開舊 release 目錄再發布，參照 b081 做法）。
   - b185–b188 新增 11 項疑義依 G01–G12 判斷，仍無法判定者集中另列，最後一次問使用者。
3. BRIEF 加入 G01–G12 後續審 b189–b217（約 3 波），每批 QA 後依序發布並更新交接。
4. 額度再剩 3% 時暫停，更新本檔。

## 5. 已知問題與注意事項

- Claude 審查的 excluded 比例明顯高於 Codex 時期（例 b083 25/40）；套用裁定後建議抽查。
- `kb/rules/candidate_filters.json` 已由程式登錄多個非正式代號顯示名；其中一筆 `criterion-1` 被誤當 mapping 代號登錄，待清理。原檔備份 TEMP `candidate_filters.before-20261207.json`。
- 網站檢查會把說明欄中獨立的 `C1`–`C8`、`U7` 當舊代號（b081 因「C4 群」失敗，已改 C₄）；實驗描述欄（E）只擋舊路線用語。BRIEF 已加註。
- GitHub API 有速率限制，發布驗證可能 403；重試即可，勿重複推送。
- 舊 Codex 驅動程式 `kb/resume_backfill_driver.py` 已停用（`kb/results/backfill/DRIVER_STOP`），不要再啟動。
- TEMP 內的發布腳本與 PDF 原檔若被清除，依 HANDOFF_KB_2026-12-05.md 所記 ID 與 SHA-256 找回。
