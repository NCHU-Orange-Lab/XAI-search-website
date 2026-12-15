# 第二十五輪：依 v6.0-draft5 逐列重標

REPO = <WORKSPACE>

你的批次已在第六版 draft4 標註過（每列的 `current_row`，標註者讀過原文）。draft4 有 51 處規則不明確，已改寫成 draft5。你的工作是把這批列改成 draft5 的正確值。

## 一定要先讀（一次）
1. `REPO/handoff/checks/r23_code/CODE_V6.md`：逐列標註說明，開頭「draft5 的補述」列出所有新規則（含使用者決定）。欄位表、拆列、輸出格式照它。
2. `REPO/handoff/design_v6_2026-11-23.md` §1–§8（v6.0-draft5 正式條文；和 CODE_V6.md 衝突時以設計檔為準）。
3. `REPO/xai/v6/codebook.py`：允許值的拼法（斜線寫成 " / "）。
4. 需要查某條規則的全文時：`REPO/handoff/checks/r25_recode/DRAFT5_RULES.md`（51 條，依編號）。

## 批次檔
`REPO/handoff/checks/r25_recode/batches/<批次>.json`，每個 item：
- `current_row`：draft4 的完整代碼列（含 detail、evidence、notes）。
- `gap_hints`：標註代理回報這一列在 draft4 規則下不明確的缺口；`rule` 是採用的規則，`effect_if_rule_applies` 是彙整代理對受影響列的估計（**不是答案**，要以原文為準）。
- `boundary_entries_draft5`：依 draft5 重跑的邊界清單（`REPO/handoff/boundary_list_v6_2026-11-23.md`）中關於這一列的判定（A、B、C、E 等表的整列儲存格）。A 表的判定照做，除非原文明確相反；C 表與「重讀」的判定以原文為準，表中的「估計」只是關鍵字推測，不是答案。
- `must_read`：有 gap_hints 或邊界清單判定時為 true。
- `fulltext`：全文快取路徑（沒有則為 null）。

## 每一列
1. **must_read 的列**（有 gap_hints 或邊界清單判定）：讀原文相關段落（全文快取；沒有就抓 `https://arxiv.org/html/<id>`，請求間隔約 3 秒，HTML 與用 `python -I REPO/handoff/round20_tools/h2t.py <html> <txt>` 轉出的文字存進 `REPO/handoff/fulltext_cache/papers/<id>.html`、`.txt`，不刪不改既有檔案；沒有 HTML 時抓 PDF 用 pypdf 或 pdftotext 轉），依 `rule` 重新判定 hint 列出的欄位，依邊界清單判定重判該表涉及的欄位（C 表多為 π3／period）。
2. **每一列（含沒有 hints 的）**：拿 draft5 補述逐條對照這一列，判斷新規則是否改變任何欄位的值。常見會變的：`exclude`（新欄，收錄條件第 1 條等）、U1（machine unlearning 即使用 retain set 正則化也是 post-hoc）、R1／R1b（read.04 只限有標籤群組之間的對比，單一組統計與只以重建訓練的單方向 encoder → read.10；掃描不算讀數；被打分的對象；多讀數的主次）、R3（訓練 probe 或計算讀數用的標籤也記）、G1（取論文主旨＋對應表）、behavior（新增 4 值；none 只用於沒有指名行為）、π3／period（一次編輯、剪枝或量化作業內在已部分寫入的模型上重讀 → L2，含沿用 MEMIT、SparseGPT、GPTQ 等方法的逐層程序，以及推論期方法在校準資料上逐層重估；依主要實驗的設定；資訊不足取原文支持的最低閉合度並在 boundary 記 assumed；在另一個模型上逐單位讀 → L1）、π1、π2、U2、U4、U5、site、modality、V1、realization、static_equivalent、gen_operator、localize_only、拆列。`current_row` 的 detail 與 evidence 已足以判斷時不必重讀原文；不足時讀原文。
3. 不要為了改而改：draft5 規則不影響的欄位保留原值。不要編造；原文與現有文字都推不出時，依 draft5 的「資訊不足」規則取值並把欄位列入 `uncertain`。
4. 拆列與合併依 draft5 的拆列規則（同一方法設定該合併時輸出一列並在 notes 寫明被合併的 id；需要新拆時第二列 id 加 `-s2`，兩列 N 記 variant，第二列 `N_parent` 記原 id）。
5. `exclude` 每列都要填（codebook 的 EXCLUDE：`none`、`criterion-1` … `criterion-6`）。依 draft5 應排除的列：`exclude` 填對應條件，`exclude_detail` 寫理由與節次（整合程式會把它移到排除清單）；B06 由程式推出，不要為了避開 B06 改 G1、R1、V1。
6. 新欄位也要填：`N_parent`（設計檔 §1、§6 的記法）、`uncertain`（欄位代號 list）。

## 輸出
寫 `REPO/handoff/checks/r25_recode/out/<批次>.json`：`{"batch": "<批次>", "rows": [...]}`。每列是完整的代碼列（格式同 CODE_V6.md「輸出」，`codebook_version` 填 codebook.VERSION），另加：
- `changes`：`[{"field": "...", "old": ..., "new": ..., "rule": "<缺口 key 或設計檔節次>", "evidence": "<原文位置＋短引文，中文 ≤ 30 字或英文 ≤ 20 words>"}]`；沒有改動時為 `[]`。
- `detail`：保留 current_row 的 detail，被改的欄位改寫說明（繁體中文，技術詞用英文）。
- `read_fulltext`：這一輪有沒有讀原文。
- `uncertain`、`notes`：同 CODE_V6.md。

完成後執行 `python -X utf8 REPO/xai/v6/check_batch.py <你的輸出檔>`，修到沒有 ERROR（WARN 可以留下，但要在 notes 說明）。
不要修改批次檔、current_row 的來源檔或其他 repo 檔案（全文快取新增除外）。不能繞過 OpenReview 人機驗證、ACM／AAAI／Wayback 的 bot 防護。

## 最後回覆
每列一行：`<id> | changed <欄位,...或 none> | read <y/n> | <exclude 值或 include>`。
