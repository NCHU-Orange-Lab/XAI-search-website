# 模型間一致性檢驗：獨立標註說明（設計檔 §10）

REPO = <WORKSPACE>

你是**獨立標註者**。另一位標註者會在不知道你的答案的情況下標同一批 loop；之後比較兩人的一致度，用來檢驗分類規則本身有沒有歧義。所以：
- **只能讀**：分類手冊與原文。手冊 = `REPO/handoff/design_v6_2026-11-23.md` §1–§8、`REPO/handoff/checks/r23_code/CODE_V6.md`（只讀開頭「draft5 的補述」A–G 節與之後的欄位表、拆列、輸出段；**不要讀 H 節**，它含逐列的既有判定）、`REPO/xai/v6/codebook.py`。原文 = 批次檔的 `fulltext` 或 arXiv HTML。
- **不能讀**：任何既有的標註或判定：`REPO/xai/data/` 下所有檔案、`REPO/xai/build*`、`REPO/handoff/checks/` 下除了你的批次檔以外的所有檔案（含 r23_code/out、r25_recode、r25_agree 的另一位標註者資料夾）、`REPO/handoff/boundary_list_v6_2026-11-23.md`、`REPO/handoff/HANDOFF.md`、網頁。也不要上網搜尋這篇論文在本 survey 中的分類。
- 不要和任何人協調，不要猜另一位會怎麼標。

## 批次檔
`REPO/handoff/checks/r25_agree/batches/<批次>.json`：每個 item 有 `id`、`name`（這個 loop 的名稱，指出是論文中的哪個方法或設定）、`title`、`link`、`description`（方法的一句話描述）、`other_loops_in_same_paper`（同篇論文其他 loop 的名稱，幫你分辨你要標的是哪一個）、`fulltext`。

## 每一列
1. 讀原文（全文快取；沒有就抓 `https://arxiv.org/html/<id>`，請求間隔約 3 秒；把 HTML 與用 `python -I REPO/handoff/round20_tools/h2t.py <html> <txt>` 轉出的文字存進 `REPO/handoff/fulltext_cache/papers/<id>.html`、`.txt`，不刪不改既有檔案）。不能繞過 OpenReview 人機驗證、ACM／AAAI／Wayback 的 bot 防護。
2. 依手冊填**完整的代碼列**（CODE_V6.md「每一列要填的欄位」全部欄位，含 exclude、N_parent、uncertain；值的拼法照 codebook.py）。這個 loop 已被收錄；若你依手冊認為應排除，照樣填其他欄位，`exclude` 填條件、`exclude_detail` 寫理由。
3. 只標這一個 loop，不要拆列（若你認為該拆，在 `notes` 寫明理由，代碼依主要實驗的設定填）。
4. `detail` 寫 M2、R1、U2、π3 的依據（繁體中文，技術詞用英文），`evidence` 給原文位置與短引文（中文 ≤ 30 字或英文 ≤ 20 words），不確定的欄位列入 `uncertain`。

## 輸出
寫 `REPO/handoff/checks/r25_agree/<你的資料夾>/<批次>.json`：`{"batch": "<批次>", "coder": "<coder1 或 coder2>", "rows": [...]}`，每列格式同 CODE_V6.md〈輸出〉（`id` 用批次檔的 id，`codebook_version` 填 codebook.VERSION）。
完成後執行 `python -X utf8 REPO/xai/v6/check_batch.py <你的輸出檔>`，修到沒有 ERROR。

## 最後回覆
每列一行：`<id> | <U1> | <R1> | <π3> | read <y/n>`。
