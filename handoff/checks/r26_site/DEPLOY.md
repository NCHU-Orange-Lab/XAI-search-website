# 第 24 輪重判後的新版網站：部署說明（2026-12-01）

可部署內容：`build/`（等同 `xai-survey-r26-deploy.tar.gz`；已含 `_headers` 與 `404.html`，`check_build_v6.py` 全部通過，已在本機以 375×812 與桌面版驗證）。各檔 SHA-256 見 `DEPLOY_MANIFEST.json`。

資料：3,352 loop、644 篇排除、81 列個別排除。舊 1,328 列中代碼未被重判改動的 1,060 列帶入 Codex 的原文核對文案；被重判改動的 227 列與第 24 輪新列 2,065 列沿用重判／讀者文案。

依 AGENTS.md，每次發布須以同一份通過驗證的靜態建置同步更新：
1. Cloudflare Pages 專案 `xai2-survey`（`main`）：https://xai2-survey.pages.dev/#ch=explorer
2. ChatGPT Site（沿用 `xai/sites-xai-v6/.openai/hosting.json` 的專案設定）：https://xai-survey-v6.<owner>.chatgpt.site/#ch=explorer
兩站發布後須驗證 HTML 應用內容與四份 JSON 與本建置一致，且都載入 3,352 筆；舊版保留在 `xai/sites-xai-v6/` 的 git 紀錄與 `handoff/checks/site_evidence_review/working/site/`。
