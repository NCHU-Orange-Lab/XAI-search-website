# 研究用知識庫（階段一）

讓 AI 在其他研究專案中查詢本 survey 的公開資料。資料只取自正式建置的七份 JSON，不含私有工作紀錄與論文全文。

| 檔案 | 用途 |
|---|---|
| [build_kb.py](build_kb.py) | 從正式建置產生 `xai_kb.sqlite3` |
| [xkb.py](xkb.py) | 查詢工具，只用 Python 標準函式庫 |
| [test_xkb.py](test_xkb.py) | 從原始 JSON 重算並比對查詢結果 |
| `xai_kb.sqlite3` | 知識庫檔（可重建） |

## 階段二：讓各種 AI 工具使用

| 檔案 | 用途 |
|---|---|
| [GUIDE.md](GUIDE.md) | 給 AI 的使用說明（單一來源）：什麼時候查、怎麼查、回報規則 |
| [install.py](install.py) | 把說明裝進研究專案，或裝成 Claude 的全域 skill |
| [xkb_mcp.py](xkb_mcp.py) | MCP server（stdio），八個工具對應八個查詢指令 |
| [build_web.py](build_web.py) | 產生網站上的 `kb/api/` 預先計算資料，供只能讀公開網址的 AI 使用 |

開新研究專案時，在工作區根目錄執行：

```powershell
python -X utf8 -B kb/research/install.py project "<研究專案資料夾>"
```

這會把說明寫進該資料夾的 `AGENTS.md`（Codex、Antigravity 等）、`CLAUDE.md`（Claude Code）、`GEMINI.md`（Gemini CLI），並在 `.mcp.json` 登記 MCP server。檔案中原有的內容不會被更動；`remove` 可還原。`--tools claude,codex,gemini` 可只裝一部分，`--no-mcp` 不寫 `.mcp.json`。

```powershell
python -X utf8 -B kb/research/install.py claude-user
python -X utf8 -B kb/research/install.py mcp-config
python -X utf8 -B kb/research/install.py remove "<研究專案資料夾>"
```

`claude-user` 把說明裝成 `~/.claude/skills/xai-kb/`，Claude Code 在任何資料夾都會載入。`mcp-config` 印出各工具登記 MCP server 要加的設定；安裝程式不會改其他工具的使用者層級設定。

網頁版 AI 讀 `<網站>/kb/api/guide.md` 與 `index.json`。這些檔案由 `xai/v6/integrate_v6.py` 在建置網站時呼叫 `build_web.py` 產生，`kb/publish_pages.py` 的允許清單已加入 `kb/api/`。網頁版只有單一欄位的清單與兩個欄位的交叉表，三個以上條件、文字搜尋與 `similar` 要用命令列。

## 階段三：語意搜尋與專案追蹤

| 檔案 | 用途 |
|---|---|
| [embed.py](embed.py) | embedding 與向量檔 `xai_kb_vectors.npz` 的建立（只重算文字有變的紀錄） |
| [watch.py](watch.py) | 研究專案描述檔，與每週更新後的相關新紀錄摘要 |
| `models/multilingual-e5-base/` | 模型檔 `model.onnx`（1.11 GB）與 `tokenizer.json`，取自 huggingface.co/intfloat/multilingual-e5-base 的 `onnx/` |

語意搜尋需要 numpy、onnxruntime、tokenizers 三個套件與上述模型檔，只用 CPU。其他指令不需要。

```powershell
python -X utf8 -B kb/research/xkb.py semantic "用 SAE 特徵在生成時抑制 VLM 的 hallucination" -w U1=inference
python -X utf8 -B kb/research/embed.py status
```

`semantic` 比對的是每筆紀錄的摘述文字：loop 用名稱、題名與 P1–P3，候選用題名、研究目的、元件、缺口與摘要。它一定會回傳最接近的幾筆，分數只供排序。

研究專案的描述檔：

```powershell
python -X utf8 -B kb/research/watch.py init "<研究專案資料夾>" --name "<名稱>" --description "<一兩句話>" -w R=read.07 -k hallucination
python -X utf8 -B kb/research/watch.py check "<研究專案資料夾>"
python -X utf8 -B kb/research/watch.py check --all --mark
```

`init` 在專案裡建立 `.xai-kb/profile.json` 與 `seen.json`（把當時的紀錄都記為已看過），並把專案登記在 `projects.json`。`check` 把上次標記之後新增、且符合欄位條件、含關鍵詞或語意最接近的紀錄寫成 `.xai-kb/new_<版本>.md`；`--mark` 更新已看過的範圍。

## 階段四：換一台電腦使用

工作層放在 GitHub 專案 `NCHU-Orange-Lab/XAI-search-website` 的 `workspace` 分支（`main` 是網站）。在另一台電腦：

```
git clone --branch workspace --single-branch https://github.com/NCHU-Orange-Lab/XAI-search-website.git XAI2
cd XAI2
python -X utf8 -B kb/research/bootstrap.py
```

