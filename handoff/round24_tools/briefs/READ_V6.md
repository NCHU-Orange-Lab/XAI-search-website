# 第二十四輪：閱讀與標註說明（讀者 READER）

本檔自足：照本檔與它指定的規則包做，不需要其他背景。總流程見 `RUNBOOK_R24.md`。

```
REPO     = <WORKSPACE>
RULES    = REPO/handoff/round24_tools/RULEPACK_V6.md      （規則包，唯一的標註標準）
CACHE    = REPO/handoff/fulltext_cache/papers              （全文快取）
OUT_ROOT = 任務指定的輸出根目錄（正式執行為 REPO/handoff/checks/r24_read；試做為 REPO/handoff/checks/r24_pilot/<run>）
```

## 0. 開始前（每個代理一次）
1. 完整讀 RULES。它是設計檔與標註說明的原文節選；所有代碼欄的定義、判定步驟、允許值都照它。值的拼法以 RULES 第三部分 codebook.py 為準（斜線寫成半形空白＋斜線＋半形空白，例如 `reward / preference signal`）。
2. 讀本檔的 §5 範例檔（若存在；格式與詳細程度的範例，不是判定的範本）。
3. 執行 `python -X utf8 REPO/handoff/round24_tools/build_rulepack.py --check`，輸出必須是 `OK`；不是 `OK` 就停下回報「規則包過期」，不要標註。

## 1. 鐵則
- **只寫原文支持的事實。** 不猜、不補。原文沒寫就寫 `not stated`（自由文字欄）或依 RULES 的「資訊不足時的預設」取值並把欄位列入 `uncertain`。
- **每個非預設的代碼判定都要能指回原文。** `evidence` 的引文必須是原文逐字片段（英文 8–20 words 放在雙引號內），且引文本身須包含支持該欄位的事實（數字、操作、條件或範圍），不可只截能通過字串比對的句首片段或與所標值矛盾的句子；並寫節次、表號或式號，品質關卡程式會逐字比對全文。
- **數字照抄。** E 的每個數字都要和原文一致，並附 Table／Figure／節次；不要自己換算（需要差值時寫出兩個原值）。
- **一篇一個檔案**，只寫到 `OUT_ROOT/rows/`。不修改批次檔、規則檔、其他人的輸出或任何 repo 檔案；全文快取只能新增檔案，不刪不改既有檔案。
- 不能繞過 OpenReview 的人機驗證、ACM／AAAI／Wayback／DBLP 的 bot 防護；不輸入任何帳號密碼。arXiv 請求之間至少間隔 3 秒。
- 自由文字欄（name、title、E、P1、P2、P3、notes 中的英文說明）用英文；`detail`、`reason`、`exclude_detail`、`boundary` 用繁體中文，技術詞用英文。

