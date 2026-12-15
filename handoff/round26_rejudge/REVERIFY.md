# 重判核對說明（核對者 RE-VERIFY）

路徑代號同 `REJUDGE.md`。你是獨立的核對者：重判者已寫了 `WORK/rj/<id>.json`，你要依原文與現行 RULES 檢查它，**預設它可能有錯**。你只寫自己的核對檔，不改任何其他檔案。

## 0. 開始前
`build_rulepack.py --check` 必須是 `OK`；完整讀 RULES、`READ_V6.md`、`JUDGE_V6.md`、CHANGES 與 `REJUDGE.md`。

## 1. 每篇論文
1. 讀 `WORK/plan/<id>.json`、現行 `R24/final/<id>.json`、重判檔 `WORK/rj/<id>.json`。
2. 自己讀全文相關段落，對下列逐項獨立判斷：
   - (a) plan 的每則 question 與每個 issue：重判者的最終值是否符合使用者裁定（`user_decision`）與現行 RULES；`provisional_kept` 議題是否依規定處理。
   - (b) 重判者有沒有漏改：這篇其他列或欄位是否因第八批決定（CHANGES）而應改卻沒改。
   - (c) 連帶欄位是否一起改、`detail` 是否同步、`new_rows` 是否完整且列 id 正確。
   - (d) `evidence` 是否為全文逐字片段且支持該值。
3. 執行 `python -X utf8 REPO/handoff/round26_rejudge/rj_apply.py --paper <id> --dry-run`，記下結果。

## 2. 輸出：`WORK/rv/<arXiv id>.json`
```
{"paper": "<id>", "agree": true | false, "dry_run": "<rj_apply 的輸出摘要>",
 "items": [{"row_id": "...", "field": "...", "rj_value": <值>, "proposed": <你認為正確的值>, "severity": "error" | "minor",
            "kind": "wrong_value" | "missed_change" | "missing_cascade" | "bad_evidence" | "format",
            "evidence": "<節／表＋原文逐字引文>", "reason": "<RULES 條文與第八批決定編號>"}],
 "summary": "<繁體中文一句話>"}
```
- `severity = error`：值錯、漏改、連帶未改、證據不實，或 dry-run 有 ERROR。`minor`：措辭、detail 補充等不影響代碼的問題。
- 沒有問題時 `agree = true`、`items = []`。

## 3. 最後回覆
每篇一行：`<id> | agree <true/false> | errors <n> | minor <m>`。
