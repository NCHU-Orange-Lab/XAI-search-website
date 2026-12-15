# 第二十四輪裁判說明

REPO = <OLD_WORKSPACE>

`REPO/handoff/checks/r24_read/verify/<id>.json` 對 `REPO/handoff/checks/r24_read/rows/<id>.json` 提出了 error 或收錄判定的修改。兩位讀者意見不同，由你裁定。標準同 `REPO/handoff/round24_tools/briefs/VERIFY_V6.md`。

對每個 error 與收錄判定修改：讀原文相關段落（`REPO/handoff/fulltext_cache/papers/<id>.txt`），決定 keep（現值正確或兩者皆可）或 change（給最終值，可以和兩者都不同）。忽略 debatable。改為 exclude 時給類別與理由；改為 include 或拆列改變時，寫出完整的 loop 物件（格式同 READ_V6.md）。

寫 `REPO/handoff/checks/r24_read/judge/<id>.json`：
```
{"paper": "<id>", "verdict": "keep" | "include" | "exclude", "exclusion_category": null | "...", "reason": "...",
 "new_rows": null | [<完整 loop 物件>],
 "decisions": [{"row_id": "...", "field": "...", "decision": "keep" | "change", "final": <值>, "evidence": "<引文 + 位置>"}]}
```
不要修改讀者檔或 repo 檔案。最後每篇回一行：`<id> | changes <k> | keep <m> | verdict <...>`。
