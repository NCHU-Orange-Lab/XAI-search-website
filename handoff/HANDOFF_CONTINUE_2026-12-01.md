# 接續交接檔（2026-12-01，最新進度）

本檔接在 `handoff/HANDOFF_CONTINUE_2026-11-25.md` 之後，是**目前最新的接續狀態**。2026-11-25 版的 §0（使用者固定要求與紅線）、§3、§4 仍然有效，且 `AGENTS.md` 的規定同樣有效；本檔只寫 2026-11-28 至 2026-12-01 之間完成的工作、目前磁碟上的實際狀態、已做的決定、工具與指令，以及還沒做的事。**所有數字都是 2026-12-01 在磁碟上實測的。**

---

## 0. 先讀這些（接手前）

1. `AGENTS.md`：語言（繁體中文、術語英文）、只寫有來源的事實、規則歧義一律問使用者、開大量代理前先告知數量並取得同意、不輸入帳密、不繞過任何人機驗證或 bot 防護、arXiv 請求間隔至少 3 秒、所有 Python 加 `-X utf8`、**絕不 `import merge_v6`**。
2. 本檔。
3. `handoff/checks/r24_read/RULE_DECISIONS_R24.md`：**使用者所有規則裁定的逐項紀錄**（T01–T45、S01–S30、Q01–Q17、R01–R89、X01–X17、U01–U25，以及各次補充決定與套用紀錄）。
4. `handoff/round24_tools/RULEPACK_V6.md`：現行唯一標註標準（由 `build_rulepack.py` 自動產生，**不要手改**；改了設計檔或 CODE_V6 或 codebook 後要重產並 `--check` 回 OK）。
5. `handoff/design_v6_2026-11-23.md` 附錄〈附：第六版檢查後的修改〉：條文修改史，最新三批是「使用者 2026-11-30 第八批決定」「2026-12-01 第九批決定」「2026-12-01 第十批決定」。

**版號仍是 `v6.0-draft5`**（使用者 2026-11-30 決定不改成 draft6，因為會讓 `qa_r24` 對全部第 24 輪列報 E11、網頁統計歸零）。

---

## 1. 目前整體狀態（一句話）

第 24 輪的 356 批（1,723 篇）已全部有 final，依第八至十批規則決定重判後已併入 `xai/data/loops_v6.json`（3,352 列），網頁已重建並**部署到 Cloudflare Pages 正式站**。**ChatGPT Site 尚未更新**（使用者指示先記下、暫不做）。

| 項目 | 數字（2026-12-01 實測） |
|---|---|
| 第 24 輪 final 檔 | 1,723 篇（`handoff/checks/r24_read/final/`），收錄 1,424、排除 299；全數唯讀 QA 0 ERROR、121 warnings |
| `xai/data/loops_v6.json` | 3,352 列（A/B 級 3,218 列計入統計）；2,396 篇論文 |
| `xai/data/excluded_v6.json` | 644 篇整篇排除 |
| `xai/data/excluded_loops_v6.json` | 81 列個別排除（該篇仍有收錄 loop） |
| 規則包 | `build_rulepack.py --check` = OK，版號 `v6.0-draft5` |
| 5% 稽核 | 86 篇，達標（見 §5.3） |
| Cloudflare Pages `xai2-survey` | 最新部署 `3e4dd35c`（Production、`main`）；公開 HTML 與資料檔與 `handoff/checks/r26_site/build_rank/` 逐位元組一致 |
| ChatGPT Site | **仍是 1,328 筆的第 4 版**（未更新） |

---

## 2. 本期已完成的工作（時間順序）

### 2.1 第 24 輪收尾與規則疑義裁定（2026-11-28 至 11-30）
- 第 24 輪 Codex 流程在 r322 停下（額度問題）。盤點磁碟後，343 批已有 final。
- 由 Verifier／Judge 留下的 499 則 `rule_questions` 歸納為 T01–T45（主要議題）、S01–S30（小議題）、O001–O095（單篇但可推廣）、C01–C42（單篇特有）。**使用者逐題或用表單裁定了 T、S 兩類**；O、C 類使用者決定「不另裁定，維持裁判的暫判；若新條文已涵蓋就依新條文」。
- 裁定紀錄：`RULE_DECISIONS_R24.md`。表單原始送出：`RULE_DECISION_FORM*_SUBMISSION_*.json`。

