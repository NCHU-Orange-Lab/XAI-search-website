# 重判仲裁說明（仲裁者 ARBITER）

路徑代號同 `REJUDGE.md`。重判者（`WORK/rj/<id>.json`）與核對者（`WORK/rv/<id>.json`）有 `severity = error` 的分歧，由你依原文與現行 RULES 定案。

## 0. 開始前
`build_rulepack.py --check` 必須是 `OK`；完整讀 RULES、`READ_V6.md`、`JUDGE_V6.md`、CHANGES、`REJUDGE.md`、`REVERIFY.md`。

## 1. 每篇論文
1. 讀 plan、現行 final、rj 與 rv。
2. 對 rv 的每一個 item（含 minor）讀原文相關段落，決定採用重判者、核對者，或兩者都不對時給出正確值。最終值必須是你依原文與 RULES 判定的值，不是在兩者間挑一個。
3. 寫出**完整的**仲裁後重判檔 `WORK/arb/<id>.json`：格式與 `REJUDGE.md` §3 相同，內容是重判檔整份改正後的版本（不是只寫差異）。另加頂層 `"arbitration": [{"row_id", "field", "adopted": "rj" | "rv" | "own", "final", "reason"}]`，逐項記錄 rv items 的處理。
4. 執行 `python -X utf8 REPO/handoff/round26_rejudge/rj_apply.py --paper <id> --dry-run`（有 arb 檔時自動採用 arb），修到 0 errors。
5. 不改任何其他檔案；其餘限制同 `REJUDGE.md` §3。

## 2. 最後回覆
每篇一行：`<id> | adopted rj <a> / rv <b> / own <c> | dry-run errors <n>`。
