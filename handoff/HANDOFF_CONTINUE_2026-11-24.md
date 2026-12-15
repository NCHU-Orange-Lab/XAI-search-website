> **⚠️ 已有更新版交接檔**：請直接閱讀 **[`handoff/HANDOFF_CONTINUE_2026-11-25.md`](./HANDOFF_CONTINUE_2026-11-25.md)**（含 2026-11-25 最新磁碟實測進度、工作 B 精確剩餘批次、`2610.23421` 完成狀態、Google M3＋8 章一頁一章網頁改版與完整待辦清單）。以下為 2026-11-24 舊版紀錄，僅供歷史參考。

# 接續交接檔（2026-11-24，舊版紀錄）

REPO = `<WORKSPACE>`（已建立 `AGENTS.md` 與 18 支活躍腳本自動偵測 `XAI2` 路徑）。專案總說明、使用者的固定要求原文與歷次決定在 `handoff/HANDOFF.md`（§1、§2、§2.1 必讀）。本檔只寫**目前進行到哪裡、下一步怎麼做、檔案在哪**。

## 0. 使用者的固定要求（摘要，原文見 HANDOFF.md §2）
- 用繁體中文回覆；專業術語直接用英文；解釋淺顯、不跳步驟、用該領域精確的詞；只寫事實、資訊全部要有來源；最後成果是網頁。
- **有問題一定要問使用者**（用 AskUserQuestion，推薦選項放第一個並標 Recommended）。規則本身的歧義一律交使用者決定，不要自己定案。
- 絕對不要自己輸入帳號密碼；不繞過 OpenReview／ACM／AAAI／Wayback 的人機驗證或 bot 防護；使用者 email 是隱私。
- 可自行調用 Gemini（ask-gemini skill；用 Chrome，模型選「Neon 高」——Carbon 有鎖、思考程度最高「高」），調完也要自己搜尋查證。
- 使用者額度大、允許大量代理（Ultracode 開啟），**但 2026-11-24 使用者表示用量快不夠**：接手後先問使用者是否繼續跑大型 workflow。
- **第 24 輪 1,723 篇新論文：使用者 2026-11-24 指示「確定好工作流程與規則後，這個工作你先不用做」**——只交付驗證過的手冊與工具，不要執行正式閱讀。

## 1. 全局狀態
| 工作 | 狀態 | 下一步 |
|---|---|---|
| A. 分類標準 v6.0-draft5 | **定稿並交付**：已寫入 51 條規則缺口＋第三～五批（22 項）＋第六批（R1–R22）＋**第七批（R24-1/2/3，2026-11-24）**決定；`build_rulepack.py --check` = `OK` | 無（除非工作 B 核對／後續稽核發現新問題） |
| B. 1,339 列依 draft5 重標 | 重標 164/164 批完成（0 ERROR）；**核對 0/164、裁判 0**（待使用者核准約 180–230 代理後啟動） | §3 |
| C. 模型間一致性檢驗（§10） | **30/30 批（150/150 列）完成**（`a00–a27` Opus、`a28–a29` Gemini Pro 跨模型補齊）；已產出初步 `kappa.json`（`mech` 0.981、`R1` 0.962、`π3_L2` 0.987、`π3_derived` 0.958） | 等工作 B 合併後重跑 `kappa_agree.py` 更新 `*_vs_data`（§4） |
| D. 合併、κ、重建網頁、發布第 32 版、改寫舊轉址頁 | 未開始（另記 R2 `2610.23421` 與 R11 13 個持續學習列待重審） | §5 |
| E. 第 24 輪執行手冊（交付物） | **已完成交付與 §4.2 關卡驗證**：第一次試做（14 篇）→ R1–R22＋手冊修訂＋`examples_v6.json` → `flash_v2`（10 篇）找出 1 `instruction`＋3 `rule_issues` → 寫入 R24-1/2/3 與查閱公開程式碼指示 → **`flash_v3`（`r001` 4 篇／5 loop）通過 §4.2 全數門檻（`cause = instruction` 0、核心欄 80/80、0 rule_issues）** | 已完成（見 §6）；**1,723 篇正式閱讀不執行** |

