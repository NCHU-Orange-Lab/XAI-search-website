> **這份檔案是匯出複本。** 你若是在 `workspace` 分支的複本（不是主機）上工作：只查詢知識庫與協助研究
> （`kb/research/`，先執行 `python -X utf8 -B kb/research/bootstrap.py`），不要執行收錄、合併、建置後的發布或任何會改動
> survey 資料的流程，那些只在主機上做。這個分支不含論文全文快取（`handoff/fulltext_cache/`）、舊建置、歷史快照、
> 搜尋索引、金鑰與第三方分級表；下文提到這些路徑時，表示它們只存在主機。文中的 `<WORKSPACE>` 指你複製下來的資料夾。
> 詳見根目錄 `README.md`。

# XAI Survey 專案工作規範（Antigravity 等價規則檔）

本檔將本工作區原本供 Claude 使用的規則、交接要求與操作習慣，等價轉換為 Antigravity 可直接讀取與自動套用的專案規範。接續工作前請務必遵守以下所有條文。

---

## 每週更新分工（2026-12-22 起）

使用者指定由 Codex 執行每週更新並自行決定所有疑義。每週任務以本節優先，涵蓋已留下的疑義及後續更正。依原文、資料版本及現行規則逐案記錄判定、證據、理由與限制。缺原文仍列 `needs_evidence`。保留舊批次原件，沿用用量、隱私、QA 及發布條件。

- 主機上的 Codex 本身依 `.agents/skills/xai-intake/SKILL.md` 和 `handoff/lab06/CODEX_WEEKLY.md` 執行，不再啟動另一個 Codex。
- 若既有 Claude 每週任務或其他執行端接到收錄工作，只在主機根目錄執行一次 `python -X utf8 -B kb/weekly_codex.py run`，等待並轉達結果後結束。即使舊交接另列操作步驟，也不要自行再檢索、審查、發布或派代理。失敗請保留現況並回報。查詢用的 workspace 複本不可執行每週任務。

## 0. 新對話接手順序

舊版、備份、試跑和現行資料的位置見 [工作區歸檔索引](handoff/ORGANIZATION.md)。

0. 2026-12-16 起主要工作機改為 LAB06（`<WORKSPACE>`）：先讀 [LAB06 交接](handoff/HANDOFF_LAB06_2026-12-16.md)。
1. 最新狀態先讀 [2026-12-14 後續工作紀錄](handoff/HANDOFF_FOLLOWUP_2026-12-14.md) 與 [2026-12-14 跨 AI 交接](handoff/HANDOFF_NEXT_AI_2026-12-14.md)，再讀 [2026-12-07 Claude 補審交接](handoff/HANDOFF_CLAUDE_2026-12-07.md)。再讀 [工作進度與待辦快照](handoff/WORK_STATUS_2026-12-03.md)。接手知識庫、候選搜尋或私有工作紀錄查詢時，再讀 [2026-12-05 知識庫交接](handoff/HANDOFF_KB_2026-12-05.md)，核對最新授權、磁碟紀錄及正式發布版本。
2. 從 [AI 搜尋入口](ai_search/README.md) 選擇資料範圍。於工作區根目錄執行下列指令，依任務替換詞組或論文 ID。
3. 開啟結果中的原檔，依 `locator` 核對行號、頁碼或 JSON Pointer。判斷規則須回到現行條文及使用者裁定，論文數字須回到原文，網站資料須核對正式建置。使用索引時仍須遵守各角色的閱讀隔離規定。

```powershell
python -X utf8 -B ai_search/search.py query --scope rules --path RULEPACK_V6.md 'AUD-02'
python -X utf8 -B ai_search/search.py query --scope rules --path RULE_DECISIONS_R24.md 'R73'
python -X utf8 -B ai_search/search.py query --scope papers --path 2602.08059.html --id 2602.08059 'Adaptive Suppression Controller'
python -X utf8 -B ai_search/search.py query --scope published --path /loops.json --id 2405.14117
```

---

## 1. 專案概述與必讀檔案

