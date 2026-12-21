---
name: xai-intake
description: 從上次成功檢索日期續查 XAI 論文，查核原文、判定及準備 GitHub 發布。
---
自 2026-12-22，每週收錄與既有疑義由 Codex 負責。在主機上若由舊 Claude 任務進入，只執行一次 `python -X utf8 -B kb/weekly_codex.py run` 並轉達結果，接著結束。Codex 直接讀 `handoff/lab06/CODEX_WEEKLY.md` 執行，禁止重複啟動。workspace 複本僅供查詢。

從工作區根讀 kb/rules/README.md 與 handoff/WORK_STATUS_2026-12-03.md。按來源與查詢詞保存日期區間、游標、查詢版本與成功時間；首輪回查最近一次已完成區間，續跑保留重疊日期。arXiv 每次請求至少相隔三秒。依 arXiv、DOI、OpenReview 和版本關係去重，題名近似送核對。查原文與撤稿來源。
逐設定依現行規則產生具證據的判定。每篇由一位審查者查閱原文並判定。不安排獨立核對。Codex 依原文及既有裁定自行處理所有每週疑義，逐項記下來源、理由和限制。`rule_pending` 僅供審查中暫存。缺證據用 `needs_evidence`。依 RUNBOOK 執行 QA、試合併、核對範圍與資料差異。保留未完成項目的游標。網站、AI 索引與結果使用同一發布版本。通過 QA 後更新 GitHub Pages 並檢查線上檔案雜湊。內部工作紀錄的原檔留在本機；授權遠端查詢的狀態和範圍見 [知識庫交接](../../../handoff/HANDOFF_KB_2026-12-05.md)，公開網站只取公開資料。

用 python -X utf8 -B kb/discover.py --source arxiv 及同指令 --source openalex 擷取本週書目，進度與查詢命中記在 kb/results/discovery.sqlite3。逐筆處理 works，依 DOI 及版本關係辨識同篇；搜尋端紀錄保留來源原始 ID。

檢索到的新論文用 kb/weekly_review.py（make、prep、check、status）建立批次與審查輸入，再用 kb/weekly_release.py 依序執行 finish、abstracts、trial；非正式判定的論文須先有繁體中文摘要譯文。trial 與網站 QA 全部通過後，直接執行 apply、建置與發布，不需另問使用者（使用者 2026-12-15 裁定）；任一檢查未通過就停下並回報。大型批次啟動前仍須先告知預估 agent 數量並取得同意。指令順序見 [後續工作紀錄](../../../handoff/HANDOFF_FOLLOWUP_2026-12-14.md)。

OpenAlex 的查詢是片語搜尋（詞組加引號），仍會比對全文，單週可回傳約兩千筆。OpenAlex 新結果先比對 kb/results 既有清單，未出現過的依使用者 2026-12-15 裁定先用摘要初篩，明顯無關者列為排除，其餘再審全文；初篩與審查啟動前先告知預估 agent 數量並取得使用者同意，未獲同意時只保存清單與游標。API key 由 kb/openalex_keys.py 從 .secrets/openalex_keys.txt 讀取，不寫入其他檔案或輸出。

每次正式發布並更新 ai_search/search.py 的 PUBLISHED 之後，重建研究用知識庫：python -X utf8 -B kb/research/build_kb.py，再執行 python -X utf8 -B kb/research/test_xkb.py，須全部相符；接著依序執行 python -X utf8 -B kb/research/embed.py build（只重算新紀錄的向量）、python -X utf8 -B kb/research/watch.py check --all --mark（為登記的研究專案寫出相關新紀錄摘要）、python -X utf8 -B kb/research/install.py claude-user（更新全域 skill）。embed.py 回報缺套件或模型時記錄下來並繼續，不影響發布。網站建置會自動產生 kb/api/ 的預先計算資料（kb/research/build_web.py），建置紀錄出現「warning: kb/api was not built」時須回報。說明見 [kb/research/README.md](../../../kb/research/README.md)。

主機在以上步驟完成後更新 GitHub 的 workspace 分支與向量檔（使用者 2026-12-16 裁定：主機負責每週上傳）：python -X utf8 -B kb/export_workspace.py --out ../XAI2_workspace_export --date <今天日期>，輸出須為「leak check: clean」，否則停下回報、不得推送；接著在 ../XAI2_workspace_export 內 git add -A、git commit、git push origin workspace（不可 force push，不可推到 main）；最後 gh release upload kb-vectors kb/research/xai_kb_vectors.npz --clobber --repo NCHU-Orange-Lab/XAI-search-website。擁有者的 email 由匯出程式從 .secrets/owner_email.txt 讀取，不要寫進任何指令、檔案或輸出。workspace 分支的複本只供查詢，不在複本上執行本 skill。

全部步驟與交接紀錄寫完後，最後執行 python -X utf8 -B ai_search/search.py refresh，讓本機 AI 搜尋索引涵蓋本次所有變更（update_judgment_index.py 只更新發布資料與固定幾份規則文件）。refresh 重讀整個工作區，只重建新增或變更的檔案；最後一行的 JSON 寫進回報，不再寫回交接檔。