## 2. 每篇論文的步驟
1. **取得全文**：用批次檔的 `fulltext`（CACHE 中的 `<id>.txt`）。沒有或小於 5 KB 時：抓 `https://arxiv.org/html/<id>`，存成 `CACHE/<id>.html`，再用 `python -I REPO/handoff/round20_tools/h2t.py CACHE/<id>.html CACHE/<id>.txt` 轉成文字；沒有 HTML（頁面寫 No HTML 或轉出文字很小）時抓 `https://arxiv.org/pdf/<id>`，存成 `CACHE/<id>.pdf`，用 pypdf 或 `pdftotext` 轉成 `CACHE/<id>.txt`。若快取 `.txt` 中主結果表只有佔位（例如 `nicematrix-placeholder`）、表格為空或主要數字只在圖上，另抓 `https://arxiv.org/pdf/<id>` 存成 `CACHE/<id>.pdf` 並以 `pypdf` 抽出文字存成 `CACHE/<id>.pdf.txt`（只新增，不覆寫 `.txt`），於 E 與 `notes` 註明取自 PDF 及圖表的讀法（例如熱圖列與欄）。都抓不到就輸出 verdict = exclude、exclusion_category = `other`、reason 寫「無法取得全文」並在 notes 寫你試過的網址。
2. **讀**：正文全部讀完（含所有實驗節）；附錄在需要方法細節或要記錄的數字時讀。`venue` 依 §3 `venue` 列的查核順序判定。當正文與附錄仍缺少判定 `U1`、`M2`、`π3` 或 `period` 所需的實作細節（將要依 RULES §1「資訊不足時的預設」記 `uncertain`／`boundary = assumed` 前），若論文載明作者公開程式碼連結（如 GitHub）且環境可存取，應先依 RULES §1 來源優先序（與主結果設定相符的作者公開程式碼 ＞ 附錄 ＞ 正文方法概述）查閱對應的修改／迴圈函式（例如權重或激活編輯、是否逐層重算）再行判定，並於 `notes` 或 `boundary` 寫明查過的檔案／網址；仍無法確認或無法存取時再退回 `assumed`。
3. **收錄判定**：判定前先列出論文方法的所有元件（每個 loss／reward 項及其目標值或權重、每個資料或元件的選取、加權、門檻步驟、推論時的每個算子，涵蓋正文方法節與消融表 w/o X 中屬本文方法的元件），逐一判斷其決定是否來自模型（或另一模型）的內部讀數，並各自套用 RULES 第一部分 §1 的六條收錄條件與「不收的判定」。任一元件構成合格 loop，verdict 就是 include（`maybe` 論文不可只檢查 `screen_note` 提到的元件，且須嚴格套用收錄條件，初篩的 `screen_note` 只是題名摘要層級的猜測）。不收時 `exclusion_category` 取下列之一（右邊是對應的收錄條件）：
   `pure diagnosis`（第 2 條：只為驗證讀數而介入，沒有改進實驗）· `detection only`（第 2 條：只偵測、不改變產生內容）· `attack / safety removal`（第 3 條）· `learned intervention, no interpretability readout`（第 4 條）· `readout not interpretability`（第 1 條，含只用最後輸出分布）· `efficiency threshold (B06)`（B06）· `no improvement experiment`（第 2 條：沒有改進的實驗）· `withdrawn by authors`（第 6 條）· `out of year range`（第 5 條）· `other`（寫明理由）。
   - 整篇不收 → verdict = exclude、rows = []。
   - 同篇有收錄 loop、另有不收的元件時，verdict = include：(1) 論文當作自己方法的一種用途、在主結果表或正文主要比較中有數字但不符收錄條件的設定，輸出為 `exclude ≠ none` 的整列（`exclude` 填 `criterion-<n>`，`exclude_detail` 寫理由與節次，id 依 §3 編號）；由讀數決定的輸出改變（abstain、阻擋／放行、從多個候選中選一個、提早結束生成等）只評估讀數或決策的離線表現、沒有驗證實際交付的輸出時，屬本款，記 `criterion-2` 整列，`M2` 填 `[]`（RULES §1 收錄條件第 2 條，第八批決定 S03、T02；Q06、Q07）；只用讀數做分類、偵測或預測並報了量化結果、但沒有讀數決定的介入時，不適用本款，這些結果視為讀數驗證或保真度證據，記在 V1、`notes` 或 detail，不另立列（RULES §1 收錄條件第 2 條，第八批決定 T21）；(2) 只為驗證讀數保真度的實驗（B01）、基線或沒有讀數的設定不單獨輸出，寫在收錄列的 `boundary` 或 `notes`；沒有合格讀數（依收錄條件第 1 或第 4 條不收）的設定，即使在主結果表、正文主要比較或可單獨看出的結果中有數字，也不適用 (1)，不輸出排除列，只在收錄主列的 `notes` 或相關 `*_detail` 記載，寫明節次與結果（RULES §1「不收的判定」(1)，使用者 2026-11-30 第八批決定 T16）。
   - B06 由程式依 G1、R1、V1 推出；不要為了避開 B06 而改這三欄。