本專案為 2024–2026 年論文 survey，收錄條件為：論文將 **interpretability readout（`R`）** 回饋給模型，經 **controller（`π`）** 透過 **intervention（`U`）** 改變 **model state（`M`）**、其訓練、輸入或這一次的輸出。迴圈形式為 `s_t = R(M_t, x_t)`、`u_t = π(s_t)`、`M_{t+1} = U(M_t, u_t)`，並記錄實驗（`E`）、問題（`P1–P3`）與驗證（`V1–V3`）。現行分類標準為 **`v6.0-draft5`**。

核心必讀與參考檔案（相對於工作區根目錄）：
- `handoff/HANDOFF_CONTINUE_2026-12-02.md`：**12-02 詳細交接**。接續 12-01 狀態，記錄 OpenAlex API key 補抓引用數、第 03 章搜尋器整合／解耦多層排序（常駐左側上方）、以及 2,306 列英文 `P1–P3`／`E` 繁體中文化與最新部署狀態。
- `handoff/HANDOFF_CONTINUE_2026-12-01.md`：**前版交接狀態**（2026-12-01）。第 24 輪已全數完成並正式合併（loops_v6.json 3,352 列）、第八至十批規則決定、重判、5% 稽核、網頁重建與 Cloudflare Pages 發布。
- `handoff/HANDOFF_CONTINUE_2026-11-25.md`：**11-25 歷史交接**、磁碟實測進度、剩餘待辦（工作 B 剩 3 批待裁判＋146 批待核對、R11、正式合併、重跑 κ、正式建置與發布）與本輪已完成項目（`2610.23421` R2 重判、Google M3＋8 章一頁一章網頁改版）。
- `handoff/HANDOFF_CONTINUE_2026-11-24.md`：11-24 歷史交接紀錄。
- `handoff/HANDOFF.md`（§1、§2、§2.1 必讀）：專案總覽、使用者固定要求原文、歷次決定。
- `handoff/design_v6_2026-11-23.md`：第六版分類標準（`v6.0-draft5`）正式條文與附錄（含第四批 `D1–D7`、第五批 `P1–P5`）。
- `handoff/checks/r23_code/CODE_V6.md`：標註說明與 `draft5` 補述（`A–H` 節；**一致性檢驗員禁止讀 H 節**）。
- `xai/v6/codebook.py`、`xai/v6/derive.py`、`xai/v6/check_batch.py`、`xai/v6/merge_v6.py`：欄位允許值、推導規則、批次檢查與合併腳本。
- `handoff/round24_tools/RUNBOOK_R24.md`、`RULEPACK_V6.md`、`briefs/`：第 24 輪執行手冊、規則包與各角色說明。
- `handoff/round25_tools/`：第 25 輪重標、核對、裁判與一致性檢驗（`AGREE_V6.md`、`kappa_agree.py` 等）工具與說明。

---

## 2. 使用者固定要求與紅線

源自 `handoff/HANDOFF.md` §2、§2.1 與 `handoff/HANDOFF_CONTINUE_2026-11-24.md` §0：

1. **語言與表達風格**：
   - 一律使用**繁體中文**回覆，**專業術語請直接用英文**（例如 interpretability readout、post-hoc、steering、probe、closed-loop、caption/citation 等）。
   - 解釋要**淺顯易懂、不跳步驟**，並使用該領域精確的詞彙。
   - **只寫事實、資訊全部要有來源**，不要寫「是否有新意」之類的主觀評價；引文須與原文逐字相符，數字須直接出自原文或工具輸出。
   - **最後成果是網頁**（第 05 節為 survey 主體）。
2. **提問與決策權限**：
   - 遇到問題**先查資料夾內的檔案**；若仍解決不了，**一定要問使用者**。
   - **每週疑義由 Codex 自行判定並留下依據，其他規則異動仍交由使用者決定**（遇到不清楚處依規則包「資訊不足時的預設」填入 `uncertain` 並在 `notes` 寫明）。
   - 使用 `ask_question` 工具提問時，將推薦選項放第一個並標註 `(Recommended)`。
