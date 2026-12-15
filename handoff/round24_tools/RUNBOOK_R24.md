# 第二十四輪執行手冊：新論文的閱讀、標註、核對與併入

這份手冊讓任何 AI 代理（或一組代理）在沒有其他背景的情況下，做出和本專案既有資料同樣嚴謹的結果。照順序做；每一步都有可檢查的產出與通過條件。

## 0. 目的與完成的定義
- 目的：把第二十四輪初篩留下的論文（2024–2026 年 arXiv 檢索，`handoff/checks/r24_search/screen_kept.json`）逐篇讀全文，判定是否收錄，收錄者依分類標準第六版（目前 v6.0-draft5）寫成 loop 列，經獨立核對與裁判後併入 `xai/data/loops_v6.json` 與排除清單。
- 完成 = 下列全部成立：
  1. 每篇候選都有 `final/<id>.json`（收錄或排除，附理由）。
  2. `qa_r24.py --all --stage final` 回報 0 個 ERROR。
  3. 抽樣稽核（§4.8）達到門檻。
  4. `merge_v6.py --extra-in` 試跑報告沒有新的 problems 類型、id 衝突或版本不符，並已正式合併。
  5. 執行紀錄（§4.10）寫好。

## 1. 需要的能力
- 讀寫本機檔案；執行 Python 3（需要 `pypdf`；`python -X utf8 ...`）與 shell 指令。
- 連上 `arxiv.org`（抓 HTML／PDF；請求間隔至少 3 秒）。
- 能開「新的、獨立的」代理（新的 context）。讀者、核對者、裁判、稽核者必須是**不同的代理實例**，彼此只透過檔案溝通（§3）。
- 網頁版聊天模型（不能執行程式、不能上網）只負責判讀。代存的代理（能執行程式、能上網）負責：(1) 補齊 `READ_V6.md §3` 規定的所有鍵（含 `read_fulltext`）；鍵缺的值無法從對話取得時退回網頁模型補答，不可自行判定代碼欄；(2) 依 `READ_V6.md §3` 查核 `venue`／`venue_detail`／`pub_year`；(3) 執行 `check_batch.py` 與 `qa_r24.py --stage rows` 直到沒有 ERROR，再交給核對者。

## 2. 檔案與目錄
```
REPO = <WORKSPACE>
REPO/handoff/round24_tools/
  RUNBOOK_R24.md            本手冊
  RULEPACK_V6.md            標註規則包（build_rulepack.py 由設計檔、CODE_V6、codebook.py 原文節選產生；附雜湊）
  build_rulepack.py         產生／檢查規則包（--check 不是 OK 就停）
  briefs/READ_V6.md         讀者說明        briefs/VERIFY_V6.md   核對者說明
  briefs/JUDGE_V6.md        裁判說明        briefs/AUDIT_V6.md    稽核者說明
  briefs/examples_v6.json   範例（格式與詳細度參考）
  prep_read_r24.py          產生批次        qa_r24.py             品質關卡
  apply_judge_r24.py        套用裁決 → final/          r24_to_merge.py   轉成合併輸入
  workflow_r24.js           Claude Code Workflow 版的整條流程（§6）
REPO/handoff/fulltext_cache/papers/<id>.txt   全文快取（只新增，不刪改；必要時另存 <id>.pdf.txt）
OUT_ROOT（正式）= REPO/handoff/checks/r24_read/
  batches/rNNN.json, batches/index.json   批次（每批 4 篇 likely 或 6 篇 maybe）
  rows/<id>.json      讀者輸出（含主會話預先判定的撤稿版本，pre_decided）
  verify/<id>.json    核對輸出         judge/<id>.json   裁判輸出
  final/<id>.json     套用裁決後的結果  merge_in/         合併輸入
  qa_report_*.json    品質關卡報告      audit/            稽核輸出      RUNLOG.md   執行紀錄
```
試做（§4.2）用另一個 OUT_ROOT：`REPO/handoff/checks/r24_pilot/<run>/`，結構相同。

## 3. 角色與獨立性
| 角色 | 說明檔 | 每個代理處理 | 不能看的東西 |
|---|---|---|---|
| 讀者 READER | READ_V6.md | 一個批次 | 其他批次的輸出、verify、judge、audit |
| 核對者 VERIFIER | VERIFY_V6.md | 一個批次（讀者完成後） | 其他核對者、judge、audit；不與讀者溝通 |
| 裁判 JUDGE | JUDGE_V6.md | 一個批次中核對者提出修改或上報的論文 | audit |
| 稽核者 AUDITOR | AUDIT_V6.md | 一組論文 | 稽核時先獨立判定，再看待評結果 |

