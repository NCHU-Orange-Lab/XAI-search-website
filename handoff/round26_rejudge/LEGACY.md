# 舊輪次列重判說明（LEGACY：重判者、核對者、仲裁者共用）

路徑代號同 `REJUDGE.md`，另加 `LG = WORK/legacy`。這些論文是第 24 輪之前標註、已合併進 `REPO/xai/data/loops_v6.json` 的列，不在第 24 輪 final 裡。篩檢（`SCREEN.md`）依列內容標出它們可能受第八批決定影響。`loops_v6.json` 只能讀，不可修改；重判結果只寫進 LG 下的暫存檔，正式合併時才取代舊列。

## 0. 開始前（每個代理一次）
`python -X utf8 REPO/handoff/round24_tools/build_rulepack.py --check` 必須是 `OK`；完整讀 RULES、CHANGES、`REPO/handoff/checks/r23_code/CODE_V6.md` 的〈每一列要填的欄位〉與〈輸出〉（**不要讀 CODE_V6 的 H 節**），以及 `REPO/handoff/round24_tools/briefs/READ_V6.md`（欄位語意與證據規則）。

## 1. 輸入
- `LG/base/<key>.json`：這篇論文目前全部的列（舊格式：detail 寫成扁平的 `<欄位>_detail` 鍵，例如 `M2_detail`；沒有 `evidence` 鍵；`derived` 是程式推導的欄位）。
- `LG/plan/<key>.json`：篩檢標出的原因（`screen_reasons`，每條有決定編號、欄位與觸發內容）、`flagged_row_ids`、全文候選檔 `fulltext_candidates`（全文快取中的檔案）。沒有候選檔時，依 `READ_V6.md` §2 第 1 步取得全文（arXiv 只透過 `fetch_arxiv_serial.py`；ACL Anthology、官方論文集可直接讀；OpenReview 遇到人機驗證就停止，改用其他一手來源或標為無法取得，不繞過）。

## 2. 重判者：輸出 `LG/rj/<key>.json`
1. 讀全文相關段落，依現行 RULES 重新判定這篇的**所有列**：先處理篩檢原因，再對照 CHANGES 檢查其他欄位。篩檢原因只是線索，不成立就不改。
2. 寫出**完整的**新列集合（舊格式、同樣的鍵；刪掉 `derived`，合併時會重算）：
```
{"paper_key": "<key>", "rows": [<每一列完整物件>], "removed_row_ids": ["<被合併或刪除的舊列 id>"],
 "changes": [{"row_id": "...", "field": "...", "old": <舊值>, "new": <新值>,
              "evidence": "<節／表＋原文逐字引文 8–20 words>", "reason": "<RULES 條文與第八批決定編號>"}],
 "issues_checked": [{"tag": "T28", "outcome": "changed" | "unchanged", "note": "<一句話>"}],
 "notes": "<繁體中文>"}
```
   - 沒改的欄位照抄舊值。改了的欄位，連帶欄位與對應的 `<欄位>_detail` 一起改，並在 `changes` 各記一筆。
   - 拆列時新列 id 沿用該篇既有寫法加 `-s2`、`-s3`…（不可和既有 id 重複）；合併或刪除的舊列 id 列入 `removed_row_ids`。
   - 每一列的 `codebook_version` 維持 `v6.0-draft5`。`notes` 補一句「2026-12 第八批決定重判：<改了什麼或未改的理由>」。
3. 執行 `python -X utf8 REPO/handoff/round26_rejudge/legacy_check.py --paper <key>`，修到沒有 ERROR；warn 逐條處理，確定不是問題的在該列 `notes` 說明。

## 3. 核對者：輸出 `LG/rv/<key>.json`
你是獨立核對者，預設重判可能有錯。自己讀全文，檢查 `LG/rj/<key>.json`：值是否正確、是否漏改（含篩檢未提到但受第八批決定影響的欄位）、連帶欄位與 `_detail` 是否同步、`changes` 的引文是否為全文逐字片段、`legacy_check.py` 是否 0 ERROR。輸出格式同 `REVERIFY.md` §2（`row_id`、`field`、`rj_value`、`proposed`、`severity`、`kind`、`evidence`、`reason`）。

## 4. 仲裁者：輸出 `LG/arb/<key>.json`
rv 有 `severity = error` 時才執行。對 rv 的每一項讀原文定案，寫出**完整的**仲裁後檔案（格式同 §2，另加頂層 `"arbitration": [{"row_id", "field", "adopted": "rj" | "rv" | "own", "final", "reason"}]`），再跑 `legacy_check.py --paper <key>`（有 arb 時自動採用 arb）到 0 ERROR。

## 5. 共同限制
只寫自己角色的輸出檔；不改 `loops_v6.json`、final、規則或程式；全文快取只能新增。所有 Python 指令加 `-X utf8`，不要 `import merge_v6`。不登入、不輸入帳號密碼、不繞過人機驗證或 bot 防護；arXiv 請求間隔至少 3 秒。使用者 email 不寫入輸出。`reason`、`notes`、`*_detail` 用繁體中文，術語用英文。

## 6. 最後回覆
每篇一行：`<key> | changes <k> | rows <n> | removed <m> | check errors <e>`（核對者：`agree`、`errors`、`minor`）。