### 2.2 條文修改（第八批，2026-11-30）
- 把 T01–T45、S01–S30 與 Q01–Q17 起草成 150 筆修改，套用到設計檔、CODE_V6、READ_V6、`codebook.py`、`derive.py`、`check_batch.py`。重點程式改動：`derive.py` 允許 criterion-2 排除列 `M2 = []`（T02）。
- 備份：`handoff/archive/backups/r24_read/backup_before_amend_2026-11-30/`。草案與核對：`DESIGN_AMENDMENT_DRAFT_R24_2026-11-30.{md,json}`。

### 2.3 依新規則重判（2026-12-01）
- **篩檢**：2,217 篇（第 24 輪其餘 1,203 篇＋舊輪次 1,014 篇）以只讀標註列的方式篩檢，標出 1,694 篇（高 450、中 740、低 504）。使用者決定**只重判高信心 450 篇**＋已裁定議題涉及的 444 篇（兩者無重疊，合計 714 篇第 24 輪＋舊輪次高信心 180 篇）。**中、低信心 1,244 篇尚未重判**（清單 `rejudge_2026-12/screen/flagged_all.json`）。
- **流程**：每篇「重判（REJUDGE）→ 獨立核對（REVERIFY）→ 有 error 才仲裁（ARBITRATE）」，minor 另經仲裁。說明檔與工具在 `handoff/round26_rejudge/`；工作檔在 `handoff/checks/r24_read/rejudge_2026-12/`。
- **結果**：第 24 輪 736 篇 final 已換成重判結果（原檔備份 `backup_final_before_rejudge_2026-12-01/`）；舊輪次 201 篇（原 259 列）新列在 `rejudge_2026-12/legacy/final_new/`，**已在 §2.5 併入**。

### 2.4 重判留下的新疑義與尾段（2026-12-01）
- R01–R89（86 題）：重判代理留下的疑義，使用者以表單裁定，定稿 150 筆條文（第九批）後套用；X01–X17：起草時發現的 17 題，使用者裁定。備份 `backup_before_amend_R_2026-12-01/`。
- 第 24 輪最後 13 批 r343–r355（76 篇）用 Claude 子代理跑完（讀者→核對者→裁判，共 71 個代理）；其 47 則規則疑義去重 25 題（表單 T01–T25，**紀錄中改稱 U01–U25**）由使用者裁定，66 筆條文（第十批）與 25 篇 final 已套用。備份 `backup_before_amend_U_2026-12-01/`、`backup_final_before_tailfix_2026-12-01/`。

### 2.5 合併試跑與正式合併（2026-12-01）
- **重要**：`merge_v6.py` 的舊輪次列是從 `handoff/checks/r25_recode/out/b*.json`（工作 B 重標輸出）＋`handoff/checks/r23_code/batches/*.json`（stored 書目）重建，**不是讀 `loops_v6.json`**。第 24 輪列經 `handoff/round24_tools/r24_to_merge.py --root handoff/checks/r24_read` 轉成 `handoff/checks/r24_read/merge_in/`。
- 舊輪次重判新列用 `handoff/round26_rejudge/legacy_to_merge.py --dest handoff/checks/r26_merge_trial/in` 換進一份複製的 `out/`（原 `r25_recode/out` 不動）。
- 試跑指令（`xai` 目錄執行，`--dest` 寫暫存）：
  ```powershell
  cd <WORKSPACE>/xai
  $T='<WORKSPACE>/handoff/checks/r26_merge_trial'
  python -X utf8 v6/merge_v6.py --outdir ../r26_merge_trial/in/out --allow-missing `
    --extra-in <WORKSPACE>/handoff/checks/r25_r2_recheck/merge_in `
    --extra-in <WORKSPACE>/handoff/checks/r24_read/merge_in `
    --extra-in $T/in/merge_in --dest $T/trial/loops_v6.json
  ```
  （`--outdir` 是相對於 `handoff/checks/r23_code/` 的路徑，所以寫 `../r26_merge_trial/in/out`。正式合併就是同一指令**不加 `--dest`**，已於 2026-12-01 執行，結果與試跑逐位元組相同。）
- 基準驗證：不含重判資料時（`--outdir ../r25_recode/out` 加 R2 的 `--extra-in`），輸出與當時正式的 `loops_v6.json` 完全相同。
- `merge_v6.py` 小修正（使用者未另問，屬 bug fix）：venue 沒有 4 位數年份（如 `SuRE'26 workshop`）時，`pub_year` 改用該列自己的 `pub_year`（`year_of(venue) or s.get('pub_year')`）。對舊資料無影響。
- 備份：合併前的三個資料檔、`merge_report.json`、`merge_v6.py` 在 `handoff/archive/backups/r26_merge_trial/backup_data_before_merge/`。
- 合併後 `merge_report.json`：`missing` 33（皆為被重判移除／改 id 的列或原本就缺的 19 個）、`codebook_version_not_current` 為空、問題列 93（皆為 warning，0 ERROR）。

