# 依 R 系列裁定修正（修正者 FIX；使用者 2026-12-01 表單裁定 R01–R89）

路徑代號同 `REJUDGE.md`，另加 `LG = WORK/legacy`。重判時代理遇到條文沒寫清楚的地方，先依字面暫記並列入 uncertain；使用者已在 2026-12-01 逐題裁定（`R01`–`R89`，題目與選項全文見 `REPO/handoff/checks/r24_read/REJUDGE_ESCALATIONS_2026-12-01.json`，裁定紀錄見 `REPO/handoff/checks/r24_read/RULE_DECISIONS_R24.md` 的〈R01–R89〉節）。你的工作是依裁定修正受影響的論文。這些裁定尚未寫進 RULES；**裁定與 RULES 字面不同時，以使用者裁定為準**，其餘照 RULES。

## 0. 開始前
`python -X utf8 REPO/handoff/round24_tools/build_rulepack.py --check` 必須是 `OK`；讀 RULES、CHANGES、`READ_V6.md`、`JUDGE_V6.md`、`REJUDGE.md`（第 24 輪論文）或 `LEGACY.md`（舊輪次論文）。

## 1. 每篇論文
1. 讀 `WORK/fix_plan/<id>.json`：`kind`（r24 或 legacy）、`decisions`（這篇牽涉的裁定：題目、使用者選的選項 `label`／`text`、`impact`、重判時的暫記 `current_handling`）、`consistency_task`（若有：與另一篇判法不一致，須依 RULES 定案並與該篇一致；先讀該篇目前的檔案）、`fact_items`。
2. 讀目前的重判結果：r24 → `WORK/arb/<id>.json`（有的話）否則 `WORK/rj/<id>.json`；legacy → `LG/arb/<key>.json` 否則 `LG/rj/<key>.json`。
3. 讀全文相關段落，依使用者選的選項修正受影響的列與欄位（含連帶欄位與 detail），把已由裁定解決的欄位移出 `uncertain`，並在該列 `notes` 補一句「2026-12-01 使用者裁定 Rxx（選項 X）：<改了什麼>」。選項的 `impact` 是估計，實際值依原文與裁定判定。
4. 寫出**完整的**修正後檔案（不是差異）：
   - r24 → `WORK/fix/<id>.json`，格式同 `REJUDGE.md` §3（以目前重判檔為底整份改寫；`decisions` 要包含原重判檔仍有效的全部決定，加上本次修改），另加頂層 `"r_decisions_applied": [{"qid": "R13", "label": "A", "changes": "<一句話>"}]`。寫完跑 `python -X utf8 REPO/handoff/round26_rejudge/rj_apply.py --paper <id> --dry-run`（有 fix 檔時自動採用）到 0 errors。
   - legacy → `LG/fix/<key>.json`，格式同 `LEGACY.md` §2（完整 rows），另加 `r_decisions_applied`。寫完跑 `python -X utf8 REPO/handoff/round26_rejudge/legacy_check.py --paper <key>` 到 0 ERROR。
5. 不改任何其他檔案（rj、rv、arb、final、loops_v6.json、規則、程式都不動）；全文快取只能新增。所有 Python 指令加 -X utf8；不要 import merge_v6；arXiv 請求只透過 `fetch_arxiv_serial.py`；不登入、不繞過人機驗證。`reason`、`notes`、`detail` 用繁體中文，術語用英文。

## 2. 核對者（FIX-VERIFY）
獨立檢查 `fix` 檔：是否完整、忠實地套用每個 R 裁定（不多不漏）、連帶欄位與 detail 是否同步、`consistency_task` 是否與對方論文一致、引文是否逐字、檢查程式是否 0 錯誤，以及原重判檔中仍有效的修改是否被保留（沒有被這次改寫意外丟掉）。輸出 r24 → `WORK/fixv/<id>.json`；legacy → `LG/fixv/<key>.json`，格式同 `REVERIFY.md` §2。

## 3. 仲裁者（FIX-ARB）
核對有 `severity = error` 時：讀原文與裁定定案，**覆寫**同一個 `fix` 檔為完整的定案版本，另加頂層 `"fix_arbitration": [{"row_id", "field", "adopted": "fix" | "fixv" | "own", "final", "reason"}]`，再跑檢查程式到 0 錯誤。