- 同一篇論文的讀者、核對者、裁判必須是三個不同的代理實例。
- 所有人都只以 RULEPACK_V6.md 為標註標準；遇到規則本身不清楚時，照規則包中「資訊不足時的預設」做並把欄位列入 `uncertain`，**不要自創規則**；核對者應寫進結構化 `rule_questions`、裁判轉錄進裁判檔，由主持者彙整後問使用者（§5）。
- 讀到有實驗支持的讀數、決定與介入，而構成 loop 的某個區塊缺少適用值時，依設計檔 §1「loop 各區塊可新增類別」記錄。核對原文與具體結果後，填上可能的新類別值與鄰近類別的分界。有疑義的案例可集中送 Gemini Neon 作第二意見；現行裁定流程適用於未決的規則疑義。
- 所有輸出都是檔案；代理的最後回覆只是摘要，不是資料。

## 4. 步驟

### 4.0 前置檢查（主持者）
1. `python -X utf8 REPO/handoff/round24_tools/build_rulepack.py --check` → `OK`（不是就先 `build_rulepack.py` 重產，並確認設計檔的變更已經使用者同意）。
2. `cd REPO/xai && python -X utf8 -c "import sys; sys.path.insert(0,'v6'); import codebook; print(codebook.VERSION)"` → 記下版本（目前 `v6.0-draft5`）。若和規則包標頭不同，停下。
3. 去重：候選在初篩前已和既有資料去重；之後若 `xai/data/loops_v6.json` 或排除清單有變動，不必重產批次，`qa_r24.py` 的 E6 會擋下已收錄或已排除的論文（遇到時記入 RUNLOG，該篇不併入）。

### 4.1 產生批次（主持者）
`python -X utf8 REPO/handoff/round24_tools/prep_read_r24.py` → `OUT_ROOT/batches/`。已在 `rows/` 有檔案的論文（例如主會話預先判定的撤稿版本）會跳過。

### 4.2 試做關卡（正式執行前必做；手冊或規則包有實質修改後也要重做）
1. 從 `batches/index.json` 選 3 批（2 批 likely、1 批 maybe；若重驗已有試做以外的新批可選 2–3 批），複製到試做 OUT_ROOT 的 `batches/`（並寫一份只含這些批的 `index.json`）。
2. 用 §4.3–§4.7 的流程跑完這些批次。
3. 一個稽核者代理依 AUDIT_V6.md 稽核這些批次的 `final/`。
4. 通過條件：收錄判定正確率 ≥ 95%；每個收錄 loop 的推導機制、R1、π3（L0／L1／L2 任何不同都算；另報其中「是否 L2」不同的數目）錯誤合計 ≤ 1 處／每 4 個 loop；`cause = instruction` 的錯誤為 0（有就改說明檔後重做試做）；`cause = rule` 的問題另列並彙整後問使用者，待使用者決定後依新條文重算；`ambiguous` 不計為錯，另列數量。
5. 通過後，從稽核全對的論文中挑 2–3 篇（含一篇排除、一篇多 loop 或閉環），把 `final/<id>.json`（去除 `judge_applied` 並確認符合 `READ_V6 §3`）合成 `briefs/examples_v6.json`（list）。

### 4.3 讀者
每個批次開一個新代理，交給它 §7 的讀者提示。產出 `rows/<id>.json`。讀者自己跑 `check_batch.py` 到沒有 ERROR。
主持者在讀者完成後跑 `qa_r24.py --root OUT_ROOT --paper <id>`；有 E1／E2（格式）錯誤時把批次退回同一位讀者修正（只修格式，不能看 verify）。
讀者不能執行程式時（例如網頁版 Gemini），主持者或代存代理在收回 `rows/<id>.json` 後補齊缺漏鍵、依 `READ_V6 §3` 查核書目、代跑 `check_batch.py` 與 `qa_r24.py`，把 ERROR／WARN 逐條貼回同一位讀者修正或在 `notes` 說明；讀者的 `notes` 不可寫預期結果代替實跑結果。

### 4.4 核對者
每個批次在讀者完成後開一個**新**代理，交給它 §7 的核對者提示。產出 `verify/<id>.json`。

### 4.5 裁判
某批中任何一篇的 verify 有 `severity = error`、`escalate = true`、`proposed_verdict`、`verdict_debatable = true`、`split_ok = false` 或 `rule_questions` 不為空時，開一個新代理當裁判（§7 提示），只處理該批中需要裁定的論文。產出 `judge/<id>.json`。