### 2.6 5% 稽核（2026-12-01）
- 依 `RUNBOOK_R24.md` §4.8：種子 20261201，從 1,723 篇抽 86 篇（收錄 43、排除 43；likely 30、maybe 56），18 個稽核者代理（每個先獨立讀原文判 gold 再比對 final）。
- 結果：收錄判定錯 2／86（97.7%）；機制 0／59、R1 0／62、π3 0／62 錯；最高單一欄位錯誤是 M3 3.6%；引文不實 0。**達標**。
- 發現的 15 項錯誤（2 篇判定錯：`2510.01228`、`2609.35210`；13 項欄位錯，其中 executor 12、instruction 3）**使用者決定先不修**。明細：`handoff/checks/r24_read/audit_2026-12/_agg.json`；逐篇稽核檔同資料夾；另有 66 則 `rule_issues`、20 則 `instruction_issues`（多為兩可，未交使用者）。

### 2.7 網站（2026-12-01）
- **重要背景**：Codex 先前已對舊 1,328 列做完全部 112 批原文核對與文案修訂（`handoff/checks/site_evidence_review/`，成果 `working/loops.json`，線上舊版即此）。**我們的新資料不能直接覆蓋它**。做法：以 Codex 的資料為底——代碼未被重判改動的 1,060 列帶入 Codex 的 E／P1–P3／name／部分 detail；被重判改動的 227 列與第 24 輪新列 2,065 列沿用重判或讀者文案。合併結果 `handoff/checks/r26_site/loops_v6.json`。
- 建置：`xai/v6/integrate_v6.py --data <loops> --out <資料夾>`（`--out` 可指定別的資料夾，不覆蓋 `xai/build_v6/`），再用 `handoff/checks/site_evidence_review/stage_cloudflare.py <資料夾>` 加 `_headers`（CSP 雜湊）與 `404.html`。`check_build_v6.py` 內建，要求「結果：全部通過」。
- `xai/build_v6/` 目前是我中途用一般資料重建的版本（沒有 Codex 文案），**不是要發布的版本**；發布用的是 `handoff/checks/r26_site/build_rank/`。
- **第 03 章新功能**（使用者要求）：「引用數」「會議等級」「期刊分區」三種排序與標籤；表格新增可排序的「引用」欄；頁面提示標明覆蓋率。細節見 §4。
- 部署：Cloudflare Pages 專案 `xai2-survey`，`main`。使用者已在本機完成 `wrangler` OAuth 登入（`npx wrangler@latest whoami` 可確認；憑證在使用者的 `~/AppData/Roaming/xdg.config/.wrangler/`，**不要讀、不要寫入輸出**）。指令：
  ```powershell
  cd <WORKSPACE>/handoff/checks/r26_site
  npx --yes wrangler@latest pages deploy build_rank --project-name xai2-survey --branch main --commit-dirty=true --commit-message "<說明>"
  ```
  部署後用 SHA-256 比對公開站與本機（`DEPLOY_MANIFEST_rank.json`；注意 `_headers` 不會公開提供，404 屬正常；正式網址切換可能延遲數十秒）。歷次部署保留在 Cloudflare 清單，可回復（上一版 `e5e436ac`、更早 `3ad11b50`）。