**最新磁碟狀態（2026-11-24）**：`r25_recode/out` 164 個（0 ERROR）、`r25_recode/verify` 0、`r25_recode/judge` 0；`r25_agree/coder1` 與 `coder2` 各 **30/30**（`a00–a29`，`a28–a29` 註記 Gemini Pro 跨模型補齊）與 `kappa.json`；`r24_pilot/audit/SUMMARY.md`、`r24_pilot/flash_v2/audit/{audit_flash_v2.json,SUMMARY_flash_v2.md}` 與 `r24_pilot/flash_v3/`（`rows/`、`verify/`、`judge/`、`final/`、`audit/{audit_flash_v3.json,SUMMARY_flash_v3.md}`）已全部產出並通過驗證。**第 24 輪 1,723 篇新論文未執行正式閱讀（遵照使用者指示）。**

背景 workflow（已停止；只能在原 session 以 resumeFromRunId 續跑；新 session 不能續跑，要依磁碟上的檔案判斷缺什麼、補跑缺的部分）：
- `wf_b51bd562-c9f`：重標＋核對＋裁判＋一致性標註（script：`<HOME>/.claude/projects/<OLD_WORKSPACE>/d8013a1e-07be-4133-b324-296e98a97e94/workflows/scripts/v6-draft5-recode-and-agreement-wf_b51bd562-c9f.js`）。
- `wf_54fe9c15-31c`：第 24 輪試做稽核（6 稽核者 → 3 仲裁 → 1 彙整）。仲裁檔已產生，彙整（SUMMARY.md）可能還沒完成。

## 2. 規則（工作 A）——已完成，供參考
- 正式條文：`handoff/design_v6_2026-11-23.md`（v6.0-draft5；附錄最上面依序記 draft5、第四批 D1–D7、第五批 P1–P5 決定與各次核對）。備份：`handoff/checks/v6check_r22/design_v6_draft*_backup.md`、`handoff/checks/r25_draft5/`。
- 標註說明：`handoff/checks/r23_code/CODE_V6.md`（開頭「draft5 的補述」A–H 節；H 節是既有列的逐列判定）。
- 程式：`xai/v6/codebook.py`（VERSION = v6.0-draft5；新增 exclude、N_parent、uncertain、behavior 四值、context round 等）、`derive.py`（⚠ 擴大到 post-hoc（P3）；functional_pi3 依 boundary 標記「建構階段的重讀：<種類>」保留 L2（P4）；B06 推導；strict_checks）、`check_batch.py`、`merge_v6.py`（argparse；exclude ≠ none 與 B06 的列移到排除清單；`--extra-in` 供新論文併入）。
- 規則缺口清單與選擇：`handoff/checks/r23_code/rule_gaps_merged.json`（每條有 chosen、decided_by）。
- 邊界清單：`handoff/boundary_list_v6_2026-11-23.md`（A 115、B 75、C 382、E 15 列）由 `handoff/checks/v6check_r22/make_boundary.py` 產生（在該資料夾執行 `python -X utf8 make_boundary.py . ../../boundary_list_v6_2026-11-23.md boundary_summary.json`）；逐列索引 `handoff/checks/r25_draft5/boundary_by_id.json`（`make_boundary_by_id.py`）。
- 使用者決定全部記在 `handoff/HANDOFF.md` §2.1（第三批 10 條、第四批 D1–D7、第五批 P1–P5）。一致性檢驗用「兩個獨立的 Opus 代理」（D7）。
- 事故：2026-11-23 一個代理誤 `import merge_v6` 觸發合併，已把 `xai/data/loops_v6.json`、`excluded_v6.json` 還原（已核對與批次輸出一致）；`handoff/checks/r23_code/merge_report.json` 是誤觸發的輸出，下次正式合併會覆寫。**注意：`import merge_v6` 會直接執行合併。**

## 3. 工作 B：重標的核對與裁判
- 工具：`handoff/round25_tools/`：`prep_recode.py`（已產生批次）、`RECODE_V6.md`（重標說明）、`VERIFY_RECODE.md`（核對）、`JUDGE_RECODE.md`（裁判，直接改 out 檔並寫 judge 檔）。
- 資料：`handoff/checks/r25_recode/batches/bNNN.json`（164 批；每 item 有 current_row、gap_hints、boundary_entries_draft5、must_read、fulltext）、`out/bNNN.json`（164 個，已完成）、`verify/`、`judge/`。
- 下一步：先看 `verify/` 與 `judge/` 有哪些批次已完成（原 workflow 若還在跑會陸續產生）。對沒有 verify 檔的批次，每批開一個新代理照 VERIFY_RECODE.md 核對（結構化回傳 errors）；errors 非空的批次開新代理照 JUDGE_RECODE.md 裁判。可用 Workflow：pipeline(批次, 核對（schema：{batch, errors[], debatable[]}）, 有 errors 才裁判)，提示文字照原 script 的第 2、3 階段。
- 完成後跑 `python -X utf8 <OLD_WORKSPACE>/xai/v6/check_batch.py <out 檔>` 確認沒有 ERROR。