### 4.6 套用裁決（主持者）
`python -X utf8 REPO/handoff/round24_tools/apply_judge_r24.py --root OUT_ROOT --all` → `final/`。印出 `NOT FINAL` 的論文：缺 verify 就回到 4.4，缺 judge 就回到 4.5。並蒐集 `verify/` 與 `judge/` 中所有的 `rule_questions` 寫進 `RUNLOG.md`，依 §5 問使用者。

### 4.7 品質關卡（主持者）
`python -X utf8 REPO/handoff/round24_tools/qa_r24.py --root OUT_ROOT --all --stage final` → `qa_report_final.json`。
- ERROR 必須是 0。處理方式：E4（引文不在全文）、E3（代碼無效）、E5（缺 detail／evidence）→ 交回該批裁判（新代理亦可）以 judge decisions 修正後重跑 4.6；E10 → 補 verify 或 judge。
- WARN：W7（E 的數字找不到）與 W8／W9（書目）由主持者抽查；確定是錯就以裁判修正。W3（一致性警告）彙整數量寫入執行紀錄。

### 4.8 抽樣稽核（主持者安排、稽核者執行）
1. 依論文 id 排序後，以固定種子隨機抽 5%（至少 40 篇；收錄與排除各半；likely 與 maybe 都要有）。
2. 每 5 篇開一個稽核者代理（AUDIT_V6.md），待評結果 = `final/`。輸出寫 `OUT_ROOT/audit/`。
3. 門檻：收錄判定正確率 ≥ 97%；收錄 loop 的推導機制、R1、π3（L0／L1／L2 與是否 L2 分別報告）各自正確率 ≥ 93%；任何單一代碼欄錯誤率 ≤ 10%；引文不實 0 件。`ambiguous` 不計為錯（另列數量）；`cause = rule` 另列，待使用者決定後重算。
4. 未達門檻：依錯誤原因處理——`executor` 錯誤集中在某些批次 → 重做那些批次的 4.4–4.7；`instruction` → 改說明檔、重做受影響的部分並重新抽樣；`rule` → 停下問使用者（§5）。

### 4.9 合併（主持者）
1. `python -X utf8 REPO/handoff/round24_tools/r24_to_merge.py --root OUT_ROOT` → `OUT_ROOT/merge_in/`（qa 有 ERROR 時會拒絕）。
2. 先試跑到暫存位置：`cd REPO/xai && python -X utf8 v6/merge_v6.py --outdir <目前正式資料使用的批次輸出資料夾> --extra-in OUT_ROOT/merge_in --dest <暫存>/loops_v6.json --allow-missing`；檢查 `<暫存>/merge_report.json`：新列的 problems、moved_to_excluded（B06 與 exclude ≠ none）、codebook_version_not_current。
3. 沒問題再不加 `--dest` 正式執行，然後依專案的頁面流程重建網頁（不在本手冊範圍）。

### 4.10 執行紀錄（主持者）
寫 `OUT_ROOT/RUNLOG.md`：日期、codebook 版本與規則包雜湊、批次數、各角色代理數與使用的模型、收錄／排除數（依類別）、裁判改動數（依欄位）、qa 報告摘要、抽樣稽核結果、所有退回重做的批次與原因、彙整所有 `rule_questions` 及待使用者決定的問題。

## 5. 停止並詢問使用者的情況
- 規則包過期，或發現設計檔需要改。
- 稽核、核對或裁判發現 `rule_questions` 不為空或 `cause = rule` 的問題（規則本身有歧義或矛盾）：把問題、選項與受影響的論文寫進 RUNLOG，交使用者決定；決定後由主持者改設計檔、重產規則包，受影響的論文重做。
- 需要登入、付費或通過人機驗證才能取得全文（OpenReview、ACM、AAAI、DBLP 等）：不要繞過，記為無法取得全文。
- 讀者發現候選清單本身的問題（例如同一篇有兩個 arXiv 編號、撤稿後改投新編號）：照 READ_V6.md 處理並記入 RUNLOG。

## 6. 自動化：Claude Code Workflow
`workflow_r24.js` 實作 §4.3–§4.5（每批：讀者 → 核對者 → 需要時裁判；各為獨立代理），參數：
`{"root": "<OUT_ROOT>", "batches": ["r000", ...], "model": null | "<模型>"}`。
在 Claude Code 中以 `Workflow({scriptPath: "<WORKSPACE>/handoff/round24_tools/workflow_r24.js", args: {...}})` 執行；之後主持者照 §4.6–§4.10 執行程式與稽核。其他代理框架（含 Antigravity `run_workflow` / `invoke_subagent`）照 §7 的提示，一個角色一個新代理，依同樣順序執行。