---

## 3. 規則決定的重點索引（完整內容在 `RULE_DECISIONS_R24.md`）

- T01 B01 診斷定位但量到控制或改善 → 依條文字面收錄；T02 criterion-2 列 `M2 = []`；T03–T09 拆列與合併的判準；T10–T45、S01–S30 表單一次裁定（66 題）。
- 使用者另有補充決定：Q01 補充（推論期累積寫入的記憶列 U1 = inference、M3 = add-on memory、仍與主推論列分列）；Q09 補充（同作者、早於 arXiv v1 的會議或 workshop 版本不要求題名相同也採用；之後另有官方錄取的正式會議時 venue 與 pub_year 記該會議；title 跟 venue 同一版本）；版號維持 draft5。
- 紀錄中有一處更正：`2403.01267` 的例子曾被我誤寫成「venue ICLR 2024」，實際查證同作者較早版本為 NeurIPS 2023 SoLaR workshop，ICLR 2024 官方清單查無，現依規則記 year／venue／pub_year 皆 2023 並因超出年份範圍排除。
- 尾段的編號：表單題號 T01–T25 與先前議題 T01–T45 無關，紀錄中統一稱 **U01–U25**。
- U04 的界線較模糊（`2611.10908` 排除、`2611.25861` 維持收錄，分界只靠「為產生證據另建的外部 encoder 系統」）；使用者知情並接受。

---

## 4. 第 03 章排序與標籤功能（細節）

- 資料檔（與 `loops.json` 放同一個 `data/`，頁面選用載入，缺檔時功能不顯示）：
  - `data/citations.json`：`{_meta:{source,fetched,papers,matched}, items:{<arXiv id 或 link 最後一段>:{n,src,oa}}}`，由 `xai/v6/fetch_citations.py` 產生（OpenAlex，以 arXiv DOI `10.48550/arxiv.<id>` 每 50 篇批次查，其餘用精確標題比對；**不送 email、不用金鑰**）。
  - `data/venue_rank.json`：`{_meta, items:{key:{kind,rank|sjr,acr,name}}}`，由 `xai/v6/build_venue_rank.py` 產生。會議用 CORE ICORE2026（`handoff/checks/r26_site/rankings/core_ICORE2026.csv`，取自 https://portal.core.edu.au/conf-ranks/ 的公開匯出，欄位：id、名稱、縮寫、來源、等級…）；期刊用 SCImago 2025 的 `SJR Best Quartile`（`rankings/scimagojr_2025.csv`，**由使用者在自己的瀏覽器下載**，SCImago 網站對機器有 Cloudflare 人機驗證，不可繞過）。縮寫對應表 `ALIAS`／`JOURNAL_ALIAS` 在腳本內，只做精確比對。
  - 規則：Findings 沿用所屬會議的 CORE 等級並在標籤註明；workshop、arXiv、兩個排名都沒收錄的發表處不分級，排序時排最後；會議（CORE）與期刊（SJR）是兩套獨立排名，**不互相換算**（使用者決定）。
- 程式：`xai/v6/papers_v6.js`（共用函式在 `RK` 物件與 `bibExtra`、`cmpByKey` 的 `cite_*`／`core_desc`／`sjr_desc`）、`xai/v6/papers_section_v6.html`（排序選項、表格欄、`#pp-rank-note`）、`xai/v6/integrate_v6.py`（建置時複製 `citations.json`、`venue_rank.json`，找 `--data` 檔所在資料夾，找不到才找 `xai/data/`；CSS `.pp-cite/.pp-core`）。改動前的備份：`xai/archive/source/papers_v6.js.bak_r26`、`xai/archive/source/papers_section_v6.html.bak_r26`。
- **已知缺口：引用數只對應到 1,630／2,397 篇（68%）**。OpenAlex 無金鑰的每日免費額度（約 0.1 美元，與同網路共用）用完，其餘 767 篇（含標題搜尋被限流者）未抓。額度於 UTC 午夜（台灣時間約 08:00）重置。補抓指令：
  ```powershell
  cd <WORKSPACE>/xai/v6
  python -X utf8 fetch_citations.py --loops ../../handoff/checks/r26_site/loops_v6.json --out ../../handoff/checks/r26_site/citations.json --delay 1.5 --resume
  ```
  `--resume` 只補沒對上的；程式在最後才寫檔，**中途被停掉不會破壞既有檔**。若需金鑰，請使用者自己到 https://openalex.org/settings/api 申請，並以環境變數提供（**不要把使用者的 email 寄給任何外部服務**）。補完後重建（見 §2.7）、驗證、再部署。

