# 第二十四輪：稽核說明（稽核者 AUDITOR）

本檔自足；總流程見 `RUNBOOK_R24.md`。路徑代號（REPO、RULES、CACHE）同 `READ_V6.md` 開頭。

稽核用在兩個地方：**試做關卡**（正式執行前，評估執行者照手冊做出的結果）與**抽樣稽核**（正式執行後，隨機抽樣評估最終結果）。你拿到一組論文，以及一份或多份「待評結果」（每份是某個執行者產出的 `final/<id>.json` 或 `rows/<id>.json`）。你的工作是判定**正確答案**，逐欄評分，並找出錯誤的原因。

## 0. 開始前
完整讀 RULES、`READ_V6.md`、`VERIFY_V6.md`、`JUDGE_V6.md`；`build_rulepack.py --check` 必須是 `OK`。需要寫檔到 `OUT_ROOT/audit/` 時，若資料夾不存在請自行建立。

## 1. 每篇的步驟
1. **先獨立判定，再看待評結果。** 讀原文（CACHE/<id>.txt，必要時輔以 `CACHE/<id>.pdf.txt` 或 PDF；正文全部、實驗節全部、需要時附錄），依 RULES 自己決定：收錄與否（含類別）、loop 的切分、每個 loop 的核心欄位（U1、M2、R1、R2、π1、π2、π3、period、U2、U4、G1、behavior、V1、exclude，以及推導的 `mech` 與 `M3`）與其餘欄位（R1b、R3_form、U3、V3、remove_target、書目等）（可把你的列存成暫存檔，用 `python -X utf8 REPO/xai/v6/check_batch.py <檔>` 推出機制與 π3）。
2. 再逐份比對待評結果。對每個欄位：待評值等於 gold 主值 → `correct`；等於 gold 中列出的兩可替代值（`ambiguous`）→ `ambiguous`（不算錯，亦另記於 `ambiguities`）；其餘不一致 → 再讀相關原文與條文，判定誰對（你也可能錯：發現自己錯就改正你的答案）。連帶錯誤（如拆列導致 `N` 錯、π3 導致 `period` 錯）亦須逐欄列出並在 `fix` 註明「連帶」。
3. 對每個錯誤，判定**原因**：
   - `executor`：說明與規則清楚，執行者沒照做或讀錯原文；
   - `instruction`：`READ_V6.md`／`VERIFY_V6.md`／`JUDGE_V6.md`／`RUNBOOK_R24.md` 沒寫清楚、遺漏或誤導（指出段落並提出改寫）；
   - `rule`：RULES 本身有歧義、缺口或互相矛盾（指出節次並提出改寫；這類要交使用者決定，不要自己定案）；
   - `source`：原文本身不清楚或前後矛盾。
4. 另外檢查：evidence 引文是否逐字存在且實質支持該欄、E 的數字（抽查 6 個）、書目欄。
5. 核對者評分：若該份待評結果有對應的 `verify/<id>.json`，須逐條檢查讀者的錯是否有在 verify 中被以 `error` 或 `debatable` 提出：若沒提出，於錯誤項目設 `"missed_by_verifier": true`，並在 `results` 填 `verifier`（`caught`、`missed`、`flagged_debatable_only`）；若待評結果僅為讀者階段（如無 verify 檔），`missed_by_verifier` 與 `verifier` 填 `null`。

## 2. 輸出（結構化回傳；任務指定時也寫成檔案）
```
{"papers": [{"paper": "<id>",
             "gold": {"verdict": "...", "exclusion_category": null|"...", "provisional": false,
                      "loops": [{"id": "...", "name": "...", "U1": ..., "M2": [...], "R1": "...", "R2": "...", "pi1": "...", "pi2": "...", "pi3": "...", "period": "...", "U2": "...", "U4": "...", "G1": "...", "behavior": [...], "V1": "...", "exclude": "...", "mech": "...",
                                 "ambiguous": {"<欄位>": "<另一可接受值與理由>"}}]},
             "results": [{"executor": "<名稱>", "provisional": false,
                          "verdict_correct": true|false|"ambiguous",
                          "split_correct": true|false|"ambiguous",
                          "loop_map": {"<執行者 loop id>": "<gold loop id>"},
                          "fields": {"<gold loop id>.<欄位>": "correct" | "wrong" | "ambiguous", "verdict": "...", "split": "...", "venue": "...", "pub_year": "..."},
                          "ambiguities": [{"loop": "...", "field": "...", "got": ..., "reason": "..."}],
                          "errors": [{"loop": "...", "field": "...", "got": ..., "gold": ..., "cause": "executor|instruction|rule|source",
                                      "missed_by_verifier": true|false|null,
                                      "where": "<哪份文件的哪一段>", "fix": "<建議的改寫（連帶錯誤註明『連帶』）>", "evidence": "<節＋原文逐字引文>"}],
                          "verifier": null | {"caught": [...], "missed": [...], "flagged_debatable_only": [...]},
                          "evidence_quotes_ok": true|false, "e_numbers_checked": n, "e_numbers_ok": n}]}],
 "instruction_issues": [{"doc": "...", "section": "...", "problem": "...", "proposed_text": "..."}],
 "rule_issues": [{"section": "...", "problem": "...", "options": ["...", "..."]}]}
```
欄位比對時，loop 依內容對應（寫進 `loop_map`）；多出或缺少的 loop 於 `fields` 寫 `<loop id>.(extra loop)` 或 `<loop id>.(missing loop)`，並記在 `split_correct = false` 的錯誤中，再比對能對應上的 loop。核心欄位（§1 第 1 步所列含 `mech`、`M3`）與其餘次要／書目欄皆須評分，並在摘要中分開計數；因待決規則暫定導致的 gold 設 `"provisional": true`。
