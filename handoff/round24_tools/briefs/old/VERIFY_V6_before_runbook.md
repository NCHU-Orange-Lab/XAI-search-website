# 第二十四輪獨立核對說明（找錯）

REPO = <OLD_WORKSPACE>

另一位讀者已把每篇論文寫成 `REPO/handoff/checks/r24_read/rows/<arXiv id>.json`。你的工作是自己重讀原文，**試著找出錯誤**；只在原文與標準都明確支持時才提出修改。

標準：`REPO/handoff/checks/r23_code/CODE_V6.md`（v6.0-draft5，含 draft5 補述 A–H 節）、設計檔 `REPO/handoff/design_v6_2026-11-23.md` §1–§8（衝突時以設計檔為準）、`REPO/xai/v6/codebook.py`。全文在 `REPO/handoff/fulltext_cache/papers/<id>.txt`。

每篇檢查：
1. 收錄判定：六條收錄條件是否套用正確；被排除的是否其實該收，反之亦然。
2. 拆列：同一方法的設定該合併、或讀數類別不同該拆。
3. 每個 loop 的代碼欄：U1、M2、M3、R1／R1b、R2、R5、pi1、pi2、pi3＋period（STEP 0–3、單一讀取判準、§4.3 子規則）、U2、U4、U5、G1、modality、behavior、V1、edit_read、gen_operator、remove_target、localize_only、realization、static_equivalent、exclude、N_parent、boundary 的標記（assumed、建構階段的重讀），以及推導出的機制與 B06（`python -X utf8 REPO/xai/v6/check_batch.py <讀者檔>` 會印出）。
4. E：抽查最多 6 個數字，確認數值、意義與 Table／Figure 編號。

寫 `REPO/handoff/checks/r24_read/verify/<arXiv id>.json`：
```
{"paper": "<id>", "verdict_ok": true|false, "proposed_verdict": null | "include" | "exclude", "verdict_evidence": "...",
 "split_ok": true|false, "split_note": "...",
 "row_checks": [{"row_id": "...", "field": "...", "current": "...", "proposed": "...", "severity": "error" | "debatable",
                 "evidence": "<引文 ≤ 25 words + 節／表／式>"}],
 "e_checked": <n>, "e_ok": <n>, "e_problems": ["..."]}
```
`error` 只用於現值和原文或標準矛盾。不要修改讀者檔或任何 repo 檔案。最後每篇回一行：`<id> | verdict ok/CHANGE | errors <k> | debatable <m> | E <ok>/<checked>`。