---

## 5. 還沒做的事（依建議優先序）

1. **補抓引用數**（§4）後重建並更新 Cloudflare。
2. **ChatGPT Site 更新**（使用者指示暫不做）。AGENTS.md 規定每次正式發布須兩站以同一份建置同步更新並比對 HTML 與四份 JSON（現在是六份：另加 `citations.json`、`venue_rank.json`）。ChatGPT Site 沿用 `xai/sites-xai-v6/.openai/hosting.json`（專案 `appgprj_6b0722aa8f508191b1ab29efefa95e96`，靜態目錄 `dist`），線上 https://xai-survey-v6.<owner>.chatgpt.site/#ch=explorer；發布工具是 OpenAI 端的，這台電腦沒有，**需使用者或 Codex 操作**。可部署包：`handoff/checks/r26_site/xai-survey-r26-deploy.tar.gz`（較舊，未含排序資料，要用最新的請從 `build_rank/` 重新打包）與 `DEPLOY.md`。
3. **修稽核發現的 15 項錯誤**（使用者決定先不修；§2.6）。
4. **中、低信心篩檢標出的 1,244 篇是否重判**（使用者決定先不重判；清單 `rejudge_2026-12/screen/flagged_all.json`，格式見 `SCREEN.md`；重判流程見 `REJUDGE.md`／`LEGACY.md`）。
5. **第 24 輪新增列的文案**（約 2,065 列）沒有經過 Codex 那種逐列回原文的文案核對；網頁看不出差別。若要同等品質需另派代理（約 2,000 列）。
6. **O／C 類單篇議題**維持暫判；各列 `notes` 已註明「O／C 議題維持暫判」。
7. **文件不一致待使用者確認後更新**：`AGENTS.md` §2-4 與 `handoff/HANDOFF.md` §9 仍寫第 24 輪暫停或不正式閱讀，與實況不符（第 24 輪已全數完成）。`handoff/HANDOFF.md` 的 §3–§11 也尚未寫入本期內容；Claude Artifact 第 32 版發布（`https://claude.ai/artifact/AdvpathYKJZpgNTf1pSprj`）與舊轉址頁改寫仍需在 Claude 端做（`AGENTS.md` 表格說明 Antigravity 沒有 Artifact 工具）。
8. 篩檢與重判時發現但不屬條文的事項：稽核者提出的 `rule_issues`（66 則）若使用者想一併裁定，可彙整成表單。

---

## 6. 重要工具、目錄與指令速查