[bootstrap.py](bootstrap.py) 從公開網站下載七份資料檔、建立 `xai_kb.sqlite3`、下載向量檔（若已發布），並列出語意搜尋還缺什麼與各 AI 工具的安裝指令。加 `--model` 會從 huggingface.co 下載模型（1.11 GB），加 `--claude` 會安裝 Claude 全域 skill。重跑即可更新到最新的發布版本。

其他電腦只用來查知識庫與做研究；知識庫資料的修改、每週收錄與發布只在主機上做。

主機更新 `workspace` 分支的方式：

```powershell
python -X utf8 -B kb/export_workspace.py --out "<匯出資料夾>" --date <YYYY-MM-DD>
```

[export_workspace.py](../export_workspace.py) 把工作層複製到工作區以外的資料夾，複製時把本機使用者路徑換成 `<WORKSPACE>`、`<OLD_WORKSPACE>`、`<HOME>`、`<user>`，擁有者的 email（以環境變數 `XAI_OWNER_EMAIL` 或 `--owner-email` 提供，不寫入任何檔案）換成 `<owner-email>`，最後檢查是否殘留個人標記或金鑰，有殘留就以錯誤結束。工作區內的原檔不變。匯出資料夾是一個 git 工作目錄，確認後由該處推送。不含：歷史快照、舊建置、論文全文快取、含論文全文的審查輸入、搜尋索引、知識庫檔、向量檔、模型與金鑰。

## 重建

每次正式發布、更新 `ai_search/search.py` 的 `PUBLISHED` 之後，從工作區根目錄執行：

```powershell
python -X utf8 -B kb/research/build_kb.py
python -X utf8 -B kb/research/test_xkb.py
python -X utf8 -B kb/research/embed.py build
python -X utf8 -B kb/research/watch.py check --all --mark
python -X utf8 -B kb/research/install.py claude-user
```

`build_kb.py` 未加 `--site` 時讀 `PUBLISHED` 所指的建置。`test_xkb.py` 須全部相符。重建後再執行一次 `install.py claude-user`，並對使用中的研究專案重跑 `install.py project`，讓說明裡的筆數與版本跟上。

## 查詢

輸出預設為 JSON，加 `--format md` 為 Markdown。`--db`、`--format` 寫在子指令之後。在其他資料夾使用時以絕對路徑呼叫，或設定環境變數 `XAI_KB_DB` 指向知識庫檔。

```powershell
python -X utf8 -B kb/research/xkb.py info
python -X utf8 -B kb/research/xkb.py fields
python -X utf8 -B kb/research/xkb.py fields R1 --full
python -X utf8 -B kb/research/xkb.py fields --search probe
python -X utf8 -B kb/research/xkb.py find -w R=read.07 -w U1=inference -w G1=safety -t refusal --show E,P3
python -X utf8 -B kb/research/xkb.py find -w closed=True -w U1=training -w "rank=A*" --by paper
python -X utf8 -B kb/research/xkb.py cross R1 U2 -w G1=safety --empty
python -X utf8 -B kb/research/xkb.py similar --loop x2603.12598
python -X utf8 -B kb/research/xkb.py similar -w R1=read.07 -w "U2=clamp / overwrite" -w G1=safety
python -X utf8 -B kb/research/xkb.py paper 2603.12598
python -X utf8 -B kb/research/xkb.py components --paper-text steering --paper-missing pi
python -X utf8 -B kb/research/xkb.py candidates -t "sparse autoencoder" --missing pi
```

| 指令 | 回答的問題 |
|---|---|
| `find` | 符合某些欄位與文字的正式 loop 有哪些；`--by paper` 一篇一列 |
| `cross` | 兩個欄位各種組合的 loop 數；`--empty` 列出稀少的組合 |
| `similar` | 標註欄位與某個 loop 或某個設計描述最接近的 loop |
| `paper` | 一篇論文的現行狀態、全部 loop、候選紀錄與歷史排除紀錄 |
| `components` | 候選清單中可重用的元件，以及要構成完整 loop 還缺什麼 |
| `candidates` | 候選清單的論文 |
| `fields` | 欄位、各值的筆數與定義；`--search` 跨欄位找詞 |

## 讀結果時要注意

- 筆數只描述本知識庫。0 筆不代表沒有這類研究，部分組合依分類標準本來就不會出現。`cross --empty` 的 `zero_in_whole_kb` 標出整個知識庫都是 0 的組合。
- 欄位值是英文代碼；`P1–P3`、`E` 與候選元件的文字是繁體中文，論文題名與 loop 名稱是英文。
- `R1` 只計主要讀數；`-w R=...` 同時比對 `R1` 與 `R1b`。
- `pi3` 採網站使用的推導值，`closed=True` 等於 `pi3=L2`。
- 論文的現行狀態看 `current`。`history_*` 與「歷史排除紀錄」是回補審查前的紀錄。
- 候選的 `roles` 是論文提供的元件角色，`missing` 是尚缺的連結，兩者分開記錄。元件層級的欠缺連結約三分之二是文字說明，`--missing` 只比對以代號記錄的元件，`--paper-missing` 涵蓋全部。
- `similar` 的分數只反映標註欄位是否相同。
- 欄位的正式定義以 `handoff/design_v6_2026-11-23.md` 與 `xai/v6/codebook.py` 為準。