4. **切分 loop**：依 RULES §1 的拆列條件與「N 與 N_parent 的記法」判定，不要只依概括句跳過。符合下列任一條就拆：(i) 機制不同（含同一操作分別在推論套用與併進權重且兩者皆報結果）；(ii) R1 主值不同；(iii) 兩個介入的讀數、觸發時機或運作彼此獨立——即使在同一流程中一起運作、讀數類別與機制都相同，仍須拆成 `N = parallel` 的列；(iv) π3（L0／L1／L2）或 M3 不同。只有「同一方法的替代設定（一次只跑其中一個）」且 (i)–(iv) 都不成立時才合併成一列，替代設定寫進 E 與 `*_detail`（只差 U2、period、π1、π2 不影響 M3、R2、R1b、U4、U5、site 時不拆）。同一方法的資料分組、串接的多個寫入步驟、多個讀數合成同一次寫入（或同一訓練 objective）的情形，依 RULES §1 拆列條件 (iii) 的補述判定，不適用本步驟「只有『同一方法的替代設定（一次只跑其中一個）』且 (i)–(iv) 都不成立時才合併成一列」的寫法（使用者 2026-11-30 第八批決定 T05、T08、T09）。正文的 case study、use case、示範或視覺化（只有個例或計數、沒有基線比較或改進指標）不拆列；其讀數或機制不同時寫進主列 `detail.N`、P3 或 `notes`。
5. **逐列填代碼欄**：依 RULES 第二部分〈每一列要填的欄位〉的表，**每一欄都要填**；判定步驟照 RULES 第一部分（機制 §2.3、讀數 §3、閉合度 §4.2 STEP 0–3 與 §4.3 子規則、欄位定義 §6、邊界規則 §8）。只看主要實驗（第一個主結果表的預設設定）決定設定相依的欄位。
6. **寫書目與自由文字欄**（§3）。
7. **寫 `detail`、`evidence`、`uncertain`、`notes`**（§3）。
8. **自我檢查**：`python -X utf8 REPO/xai/v6/check_batch.py OUT_ROOT/rows/<id>.json`，修到沒有 ERROR。WARN 逐條看：是真的問題就修；確定不是問題就在 `notes` 說明為什麼。若你是不能執行程式的網頁版讀者，不可在 `notes` 寫預期通過代替實跑結果，交由代存代理補齊鍵值並執行 `check_batch.py` 與 `qa_r24.py`。

## 3. 輸出格式：`OUT_ROOT/rows/<arXiv id>.json`
```
{"paper": "<arXiv id>", "verdict": "include" | "exclude",
 "exclusion_category": null | "<上列類別之一>",
 "reason": "<≤ 40 字，繁體中文，附節次>",
 "rows": [ <每個 loop 一個物件；exclude 時為 []> ]}
```
每個 loop 物件**恰好**有下列鍵（沒有值時依說明填，不可省略鍵）：