3. **用量與大型工作流程管制**：
   - 使用者用量有限，**啟動大型 workflow 或大量子代理前，必須先告知預估代理數量並取得使用者同意**。
4. **第 24 輪狀態**：
   - 第 24 輪的 1,723 篇論文已全數完成閱讀、核對、裁定、5% 稽核、依第八至十批規則重判，並已正式合併入 `xai/data/loops_v6.json`（3,352 列）及完成網頁 `P1–P3`／`E` 繁體中文化；後續規則修改或補審仍須先經使用者同意。
5. **隱私與防爬紅線**：
   - **絕對不要自己輸入帳號密碼**（登入動作由使用者自行完成，不要代為核准登入或受保護操作）。
   - **絕不繞過** OpenReview、ACM DL、AAAI、Wayback Machine、DBLP 等網站的 CAPTCHA、人機驗證或 bot 防護；遇到阻擋時停止並回報或改採允許的替代來源／標為無法取得。
   - 使用者 email 屬於隱私，不可外洩或寫入輸出。
   - 存取 arXiv（HTML／PDF／API）時，每次請求之間**至少間隔 3 秒**。
6. **多方查證原則**：
   - 不論引用先前模型輸出、外部搜尋結果或他人標註，都必須**自行搜尋與查證原文／一手來源**，不得未經核對直接採信。

---

## 3. Claude → Antigravity 規則、工具與習慣等價對照表

**現行論文審核（使用者裁定）**：持續收錄與補審一律依 [收錄規則](kb/rules/intake.md)，每篇由一位審查者查閱原文並判定。取消獨立核對及雙方分歧裁決，保留引文、來源版本、編碼與批次 QA。每週收錄疑義由 Codex 依原文逐案裁定，批次結束前彙整至 Markdown。其他工作沿用原授權範圍。下表的獨立審查角色適用於有另行授權的工作。

**正式網站發布（2026-12-05 使用者裁定）**：依 kb/rules/intake.md，每週搜尋，通過 QA 自動發布至現有 GitHub Pages。GitHub 知識庫新版正式驗證後，下架 Cloudflare Pages 和 ChatGPT Site。歷史三站發布紀錄僅供追溯。

| 原 Claude 工具／習慣 | Antigravity 等價做法與注意事項 |
|---|---|
| `AskUserQuestion`（推薦標 `Recommended`） | 使用 `ask_question`；推薦選項放第一位並加前綴 `(Recommended)`。簡單 yes/no 或開放問題可用純文字提問。 |
| `Workflow` tool（`workflow_r24.js` 等 JS workflow） | 使用 `run_workflow`（Python 腳本，調用前先讀 `run-workflow` skill，使用 `agent` / `parallel` / `pipeline` / `phase`）；若只有數個子任務，改用 `invoke_subagent`。大型編排前須先問使用者。 |
| 獨立角色子代理（Reader / Verifier / Judge / Auditor / coder1 / coder2） | 使用 `invoke_subagent`（每個實例皆有獨立新對話 context）。嚴格遵守各 brief 的「不能看」隔離清單；角色間只透過檔案溝通。**任務一開始即要求子代理直接寫檔**，避免事後要求「把剛才輸出原樣寫檔」而觸發問題。 |
| `.claude/launch.json`（`preview_start`: `xai-static` port 8765） | 用 `run_command`（`IsDaemon: true`）啟動本機 Python HTTP 靜態伺服器（例如 `python -m http.server 8765 --bind 127.0.0.1 --directory <workspace>/xai` 或 `xai/build_v6`），再派 `browser` subagent 開 `http://localhost:8765/...` 檢查桌面版、375 px 手機版（無水平捲動）、深／淺色模式與 console 錯誤。 |
| `ask-gemini` skill（Chrome 呼叫 Gemini 4 Neon 高） | 本代理本身即在 Gemini 上運行，無須透過 Chrome 外掛呼叫 Gemini 網頁；但仍須嚴格遵守「自行搜尋與查證原文／來源」，不可跳過檢索與原文比對。 |
| Claude `Artifact` 發布工具（線上網址 `https://claude.ai/artifact/AdvpathYKJZpgNTf1pSprj` 與舊轉址頁 `GBjvY842i4E6HYw8jrc5Mp`） | Antigravity 沒有 Claude.ai Artifact 的讀取與發布工具。在本機完成資料合併、`xai/build_v6/` 網頁重建與瀏覽器驗證；最終發布至 `claude.ai/artifact/...` 及改寫舊轉址頁須交還 Claude 端或由使用者操作。 |
| 一般對話逐步執行（不用 Research 模式） | 循序與驗證並重，直接用檔案工具與指令核對一手來源；勿依賴未驗證的自動研究摘要。 |