## 4. 工作 C：一致性檢驗（30/30 已補齊，初步 κ 完成）
- 工具：`handoff/round25_tools/sample_agree.py`（已抽樣，種子 20261123）、`AGREE_V6.md`（標註者說明，含「不能讀」清單）、`kappa_agree.py`（κ 與 bootstrap 95% CI；coder1 vs coder2、各自 vs 最終資料）。
- 資料：`handoff/checks/r25_agree/sample.json`（150 列）、`batches/a00–a29.json`、`coder1/`（30/30）、`coder2/`（30/30）、`kappa.json`。
- **已完成**：2026-11-24 經使用者同意，在 Antigravity 以 Gemini Pro 獨立補齊 `a28–a29` 共 4 檔（均通過 `check_batch.py` 0 ERROR，註記 `"model_note": "Gemini Pro (cross-model supplement for a28-a29; a00-a27 coded by Claude Opus)"`）。已執行 `python -X utf8 handoff/round25_tools/kappa_agree.py`，全樣本 150 列初步結果：`mech` **0.981**（`[0.951, 1.0]`）、`U1` **0.985**、`R1` **0.962**（`[0.924, 0.992]`）、`pi3_L2` **0.987**（`[0.959, 1.0]`）、`pi3_derived` **0.958**（`[0.916, 0.99]`）、`U2` **0.948**、`M2` macro-κ **0.913**、`behavior` macro-κ **0.921**、`remove_target` **0.878**、`localize_only` **0.956**（全數遠高於設計檔 §10 門檻 0.80；純 Opus `a00–a27` 140 列亦達 `mech` 0.980、`R1` 0.959、`pi3_L2` 0.986）。
- **待做**：`kappa.json` 的 `coder1_vs_data`／`coder2_vs_data` 目前對照尚未合併的 `loops_v6.json`，**必須在工作 B 完成並正式合併後重跑 `kappa_agree.py`**；寫入網頁與設計檔 §10 時須附「主要採同一模型（Opus）兩個獨立代理，僅最後 2 批（10/150 列）以 Gemini Pro 跨模型補齊；量的是規則本身的歧義，非人類信度」之限制說明。

## 5. 工作 D：合併、重建、發布
1. 合併（先試跑）：`cd <WORKSPACE>/xai && python -X utf8 v6/merge_v6.py --outdir ../r25_recode/out --allow-missing --dest <暫存資料夾>/loops_v6.json`（`--outdir` 是相對 `handoff/checks/r23_code/` 的路徑）。看 `<暫存>/merge_report.json`：problems、moved_to_excluded（exclude ≠ none 與 B06）、codebook_version_not_current（應為空）、missing（重標時合併或拆列造成的 id 變動要逐一確認）。沒問題再不加 `--dest` 正式執行。（註：另依第六批 R2/R11 決定檢查 `2610.23421` 與 13 個持續學習列之 `behavior`。）
2. 重跑工作 C 的 `kappa_agree.py`。
3. 重建網頁：`cd xai && python -X utf8 v6/integrate_v6.py`（產生 `xai/build_v6/index.html` 與 `data/*.json`），`python -X utf8 v6/check_build_v6.py`；瀏覽器檢查（桌面、375px 無水平捲動、深／淺色模式、無 console error）。**頁面文字待改**（設計檔 §9 有清單）：⚠ 條件（P3；integrate_v6.py 約 385 行、page_text_v6.py 約 318 行）、依功能計數的例外（P4；約 388、305 行）、推論期校準與依序建構為 L2（D5、P2；page_text_v6.py 約 213、272、312 行，含 PID Steering 被寫成 L0）、behavior 新值、exclude 與 loop 層級排除清單 `excluded_loops_v6.json`（頁面目前不讀）、κ 結果與限制說明、版本字串 draft5。頁面相關檔：`xai/v6/integrate_v6.py`、`page_text_v6.py`、`papers_v6.js`、`papers_section_v6.html`。
4. 發布第 32 版到同一個 artifact：`https://claude.ai/artifact/AdvpathYKJZpgNTf1pSprj`（目前第 31 版），並改寫舊轉址頁 `https://claude.ai/artifact/GBjvY842i4E6HYw8jrc5Mp`（「可解釋性的開環與閉環」）成第六版說法（**須在 Claude 端或由使用者透過 Artifact 工具發布；Antigravity 無 Artifact 發布工具**）。
5. 發布後更新 `handoff/HANDOFF.md` §3–§11（數字、檔案、發布紀錄）。