| 鍵 | 寫法 |
|---|---|
| `id` | 第一個 loop（論文明寫預設、主方法或 ours 者；沒寫明時取主結果表第一個出現且有讀數的設定）用 `x<arXiv id>`。同篇其他 loop 依 RULES〈拆列〉按出現順序加 `-s2`、`-s3`…；**不要用 `-2`、`-3`**（那是先前版本已有的同篇列編號）。排除列（`exclude ≠ none`）亦照此編號 |
| `name` | 英文，≤ 90 字元：論文的方法名 + 這個 loop 做什麼（例：`SAE-TS: SAE-targeted steering vectors for topic control`） |
| `title` | 論文標題原文（正式發表版；只有 arXiv 時用 arXiv 最新版；依 RULES §9 採用同作者的較早會議或 workshop 版本為 `venue` 時，取該版本的題名）。不同版本題名不同時，其他的寫進 `title_detail`（第八批決定 T30；Q09 補充） |
| `title_detail` | 通常 `""` |
| `link` | `https://arxiv.org/abs/<id>` |
| `year` | 首次公開年份（arXiv v1 的年份；同作者的較早會議或 workshop 版本先公開時，取該版本的公開年份，作者相同即採用、不要求題名相同；只看本篇 arXiv id 的 v1 與較早的會議或 workshop 版本，同作者另一 arXiv id 的較早預印本不計（使用者 2026-12-01 第九批決定 R34）；整數；RULES §6 year，第八批決定 T30；Q09） |
| `venue` | 被接受的發表處，依 RULES §9 依序查核：(1) 論文首頁腳註；(2) `arXiv comment`／`journal_ref`；(3) 皆無時，以標題查官方論文集或錄取清單（例如 `proceedings.iclr.cc`、`neurips.cc`、`proceedings.mlr.press`、`openaccess.thecvf.com`、ACL Anthology、Crossref；禁止繞過 OpenReview、DBLP 人機驗證）。標題相同且作者相同或為 arXiv 作者子集者採用（含非存檔 workshop）；官方名單為 arXiv 作者的超集（另多列作者）者不採用，venue 維持 `arXiv`（RULES §9，第八批決定 S30）；作者相同、已在官方錄取清單上的正式版，題名不同也採用：`venue`、`pub_year`、`title` 記正式版，arXiv 題名寫 `title_detail`（RULES §9，使用者 2026-12-01 第九批決定 R33）；同作者、早於 arXiv v1 公開的會議或 workshop 版本不要求標題相同也採用：之後另有官方錄取的正式會議時，`venue` 與 `pub_year` 記該會議，較早版本只決定 `year`，寫在 `venue_detail`；沒有之後的正式會議時，`venue`、`year`、`pub_year` 都取該較早版本；`title` 取 `venue` 所記版本的題名，其他版本的題名寫 `title_detail`（RULES §9，第八批決定 T30；Q09 補充）；都查不到或只寫 submitted／under review → `arXiv`（`notes` 寫查過的來源）。寫法依 RULES §9：`ACL 2026`、`Findings of ACL 2026`、`ICLR 2026 Workshop (名稱)`、`期刊名 卷號 (年)`。不能上網的讀者先寫 `arXiv`，`notes` 記「未查官方清單」交代存代理或核對者查 |
| `venue_detail` | 錄取依據與來源／網址（例：`arXiv comment: Accepted to ICLR 2026`、`ACL Anthology 2025.coling-main.200`）；`arXiv` 時 `""` |
| `pub_year` | venue 的年份（整數）；`arXiv` 時 `null` |
| `grade` | `A`：方法與每個實驗表都讀完並記錄；`B`：方法與主要結果有數字；`C`：只核實機制、結果數字只在圖上或沒記錄（C 不進統計，原因寫進 P3） |
| 代碼欄 | RULES〈每一列要填的欄位〉表中的每一欄：U1、M1、M2、M3、R1、R1b、R2、R3_form、R3_producer、R5、pi1、pi2、pi3、period、U2、U3、U4、U5、U6_override、U6_override_reason、site、G1、modality、behavior、V1、V2、V3、O1、F1、N、N_parent、realization、static_equivalent、edit_read、gen_operator、remove_target、localize_only、exclude、exclude_detail、boundary。list 型（M1、M2、R3_form、behavior）一律寫成 JSON list。不適用時依 RULES 填 `n/a`、`N/A`、`none` 或 `""`（照該欄定義，不要自創） |
| `codebook_version` | RULES 標頭的 codebook 版本（目前 `v6.0-draft5`） |
| `E` | 英文：模型；資料集／benchmark；基線；關鍵數字逐字照抄並附 Table／Figure 編號（例：`Llama-2-7B: TruthfulQA MC1 45.1 vs 32.4 (no steering), Table 2`） |
| `P1` | 英文一句：論文指出的問題 |
| `P2` | 英文一句：實驗支持的解決（只寫實驗支持的；沒有實驗支持寫 `claim only`） |
| `P3` | 英文：作者自述的限制＋你觀察到的不一致（正文與表格不符、缺基線、在同一資料上調參與評估等） |
| `detail` | 物件，鍵為欄位名，值為繁體中文的判定依據。至少寫 U1、M2、R1、R2、pi1、pi3、U2、U4、G1、behavior、V1；其餘非顯然的欄位也寫。要寫出依據的條文（例：「4.2 STEP 1：寫入量隨當下狀態而變」）與原文事實 |
| `evidence` | list，每項：`"<節／表／式>: \"<原文逐字引文 8–20 words>\"（<支持哪些欄位>）"`；引文本身須含支持該欄的事實，不可只截句首片段；每個非預設的判定至少一項 |
| `uncertain` | 依原文仍無法確定的欄位代號 list（沒有則 `[]`） |
| `notes` | 給核對者的其他說明（含 WARN 的處理與查過的 venue 來源）；沒有則 `""` |
| `read_fulltext` | `true`（讀了全文）／`false` |

## 4. 最後回覆（簡短）
每篇一行：`<id> include <k> | <機制> <π3> | <name>` 或 `<id> exclude | <類別> | <≤ 12 字>`。機制與 π3 用 check_batch.py 印出的推導值。

## 5. 範例
`REPO/handoff/round24_tools/briefs/examples_v6.json`（若存在）：已經過獨立核對、裁判與稽核的完整論文檔，示範每個鍵的寫法、detail 與 evidence 的詳細程度。範例中的代碼判定針對那篇論文，不能套用到其他論文。
