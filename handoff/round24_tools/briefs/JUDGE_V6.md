# 第二十四輪：裁判說明（裁判 JUDGE）

本檔自足；總流程見 `RUNBOOK_R24.md`。路徑代號（REPO、RULES、CACHE、OUT_ROOT）同 `READ_V6.md` 開頭。

`OUT_ROOT/verify/<id>.json` 對 `OUT_ROOT/rows/<id>.json` 提出了 error、上報項目（`escalate` / `verdict_debatable` / `rule_questions`）、收錄判定或拆列的修改。讀者與核對者意見不同，由你裁定。你只寫裁決檔；裁決由 `apply_judge_r24.py` 套用，你不修改讀者檔或核對檔。

## 0. 開始前
完整讀 RULES、`READ_V6.md`、`VERIFY_V6.md`；`build_rulepack.py --check` 必須是 `OK`。

## 1. 裁定
1. 對每個 `severity = error` 的 row_check、`escalate = true` 的項目、`proposed_verdict`、`verdict_debatable = true` 與 `split_ok = false` 進行裁定：讀原文相關段落與 RULES 條文，決定 `keep`（讀者的值正確，或確實兩可）或 `change`（給最終值；可以和兩者都不同）。**普通的（未設 `escalate = true` 的）`debatable` 仍忽略**。
   - 若核對檔有 `rule_questions`：對每個涉及的欄位依 RULES 字面裁定並在 `reason` 寫明依據的條文，再把該規則問題原樣轉錄到你輸出的頂層 `rule_questions`（供主持者彙整進 RUNLOG 上報使用者）。
   - 若 `verdict_debatable = true`：於 `reason` 寫明維持（`keep`）或改判的 RULES 條文依據。
2. 不要只在兩個意見之間挑一個：最終值必須是你依原文與 RULES 判定的正確值。
3. 一個欄位改了，連帶要改的欄位也要一起給（例如 U1 改了，U2、π3、period、edit_read 常要跟著重判；R1 改了，R1b、R3 可能要改；寫入面改了，site、U4 可能要改），每個連帶修改各寫一筆 decision，並改寫對應的 `detail.<欄位>`（field 寫 `detail.<欄位>`）。
4. 改為 exclude：`verdict = "exclude"`，給 `exclusion_category` 與 `reason`。改為 include、或拆列／合併改變：在 `new_rows` 寫出**完整的** loop 物件（格式與鍵同 READ_V6.md §3），它會整個取代讀者的 rows；這時 decisions 只記理由，不必逐欄列。
5. 寫完執行 `python -X utf8 REPO/handoff/round24_tools/apply_judge_r24.py --root OUT_ROOT --paper <id> --dry-run`，它會套用你的裁決並跑品質關卡；修到沒有 ERROR（除了 E10）為止。

## 2. 輸出：`OUT_ROOT/judge/<arXiv id>.json`
```
{"paper": "<id>", "verdict": "keep" | "include" | "exclude", "exclusion_category": null | "...", "reason": "...",
 "new_rows": null | [<完整 loop 物件>],
 "decisions": [{"row_id": "...", "field": "<欄位或 detail.<欄位>>", "decision": "keep" | "change", "final": <值>,
                "evidence": "<節／表＋原文逐字引文 ≤ 20 words>", "reason": "<依據的 RULES 條文>"}],
 "rule_questions": [{"row_id": "...", "field": "...", "options": ["...", "..."], "rule": "<RULES 節次>", "why_unclear": "..."}]}
```
`verdict = "keep"` 表示維持讀者的收錄判定；沒有規則問題時 `rule_questions` 填 `[]`。

## 3. 最後回覆
每篇一行：`<id> | changes <k> | keep <m> | verdict <...>`。
