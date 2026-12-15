# 篩檢說明（篩檢者 SCREEN；第八批決定後）

路徑代號同 `REJUDGE.md`。這一步只看已標註的列，不讀論文全文，目的是找出**可能**因第八批決定而需要改判的論文，交給後續重判。寧可多標，不要漏標；但每個標記都要指出具體的列、欄位與決定編號。

## 0. 開始前
1. `python -X utf8 REPO/handoff/round24_tools/build_rulepack.py --check` 必須是 `OK`。
2. 完整讀 CHANGES（第八批決定 95 條摘要）。需要條文細節時查 RULES 對應節次（RULES 以外不要讀其他規則檔）。

## 1. 輸入
`WORK/screen/in/scNNN.json`：一個陣列，每項是一篇論文：
- `src = "r24"`：第 24 輪最終檔的內容（`verdict`、`reason`、`rows`）。
- `src = "legacy"`：先前輪次已合併進 `xai/data/loops_v6.json` 的列（依論文分組）。
列中已去掉 evidence、changes 等欄位；`detail`、`notes`、`boundary`、`uncertain`、`E` 仍在，是主要線索。

## 2. 判斷
對每篇論文、每一列，逐條對照 CHANGES，問：**依列中已寫的內容（代碼、detail、notes、E），第八批決定是否可能改變這篇的拆列、收錄判定或任何代碼欄？** 常見訊號：
- 拆列：同一流程多個寫入步驟、跨訓練與推論、資料分組、替代設定、元件只在附錄、作者對照或前導實驗、N 的 inner／parallel／variant（T03–T06、T08–T10、T12、T14–T16、T27、T28、T43、Q01、Q14）。
- 收錄：診斷或驗證定位但有量到控制、只偵測或只評離線表現、另一模型離線讀數、群組差異統計只當擬合 loss、整體條件比較當 read.01、攻擊目的（T01、T13、T21、S03、S04、S07、T29、T35、Q06、Q07、Q10、Q11）。
- 讀數類別：內部統計進 loss、學出的打分元件、試做介入與 read.08、SAE 與對比統計並用、配對差原型、entropy 與概念瓶頸、非恆等近似（T07、T11、T17、T18、T22、T23、T31–T38、S08–S16、Q02–Q05、Q12）。
- 寫入面與閉合度：criterion-2 列的 M2、範數還原、試寫入、外掛組件、prefill 寫入、資料項產生過程內的重讀、連續輸出改值、局部重算、period（T02、T19、T20、T24–T26、T39–T42、S17–S27、Q15–Q17）。
- V1 與書目：聯合對照、預算相同、跨模型沿用、較早版本與 venue、作者超集（T44、T45、S29、T30、S30、Q09）。
不確定是否受影響時就標（`confidence = low`）。完全不涉及任何一條的論文不要列出。

## 3. 輸出：`WORK/screen/out/scNNN.json`
```
{"chunk": "scNNN", "screened": <這個檔的論文數>,
 "flagged": [{"src": "r24" | "legacy", "paper": "<id>", "row_ids": ["..."],
              "reasons": [{"tag": "T10", "field": "<欄位或 split／verdict>", "why": "<繁體中文一句話，指出列中哪段內容觸發>"}],
              "confidence": "high" | "medium" | "low"}]}
```
不改任何其他檔案。所有 Python 指令加 -X utf8。

## 4. 最後回覆
`scNNN | screened <n> | flagged <k>`。
