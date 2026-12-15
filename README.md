# XAI survey: interpretability readouts that drive model control

這個專案是一份 2024–2026 年論文 survey 的網站與知識庫。收錄條件：論文把 **interpretability readout** 交給 **controller**，經 **intervention** 改變模型狀態、其訓練、輸入或輸出（例如 activation steering、SAE feature steering、以 probe 作為監測或訓練訊號、依 attention 淘汰 KV cache、定位後的 unlearning 與 model editing、concept bottleneck 介入）。

A survey website and knowledge base of 2024–2026 papers in which an interpretability readout is passed to a controller that intervenes on a model, its training, its input or its output.

**網站 / Website：** https://nchu-orange-lab.github.io/XAI-search-website/

| | |
|---|---|
| 正式收錄 / formally included | 4,587 篇論文、7,666 個 loop（一篇論文中的一個「讀數→controller→介入」設定） |
| 候選清單 / candidate list | 6,656 筆（查核後未構成完整 loop 的論文，含可重用元件與缺口） |
| 資料版本 / data version | site_20261216_072456，分類標準 v6.0-draft5 |
| 更新 / updates | 每週 / weekly |

## 讓你的 AI 助理使用這個知識庫 / Let your AI assistant use it

把下面這句話貼給能在你電腦上執行指令的 AI 助理（Claude Code、Codex、Antigravity、Gemini CLI 等）：

> 請讀 https://raw.githubusercontent.com/NCHU-Orange-Lab/XAI-search-website/workspace/README.md ，照其中「Setup steps for an AI assistant」一節幫我安裝 XAI 知識庫，裝好後告訴我怎麼用。

Paste this to an AI assistant that can run commands on your computer:

> Read https://raw.githubusercontent.com/NCHU-Orange-Lab/XAI-search-website/workspace/README.md and follow its section "Setup steps for an AI assistant" to install the XAI knowledge base for me. Tell me how to use it when you are done.

需要 Python 3.11 以上與 git。裝好後直接向 AI 描述研究想法，它會自己查詢最相近的既有做法、稀少的組合、相近論文用的 benchmark 與 related work 清單。
You need Python 3.11 or newer and git. Afterwards just describe your research idea to the assistant.

只用網頁版 AI（ChatGPT、Gemini、Claude 網頁）時不必安裝：請它先讀 https://nchu-orange-lab.github.io/XAI-search-website/kb/api/guide.md 。網頁版只能做簡單查詢。
With a web chat assistant nothing needs installing: ask it to read https://nchu-orange-lab.github.io/XAI-search-website/kb/api/guide.md first. Web chat can only do simple look-ups.

## 這個專案裡有什麼 / What is in this repository

| 分支 / branch | 內容 / content |
|---|---|
| `main`（本頁 / this page） | 網站本身，由建置程式自動產生並發布，請勿手動修改。The published site, generated and published automatically; do not edit by hand. |
| [`workspace`](https://github.com/NCHU-Orange-Lab/XAI-search-website/tree/workspace) | 查詢工具、給 AI 的使用說明、收錄規則、分類標準與建置程式。The query tool, the guide for assistants, the intake rules, the classification standard and the build tools. |

網站上的資料檔 / Data files on the site：

- `https://nchu-orange-lab.github.io/XAI-search-website/data/loops.json`：正式收錄的 loop 與全部標註欄位 / included loops with all coded fields
- `https://nchu-orange-lab.github.io/XAI-search-website/data/candidates.json`：候選清單 / the candidate list
- `https://nchu-orange-lab.github.io/XAI-search-website/kb/papers/<id>.json`：每篇論文的卡片 / one card per paper
- `https://nchu-orange-lab.github.io/XAI-search-website/kb/api/index.json`：預先計算的查詢結果索引 / index of precomputed query results

## 使用資料時請注意 / Reading the data

- 摘述（P1–P3、E）是標註者依原文寫成的摘要，引用數字前請回原文核對。Summaries are written by annotators from the papers; check numbers against the paper before citing them.
- 筆數只描述這個知識庫的收錄範圍。A count describes what this knowledge base includes, not the whole literature.
