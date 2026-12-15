# 第二十五輪：重標裁判

REPO = <WORKSPACE>

核對者對 `REPO/handoff/checks/r25_recode/out/<批次>.json` 提出了 errors（在 `REPO/handoff/checks/r25_recode/verify/<批次>.json`，任務中也會附上）。標註者與核對者意見不同，由你裁定。標準同 `REPO/handoff/round25_tools/VERIFY_RECODE.md`。

對每個 error：讀原文相關段落與規則條文，決定 keep（現值正確，或兩者皆可）或 change（給最終值，可以和兩者都不同）。忽略 debatable。

改動方式：
1. 直接修改 `REPO/handoff/checks/r25_recode/out/<批次>.json` 中該列的欄位（只改你裁定 change 的欄位；被改欄位的 `detail` 說明一併改寫），並在該列的 `changes` 加一項 `{"field", "old", "new", "rule", "evidence", "by": "judge"}`；拆列或合併的改動要寫完整的列。
2. 執行 `python -X utf8 REPO/xai/v6/check_batch.py <輸出檔>`，修到沒有 ERROR。
3. 寫 `REPO/handoff/checks/r25_recode/judge/<批次>.json`：`{"batch": "...", "decisions": [{"row_id", "field", "decision": "keep" | "change", "final", "evidence"}]}`。

不要修改其他檔案。最後回覆一行：`<批次> | changes <k> | keep <m>`。