## 7. 交給代理的提示（逐字使用；把 <…> 換成實際值）
**讀者**
```
你是第二十四輪的讀者（READER）。只依下列文件工作，不需要其他背景：
<WORKSPACE>/handoff/round24_tools/briefs/READ_V6.md（先完整讀，照它做）。
OUT_ROOT = <OUT_ROOT>
你的批次檔：<OUT_ROOT>/batches/<rNNN>.json（papers 列出要讀的論文與全文路徑）。
每篇寫 <OUT_ROOT>/rows/<arXiv id>.json，最後照 READ_V6.md §4 回覆。
```
**核對者**
```
你是第二十四輪的獨立核對者（VERIFIER）。只依下列文件工作：
<WORKSPACE>/handoff/round24_tools/briefs/VERIFY_V6.md（先完整讀，照它做）。
OUT_ROOT = <OUT_ROOT>
你的批次檔：<OUT_ROOT>/batches/<rNNN>.json；讀者輸出在 <OUT_ROOT>/rows/。
每篇寫 <OUT_ROOT>/verify/<arXiv id>.json，最後照 VERIFY_V6.md §3 回覆。
```
**裁判**
```
你是第二十四輪的裁判（JUDGE）。只依下列文件工作：
<WORKSPACE>/handoff/round24_tools/briefs/JUDGE_V6.md（先完整讀，照它做）。
OUT_ROOT = <OUT_ROOT>
需要裁定的論文：<arXiv id 清單>（讀者檔 <OUT_ROOT>/rows/、核對檔 <OUT_ROOT>/verify/）。
每篇寫 <OUT_ROOT>/judge/<arXiv id>.json，最後照 JUDGE_V6.md §3 回覆。
```
**稽核者**
```
你是第二十四輪的稽核者（AUDITOR）。只依下列文件工作：
<WORKSPACE>/handoff/round24_tools/briefs/AUDIT_V6.md（先完整讀，照它做）。
要稽核的論文：<arXiv id 清單>。待評結果：<執行者名稱> = <OUT_ROOT>/final/<id>.json（可列多份）。
把結果寫到 <輸出檔路徑>，並以 AUDIT_V6.md §2 的結構回傳。
```

## 8. 常見錯誤（試做後補充）
依試做稽核 `handoff/checks/r24_pilot/audit/SUMMARY.md` 彙整常見錯誤如下，執行與核對時應優先檢查：
1. **未查官方發表清單即記 `arXiv`**：`arXiv comment`／`journal_ref` 為空但已於 COLING／ICLR／NeurIPS Workshop 等發表的論文，未依 §9 以標題查官方論文集、ACL Anthology 或 Crossref，導致 `venue` 與 `pub_year` 漏記。
2. **拆列 `id` 誤用 `-2/-3`**：新拆列第二列起須依 `READ_V6 §3` 寫 `-s2`、`-s3`（附 `N_parent`），誤寫 `-2/-3` 會繞過 `derive.py` 的拆列嚴格檢查。
3. **同流程多元件誤合併或拆到 `use case`**：同流程但讀數／觸發獨立的元件（拆列條件 `(iii)`）漏拆為 `parallel`；反之把沒有基線或改進指標的 `case study / use case` 誤拆成獨立 loop。
4. **只看 `screen_note` 漏查方法其他元件**：`maybe` 論文未先逐一列出方法節與消融表所有由讀數決定寫入的元件，僅檢查題名／`screen_note` 提及之元件即誤判全篇 `exclude`。
5. **誤用 D6 取最低閉合度**：可訓練範圍已明寫（例如僅訓練輸出層），卻仍套用「可訓練範圍不明」把對被訓練參數求的梯度或每步重算遮罩誤記 `L1`。
6. **在未依單位變動的算子上誤判 `L1` 或將 prompt 量化記 `L2`**：post-hoc 僅依作業開始前模型或基準算子時未判 `L0`/`shared`；或把 `static KV` 中離開滑動視窗才延後量化的 prompt token 誤判 `L2 (token)`。
7. **`evidence` 引文過短或矛盾**：僅節錄 3–4 words 句首片段通過字串比對，或引文內容實質否定所標欄位值。
8. **核對者把明確違反預設標為 `debatable`**：見讀者未照 `RULES` 預設（如 `assumed`、最低閉合度、`fixed rule`）或明確拆列條件時未標 `error`／`escalate`，使錯誤直接流入 `final/`。
9. **正文缺乏實作細節時未先查論文附帶的公開程式碼即記 `assumed`**：遇正文與附錄未明寫 `U1`/`M2`/`π3`/`period`（如是否為逐層重算或歸零權重 vs 激活）但論文附有作者公開程式碼連結（如 GitHub）時，須先依 `RULES §1`「公開程式碼＞附錄＞正文概述」查閱對應函式，再決定是否退回 `assumed`。
