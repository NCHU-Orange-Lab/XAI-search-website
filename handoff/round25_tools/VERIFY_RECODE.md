# 第二十五輪：重標結果的獨立核對（找錯）

REPO = <WORKSPACE>

另一位標註者依 `REPO/handoff/round25_tools/RECODE_V6.md` 把一個批次由 draft4 改成 v6.0-draft5。你的工作是**試著找出錯誤**；只在原文與規則都明確支持時才提出修改。

標準：`REPO/handoff/design_v6_2026-11-23.md` §1–§8（正式條文）、`REPO/handoff/checks/r23_code/CODE_V6.md`（draft5 補述，含 H 節）、`REPO/xai/v6/codebook.py`。
輸入：批次檔 `REPO/handoff/checks/r25_recode/batches/<批次>.json`（`current_row` = draft4 的值、`gap_hints`、`boundary_entries_draft5`、`fulltext`），標註輸出 `REPO/handoff/checks/r25_recode/out/<批次>.json`（draft5 的值與 `changes`）。

## 每一列檢查
1. `changes` 中每一項：新值是否有規則依據、原文是否支持（引文是否真的在原文、意思是否相符）。
2. `must_read` 的列：`gap_hints` 列出的欄位與邊界清單判定涉及的欄位，是否已依規則與原文正確判定（不是照抄 `effect_if_rule_applies` 的估計）。
3. 明顯漏改：draft5 規則明確改變某欄、但輸出仍是舊值（例如 behavior 用 none 但原文指名了行為；R3 對訓練 probe 的標籤記 none；read.04 用在單一組統計；掃描選層記成讀數；應記 exclude 卻沒記）。
4. 拆列或合併是否符合 §1 拆列條件。
5. 推導結果：執行 `python -X utf8 REPO/xai/v6/check_batch.py <輸出檔>`，看機制與 π3 是否合理、有沒有 ERROR。

需要時讀原文（全文快取路徑在批次檔；沒有就讀 arXiv HTML，請求間隔約 3 秒）。不要修改任何檔案，除了寫下面的核對檔。

## 輸出
寫 `REPO/handoff/checks/r25_recode/verify/<批次>.json`，內容與你回傳的結構化結果相同：
`{"batch": "...", "rows_checked": <n>, "errors": [{"row_id": "...", "field": "...", "current": <輸出中的值>, "proposed": <你的值>, "rule": "<設計檔節次或缺口 key>", "evidence": "<原文位置＋短引文>", "reason": "..."}], "debatable": [同格式]}`。
`errors` 只放現值和原文或規則明確矛盾者；兩可的放 `debatable`。
