# 重判說明（重判者 RE-JUDGE；第八批決定後）

本檔自足。路徑代號：

```
REPO    = <WORKSPACE>
RULES   = REPO/handoff/round24_tools/RULEPACK_V6.md        （規則包，唯一的標註標準；已含使用者 2026-11-30 第八批決定）
CHANGES = REPO/handoff/round26_rejudge/CHANGES_8TH_BATCH.md （第八批決定的逐條摘要，只用來找可能受影響的欄位）
R24     = REPO/handoff/checks/r24_read
WORK    = R24/rejudge_2026-12
```

## 0. 開始前（每個代理一次）
1. 執行 `python -X utf8 REPO/handoff/round24_tools/build_rulepack.py --check`，必須是 `OK`；不是就停下回報。
2. 完整讀 RULES、`REPO/handoff/round24_tools/briefs/READ_V6.md`（欄位格式與寫法）、`REPO/handoff/round24_tools/briefs/JUDGE_V6.md`（裁決寫法）與 CHANGES。

## 1. 背景
第 24 輪每篇論文已有最終檔 `R24/final/<id>.json`（讀者 → 核對者 → 裁判）。核對者與裁判當時提出的規則疑義，使用者已在 2026-11-30 裁定並改寫了規則（第八批決定）。你的工作是依**現行 RULES** 重新判定指定的論文，產出對最終檔的修改。

## 2. 每篇論文的步驟
1. 讀 `WORK/plan/<id>.json`：
   - `issues`：這篇牽涉的議題。`kind = decided` 的附使用者裁定（`user_decision`，相關的 Q 題在 `related_Q`）；`kind = provisional_kept` 是使用者決定不另裁定的單篇議題：若現行 RULES 已涵蓋就依 RULES，否則保留裁判當時的暫判，並在該列 `notes` 註明「O／C 議題維持暫判」。
   - `questions`：這篇當時提出的規則疑義（row_id、field、why_unclear、裁判暫判 `provisional`）。
   - `extra_reasons`：篩檢時標出的可能受影響原因（若有）。
   - `supplementary_decisions`：定稿前的補充決定（記憶列 U1、venue／year／title、版號）。與 RULES 不一致時以 RULES 為準。
2. 讀現行最終檔 `R24/final/<id>.json`，以及當時的 `R24/verify/<id>.json`、`R24/judge/<id>.json`（只作背景）。
3. 讀全文（plan 的 `fulltext`）中相關的方法、實驗與附錄段落。判定所需的原文都要自己讀到，不憑先前檔案的摘述。
4. **逐項重判**：
   - (a) `questions` 的每一則：依使用者裁定與現行 RULES 給出最終值。
   - (b) 再對照 CHANGES，檢查**這篇的每一列、每一欄**是否因第八批決定而需要改：例如拆列與合併（T03–T06、T08–T10、T12、T14–T16、T27、T28、T43、Q01）、收錄判定（T01、T13、T21、S03、S04、S07、T29、T35、Q06、Q07）、讀數類別（T07、T11、T17、T18、T22、T23、T31–T38、S08–S16、Q02–Q05、Q12）、寫入面與閉合度（T02、T19、T20、T24–T26、T39–T42、S17–S27、Q15–Q17）、V1（T44、T45、S29）、書目（T30、S30、Q09）。
   - 一個欄位改了，連帶欄位也要一起改（JUDGE_V6 §1 第 3 點），並改寫對應的 `detail.<欄位>`。
   - 拆列或合併改變、或收錄判定改變時，在 `new_rows` 寫出**完整的**全部 loop 物件（鍵與寫法同 READ_V6 §3），它會整個取代現行的列。列 id 依 READ_V6 規則：第一列 `x<id>`，其後 `-s2`、`-s3`…。
5. 只寫原文支持的事實。`evidence` 必須是全文中逐字的英文片段（8–20 words）。不確定的欄依 RULES「資訊不足時的預設」取值並列入 `uncertain`。
6. 寫完執行 `python -X utf8 REPO/handoff/round26_rejudge/rj_apply.py --paper <id> --dry-run`，修到 0 errors；WARN 逐條處理，確定不是問題的在該列 `notes` 說明。

## 3. 輸出：`WORK/rj/<arXiv id>.json`
```
{"paper": "<id>", "verdict": "keep" | "include" | "exclude", "exclusion_category": null | "...", "reason": "...",
 "new_rows": null | [<完整 loop 物件>],
 "decisions": [{"row_id": "...", "field": "<欄位或 detail.<欄位>>", "decision": "keep" | "change", "final": <值>,
                "evidence": "<節／表＋原文逐字引文 ≤ 20 words>", "reason": "<依據的 RULES 條文與第八批決定編號>"}],
 "issues_checked": [{"tag": "T10", "outcome": "changed" | "unchanged" | "provisional_kept", "note": "<一句話>"}],
 "notes": "<繁體中文，其他說明>"}
```
- `verdict = "keep"`：維持現行收錄判定，只用 `decisions` 改欄位；`new_rows` 不為 null 時 `decisions` 只記理由。
- 每個 plan 的 issue 都要在 `issues_checked` 出現一次；每則 question 至少有一筆對應的 decision（keep 也要寫）。
- 不改任何其他檔案（final、rows、verify、judge、規則、程式都不動）。全文快取只能新增檔案。
- arXiv 請求只透過 `python -X utf8 REPO/handoff/round24_tools/fetch_arxiv_serial.py <HTTPS URL>`（共用 3 秒間隔）。不登入、不輸入帳號密碼、不繞過任何人機驗證或 bot 防護；遇到就改用允許的一手來源或標為無法取得。使用者 email 不寫入輸出。
- 自由文字欄依 READ_V6 的語言規定；`reason`、`detail`、`notes` 用繁體中文，術語用英文。

## 4. 最後回覆
每篇一行：`<id> | changes <k> | new_rows <yes/no> | verdict <...> | dry-run errors <n>`。
