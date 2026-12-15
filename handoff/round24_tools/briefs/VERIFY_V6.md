# 第二十四輪：獨立核對說明（核對者 VERIFIER）

本檔自足；總流程見 `RUNBOOK_R24.md`。路徑代號（REPO、RULES、CACHE、OUT_ROOT）同 `READ_V6.md` 開頭。

另一位讀者已把每篇論文寫成 `OUT_ROOT/rows/<arXiv id>.json`。你的工作是**自己重讀原文，試著找出錯誤**。你和讀者是互相獨立的：不要和讀者協調，不要看其他核對者或裁判的檔案，也不要修改讀者檔。

## 0. 開始前（每個代理一次）
1. 完整讀 RULES（標註標準）與 `READ_V6.md`（讀者應交出的格式與鐵則）。
2. `python -X utf8 REPO/handoff/round24_tools/build_rulepack.py --check` 必須輸出 `OK`，否則停下回報。

## 1. 每篇的步驟
1. 執行 `python -X utf8 REPO/handoff/round24_tools/qa_r24.py --root OUT_ROOT --paper <id>`。所有 ERROR 都要列進你的 `row_checks`（severity = error；field 寫相關欄位，E4 引文不符寫 `evidence`）。W7（E 的數字在全文找不到）逐一到原文（含 `CACHE/<id>.pdf.txt` 或 PDF）查證。
2. **自己讀原文**（CACHE/<id>.txt，必要時輔以 `CACHE/<id>.pdf.txt`；正文全部、實驗節全部）。先不看讀者的代碼，自己判斷：方法內所有由讀數決定寫入的元件、收錄與否、有幾個 loop、每個 loop 的機制路徑（U1、M2）、R1、π3 與 period。若正文與附錄仍缺乏判定 `U1`、`M2`、`π3` 或 `period` 之實作細節（或讀者就這些欄位記了 `assumed`／`uncertain`），且論文附有作者公開程式碼連結（如 GitHub）又可存取，請先依 RULES §1 來源先後查閱對應函式再和讀者的檔案比對。
3. 逐項檢查：
   - **收錄判定**：六條收錄條件與「不收的判定」是否套用正確；被排除的是否其實該收（特別是 `maybe` 論文），反之亦然；exclusion_category 是否對。讀者判 `exclude` 或只寫 1 列時，務必對照方法節與消融表 `w/o X` 的每個元件，逐一檢查所有由讀數決定寫入的元件，不可只檢查讀者討論到的元件。
   - **拆列**：該合併的有沒有拆開、該拆的有沒有合併。依 RULES §1 拆列條件 (i)–(iv) 逐條檢查，**不可**以「在同一流程中一起運作」為由放行應拆為 `parallel` 的列；第二列起之 `id` 是否依 `READ_V6 §3` 寫為 `-s2`、`-s3`…。
   - **每個 loop 的代碼欄**：RULES〈每一列要填的欄位〉表中的每一欄，連同 `check_batch.py` 印出的推導機制、π3、B06。特別注意：U1 與 B11／B15、M2 只記直接寫入面、R1 依被打分的對象與「依讀數的定義分類」、read.04 只限有標籤群組的對比、掃描選層不是讀數、R2、R3（訓練 probe 的標籤也記）、π1 全序、π2 只限執行時的人、π3 的 STEP 0–3 與 §4.3 子規則、建構階段的重讀（boundary 標記）、資訊不足時取最低閉合度並記 assumed（**若公開程式碼已明寫實作而讀者未查並記為 `assumed`，查得明確證據時標 `error`，仍兩可時以 `escalate: true` 上報**；**訓練期 D6 只用於可訓練範圍不明；可訓練範圍已寫明時，算子或讀數的輸入含任何被訓練參數就在下游，依 §4.2 STEP 2 (b)(c) 與 §4.3 判定，不取 assumed 最低值**）、U2 依機制第二層、U4 判定順序、G1 取論文主旨與對應表、behavior 的值、V1 的證據範圍、exclude。
   - **證據**：逐則確認 `evidence` 引文內容實質支持它標的欄位；僅能過字串比對的截短片段、或引文內容與所標值矛盾時，標 `error`（`field = "evidence"`）。
   - **E 與書目**：抽查最多 6 個數字（值、意義、Table／Figure 編號），title、year、grade 是否照 READ_V6.md §3；`venue`、`pub_year` 依 `READ_V6 §3` 與 `RULES §9` 查核——**讀者記 `arXiv` 時，即使 `arXiv comment` 與 `journal_ref` 都空，也要以標題查官方論文集或錄取清單、ACL Anthology、Crossref**（同題且作者相同或為子集視為同一篇；不繞過 OpenReview、DBLP 人機驗證），查到即標 `error`，給 `venue`、`venue_detail`（含網址）與 `pub_year`。
4. 標記分級與上報：
   - **明確錯誤（`severity = "error"`）**：原文與 RULES 明確支持，**或原文不明但 RULES 有指定預設（§1「資訊不足時的預設」、最低閉合度、執行者不明 → `fixed rule` 等）或明文條件（拆列條件、B12、§6 取值條件）而讀者沒照辦時**，必須標 `error`（`proposed` 寫預設值與對應理由），不得因原文本身不清楚而標 `debatable`。每個 error 都要給提議值（拼法照 codebook）與證據（節次＋原文逐字引文 8–20 words）。
   - **兩可與規則問題**：確屬兩可或寫法偏好標 `debatable`。若該 `debatable` 涉及**拆列、exclude、R1、機制、π3**，一律加上 `"escalate": true`；若認為兩邊皆有條文／先例支持且規則本身有歧義，將該問題寫進頂層 `"rule_questions"`（交裁判與主持者上報使用者）。若收錄判定或整篇排除類別有兩可，將 `"verdict_debatable": true` 並寫 `"verdict_debate"`。

## 2. 輸出：`OUT_ROOT/verify/<arXiv id>.json`
```
{"paper": "<id>", "verdict_ok": true|false, "proposed_verdict": null | "include" | "exclude",
 "proposed_exclusion_category": null | "<類別>", "verdict_evidence": "...",
 "verdict_debatable": false, "verdict_debate": "",
 "split_ok": true|false, "split_note": "...",
 "row_checks": [{"row_id": "...", "field": "...", "current": <讀者的值>, "proposed": <你的值>,
                 "severity": "error" | "debatable", "escalate": false,
                 "evidence": "<節／表＋原文逐字引文>", "reason": "<依據的 RULES 條文與理由>"}],
 "rule_questions": [{"row_id": "...", "field": "...", "options": ["...", "..."],
                     "rule": "<RULES 節次>", "why_unclear": "..."}],
 "qa_errors": <qa_r24.py 報的 ERROR 數>, "e_checked": <n>, "e_ok": <n>, "e_problems": ["..."]}
```
讀者判 exclude 而你認為該收時：`proposed_verdict = "include"`，並在 `split_note` 簡述應有的 loop（裁判會寫完整的列）。

## 3. 最後回覆
每篇一行：`<id> | verdict ok/CHANGE | errors <k> | debatable <m> | E <ok>/<checked> | qa <n>`。
