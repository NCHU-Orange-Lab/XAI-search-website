---
name: xai-search
description: 搜尋 XAI2 的正式 loop、候選元件、原文與規則，協助比較待驗證的研究設計。
---
讀 kb/rules/README.md 與 kb/results/manifest.json。從結果中的論文與 loop ID 查同版本資料。用 python -X utf8 -B ai_search/search.py query --scope papers --id 論文ID 定位原文，再以原檔核對段落、圖表及數字。舊索引查無結果時依 ID 查 handoff/fulltext_cache。查規則時先讀最新裁定。
輸出研究問題、論文與 loop ID、版本、已驗證的操作、原文網址與定位。跨篇構想標為待驗證，列出兩個元件的輸入輸出、適用條件、缺口與可檢驗的比較。撤稿與歷史處置明列狀態。盲標工作依角色 brief 限制查詢範圍。

查逐篇 reader、verifier、裁決或其他私有工作紀錄時，依 [知識庫交接](../../../handoff/HANDOFF_KB_2026-12-05.md) 確認來源版本、授權管道與查詢角色。