| 用途 | 位置 |
|---|---|
| 規則裁定紀錄 | `handoff/checks/r24_read/RULE_DECISIONS_R24.md` |
| 現行標註標準 | `handoff/round24_tools/RULEPACK_V6.md`（`python -X utf8 handoff/round24_tools/build_rulepack.py [--check]`） |
| 第 24 輪各角色說明 | `handoff/round24_tools/briefs/`（READ、VERIFY、JUDGE、AUDIT、SCREEN） |
| 第 24 輪 QA | `python -X utf8 handoff/round24_tools/qa_r24.py --root handoff/checks/r24_read --paper <id> --stage final`；全量唯讀版 `python -X utf8 handoff/round26_rejudge/qa_readonly.py <報告.json>`（只寫指定的報告） |
| 重判工具與說明 | `handoff/round26_rejudge/`：`REJUDGE.md`、`REVERIFY.md`、`ARBITRATE.md`、`LEGACY.md`、`SCREEN.md`、`FIX.md`、`CHANGES_8TH_BATCH.md`；`build_plan.py`、`rj_apply.py`（套用重判檔，`--src auto` 依 fix>arb>rj）、`legacy_prep.py`、`legacy_check.py`、`legacy_to_merge.py`、`qa_readonly.py` |
| 重判工作檔 | `handoff/checks/r24_read/rejudge_2026-12/`：`plan/`、`rj/`、`rv/`、`arb/`、`fix/`、`fixv/`、`final_new/`、`legacy/{base,plan,rj,rv,arb,fix,final_new}/`、`screen/`、`escal/`、`tail_fix/` |
| 合併試跑與資料備份 | `handoff/checks/r26_merge_trial/` |
| 網站成品與部署 | `handoff/checks/r26_site/`（`loops_v6.json`、`citations.json`、`venue_rank.json`、`rankings/`、`build_rank/`、`DEPLOY*.{md,json}`） |
| Codex 的網站核對成果 | `handoff/checks/site_evidence_review/`（`working/loops.json`、`working/site/`、`candidate/`、`RECONCILIATION.md`、`stage_cloudflare.py`） |
| 本機預覽 | `.claude/launch.json` 有 `xai-static`、`xai-r26-build`（port 8767，指向 `r26_site/build`）、`xai-r26-rank`（port 8768，指向 `r26_site/build_rank`）；用 Claude 的 `preview_start`，**不要用 Bash 開伺服器**。瀏覽器窗格若拒絕本機網址，請使用者在窗格允許 |
| 條文草案與核對（供追溯） | `handoff/checks/r24_read/DESIGN_AMENDMENT_DRAFT_*.{md,json}`；`RULE_DECISION_FORM*_*.json` 為各次表單原件 |

### 工作方式提醒（本期踩過的坑）
- **所有 Python 指令加 `-X utf8`**；`merge_v6.py` 只能用 CLI 跑，先 `--dest` 試跑。
- 專案文字檔多為 **CRLF**（設計檔、CODE_V6、READ_V6、`codebook.py`、`derive.py`、`check_batch.py`）。用 Python 改檔時讀文字模式、寫回用 `newline='\r\n'`；改完檢查 CRLF 行數與總行數一致。`papers_v6.js`、`papers_section_v6.html` 是 LF。
- 不要把 `"...".sort` 等 shell 的 `sleep` 串起來等背景工作（Bash 工具會擋）；用背景執行或 Monitor。
- Claude 的 Workflow／Agent 是用 Claude 額度；大量代理前先告知數量並取得同意（使用者在「ultracode」開啟時另有一般授權，但仍建議先講代理數）。啟動 workflow 時**確認傳入的 args 是真實名單**（本期曾兩次誤傳空或推測的批次名單，立即停掉重跑）。
- 重判代理偶爾「做一半就停」（只寫第一篇的檔案）；每次 workflow 結束後都要用程式檢查每篇是否都有輸出檔，缺的改成**一篇一批**補跑。
- 並行代理共用 scratchpad 時，同名腳本會互相覆蓋；請用代理專屬的檔名。
- 表單頁（Artifact + `db` 能力）用法：發布頁面後，用 `ArtifactData` 的 `get` 讀 `decisions/<doc_id>`；使用者回覆「已送出」後才讀。歷次表單網址在 `RULE_DECISIONS_R24.md` 各節。

---

## 7. 使用者偏好（本期確認或提醒）

- 繁體中文回答，術語用英文，簡短直接，不跳步驟；只寫事實並附來源，不做主觀評價；規則歧義一律問使用者；問問題時推薦選項放第一個並標 `(Recommended)`。
- 需要網路發布、下載檔案、登入或改設定前先問；使用者 email 絕不外流；不繞過 CAPTCHA 與 bot 防護（OpenReview、ACM DL、AAAI、Wayback、DBLP、SCImago 等）。
- 使用者喜歡用表單一次選完大量規則題（`Artifact` 表單頁），而不是逐題問。
- 使用者目前的暫停決定：不修稽核 15 項錯誤；不重判中低信心 1,244 篇；ChatGPT Site 暫不更新。