---

## 4. Windows / Python / 專案技術防雷規則

1. **路徑硬編碼警訊（`XAI` vs `XAI2`）**：
   - 目前工作區為 `<WORKSPACE>`。原先資料夾內 18 支活躍腳本（`handoff/round24_tools/` 下的 8 支 `.py` 與 `workflow_r24.js`、`handoff/round25_tools/` 的 3 支 `.py`、`xai/v6/` 的 `merge_v6.py`、`prep_batches.py`、`venue_norm.py`、以及 `v6check_r22/common.py`、`v6check_r22/make_boundary.py`、`r25_draft5/make_boundary_by_id.py`）與 `.claude/launch.json` 已更新為自動偵測目前工作區 `XAI2`（或指向 `XAI2`）。
   - 但歷史備份／暫存腳本（如 `handoff/archive/backups/`、`handoff/archive/trials/`、`r23_work/` 等）與部分舊 `.md` 文件內文仍可能寫為 `<OLD_WORKSPACE>`；執行任何未確認過的老舊腳本前，仍須先檢查其路徑目標，避免讀錯目錄或寫入原本的 `Desktop/XAI` 資料夾。
2. **Python UTF-8 編碼**：
   - Windows 主控台預設編碼為 `cp950`，遇到 `SchröMind` 等 Unicode 字元會拋出編碼錯誤。**所有 Python 指令一律加上 `-X utf8`**（或設定 `PYTHONIOENCODING=utf-8`）。
3. **禁止 `import merge_v6`**：
   - `xai/v6/merge_v6.py` 在模組頂層就會執行讀寫與合併流程。**絕對不可在 Python 中 `import merge_v6`**；只能透過 CLI 執行，且正式合併前必須先加 `--dest <暫存資料夾>/loops_v6.json` 試跑並檢查 `merge_report.json`（確認 `problems`、`moved_to_excluded`、`codebook_version_not_current`、`missing`），確認無誤後才可正式執行。
4. **規則包與批次品質檢查**：
   - 第 24 輪所有作業前必須確認 `build_rulepack.py --check` 回傳 `OK`；設計檔經使用者同意修改後必須重產 `RULEPACK_V6.md`。
   - 任何批次標註檔完成後，須通過 `python -X utf8 xai/v6/check_batch.py <輸出檔>` 且 **0 個 ERROR**（`warn` 需在 `notes` 逐項說明）。
   - `handoff/fulltext_cache/`（含 `papers/`）**只新增，不刪改既有檔案**。
5. **一致性檢驗模型規範（`D7`）**：
   - 依設計檔 §10 與第四批決定 `D7`，`r25_agree` 採「同一模型的兩個獨立代理」（目前 `a00–a27` 為 Claude Opus 所標），用來量測規則本身的歧義。若要補跑最後 2 批（`a28–a29`）或切換模型，必須先徵詢使用者同意。

---

## 5. 現行分類標準與歷次決定索引

現行分類標準 `v6.0-draft5` 已包含 51 條規則缺口選擇與使用者第三批（10 條）、第四批（`D1–D7`）、第五批（`P1–P5`）共 22 項決定，完整條文與逐項紀錄見 `handoff/HANDOFF.md` §2.1 與 `handoff/design_v6_2026-11-23.md` 附錄。任何未決規則議題（例如第 24 輪試做稽核 `r015`／`r022`／`r230` 所列 `rule_issues`）在未獲得使用者明確答覆前，不得擅自修改設計檔或手冊條文。
