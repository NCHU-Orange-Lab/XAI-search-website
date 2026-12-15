# 第二十四輪閱讀與標註說明（直接依第六版）

REPO = <OLD_WORKSPACE>

## 先讀（一次）
1. `REPO/handoff/checks/r23_code/CODE_V6.md`（第六版逐列標註說明，v6.0-draft5，含最上面的 draft5 補述 A–H 節）與設計檔 `REPO/handoff/design_v6_2026-11-23.md` §1–§8、`REPO/xai/v6/codebook.py`。代碼欄的定義、判定步驟與允許值全部照它們；CODE_V6 與設計檔衝突時以設計檔為準。
2. 第二十輪的閱讀說明 `REPO/handoff/round20_tools/briefs/READ.md` §1 與 §2 中 **E、P1–P3、grade、name、title、N、拆列** 的寫法（這些自由文字欄維持英文，和既有資料一致）；該檔其他關於 36 欄與 route 的規則已停用，不要照做。

## 每篇論文
1. 讀全文：先找 `REPO/handoff/fulltext_cache/papers/<arXiv id>.txt`；沒有就抓 `https://arxiv.org/html/<id>`（arXiv 請求間隔約 3 秒），把 HTML 與轉出的文字存進同一個資料夾（`<id>.html`、`<id>.txt`，用 `python -I REPO/handoff/round20_tools/h2t.py <html> <txt>` 轉換），不刪不改既有檔案。沒有 HTML 時下載 PDF 用 `pdftotext` 轉。不能繞過 OpenReview 的人機驗證、ACM／AAAI／Wayback 的 bot 防護。
2. 依設計檔 §1 六條收錄條件與「不收的判定」判 include／exclude。exclude 類別：pure diagnosis · detection only · attack / safety removal · learned intervention, no interpretability readout · readout not interpretability · efficiency threshold (B06) · no improvement experiment · withdrawn by authors · out of year range · other。整篇不收時 verdict = exclude、rows 為空；同篇部分 loop 不收時 verdict = include，該 loop 照常輸出，`exclude` 填對應條件（criterion-1 … criterion-6）並寫 `exclude_detail`。B06 由程式依 G1、R1、V1 推出，不要為了避開 B06 改這三欄。撤稿後以新編號重投的論文：舊編號記 withdrawn by authors（理由寫「作者撤稿，改投 <新編號>」），新編號另行判定。
3. include 時逐 loop 填代碼欄（照 CODE_V6.md 的欄位表與補述），並寫：
   - 書目：`id`（`x<arXiv id>`，同篇其他 loop 加 `-2`、`-3`）、`name`、`title`（正式發表版的標題；只有 arXiv 時用 arXiv 最新版）、`link`（`https://arxiv.org/abs/<id>`）、`year`（首次公開年份）、`venue`（arXiv comment、journal_ref 或論文自述的錄取處；依設計檔 §9 書目寫法，例如 `ACL 2026`、`Findings of ACL 2026`、`ICLR 2026 Workshop (名稱)`；沒有就 `arXiv`）、`pub_year`（正式發表年份，沒有就 null）、`grade`（A／B／C 依 READ.md）。
   - `E`、`P1`、`P2`、`P3`（英文；E 的每個數字附 Table、Figure 或節次）。
   - `detail`：各代碼欄的說明（繁體中文，技術詞用英文），至少寫 M2、R1、pi1、pi3、U2、U4 的依據。
   - `evidence`、`uncertain`、`notes`（同 CODE_V6.md）；`exclude`（每列都填，收錄的列為 none）、`N_parent`（設計檔 §1、§6 的記法）、`codebook_version`（codebook.VERSION）。
   - 有建構階段的重讀而使 π3 = L2 時，`boundary` 依 CODE_V6 寫「建構階段的重讀：<種類>」標記；資訊不足而取最低閉合度時，`boundary` 記「assumed：<事實>」並把欄位列入 `uncertain`。
4. 寫 `REPO/handoff/checks/r24_read/rows/<arXiv id>.json`：
```
{"paper": "<arXiv id>", "verdict": "include" | "exclude", "exclusion_category": null | "...", "reason": "<≤ 40 字，附節次>",
 "rows": [ <每個 loop 一個物件；exclude 時為空> ]}
```
5. 用 `python -X utf8 REPO/xai/v6/check_batch.py <你的檔案>` 自我檢查（它讀 `rows`），修到沒有 ERROR 為止。

## 最後回覆（簡短）
每篇一行：`<id> include <k> | <mech> <π3> | <name>` 或 `<id> exclude | <類別> | <≤ 12 字>`。
