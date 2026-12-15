# 第二十四輪初篩說明（只讀題名與摘要；寧可多留）

Survey 範圍：2024–2026 年的論文，方法**讀取模型自身計算的可解釋性訊號**，並**用這個讀數改變**模型、它的訓練、它的輸入 context，或這一次的輸出／解碼。完整收錄條件見 `<OLD_WORKSPACE>/handoff/design_v6_2026-11-23.md` §1（六條）。

算數的讀數：hidden state 上的 probe（線性或非線性）、激活的平均差或 PCA 方向、SAE／transcoder／crosscoder 特徵、歸因（gradient、integrated gradients、LRP、以注意力為基礎的歸因）、用來定位元件的 causal tracing／patching／circuit discovery、logit lens／tuned lens、有驗證角色的 attention head 或 neuron（retrieval heads、safety heads、sink token）、由 hidden state 算出的不確定度、training-data attribution／influence function、concept bottleneck 的概念、讀思維鏈的監控器。

算數的用法：steering（加或移除方向，含 gated／conditional／adaptive）、依讀數挑元件做剪枝或量化、在定位處編輯權重、對定位到的元件 unlearning、依歸因挑選／過濾／加權訓練資料、把讀數放進 loss 或 RL reward、解碼介入（對比層、logit lens 解碼）、依內部狀態觸發檢索、拒答、提早結束或重新生成、依 head 角色驅逐 KV、人依概念或解釋修正、用控制理論（PID、LQR、閉環）驅動的 steering、VLA 或擴散模型的 steering。

**明確屬於下列之一才判 exclude**：
- 純分析或診斷（介入只為證明因果，沒有改進實驗）；
- 只偵測、不改變產生內容；
- 攻擊、jailbreak、移除安全機制；
- 學出的介入、沒有可解釋性讀數參與決定（ReFT、LoRA 變體、端到端訓練的 steering 或 router）；
- 只用 magnitude 或 heuristic 重要度做壓縮、沒有可解釋性驗證；
- 綜述、立場論文、不做介入的可解釋性評測；
- 作者已撤稿（comment 寫 withdrawn）。

不確定就留 maybe。漏掉一篇相關論文比多留一篇不相關的更糟。

輸出：只輸出保留的論文，每篇一行：
`<arxiv id> TAB <likely|maybe> TAB <機制猜測 mech.01–mech.08> TAB <讀數 → 怎麼用 → 改了什麼，≤ 25 words，英文>`
機制：mech.01 讀數決定訓練資料；mech.02 讀數進 loss 或 reward；mech.03 讀數只決定訓練時哪些參數更新、訓練前向怎麼算；mech.04 部署前一次存進參數或結構（編輯、剪枝、量化）；mech.05 推論時改激活、注意力、概念值、執行期權重或結構；mech.06 推論時改輸出（解碼、候選選擇、提早結束、拒答）；mech.07 推論時改輸入或 context（檢索、重新提示）；mech.08 推論時只改 KV cache。
最後一行：`COUNT likely=<n> maybe=<n> of <讀過的總數>`。