## 6. 工作 E：第 24 輪執行手冊（已完成驗證與交付）
目標：別的 AI 只照文件就能做出同樣嚴謹的結果；**不要執行 1,723 篇的正式閱讀**。
- **已完成修訂與三輪試做驗證**：
  1. 第一次試做（`r015`、`r022`、`r230`，14 篇）稽核彙整已寫成 `handoff/checks/r24_pilot/audit/SUMMARY.md`。
  2. 使用者第六批決定 R1–R22（2026-11-24）已寫入 `design_v6_2026-11-23.md`、`CODE_V6.md`、`HANDOFF.md`，並重產 `RULEPACK_V6.md`。
  3. 依 `SUMMARY.md` 的 10 項 `instruction_issues` 修訂 `RUNBOOK_R24.md`（§8 新增常見錯誤）、`READ_V6.md`、`VERIFY_V6.md`（含 `escalate`、`verdict_debatable`、`rule_questions` 與必須查官方發表清單）、`JUDGE_V6.md`、`AUDIT_V6.md`、`qa_r24.py`、`apply_judge_r24.py`、`workflow_r24.js`，並建好 `briefs/examples_v6.json`（3 篇範例，`check_batch.py` / `qa_r24.py` 0 ERROR/0 warn）。
  4. **第一次再試做 `flash_v2`**（2 批新樣本 `r002` + `r206` 共 10 篇，`flash` 模型全流程）：`qa_r24` 0 ERROR/0 warn，稽核（`flash_v2/audit/audit_flash_v2.json`、`SUMMARY_flash_v2.md`）收錄 10/10、拆列 10/10、書目 35/35、`mech` 8/8、`R1` 8/8、`π3` 7/8、引文 7/7、`E` 48/48；並發現 1 項 `instruction_issue`（未提示查作者公開 GitHub 程式碼）與 3 項 `rule_issues`（R24-1/2/3）。
  5. **最終修訂與 `flash_v3` 重驗通過**：依使用者決定將 **R24-1/2/3（第七批）** 寫入設計檔與 `CODE_V6.md` 並重產 `RULEPACK_V6.md`（`--check` = `OK`），並在 `READ_V6.md`、`VERIFY_V6.md`、`RUNBOOK_R24.md §8` 第 9 點補入「正文缺實作細節前先查閱作者公開程式碼」指示；接著以 `flash` 跑完 `r001`（4 篇皆附 GitHub 連結、5 loop）＋ `inherit` 模型稽核（`flash_v3/audit/audit_flash_v3.json`、`SUMMARY_flash_v3.md`）：**收錄 4/4 (100%)、拆列 4/4 (100%)、核心 16 欄 80/80 (`mech`/`R1`/`π3` 0 誤)、書目 25/25 (100%)、引文 4/4、`E` 24/24 (100%)、`qa_r24` 0 ERROR、`cause = instruction` 0 處、`rule_issues` 0 項**（讀者與核對者均已主動查閱 `2401.14142`、`2401.15449` 公開程式碼與 ACL Anthology），全面通過 `RUNBOOK_R24.md §4.2` 關卡。
- 已知的小問題：Chrome 擴充回傳 JS 結果時會擋「cookie／query string 樣式」的內容，取 Gemini 回答改用 `get_page_text`；Gemini 輸入框用 `document.execCommand('insertText', …)` 填入（form_input 不支援）；檔案上傳用 `file_upload` 對「上傳檔案」的 file-input ref。

## 7. 本 session 的其他產出位置
- 第 24 輪初篩與全文：`handoff/checks/r24_search/`（screen_kept.json 1,728 筆；fetch_log.tsv）；全文快取 `handoff/fulltext_cache/papers/`。
- draft5 各 workflow 的回傳：`handoff/checks/r25_draft5/workflow_*.json`、`derive_diff.json`。
- 尚未處理的待辦清單（較早）：`handoff/archive/design/open_items_2026-11-23.md`。
