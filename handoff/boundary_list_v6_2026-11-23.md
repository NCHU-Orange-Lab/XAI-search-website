# 第六版邊界清單（2026-11-23，v6.0-draft5）

由 `xai/data/loops.json`（第 31 版，1,237 個 A、B 級 loop）依 `design_v6_2026-11-23.md`（v6.0-draft5）的規則產生；B 表「遺忘的階段」、C 表依據為「4.2 STEP 2 post-hoc 作業內重讀」的列與 E 表另讀 `xai/data/loops_v6.json`（draft4 標註，1,310 個 A、B 級列，含只在該檔的拆列）。產生程式：`handoff/checks/v6check_r22/make_boundary.py`（依據同資料夾的檢查輸出與設計檔 8 節「draft5 對邊界清單的修改」）；draft4 的程式與清單備份在 `handoff/checks/r25_draft5/`。
「重讀」= 現有欄位不足以判定，逐篇重讀時依所列規則判定；判定欄的機制是現有欄位下的暫定結果。

## A. 機制邊界（逐列）

| loop id | 邊界類型 | 現有 U1｜M2 | 判定 | 依據規則 | 重讀 |
|---|---|---|---|---|---|
| lsn | U1 跨訓練與推論 | mixed｜parameter gradient ; forward activation | 拆成兩列：訓練中的梯度遮罩 → mech.03；推論時改激活 → mech.05 | B12、B08 |  |
| p115 | U1 跨訓練與推論 | mixed｜forward activation + objective | 拆成兩列：MCL 目標 → mech.02；推論時改激活 → mech.05（重讀確認讀數是否進 MCL） | B12、B08、B16 | 是 |
| p201 | U1 跨訓練與推論 | mixed｜parameter gradient + topology | 拆成兩列：訓練中的梯度遮罩 → mech.03；fc1 遮罩依 B11 記部署前併進結構 → mech.04（依 B11，與輸入無關、推論前就固定的權重 mask 不論以 hook 或存回權重套用都是 post-hoc；遮罩作用在激活或子層輸出上時改 inference、mech.05；重讀確認） | B12、B11 | 是 |
| rlfr-m | U1 跨訓練與推論 | mixed｜input / context | U1 = inference：probe 在生成中觸發開子 context → mech.07 | B12 |  |
| beyondcbm | U1 跨訓練與推論 | mixed｜forward activation | 拆成兩列：推論時依 probe 改表示 → mech.05；intervenability 目標含讀數 → mech.02 | B12、B08 |  |
| kts | U1 跨訓練與推論 | inference｜forward activation + model parameters | 推論 steering → inference、forward activation、mech.05；KL LoRA 訓練依 activation-derived vector 改寫訓練前向 → training、training-time activation operator、mech.03（Figure 1、Algorithm 1，使用者 2026-11-26 決定） | B12 |  |
| x2605.16928 | U1 跨訓練與推論 | training｜KV cache + model parameters | 拆成兩列：推論時 retrieval head 的 KV 保留模式 → inference、mech.08；在稀疏模式下自蒸餾 → training、mech.03 | B12、B08 |  |
| p141 | 推論期多寫入面 | inference｜add-on module + forward activation | add-on module＋forward activation → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| x2602.00707 | 推論期多寫入面 | inference｜forward activation + input / context | forward activation＋input/context → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| x2602.01901 | 推論期多寫入面 | inference｜KV cache + topology | KV cache＋topology（略過 Q／K 投影）→ topology 屬 mech.05，依優先順序 mech.05 | B13 |  |
| x2602.07013 | 推論期多寫入面 | inference｜add-on module + forward activation | add-on module＋forward activation → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| x2603.06745 | 推論期多寫入面 | inference｜KV cache + decoding distribution | KV cache＋decoding distribution → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.08 | B13 |  |
| x2603.08234 | 推論期多寫入面 | inference｜decoding distribution + forward activation | decoding distribution＋forward activation → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| x2603.15615 | 推論期多寫入面 | inference｜add-on module + forward activation | add-on module＋forward activation → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| x2603.24058 | 推論期多寫入面 | inference｜forward activation + model parameters | 執行時改 attention＋一次性改 W_QK；不能拆 → 依 B11 為 inference → mech.05 | B13、B11 |  |
| x2604.12424 | 推論期多寫入面 | inference｜forward activation + decoding distribution | forward activation＋decoding distribution → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| x2604.18567 | 推論期多寫入面 | inference｜KV cache + forward activation | KV cache＋forward activation → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| x2604.18567 | token 刪減 | inference｜KV cache + forward activation | KV＋激活兩個寫入面，依優先順序 mech.05 → mech.05 | B14、B13 |  |
| x2605.25377 | 推論期多寫入面 | inference｜forward activation + decoding distribution | forward activation＋decoding distribution → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| x2606.07978 | 推論期多寫入面 | inference｜forward activation or decoding distribution | 拆成兩列（同一方法的兩種設定）：CAA → mech.05；DoLa → mech.06 | B08 |  |
| x2606.08408 | 推論期多寫入面 | inference｜forward activation + generation canvas | 激活＋生成畫布（把選中的字重設為 mask 再生成 → output selection）→ 依優先順序 mech.05 | B13、B17 |  |
| x2606.17449 | 推論期多寫入面 | inference｜input / context + decoding distribution + output | input/context＋decoding distribution＋output selection → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.06 | B13 |  |
| x2606.27596 | 推論期多寫入面 | inference｜forward activation + decoding distribution | forward activation＋decoding distribution → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| x2606.28589-2 | 推論期多寫入面 | inference｜forward activation + output | forward activation＋output selection → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| x2606.29847 | 推論期多寫入面 | inference｜forward activation ; decoding distribution only in the optio | forward activation＋decoding distribution → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| x2607.17188 | 推論期多寫入面 | inference｜decoding distribution + generation length | 解碼分布＋生成長度（強制結束 → output selection）→ 都屬 mech.06 | B13、B17 |  |
| x2607.20125 | 推論期多寫入面 | inference｜KV cache and the per-head attention path | KV cache＋attention → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| x2608.06849 | 推論期多寫入面 | inference｜KV cache + offline reordering of Q/K/V output channels | Q／K／V 通道的離線重排不由讀數決定，不算寫入面 → mech.08 | B13 |  |
| x2609.20734 | 推論期多寫入面 | inference｜forward activation + KV cache | forward activation＋KV cache → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| x2609.23979 | 推論期多寫入面 | inference｜forward activation + add-on module | forward activation＋add-on module → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| x2609.29287 | 推論期多寫入面 | inference｜add-on module + forward activation | add-on module＋forward activation → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| x2609.35536 | 推論期多寫入面 | inference｜forward activation + input / context | forward activation＋input/context → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| x2610.17301 | 推論期多寫入面 | inference｜forward activation ; output | 激活＋輸出（後續工具呼叫送審並可封鎖）→ mech.05；重讀確認送審是否為另一個獨立 loop | B13、B08 | 是 |
| x2611.25524 | 推論期多寫入面 | inference｜forward activation + input / context + decoding distribution | forward activation＋input/context＋decoding distribution → 依 mech.05 ＞ mech.08 ＞ mech.06 ＞ mech.07 取 mech.05 | B13 |  |
| shift | 標 post-hoc、寫入面屬推論期 | post-hoc｜forward activation | U1 改 inference（在前向計算中用 hook 改激活）→ mech.05 | B11 |  |
| scr | 標 post-hoc、寫入面屬推論期 | post-hoc｜forward activation | U1 改 inference（在前向計算中用 hook 改激活）→ mech.05 | B11 |  |
| ssae | 標 post-hoc、寫入面屬推論期 | post-hoc｜forward activation | U1 改 inference（在前向計算中用 hook 改激活）→ mech.05 | B11 |  |
| x2610.04727 | 標 post-hoc、寫入面屬推論期 | post-hoc｜forward activation | U1 改 inference（在前向計算中用 hook 改激活）→ mech.05 | B11 |  |
| x2611.11433 | 標 post-hoc、寫入面屬推論期 | post-hoc｜forward activation | U1 改 inference（在前向計算中用 hook 改激活）→ mech.05 | B11 |  |
| x2605.06675 | 標 post-hoc、寫入面屬推論期 | post-hoc｜KV cache | U1 改 inference（每個 head 的 KV 位元數在推論時套用）→ mech.08 | B11 |  |
| s9 | 標 post-hoc、寫入面屬推論期（多寫入面） | post-hoc｜forward activation / model parameters | 激活／參數：能拆就拆（激活 → mech.05；存進參數 → mech.04）；不能拆依 B11 | B13、B11 | 是 |
| p119 | 標 post-hoc、寫入面屬推論期（多寫入面） | post-hoc｜forward activation / model parameters | 同 s9（現有 M2 註明 unconfirmed） | B13、B11 | 是 |
| x2606.16939 | 標 post-hoc、寫入面屬推論期（多寫入面） | post-hoc｜forward activation ; model parameters of the linear classifi | 拆成兩列（兩種設定）：分類器前把 SAE 特徵歸零 → inference、mech.05；-retrain 設定在去掉特徵後重訓分類器 → training、mech.03 | B08、B11、B15 |  |
| x2606.00011 | 標 post-hoc、寫入面屬推論期（多寫入面） | post-hoc｜output ; training data | 拆成兩列：規則層和凍結網路的輸出合併 → inference、mech.06；重新標註的案例加入後微調 → training、mech.01 | B08、B11 |  |
| cb2m | 概念值覆寫 | inference｜concept values | concept bottleneck 的概念值介入 → mech.05 | B17 |  |
| cirm | 概念值覆寫 | inference｜other concept values; next concept to query | concept bottleneck 的概念值介入 → mech.05 | B17 |  |
| scbm | 概念值覆寫 | inference｜concept values | concept bottleneck 的概念值介入 → mech.05 | B17 |  |
| x2605.20612 | 概念值覆寫 | inference｜concept values in the bottleneck fed to the matched k-concep | concept bottleneck 的概念值介入 → mech.05 | B17 |  |
| x2606.30313 | 概念值覆寫 | inference｜concept values in the bottleneck | concept bottleneck 的概念值介入 → mech.05 | B17 |  |
| x2608.10004 | 概念值覆寫 | inference｜concept values | concept bottleneck 的概念值介入 → mech.05 | B17 |  |
| tokcomp | token 刪減 | inference｜input / context | 在進入語言模型前刪減視覺 token → mech.07 | B14 |  |
| embedlens | token 刪減 | inference｜input / context | 在進入語言模型前刪減視覺 token → mech.07 | B14 |  |
| x2604.07812 | token 刪減 | inference｜input / context | 在進入語言模型前刪減視覺 token → mech.07 | B14 |  |
| x2607.04593 | token 刪減 | inference｜input / context | 在進入語言模型前合併成每組一個 token → mech.07 | B14 |  |
| x2611.06047 | token 刪減 | inference｜forward activation | 在投影層與語言模型之間刪減（現記 forward activation，改記 input／context） → mech.07 | B14 |  |
| safeptr | token 刪減 | inference｜forward activation | 在執行中的序列刪減 → mech.05 | B14 |  |
| himap | token 刪減 | inference｜forward activation | 在第 K 層從序列刪減影像 token → mech.05 | B14 |  |
| x2609.00667 | token 刪減 | inference｜forward activation | 在第 7、22、24、29 層從序列刪減 → mech.05 | B14 |  |
| x2609.00667-2 | token 刪減 | inference｜forward activation | 決定哪些層刪減視覺 token → mech.05 | B14 |  |
| x2610.26258 | token 刪減 | inference｜forward activation | 在第 2 層之後刪減音訊 token → mech.05 | B14 |  |
| x2609.34861 | token 刪減 | inference｜forward activation | 進入語言模型前留候選、在第 D/2 層再刪 → 兩個寫入面，依優先順序 mech.05 → mech.05 | B14、B13 |  |
| x2601.18383 | token 刪減 | inference｜KV cache | 只從 cache 驅逐 → mech.08 | B14 |  |
| x2606.24467 | token 刪減 | inference｜KV cache | 只從 cache 驅逐 → mech.08 | B14 |  |
| x2611.02230-2 | token 刪減 | inference｜KV cache | 只在 cache 中遮掉 → mech.08 | B14 |  |
| x2602.03060 | token 刪減 | inference｜KV cache | 從前面各層的 cache 移除，且後面各層跳過這些 token → 不只動 cache（重讀確認） → mech.05 | B14 | 是 |
| x2601.13548 | token 層級的資料處理 | pre｜training data | 讀數決定每個 token 在 loss 中的權重 → mech.02，U1 改 training，U6 = direct differentiable | B19 |  |
| x2601.13879 | token 層級的資料處理 | pre｜training data | 依保留遮罩改寫推理鏈文字、再當 SFT 目標 → 資料內容改變 → mech.01 | B19 |  |
| x2609.20027 | token 層級的資料處理 | pre｜training data | 拆成兩列（兩種設定）：丟掉整筆樣本 → mech.01；在 loss 中遮掉 token → mech.02 | B19、B08 |  |
| baker-patch | 訓練期、U6 = indirect | training｜training data | 讀數決定訓練資料、rollout 或環境 → mech.01（不變） | 7 節 U6 第 5 條 |  |
| x2603.01756 | 訓練期、U6 = indirect | training｜training data | 讀數決定訓練資料、rollout 或環境 → mech.01（不變） | 7 節 U6 第 5 條 |  |
| x2605.18814 | 訓練期、U6 = indirect | training｜training data | 讀數決定訓練資料、rollout 或環境 → mech.01（不變） | 7 節 U6 第 5 條 |  |
| x2609.11061 | 訓練期、U6 = indirect | training｜training data | 讀數決定訓練資料、rollout 或環境 → mech.01（不變） | 7 節 U6 第 5 條 |  |
| x2609.11061-2 | 訓練期、U6 = indirect | training｜training data | 讀數決定訓練資料、rollout 或環境 → mech.01（不變） | 7 節 U6 第 5 條 |  |
| x2610.28883 | 訓練期、U6 = indirect | training｜training data | 讀數決定訓練資料、rollout 或環境 → mech.01（不變） | 7 節 U6 第 5 條 |  |
| x2611.09828-2 | 訓練期、U6 = indirect | training｜training data | 整筆 rollout 從 loss 排除 → mech.01（不變） | B19 |  |
| x2606.26036 | 訓練期、U6 = indirect | training｜model parameters | 影響力只挑 forget set（M2 改記 training data）→ mech.01：讀數只決定待遺忘集合的成員，依 B15 的例外（使用者 2026-11-23 第五批決定 P1）不改 post-hoc，依 B19、2.2 維持 mech.01，U1 依資料產生的時間；另列 B 表「遺忘的階段」；重讀確認讀數只決定 forget set 的成員、沒有直接決定對已訓練模型的梯度更新（讀數進遺忘 loss、決定更新哪些參數等），有則依 B15 改 post-hoc | 7 節 U6 第 5 條、B19、B15 的例外（第五批決定 P1） | 是 |
| x2609.24243-2 | 訓練期、U6 = indirect | training｜model parameters + input / context | 讀數決定重試時的引導提示（訓練輸入）；M2 改記 input／context（model parameters 是下游效果）→ mech.01（不變） | 7 節 U6 第 5 條 |  |
| x2610.39358 | 訓練期、U6 = indirect | training｜input / context | 讀數決定改寫哪些技能文字（訓練輸入）→ mech.01（不變） | 7 節 U6 第 5 條 |  |
| x2603.08234-2 | 訓練期、U6 = indirect | training｜objective → model parameters | 被 steer 的教師產生蒸餾目標 → mech.01（不變） | B20 |  |
| x2610.34005 | 訓練期、U6 = indirect | training｜objective → model parameters | 被 steer 的教師產生蒸餾目標 → mech.01（不變） | B20 |  |
| x2609.38342 | 訓練期、B20 蒸餾目標原記 objective | training｜objective -> model parameters | 被 steer 的凍結自身副本產生蒸餾目標（KL 目標）→ M2 改記 training data，U6 依 7 節第 (5) 條為 indirect via data → mech.01 | B20、7 節「讀數進 loss」例外 |  |
| x2605.24154 | 訓練期、B20 激活回歸目標原記 objective | training｜objective -> model parameters | 讀數修改凍結副本的激活，作為新模型的激活回歸目標 → M2 改記 training data → mech.01 | B20（使用者 2026-11-23 決定含激活回歸目標） |  |
| x2610.32059 | 訓練期、B20 激活回歸目標原記 model parameters | training｜model parameters | 讀數修改凍結副本的激活，作為選定 block 的 MSE 目標 → M2 改記 training data → mech.01（另列 B 表「遺忘的階段」：本列是概念抹除，讀數只決定蒸餾目標與只訓練哪個 block，依 B15 的例外照 B20 判定，不改 post-hoc，使用者 2026-11-23 第五批決定 P1） | B20（使用者 2026-11-23 決定含激活回歸目標）、B15 的例外（第五批決定 P1） |  |
| bupo-out | 訓練期、U6 = indirect | training｜objective | 讀數決定哪一層成為 RL 的 policy 目標，該層出現在被最佳化的式子中 → U6 改 RL／preference → mech.02 | 7 節 U6 第 3 條、讀數進 loss 的定義 |  |
| x2604.10219 | 訓練期、U6 = indirect | training｜objective / reward | 讀數決定 GRPO reward 讀哪些層 → 出現在 reward 式子中 → U6 改 RL／preference → mech.02 | 7 節 U6 第 3 條、讀數進 loss 的定義 |  |
| x2604.01597 | 訓練期、U6 = indirect | training｜training data + objective / reward | rollout 過濾＋依影響力給每個 episode 的 PPO 權重 → U6 改 RL／preference → mech.02 | B19、B16 |  |
| selfie-sc | 訓練期、U6 = indirect | training｜model parameters | 重讀：SelfIE 選出的 v 若出現在 loss → mech.02；只決定可訓練的層 → mech.03 | 7 節 U6、讀數進 loss 的定義 | 是 |
| cbdebug | 訓練期、U6 = indirect | training｜training data + concept set | 重讀：每筆樣本在 loss 中的權重 → mech.02；取樣比例或補充樣本 → mech.01 | B19 | 是 |
| sails | 訓練期、U6 = none | training｜model parameters | SAE 方向只初始化 LoRA → U6 改 structural constraint → mech.03 | 7 節 U6 第 6 條、B17 |  |
| drift | 訓練期、U6 = none | training｜training dataset | 訓練中挑 SFT 資料 → U6 改 indirect via data → mech.01 | 7 節 U6 第 5 條、B17 |  |
| p27 | post-hoc、U6 ≠ none | post-hoc｜model parameters | U6 改 none → mech.04（不變） | 7 節一致性檢查 |  |
| led | post-hoc、U6 ≠ none | post-hoc｜model parameters | U6 改 none → mech.04（不變） | 7 節一致性檢查 |  |
| r3-rm | post-hoc、U6 ≠ none | post-hoc｜objective | 重讀：在資料集上多步訓練 → U1 改 training、mech.02；一次性更新 → U6 改 none、mech.04 | B15 | 是 |
| zhangexit | M2 寫 generation（無代碼） | inference｜generation | 截斷生成 → M2 = output selection → mech.06 | B17 |  |
| lynx | M2 寫 generation（無代碼） | inference｜generation | 附加答案提示以強制結束 → M2 = output selection → mech.06 | B17 |  |
| x2603.05488 | M2 寫 generation（無代碼） | inference｜generation | 在 exit step 截斷推理 → M2 = output selection → mech.06 | B17 |  |
| x2603.14251 | M2 寫 generation（無代碼） | inference｜generation | 附加 </think> 強制結束 → M2 = output selection → mech.06 | B17 |  |
| x2603.14294 | M2 寫 generation（無代碼） | inference｜generation | 終止低分的去噪軌跡（在候選生成間選擇） → M2 = output selection → mech.06 | B17 |  |
| x2603.14294-2 | M2 寫 generation（無代碼） | inference｜generation state | 改每個去噪步的 guided noise prediction → M2 = decoding distribution → mech.06 | B17 |  |
| x2603.25412 | M2 寫 generation（無代碼） | inference｜generation | 中止生成 → M2 = output selection → mech.06 | B17 |  |
| x2604.14528 | M2 寫 generation（無代碼） | inference｜generation | 三個續寫中保留 entropy 最低者（另有 Wait 前綴 → input，依優先順序取 mech.06） → M2 = output selection → mech.06 | B17 |  |
| x2604.16694 | M2 寫 generation（無代碼） | inference｜generation | 下一步改由另一個模型生成（切換生成者） → M2 = output selection → mech.06 | B17 |  |
| x2605.09252 | M2 寫 generation（無代碼） | inference｜generation | 在回應中預填 steering 句子 → M2 = input／context → mech.07 | B17 |  |
| x2606.13603 | M2 寫 generation（無代碼） | inference｜generation | 在 exit 句截斷並附加結束標記 → M2 = output selection → mech.06 | B17 |  |
| x2607.22602 | M2 寫 generation（無代碼） | inference｜generation | 分支中選 ALC 最高者取代原片段 → M2 = output selection → mech.06 | B17 |  |
| x2608.03450 | M2 寫 generation（無代碼） | inference｜generation | 逐 token 決定送 soft embedding 或 greedy token（解碼方式切換；重讀確認） → M2 = output selection → mech.06 | B17 | 是 |
| x2608.07528-2 | M2 寫 generation（無代碼） | inference｜generation | K 個回應中選一個 → M2 = output selection → mech.06 | B17 |  |
| x2609.03629 | M2 寫 generation（無代碼） | inference｜generation | 改每個去噪步的 noise prediction（negative CFG） → M2 = decoding distribution → mech.06 | B17 |  |
| x2609.04516 | M2 寫 generation（無代碼） | inference｜generation state | 在去噪步之間改 latent → M2 = decoding distribution → mech.06 | B17 |  |
| x2609.32653 | M2 寫 generation（無代碼） | inference｜generation | 寫入作答或放棄的路由 token → M2 = output selection → mech.06 | B17 |  |
| x2609.38006 | M2 寫 generation（無代碼） | inference｜generation | 略過動作、帶答案停止或往下執行 → M2 = output selection → mech.06 | B17 |  |
| x2611.11034 | M2 寫 generation（無代碼） | inference｜generation | 停止推理並回傳已說出的答案 → M2 = output selection → mech.06 | B17 |  |
| wagle | 遺忘的階段（使用者已定） | training｜parameter gradient | 依 B15 與使用者 2026-11-23 第四批決定 D3（2.4 的 mech.04 例子）：依權重歸因選出可更新的權重，對已訓練好的模型為一個待遺忘集合做多步梯度更新（以 retain set 正則化）、之後凍結部署 → U1 = post-hoc，M2 gradient / freeze mask 依 2.2 post-hoc 欄 → mech.04；U2 gradient update、U6 = none；π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（見 C 表） | B15（第四批決定 D3） |  |
| x2608.24065-2 | pre-training-data、寫入面是生成器激活 | pre｜forward activation producing training data | steer 生成模型產生合成訓練資料 → mech.01，U1 = pre-training-data，U6 = indirect via data | B20 |  |
| duo | 離線學 gate、推論時套用 | inference｜KV cache | U1 = inference → mech.08（不變） | B11 |  |

## B. 閉合度邊界與遺忘的階段（逐列）

「遺忘的階段」一類（B15，使用者 2026-11-23 第四批決定 D3）依 loops_v6.json 選出：U1 為 training 或 pre-training-data 的 A、B 級列，G1 = privacy／unlearning，或 name、title、M2_detail、U2_detail、R1_detail、U1_detail 含 unlearn、forget set、遺忘、erase、erasure、抹除者（比對不分大小寫）；只因 erase、erasure 比對到、依現有文字不屬遺忘的 x2606.03376（注意力框抹除影像區域以建 DPO 偏好對（輸入處理），不是遺忘）、x2610.01323（在安全偏好資料上的一般訓練（title 的 erasure 指對比式的拒答訓練），不是為一個待遺忘集合或概念更新已訓練好的模型） 不列入；wagle 已由使用者 D3 定為 post-hoc、mech.04，列在 A 表（閉合度在 C 表）。U1 改 post-hoc 時，U2、U6、π3 與 period 一併重判（B15：U2 記 gradient update，U6 = none，π3 依 edit_read 與 4.2 STEP 2 post-hoc 作業內一條；training step 不在 4.1 單位表 post-hoc 列的時間軸內），所以「現有 π3」欄的值不沿用。M2 = training data 的列（讀數只決定待遺忘集合的成員或其蒸餾目標）依 B15 的例外不改 post-hoc，依 B19、B20 與 2.2 維持 mech.01，U1 依資料產生的時間（使用者 2026-11-23 第五批決定 P1）；重讀確認讀數沒有直接決定對已訓練模型的梯度更新。

| loop id | 邊界類型 | 現有 π3 | 判定 | 依據規則 | 重讀 |
|---|---|---|---|---|---|
| x2602.20708 | 代理步驟經由環境回饋 | L1 | L2（agent step） | 4.3 代理列 |  |
| x2610.03498 | 代理步驟經由環境回饋 | L1 | L2（agent step） | 4.3 代理列 |  |
| x2610.20107 | 代理步驟經由環境回饋 | L1 | L2（agent step） | 4.3 代理列 |  |
| x2606.30313 | 人在迴路（模擬） | L0 | L1（每個案例一次模擬人工修正，period = once per case） | 4.3 人在迴路列 |  |
| talktuner | 人在迴路 | L2 | 重讀；看到人拿到依修正重算的讀數 → L2（human round）；看不到且沒有其他重讀路徑時 π3 記 L1（period = once per case），boundary 記 assumed；有其他重讀路徑時依 4.3 該路徑的列判定 | 4.3 人在迴路列、6 節 boundary | 是 |
| arith | gate 是否在寫入後重讀 | L1 | 重讀：寫入後重讀 gate → L2（token）；否則 L1 | 4.3 gate 列 | 是 |
| x2606.09876 | gate 是否在寫入後重讀 | L1 | 重讀：寫入後重讀 gate → L2（token）；否則 L1 | 4.3 gate 列 | 是 |
| p97 | 迭代的對象不明 | L1 | 重讀：每次迭代重跑網路並重讀讀數 → L2（iteration）；否則 L1；p97 的 R2 依第六版定義為 single instance，非 L2 時為 L1 | 4.3 迭代列、4.5 | 是 |
| x2604.04946 | 迭代的對象不明 | L1 | 重讀：每次迭代重跑網路並重讀讀數 → L2（iteration）；否則 L1 | 4.3 迭代列 | 是 |
| x2607.25907 | 單次介入內部迭代、每次重跑網路並重讀讀數 | L1 | L2（iteration） | 4.3 迭代列 |  |
| x2607.25907-2 | 單次介入內部迭代、每次重跑網路並重讀讀數 | L1 | L2（iteration） | 4.3 迭代列 |  |
| x2611.10528 | 單次介入內部迭代、每次重跑網路並重讀讀數 | L1 | L2（iteration） | 4.3 迭代列 |  |
| fine | 迭代時重跑網路但只重讀任務 loss | L1 | L1（不變） | 4.3 迭代列 |  |
| x2603.15226 | 迭代時重跑網路但只重讀任務 loss | L1 | L1（不變） | 4.3 迭代列 |  |
| x2606.01610 | 連續編輯 | L2 | 重讀：方法本身規定在已編輯的模型上重讀再決定下一次編輯 → L2（edit round）；只是評測依序送入 → 依每個請求判 L1／L0；posthoc-in-operation-reread 影響清單已定：多層設定的更新式含先前編輯留下的 K_p → L2（edit round）（同篇 x2606.01610-2 在 C 表同此） | 4.3 連續編輯列（posthoc-in-operation-reread 影響清單） | 是 |
| x2603.12677 | 連續編輯 | L2 | 重讀：方法本身規定在已編輯的模型上重讀再決定下一次編輯 → L2（edit round）；只是評測依序送入 → 依每個請求判 L1／L0 | 4.3 連續編輯列 | 是 |
| x2608.16932 | 連續編輯 | L2 | 重讀：方法本身規定在已編輯的模型上重讀再決定下一次編輯 → L2（edit round）；只是評測依序送入 → 依每個請求判 L1／L0；另依 4.2 STEP 2 post-hoc 作業內檢查是否逐層在已編輯的前層上重算 key（→ L2，layer） | 4.3 連續編輯列、4.2 STEP 2 post-hoc 作業內 | 是 |
| p19 | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| p116b | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| hegde | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| x2601.12758 | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| x2602.12026 | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| x2602.21428 | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| x2605.16339 | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| x2606.31257 | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| x2606.31257-2 | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| x2607.12863 | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| x2608.08514-3 | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| x2608.15687 | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| x2610.01062 | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| x2610.05295 | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| x2610.31520 | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| x2611.04878 | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| x2611.09818 | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| x2611.20637 | 介入擺放位置不在現有文字 | L0 | 重讀後依 4.2 判定（逐 token 或多層 → L2；一處一次 → L1） | 4.2 | 是 |
| p49b | 執行時是否依狀態計算寫入值不明 | L0 | 重讀後依 4.2 STEP 1 判定 | 4.2 STEP 1 | 是 |
| x2602.00621-2 | 執行時是否依狀態計算寫入值不明 | L0 | 重讀後依 4.2 STEP 1 判定 | 4.2 STEP 1 | 是 |
| x2602.10508-2 | 執行時是否依狀態計算寫入值不明 | L0 | 重讀後依 4.2 STEP 1 判定 | 4.2 STEP 1 | 是 |
| x2606.10046 | 執行時是否依狀態計算寫入值不明 | L0 | 重讀後依 4.2 STEP 1 判定 | 4.2 STEP 1 | 是 |
| x2607.19364 | 執行時是否依狀態計算寫入值不明 | L0 | 重讀後依 4.2 STEP 1 判定 | 4.2 STEP 1 | 是 |
| pv-data | R2 混合層級 | L0 | 有逐單位讀數決定該單位的寫入：依第六版 R2 定義記 single instance → 非 L2 時依 4.5 規則 (3) 為 L1（重讀確認） | 6 節 R2、4.5 規則 (3) | 是 |
| p5a | R2 混合層級 | L0 | 有逐單位讀數決定該單位的寫入：依第六版 R2 定義記 single instance → 非 L2 時依 4.5 規則 (3) 為 L1（重讀確認） | 6 節 R2、4.5 規則 (3) | 是 |
| p131 | R2 混合層級 | L0 | 有逐單位讀數決定該單位的寫入：依第六版 R2 定義記 single instance → 非 L2 時依 4.5 規則 (3) 為 L1（重讀確認） | 6 節 R2、4.5 規則 (3) | 是 |
| x2605.05715 | R2 混合層級 | L1 | 有逐單位讀數決定該單位的寫入：依第六版 R2 定義記 single instance → 非 L2 時依 4.5 規則 (3) 為 L1（重讀確認） | 6 節 R2、4.5 規則 (3) | 是 |
| x2605.29881 | R2 混合層級 | L0 | 有逐單位讀數決定該單位的寫入：依第六版 R2 定義記 single instance → 非 L2 時依 4.5 規則 (3) 為 L1（重讀確認） | 6 節 R2、4.5 規則 (3) | 是 |
| x2606.29824 | R2 混合層級 | L1 | 有逐單位讀數決定該單位的寫入：依第六版 R2 定義記 single instance → 非 L2 時依 4.5 規則 (3) 為 L1（重讀確認） | 6 節 R2、4.5 規則 (3) | 是 |
| x2607.27910 | R2 混合層級 | L1 | 有逐單位讀數決定該單位的寫入：依第六版 R2 定義記 single instance → 非 L2 時依 4.5 規則 (3) 為 L1（重讀確認） | 6 節 R2、4.5 規則 (3) | 是 |
| x2611.09818-2 | R2 混合層級 | L1 | 推論期狀態相依算子（U2 = clamp／overwrite 或 KV quantize）：非 L2 時依 4.5 規則 (1) → L1，不送人工 | 4.5 規則 (1) |  |
| x2611.10511 | R2 混合層級 | L1 | 推論期狀態相依算子（U2 = clamp／overwrite 或 KV quantize）：非 L2 時依 4.5 規則 (1) → L1，不送人工 | 4.5 規則 (1) |  |
| x2610.07647 | 覆寫成定值 | L1 | 寫入量隨當下狀態而變 → 算讀取；依 STEP 2 判定（現為 L1） | 4.2 STEP 1 | 是 |
| mechun | 遺忘的階段 | L0 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| mechun-s2 | 遺忘的階段 | L0 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| crisp | 遺忘的階段 | L2 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| sspu | 遺忘的階段 | L0 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| saeunk | 遺忘的階段 | L2 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2601.21682 | 遺忘的階段 | L2 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2601.21682-2 | 遺忘的階段 | L2 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2602.07919 | 遺忘的階段 | L2 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2602.22562 | 遺忘的階段 | L0 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2602.22562-s2 | 遺忘的階段 | L0 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2603.12598 | 遺忘的階段 | L0 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2605.01699 | 遺忘的階段 | L2 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2605.01699-4 | 遺忘的階段 | L1 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2605.15138 | 遺忘的階段 | L0 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2606.22700 | 遺忘的階段 | L0 | 現有 U1 = pre-training-data；本列 M2 = training data（讀數只決定待遺忘集合的成員或其蒸餾目標）：依 B15 的例外（使用者 2026-11-23 第五批決定 P1）不改 post-hoc，依 B19（整筆樣本 0／1 → training data）、B20 與 2.2 維持 mech.01，U1 依資料產生的時間（pre-training-data 或 training）；重讀確認讀數沒有直接決定對已訓練模型的梯度更新（讀數進遺忘 loss、決定更新哪些參數等；B20 的列讀數同時選定只訓練哪個層、block 或參數子集時依 B20 仍屬例外），有則依 B15 改 post-hoc（mech.04），U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判 | B15（使用者 2026-11-23 第四批決定 D3）；B15 的例外（第五批決定 P1）、B19、B20、2.2 | 是 |
| x2606.26036 | 遺忘的階段 | L0 | 現有 U1 = training；本列 M2 = training data（讀數只決定待遺忘集合的成員或其蒸餾目標）：依 B15 的例外（使用者 2026-11-23 第五批決定 P1）不改 post-hoc，依 B19（整筆樣本 0／1 → training data）、B20 與 2.2 維持 mech.01，U1 依資料產生的時間（pre-training-data 或 training）；重讀確認讀數沒有直接決定對已訓練模型的梯度更新（讀數進遺忘 loss、決定更新哪些參數等；B20 的列讀數同時選定只訓練哪個層、block 或參數子集時依 B20 仍屬例外），有則依 B15 改 post-hoc（mech.04），U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（另列在 A 表） | B15（使用者 2026-11-23 第四批決定 D3）；B15 的例外（第五批決定 P1）、B19、B20、2.2 | 是 |
| x2607.02903 | 遺忘的階段 | L2 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2608.10985 | 遺忘的階段 | L2 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2609.34475 | 遺忘的階段 | L0 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2609.34591 | 遺忘的階段 | L2 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2609.37858 | 遺忘的階段 | L0 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2610.09496 | 遺忘的階段 | L2 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2610.25876 | 遺忘的階段 | L2 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |
| x2610.32059 | 遺忘的階段 | L0 | 現有 U1 = pre-training-data；本列 M2 = training data（讀數只決定待遺忘集合的成員或其蒸餾目標）：依 B15 的例外（使用者 2026-11-23 第五批決定 P1）不改 post-hoc，依 B19（整筆樣本 0／1 → training data）、B20 與 2.2 維持 mech.01，U1 依資料產生的時間（pre-training-data 或 training）；重讀確認讀數沒有直接決定對已訓練模型的梯度更新（讀數進遺忘 loss、決定更新哪些參數等；B20 的列讀數同時選定只訓練哪個層、block 或參數子集時依 B20 仍屬例外），有則依 B15 改 post-hoc（mech.04），U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（另列在 A 表） | B15（使用者 2026-11-23 第四批決定 D3）；B15 的例外（第五批決定 P1）、B19、B20、2.2 | 是 |
| x2611.10697 | 遺忘的階段 | L0 | 現有 U1 = training；依 B15 重判 U1：對已訓練好的模型為一個待遺忘集合（或一個概念）做梯度更新、之後凍結部署 → post-hoc（mech.04），retain set 或一般資料只當正則項不改變階段；U1 改 post-hoc 時 U2 記 gradient update、U6 = none，π3 與 period 依 edit_read 與 4.2 STEP 2 post-hoc 作業內重判（training step 不在 post-hoc 的時間軸內：讀數每步在已部分更新的模型上重算 → L2（iteration）；重新訓練之後才重讀 → round；固定梯度 mask 或只算一次的讀數依 edit_read：per-unit → L1、shared → L0）；現有文字看不出最佳化的對象或 retain 資料的角色時重讀 | B15（使用者 2026-11-23 第四批決定 D3） | 是 |

## C. 閉合度重判候選（關鍵字估計，重讀時逐列確認）

依現有欄位文字的關鍵字估計，不是判定結果。「4.2 STEP 1 單一判準」一類是推論期的 ablate、覆寫成定值、clamp、乘在激活上的固定 mask 或縮放（含 reweight）、affine map 或投影移除，現為 L0 或 L1；依第六版 STEP 1 都算讀取，多層或逐 token 套用者改 L2，只在一處做一次者為 L1，可併進權重者 static_equivalent = yes。「隨範數縮放的加向量」一類加上的量隨被寫入的狀態而變，算讀取（加後縮放回原範數者依 6 節 U2 屬 rotation）。「待確認是否狀態相依」一類要重讀確認寫入量是否隨當下狀態而變：是 → 依 4.3 推論期狀態相依算子列，否 → 依 4.5 規則 (3)。「KV 固定樣式」一類是現為 L0 的推論期 KV 方法：依 STEP 1 算讀取，生成中每步套用 → L2（token），只在 prefill 做一次 → L1，可用固定 attention mask 表示者 static_equivalent = yes。「A 表改 inference」一類原本標 post-hoc，依 A 表改為推論期後依推論期規則判定。「4.2 STEP 2 建構階段的重讀（推論期方法的校準）」一類是 U1 = inference、在校準資料上逐層重估的 loop（x2606.18790-2、x2609.34678、x2610.40055-2）：後層的讀數在已套用前層算子的激活上重算 → L2（layer）；只在原模型上一次算好各層讀數者不是 L2，依推論期算子判定（使用者 2026-11-23 第四批決定 D5）；x2610.40055-2 執行時另有逐 token 路徑，依 4.4 period 取 token。「4.2 STEP 2 建構階段的重讀（推論期方法的校準，依序建構）」一類是同批 9 列中其餘 6 列：建構是依序的輪次（trait、projection round、AL acquisition round、refinement iteration、curation round、acquisition round），不是逐層；每輪在已套用先前寫入的模型或 context 上重算讀數並決定下一輪寫入 → L2（iteration），含寫入 context 而不是模型的 x2610.07996 兩列（記 iteration，不記 retrieval round 或 context round，4.4；使用者 2026-11-23 第五批決定 P2）；執行時另有其他 L2 路徑（含同一次前向的逐層路徑 layer、跨 token、跨步或跨輪）時 period 依 4.4 取該時間軸（iteration 只在沒有其他路徑時記，建構輪次寫 π3_detail）：x2605.01699-2、x2608.29458 的現有資料記執行時多層狀態相依算子、主結果不生成 → period 為 layer（第五批決定寫入後核對）；各輪讀數都不在已套用先前寫入的模型或 context 上重算者依推論期算子判定。有建構階段的重讀（post-hoc 作業內重讀、沿用方法的逐層程序、推論期方法的校準）、且這個重讀本身就足以使 π3 = L2 的列，boundary 記「建構階段的重讀：<種類>」，不論 π3 是否另因執行時的路徑為 L2、period 取哪個時間軸（4.2 STEP 2、6 節 boundary；依功能計數時保留 L2，第五批決定 P4 與寫入後核對）。「4.3 訓練前向固定算子」與「4.3 讀數在 loss 中每步重算」兩類依 4.2 STEP 2 (b)(c)：算子的輸入或讀數值在被訓練參數下游 → L2（training step）；上游可訓練範圍不明時取最低閉合度（第四批決定 D6）。「4.3 資料階段列」一類是套用 A 表後屬 mech.01、現為 L0 的訓練期或資料階段 loop：每個候選資料項各有自己的讀數，即使再用共用門檻、名次或百分位決定，依第六版為 L1；決定只來自資料集層級統計（例如整體 mixing weight、類別比例）才是 L0；合成資料與補充資料的 loop 也列在這一類，要重讀確認讀數是否逐項。「B20」一類依 4.5 規則 (2′)。「loss 或 reward」一類套用 A 表後屬 mech.02，依 4.3 讀數在 loss 或 reward 中的兩列判定。「4.3 post-hoc 列」一類是現為 L0 的 post-hoc loop：寫入值依該作業在被編輯的模型上的讀取而定（含校準資料，edit_read = per-unit），非 L2 時為 L1；讀數來自其他模型或寫入不依該次讀取（edit_read = shared）為 L0；作業內在已部分編輯的模型上重讀並決定後續寫入者為 L2（4.2 STEP 2 post-hoc 作業內），posthoc-in-operation-reread 影響清單所列者估計照該清單。依據以「4.2 STEP 2 post-hoc 作業內重讀」開頭的兩類是不在 B 表、也不在上述各類的列：註明「posthoc-in-operation-reread 影響清單」者是該清單所列的 post-hoc loop 與 x2605.14075，估計照該清單（同清單的 x2608.25581 是推論期的人在迴路列，依據記「4.3 人在迴路列（posthoc-in-operation-reread 影響清單）」；x2606.01610 在 B 表連續編輯一類，判定加上該清單的結果）；「4.3 post-hoc 列（A 表依第四批決定 D3 改 post-hoc）」是 A 表由 training 改為 post-hoc 的 wagle，依 4.3 post-hoc 列與 4.2 STEP 2 post-hoc 作業內判定；另一類是 U1 = post-hoc、現為 L1，且 loops.json 的 E、U2、pi3、period 或 loops_v6.json 的 E、pi3_detail、U2_detail 含 MEMIT、PMET、AlphaEdit、殘差分攤、逐層、layer-by-layer、layer-wise、sequential、SparseGPT、GPTQ、Wanda 的 A、B 級列（關鍵字比對不分大小寫），論文沿用的方法本身規定的逐層程序視為原文已寫明（第四批決定 D4）。

| loop id | 現有 π3 | 估計 | 依據 |
|---|---|---|---|
| caft-pca | L0 | L2 或 L1（算子的輸入受被訓練參數影響 → L2（training step）；輸入全部來自未被訓練的部分 → L1；可訓練範圍不明 → L1，boundary 記「assumed：可訓練範圍不明」，π3 列入 uncertain；4.2 STEP 2 (b)，第四批決定 D6） | 4.3 訓練前向固定算子 |
| caft-sae | L0 | L2 或 L1（算子的輸入受被訓練參數影響 → L2（training step）；輸入全部來自未被訓練的部分 → L1；可訓練範圍不明 → L1，boundary 記「assumed：可訓練範圍不明」，π3 列入 uncertain；4.2 STEP 2 (b)，第四批決定 D6） | 4.3 訓練前向固定算子 |
| pv-prev | L0 | L2 或 L1（算子的輸入受被訓練參數影響 → L2（training step）；輸入全部來自未被訓練的部分 → L1；可訓練範圍不明 → L1，boundary 記「assumed：可訓練範圍不明」，π3 列入 uncertain；4.2 STEP 2 (b)，第四批決定 D6） | 4.3 訓練前向固定算子 |
| x2601.18699 | L0 | L2 或 L1（算子的輸入受被訓練參數影響 → L2（training step）；輸入全部來自未被訓練的部分 → L1；可訓練範圍不明 → L1，boundary 記「assumed：可訓練範圍不明」，π3 列入 uncertain；4.2 STEP 2 (b)，第四批決定 D6） | 4.3 訓練前向固定算子 |
| x2604.12384-2 | L0 | L0（不變） | 4.3 固定的梯度投影：寫入對狀態的依賴只經過任務 loss 的梯度 |
| x2605.08245-2 | L0 | L2 或 L1（算子的輸入受被訓練參數影響 → L2（training step）；輸入全部來自未被訓練的部分 → L1；可訓練範圍不明 → L1，boundary 記「assumed：可訓練範圍不明」，π3 列入 uncertain；4.2 STEP 2 (b)，第四批決定 D6） | 4.3 訓練前向固定算子 |
| x2606.07963 | L0 | L2 或 L1（算子的輸入受被訓練參數影響 → L2（training step）；輸入全部來自未被訓練的部分 → L1；可訓練範圍不明 → L1，boundary 記「assumed：可訓練範圍不明」，π3 列入 uncertain；4.2 STEP 2 (b)，第四批決定 D6） | 4.3 訓練前向固定算子 |
| x2608.27397 | L0 | L2 或 L1（算子的輸入受被訓練參數影響 → L2（training step）；輸入全部來自未被訓練的部分 → L1；可訓練範圍不明 → L1，boundary 記「assumed：可訓練範圍不明」，π3 列入 uncertain；4.2 STEP 2 (b)，第四批決定 D6） | 4.3 訓練前向固定算子 |
| x2609.35544 | L0 | L2 或 L1（算子的輸入受被訓練參數影響 → L2（training step）；輸入全部來自未被訓練的部分 → L1；可訓練範圍不明 → L1，boundary 記「assumed：可訓練範圍不明」，π3 列入 uncertain；4.2 STEP 2 (b)，第四批決定 D6） | 4.3 訓練前向固定算子 |
| x2610.40998 | L1 | L2 或 L1（算子的輸入受被訓練參數影響 → L2（training step）；輸入全部來自未被訓練的部分 → L1；可訓練範圍不明 → L1，boundary 記「assumed：可訓練範圍不明」，π3 列入 uncertain；4.2 STEP 2 (b)，第四批決定 D6） | 4.3 訓練前向固定算子 |
| dial-dir | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| bbt-c | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| mera | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| dial-filt | L1 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| p59 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| p52 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| p86 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| p103 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| p87c | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| p128a | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| adasteer | L1 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| spherical | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| lqr | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| astra | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| abd | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| wumi | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| llmguardrail | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| dress | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| sea | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| conceptors | L0 | L1 | 4.3 每層／每 token 的狀態相依算子 |
| x2602.00158 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| x2602.05539 | L0 | L1 | 4.3 每層／每 token 的狀態相依算子 |
| x2603.11493 | L0 | L1 | 4.3 每層／每 token 的狀態相依算子 |
| x2603.20554 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| x2604.06695 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| x2604.06695-2 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| x2604.06714 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| x2604.08846-2 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| x2605.01699-3 | L0 | L1 | 4.3 每層／每 token 的狀態相依算子 |
| x2605.08245 | L0 | L1 | 4.3 每層／每 token 的狀態相依算子 |
| x2605.09502 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| x2605.16372 | L0 | L1 | 4.3 每層／每 token 的狀態相依算子 |
| x2605.25377 | L0 | L1 | 4.3 每層／每 token 的狀態相依算子 |
| x2606.01243 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| x2606.04775 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| x2606.22357 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| x2607.14943 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| x2608.09928-2 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| x2608.18089 | L0 | L1 | 4.3 每層／每 token 的狀態相依算子 |
| x2608.25542 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| x2609.36461-2 | L0 | L1 | 4.3 每層／每 token 的狀態相依算子 |
| x2610.01969 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| x2610.06945 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| x2610.40055 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| x2611.05278 | L0 | L2 | 4.3 每層／每 token 的狀態相依算子 |
| cfrm-dpo | L1 | L2、L1 或 L0（讀數值每步在當前模型上重算且位在被訓練參數下游 → L2（training step）；只依未被訓練的部分，或上游可訓練範圍不明 → 依「事先在凍結模型上算成固定數值」列：每筆樣本 → L1、共用 → L0，上游可訓練範圍不明時 boundary 記「assumed：可訓練範圍不明」，π3 列入 uncertain；4.2 STEP 2 (c)，第四批決定 D6） | 4.3 讀數在 loss 中每步重算 |
| x2609.18860-2 | L1 | L2、L1 或 L0（讀數值每步在當前模型上重算且位在被訓練參數下游 → L2（training step）；只依未被訓練的部分，或上游可訓練範圍不明 → 依「事先在凍結模型上算成固定數值」列：每筆樣本 → L1、共用 → L0，上游可訓練範圍不明時 boundary 記「assumed：可訓練範圍不明」，π3 列入 uncertain；4.2 STEP 2 (c)，第四批決定 D6） | 4.3 讀數在 loss 中每步重算 |
| x2610.01323 | L1 | L2、L1 或 L0（讀數值每步在當前模型上重算且位在被訓練參數下游 → L2（training step）；只依未被訓練的部分，或上游可訓練範圍不明 → 依「事先在凍結模型上算成固定數值」列：每筆樣本 → L1、共用 → L0，上游可訓練範圍不明時 boundary 記「assumed：可訓練範圍不明」，π3 列入 uncertain；4.2 STEP 2 (c)，第四批決定 D6） | 4.3 讀數在 loss 中每步重算 |
| p76 | L2 | L2（不變：上一個 token 的寫入改變取樣，下一個 token 重讀；period token，單次 token 內的迭代記在 π3_detail） | 4.2 STEP 2 跨 token 路徑、4.4 |
| x2609.10658 | L2 | L2（不變：period 取 token） | 4.4 多個時間軸取受控對象的時間軸 |
| x2610.41165 | L2 | L2（不變：上一個 token 的寫入改變取樣，下一個 token 重讀；period token，單次 token 內的迭代記在 π3_detail） | 4.2 STEP 2 跨 token 路徑、4.4 |
| p82b | L1 | L0 | 4.2 STEP 1 常數 |
| x2608.23497-2 | L2 | L2（不變：依固定程序在重訓後重讀並擴大層集，π2 改記 fixed rule） | 4.3 人在迴路列（研究者選定屬設計階段） |
| dsg | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| farrell | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| golden | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| p51 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| p5b | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| p144 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| p69 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| p107 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（fixed mask） |
| p42b | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| p105 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| projectaway | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（projection removal） |
| obrien | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| privscalpel | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| srs | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| neurosurg | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2601.05201 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2601.08331 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2601.12430 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2602.02464 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2602.04903 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2602.06022-2 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2602.20880-2 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（projection removal） |
| x2602.22719 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2603.04464 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2603.04464-2 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2603.08234 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2603.12795 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2603.18353 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2603.18353-2 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2603.21461 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2603.21461-2 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2603.24058 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（fixed mask） |
| x2603.27240 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2604.03556 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2604.07812 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2604.09364-2 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2605.05980 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2605.10971 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2605.12299 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2605.19250 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2605.20612 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2605.23040 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2605.24977 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2605.30049 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2605.31304 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2606.06664 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2606.12841 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2607.02494 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2607.05615 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2607.12985 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2607.16254 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2608.08032 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2608.10004 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2608.12829 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2608.16577 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2608.18089-2 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2608.23666 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2608.27504 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2608.28233 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2608.28233-3 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2609.01081 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2609.09909 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2609.33818 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2609.38817 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2610.03389 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2610.20683 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2610.21708 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2610.29129 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2610.29129-2 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2611.00020 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2611.00020-3 | L1 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2611.00602 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2611.01513 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| x2611.04112-2 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（fixed mask） |
| x2611.05919 | L0 | L1 或 L2 | 4.2 STEP 1 單一判準（ablate/overwrite/clamp） |
| shift | L0 | L0、L1 或 L2（依推論期規則重讀） | 4.2 STEP 1 單一判準（A 表改 inference） |
| scr | L0 | L0、L1 或 L2（依推論期規則重讀） | 4.2 STEP 1 單一判準（A 表改 inference） |
| ssae | L0 | L0、L1 或 L2（依推論期規則重讀） | 4.2 STEP 1 單一判準（A 表改 inference） |
| x2610.04727 | L0 | L0、L1 或 L2（依推論期規則重讀） | 4.2 STEP 1 單一判準（A 表改 inference） |
| x2611.11433 | L0 | L0、L1 或 L2（依推論期規則重讀） | 4.2 STEP 1 單一判準（A 表改 inference） |
| x2605.06675 | L0 | L0、L1 或 L2（依推論期規則重讀） | 4.2 STEP 1 單一判準（A 表改 inference） |
| s9 | L0 | L0、L1 或 L2（依推論期規則重讀） | 4.2 STEP 1 單一判準（A 表改 inference） |
| p119 | L0 | L0、L1 或 L2（依推論期規則重讀） | 4.2 STEP 1 單一判準（A 表改 inference） |
| x2606.16939 | L0 | L0、L1 或 L2（依推論期規則重讀） | 4.2 STEP 1 單一判準（A 表改 inference） |
| razor | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| duo | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| stream | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| sparsemm | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| x2602.01901 | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| x2602.03060 | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| x2602.04541 | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| x2605.09681 | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| x2605.14487 | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| x2605.18346 | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| x2606.08302 | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| x2606.24467 | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| x2608.06849 | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| x2608.22704 | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| x2609.03235 | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| x2609.35800 | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| x2610.14754-2 | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| x2611.02230 | L0 | L1 或 L2（生成中每步套用 → L2；只在 prefill → L1） | 4.2 STEP 1 單一判準（KV 固定樣式） |
| bupo-out | L0 | L0（不變：讀數只決定哪一層成為 policy 目標，式子中沒有讀數值） | 4.3 讀數只決定 loss 作用的位置 |
| less | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| s26 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| p35 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| cbdebug | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| saev | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| drift | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| prism | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| prism-rep | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2601.02993 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2601.08828 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2601.11019 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2601.11020 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2601.13548 | L0 | L1（每個 token 各自的讀數，事先在凍結模型上算好） | 4.3 讀數在 loss 或 reward 中、事先算好 |
| x2601.13548-2 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2602.03783-2 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2602.10388 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2602.11079 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2602.11690 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2602.17835 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2602.19416-2 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2602.23947 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2603.08234-2 | L0 | L1 或 L0（生成器或教師上的算子屬狀態相依清單 → L1；只加常數向量 → 依 R2） | 4.5 規則 (2′)（B20） |
| x2603.09056 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2603.11400 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2604.08232-2 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2604.10219 | L0 | L2（training step：reward 每次 rollout 都在當前 policy 上讀所選層的注意力） | 4.3 讀數在 loss 或 reward 中、每步重算 |
| x2604.16197 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2604.16242 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2604.25167 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2605.11887 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2605.18814-2 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2605.24154 | L0 | L1 或 L0（生成器或教師上的算子屬狀態相依清單 → L1；只加常數向量 → 依 R2） | 4.5 規則 (2′)（B20） |
| x2605.27354 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2605.27354-2 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2606.01000 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2606.05165 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2606.06892 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2606.07678 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2606.22700 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0）（另列 B 表「遺忘的階段」：本列依 B15 的例外維持現有 U1（第五批決定 P1），本估計適用；重讀發現讀數直接決定對已訓練模型的梯度更新而改 post-hoc 時依該列重判） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2606.26036 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0）（另列 B 表「遺忘的階段」：本列依 B15 的例外維持現有 U1（第五批決定 P1），本估計適用；重讀發現讀數直接決定對已訓練模型的梯度更新而改 post-hoc 時依該列重判） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2606.29171 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2607.11898 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2607.15081 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2608.24065 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2608.24065-2 | L0 | L1 或 L0（生成器或教師上的算子屬狀態相依清單 → L1；只加常數向量 → 依 R2） | 4.5 規則 (2′)（B20） |
| x2609.02771 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2609.20027 | L0 | L1 或 L0（兩列：丟整筆樣本依資料階段列；遮 token 依「讀數在 loss 中、事先算好」列） | 4.3 資料階段列與 loss 列 |
| x2609.37914 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2609.38342 | L0 | L2（training step：凍結教師在學生每步生成的樣本上重算目標，讀取位於先前寫入的因果下游） | 4.2 STEP 2（B20 凍結教師） |
| x2610.00895 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2610.00895-2 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2610.15336 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2610.18516 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2610.32059 | L0 | L1 或 L0（生成器或教師上的算子屬狀態相依清單 → L1；只加常數向量 → 依 R2）（另列 B 表「遺忘的階段」：本列依 B15 的例外維持現有 U1（第五批決定 P1），本估計適用；重讀發現讀數直接決定對已訓練模型的梯度更新而改 post-hoc 時依該列重判） | 4.5 規則 (2′)（B20） |
| x2610.34005 | L0 | L1 或 L0（生成器或教師上的算子屬狀態相依清單 → L1；只加常數向量 → 依 R2） | 4.5 規則 (2′)（B20） |
| x2610.36755 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2611.04085 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2611.16183 | L0 | L1 或 L0（每個候選資料項各有讀數、再用共用門檻或名次決定 → L1；只依資料集層級統計 → L0） | 4.3 資料階段列（現為 L0 的 mech.01；是否逐項打分待重讀確認） |
| x2603.03326 | L2 | L2（iteration：推論期方法在校準資料上依序建構，每輪在已套用先前寫入的模型或 context 上重算讀數並決定下一輪寫入（trait 輪次：每個 probe 在已被前面 probe steer 的激活上重訓），使用者 2026-11-23 第五批決定 P2；各輪讀數都不在已套用先前寫入的模型或 context 上重算者依推論期算子判定；執行時另有其他 L2 路徑（含同一次前向的逐層路徑 layer、跨 token、跨步或跨輪）時 period 依 4.4 取該時間軸（iteration 只在沒有其他路徑時記，建構輪次寫 π3_detail）；依序建構的輪次不記 retrieval round 或 context round） | 4.2 STEP 2 建構階段的重讀（推論期方法的校準，依序建構） |
| x2605.01699-2 | L2 | L2（layer：推論期方法在校準資料上依序建構，每輪在已套用先前寫入的模型或 context 上重算讀數並決定下一輪寫入（projection round：每移除一個方向後重 fit probe），使用者 2026-11-23 第五批決定 P2，建構階段的重讀本身得 L2；現有資料記執行時多層狀態相依算子（推論時在多層對 residual stream 做固定方向的投影移除）、主結果不生成，前層寫入影響後層讀取 → 依 4.4 iteration 只在沒有其他路徑時記，period 為 layer，建構輪次寫 π3_detail；boundary 仍記「建構階段的重讀：推論期校準依序建構」；各輪讀數都不在已套用先前寫入的模型或 context 上重算者依推論期算子判定；執行時另有其他 L2 路徑（含同一次前向的逐層路徑 layer、跨 token、跨步或跨輪）時 period 依 4.4 取該時間軸（iteration 只在沒有其他路徑時記，建構輪次寫 π3_detail）；依序建構的輪次不記 retrieval round 或 context round） | 4.2 STEP 2 建構階段的重讀（推論期方法的校準，依序建構） |
| x2606.18790-2 | L2 | L2（layer）；只在原模型上一次算好各層讀數者依推論期算子判定 | 4.2 STEP 2 建構階段的重讀（推論期方法的校準） |
| x2608.29458 | L2 | L2（layer：推論期方法在校準資料上依序建構，每輪在已套用先前寫入的模型或 context 上重算讀數並決定下一輪寫入（AL acquisition round：每輪在已套用先前選定 graft 的模型上評估），使用者 2026-11-23 第五批決定 P2，建構階段的重讀本身得 L2；現有資料記執行時多層狀態相依算子（推論時在 5 個 AL 選定層做 graft h − (hᵀv)v + t*v）、主結果不生成，前層寫入影響後層讀取 → 依 4.4 iteration 只在沒有其他路徑時記，period 為 layer，建構輪次寫 π3_detail；boundary 仍記「建構階段的重讀：推論期校準依序建構」；各輪讀數都不在已套用先前寫入的模型或 context 上重算者依推論期算子判定；執行時另有其他 L2 路徑（含同一次前向的逐層路徑 layer、跨 token、跨步或跨輪）時 period 依 4.4 取該時間軸（iteration 只在沒有其他路徑時記，建構輪次寫 π3_detail）；依序建構的輪次不記 retrieval round 或 context round） | 4.2 STEP 2 建構階段的重讀（推論期方法的校準，依序建構） |
| x2609.20722-2 | L2 | L2（iteration：推論期方法在校準資料上依序建構，每輪在已套用先前寫入的模型或 context 上重算讀數並決定下一輪寫入（refinement iteration：最多 5 輪，在已加 hook 的模型上重跑 discovery），使用者 2026-11-23 第五批決定 P2；各輪讀數都不在已套用先前寫入的模型或 context 上重算者依推論期算子判定；執行時另有其他 L2 路徑（含同一次前向的逐層路徑 layer、跨 token、跨步或跨輪）時 period 依 4.4 取該時間軸（iteration 只在沒有其他路徑時記，建構輪次寫 π3_detail）；依序建構的輪次不記 retrieval round 或 context round） | 4.2 STEP 2 建構階段的重讀（推論期方法的校準，依序建構） |
| x2609.34678 | L2 | L2（layer）；只在原模型上一次算好各層讀數者依推論期算子判定 | 4.2 STEP 2 建構階段的重讀（推論期方法的校準） |
| x2610.07996 | L2 | L2（iteration：推論期方法在校準資料上依序建構，每輪在已套用先前寫入的模型或 context 上重算讀數並決定下一輪寫入（curation round：每輪移除 5% demonstration 後 refit、re-rank；寫入的是 context（mech.07），不是模型），使用者 2026-11-23 第五批決定 P2；各輪讀數都不在已套用先前寫入的模型或 context 上重算者依推論期算子判定；執行時另有其他 L2 路徑（含同一次前向的逐層路徑 layer、跨 token、跨步或跨輪）時 period 依 4.4 取該時間軸（iteration 只在沒有其他路徑時記，建構輪次寫 π3_detail）；依序建構的輪次不記 retrieval round 或 context round） | 4.2 STEP 2 建構階段的重讀（推論期方法的校準，依序建構） |
| x2610.07996-2 | L2 | L2（iteration：推論期方法在校準資料上依序建構，每輪在已套用先前寫入的模型或 context 上重算讀數並決定下一輪寫入（acquisition round：每輪在擴大後的 context 上重算；寫入的是 context（mech.07），不是模型），使用者 2026-11-23 第五批決定 P2；各輪讀數都不在已套用先前寫入的模型或 context 上重算者依推論期算子判定；執行時另有其他 L2 路徑（含同一次前向的逐層路徑 layer、跨 token、跨步或跨輪）時 period 依 4.4 取該時間軸（iteration 只在沒有其他路徑時記，建構輪次寫 π3_detail）；依序建構的輪次不記 retrieval round 或 context round） | 4.2 STEP 2 建構階段的重讀（推論期方法的校準，依序建構） |
| x2610.40055-2 | L2 | L2（token：建構階段逐層重估得 L2，執行時每個 hook 的 routing 依當下激活逐 token 計算，有跨 token 路徑，依 4.4 period 取 token 不取 layer） | 4.2 STEP 2 建構階段的重讀（推論期方法的校準） |
| x2608.22363-2 | L0 | L1 或 L2（加上的量隨被寫入的狀態而變，算讀取） | 4.2 STEP 1 單一判準（隨範數縮放的加向量） |
| x2602.11395 | L0 | L1 或 L2（加上的量隨被寫入的狀態而變，算讀取） | 4.2 STEP 1 單一判準（隨範數縮放的加向量） |
| x2605.12765 | L0 | L1 或 L2（加上的量隨被寫入的狀態而變，算讀取；加後縮放回原範數，依 6 節 U2 屬 rotation） | 4.2 STEP 1 單一判準（隨範數縮放的加向量） |
| x2609.38157 | L0 | L1 或 L2（加上的量隨被寫入的狀態而變，算讀取；加後縮放回原範數，依 6 節 U2 屬 rotation） | 4.2 STEP 1 單一判準（隨範數縮放的加向量） |
| x2606.07473 | L0 | L0、L1 或 L2（寫入量隨當下狀態而變 → 算讀取，依 4.3 推論期狀態相依算子列：只在一處做一次 → L1，多層或逐 token → L2；寫入量與當下狀態無關 → 依 4.5 規則 (3)） | 4.2 STEP 1 單一判準（待確認是否狀態相依） |
| x2610.13997 | L0 | L0、L1 或 L2（寫入量隨當下狀態而變 → 算讀取，依 4.3 推論期狀態相依算子列：只在一處做一次 → L1，多層或逐 token → L2；寫入量與當下狀態無關 → 依 4.5 規則 (3)） | 4.2 STEP 1 單一判準（待確認是否狀態相依） |
| x2606.19946 | L0 | L0、L1 或 L2（寫入量隨當下狀態而變 → 算讀取，依 4.3 推論期狀態相依算子列：只在一處做一次 → L1，多層或逐 token → L2；寫入量與當下狀態無關 → 依 4.5 規則 (3)） | 4.2 STEP 1 單一判準（待確認是否狀態相依） |
| x2607.00946 | L0 | L0、L1 或 L2（寫入量隨當下狀態而變 → 算讀取，依 4.3 推論期狀態相依算子列：只在一處做一次 → L1，多層或逐 token → L2；寫入量與當下狀態無關 → 依 4.5 規則 (3)） | 4.2 STEP 1 單一判準（待確認是否狀態相依） |
| x2607.00946-2 | L0 | L0、L1 或 L2（寫入量隨當下狀態而變 → 算讀取，依 4.3 推論期狀態相依算子列：只在一處做一次 → L1，多層或逐 token → L2；寫入量與當下狀態無關 → 依 4.5 規則 (3)） | 4.2 STEP 1 單一判準（待確認是否狀態相依） |
| knowbias | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| pasta | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| s41 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| p125a | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| p23 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| devils | L0 | L1 或 L2（依 4.3 推論期狀態相依算子列） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| cram | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| sac | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| alphasteer | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2601.11019-2 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2601.21900 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2602.04428 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2602.09528 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2603.18523-3 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2603.19028-2 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2603.20795 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2603.22094 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2603.23934 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2604.00983 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2604.11867 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2604.18880 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2604.22345 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2605.10622 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2605.11808 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2605.12122 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2605.13156 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2605.21980 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2605.28543 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2606.08454 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2606.15821 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2606.29431 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2607.03936 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2607.10226 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2609.00667-2 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2609.38802 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2609.38810 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2609.38810-2 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2609.39625-2 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2610.11469 | L0 | L1 或 L2（依 4.3 推論期狀態相依算子列） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2610.11986-2 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2610.15227 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2610.15227-2 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2611.07778 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2611.18514-2 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| x2611.25119 | L0 | L1 或 L2（狀態相依算子：只在一處做一次 → L1；多層或逐 token → L2） | 4.2 STEP 1 單一判準（其他狀態相依算子） |
| nullu | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| lieq | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| mixqvit | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| superw | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| s143 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| p127 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| p129 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| p27 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| p38 | L0 | L2（layer 或 iteration：作業內在已部分編輯的模型上重讀並決定後續寫入，4.2 STEP 2 post-hoc 作業內） | 4.3 post-hoc 列（edit_read = per-unit） |
| p47 | L0 | L2（layer 或 iteration：作業內在已部分編輯的模型上重讀並決定後續寫入，4.2 STEP 2 post-hoc 作業內） | 4.3 post-hoc 列（edit_read = per-unit） |
| p49a | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| p50 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| p88 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| p122 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| r3-rm | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| r3-sel | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| p139 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| p140 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| spin | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| pmet | L0 | L0、L1 或 L2（讀數可能來自其他模型，或寫入不依該次讀取 → L0；依 B03 檢查是否逐請求讀取 → L1；作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列 |
| multedit | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| led | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| delman | L0 | L0、L1 或 L2（讀數可能來自其他模型，或寫入不依該次讀取 → L0；依 B03 檢查是否逐請求讀取 → L1；作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列 |
| msurgery | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| pisces | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| safepatching | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| cpe | L0 | L2（iteration：作業內在已部分編輯的模型上重讀並決定後續寫入，4.2 STEP 2 post-hoc 作業內） | 4.3 post-hoc 列（edit_read = per-unit） |
| capprune | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| lrp-comp | L0 | L0、L1 或 L2（讀數可能來自其他模型，或寫入不依該次讀取 → L0；依 B03 檢查是否逐請求讀取 → L1；作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列 |
| x2601.06163 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2601.17086 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2601.21709-2 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2602.02195 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2602.09870 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2602.20207 | L0 | L0、L1 或 L2（讀數可能來自其他模型，或寫入不依該次讀取 → L0；依 B03 檢查是否逐請求讀取 → L1；作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列 |
| x2602.23400 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2603.03324 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2603.03324-2 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2603.14219 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2603.14343 | L0 | L2（edit round：多層設定的更新式含先前編輯留下的 K_p，方法規定連續編輯；4.3 連續編輯列） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2603.15518 | L0 | L0、L1 或 L2（讀數可能來自其他模型，或寫入不依該次讀取 → L0；依 B03 檢查是否逐請求讀取 → L1；作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列 |
| x2603.17809 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2603.23268 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2604.00443 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2604.08284 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2604.16076 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2604.27401 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2605.03258-2 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2605.27997-2 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2605.28649 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2605.31124 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2606.02398 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2606.03924 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2606.20419 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2607.01978-2 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2607.05355 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2607.11327 | L0 | L2（layer 或 iteration：作業內在已部分編輯的模型上重讀並決定後續寫入，4.2 STEP 2 post-hoc 作業內） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2607.17568 | L0 | L0、L1 或 L2（讀數可能來自其他模型，或寫入不依該次讀取 → L0；依 B03 檢查是否逐請求讀取 → L1；作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列 |
| x2607.28319 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2608.14894-2 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2608.15940 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2608.18093 | L0 | L2（iteration：作業內在已部分編輯的模型上重讀並決定後續寫入，4.2 STEP 2 post-hoc 作業內） | 4.3 post-hoc 列 |
| x2609.00051 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2609.00051-2 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2609.00689 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2609.32355-2 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2609.32720 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2609.34184 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2609.36813-2 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2610.18674 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2610.24367 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2610.29555 | L0 | L0、L1 或 L2（讀數可能來自其他模型，或寫入不依該次讀取 → L0；依 B03 檢查是否逐請求讀取 → L1；作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列 |
| x2610.32866 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2610.35530 | L0 | L0、L1 或 L2（讀數可能來自其他模型，或寫入不依該次讀取 → L0；依 B03 檢查是否逐請求讀取 → L1；作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列 |
| x2611.10056 | L0 | L0、L1 或 L2（讀數可能來自其他模型，或寫入不依該次讀取 → L0；依 B03 檢查是否逐請求讀取 → L1；作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列 |
| x2611.10279 | L0 | L0、L1 或 L2（讀數可能來自其他模型，或寫入不依該次讀取 → L0；依 B03 檢查是否逐請求讀取 → L1；作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列 |
| x2611.10974 | L0 | L0、L1 或 L2（讀數可能來自其他模型，或寫入不依該次讀取 → L0；依 B03 檢查是否逐請求讀取 → L1；作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列 |
| x2611.22234 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2611.22564 | L0 | L1 或 L2（作業內在已部分編輯的模型上重讀 → L2，4.2 STEP 2） | 4.3 post-hoc 列（edit_read = per-unit） |
| x2607.19894 | L2 | L2（layer 或 iteration：作業內在已部分編輯的模型上重讀並決定後續寫入，4.2 STEP 2 post-hoc 作業內） | 4.2 STEP 2 post-hoc 作業內重讀（posthoc-in-operation-reread 影響清單） |
| x2610.05277 | L1 | L2（iteration：作業內在已部分編輯的模型上重讀並決定後續寫入，4.2 STEP 2 post-hoc 作業內） | 4.2 STEP 2 post-hoc 作業內重讀（posthoc-in-operation-reread 影響清單） |
| x2606.01610-2 | L2 | L2（edit round：多層設定的更新式含先前編輯留下的 K_p，方法規定連續編輯；4.3 連續編輯列） | 4.2 STEP 2 post-hoc 作業內重讀（posthoc-in-operation-reread 影響清單） |
| x2602.19967 | L2 | L2（iteration：同一次剪枝作業內的迭代重讀；4.2 STEP 2 post-hoc 作業內、4.4） | 4.2 STEP 2 post-hoc 作業內重讀（posthoc-in-operation-reread 影響清單） |
| x2608.25581 | L2 | L1（人拿到的只是重算的任務輸出或標籤、不是讀數 → L1，once per case；4.3 人在迴路列） | 4.3 人在迴路列（posthoc-in-operation-reread 影響清單） |
| x2605.14075 | L2 | L2（iteration：同一次剪枝作業內的迭代重讀；4.2 STEP 2 post-hoc 作業內、4.4） | 4.2 STEP 2 post-hoc 作業內重讀（posthoc-in-operation-reread 影響清單） |
| wagle | L0 | L1 或 L2（U1 依 A 表改 post-hoc：讀數在被編輯的模型上（含待遺忘集合與 retain 資料）算出 → edit_read = per-unit → L1；作業內在已部分編輯的模型上重讀並決定後續寫入 → L2（iteration 或 layer），4.2 STEP 2 post-hoc 作業內） | 4.3 post-hoc 列（A 表依第四批決定 D3 改 post-hoc） |
| p134 | L1 | L1 或 L2（layer 或 iteration；作業內在已部分編輯的模型上重讀，含沿用方法的逐層程序 → L2） | 4.2 STEP 2 post-hoc 作業內重讀 |
| p149 | L1 | L1 或 L2（layer 或 iteration；作業內在已部分編輯的模型上重讀，含沿用方法的逐層程序 → L2） | 4.2 STEP 2 post-hoc 作業內重讀 |
| fidal | L1 | L1 或 L2（layer 或 iteration；作業內在已部分編輯的模型上重讀，含沿用方法的逐層程序 → L2） | 4.2 STEP 2 post-hoc 作業內重讀 |
| x2604.05876 | L1 | L1 或 L2（layer 或 iteration；作業內在已部分編輯的模型上重讀，含沿用方法的逐層程序 → L2） | 4.2 STEP 2 post-hoc 作業內重讀 |
| x2605.14750 | L1 | L1 或 L2（layer 或 iteration；作業內在已部分編輯的模型上重讀，含沿用方法的逐層程序 → L2） | 4.2 STEP 2 post-hoc 作業內重讀 |
| x2605.24932 | L1 | L1 或 L2（layer 或 iteration；作業內在已部分編輯的模型上重讀，含沿用方法的逐層程序 → L2） | 4.2 STEP 2 post-hoc 作業內重讀 |
| x2605.29826 | L1 | L1 或 L2（layer 或 iteration；作業內在已部分編輯的模型上重讀，含沿用方法的逐層程序 → L2） | 4.2 STEP 2 post-hoc 作業內重讀 |
| x2606.01053 | L1 | L1 或 L2（layer 或 iteration；作業內在已部分編輯的模型上重讀，含沿用方法的逐層程序 → L2） | 4.2 STEP 2 post-hoc 作業內重讀 |
| x2607.05355-s2 | L1 | L1 或 L2（layer 或 iteration；作業內在已部分編輯的模型上重讀，含沿用方法的逐層程序 → L2） | 4.2 STEP 2 post-hoc 作業內重讀 |

## D. 機制試算（套用 A 表後）

| 類別 | 數量 |
|---|---|
| mech.01 | 78 |
| mech.02 | 131 |
| mech.03 | 87 |
| mech.04 | 104 |
| mech.05 | 625 |
| mech.06 | 121 |
| mech.07 | 65 |
| mech.08 | 36 |
| 合計（拆列的 loop 每列各計一次） | 1247 |
| 仍無法歸類 | 0  |

## E. 讀數邊界（R1，逐列）

「梯度的用途」依 3 節優先規則第 1 條：用方向、probe 或特徵的輸出對輸入或內部狀態求梯度，梯度值被當作分數、用來排序、加權、挑選或遮罩輸入或內部單位 → read.01，R1b 記該方向、probe 或特徵的類別；梯度只用來決定 steering 或最佳化的方向，或當作局部線性映射 → R1 取該方向、probe 或特徵的類別，R1b read.01；歸因值落在方向、probe 或特徵本身 → R1 取被歸因對象的類別，方法記 R1b。「read.04 的範圍」依 3 節 read.04（限有標籤群組（兩組或以上）之間的對比，沒有擬合分類參數；以有標籤類別平均為中心的最近中心距離不論類別數，使用者 2026-11-23 第四批決定 D1；群組由標籤界定即可，不論標籤來源，含模型產生的 pseudo-label，第五批決定 P5 (1)）。「read.04 的範圍（第五批決定）」依使用者 2026-11-23 第五批決定 P5：群組由標籤界定即可，不論標籤來源（含 pseudo-label）；對有標籤群組的中心只算相似度或距離、沒有最近中心決策時，用到兩個以上有標籤群組的中心 → read.04，只用單一有標籤群組的中心 → read.10，以擬合的高斯模型的 posterior 當分類器 → read.05；在有標籤群組內做無監督分群（K-means 等）再取最近中心 → read.04。

| loop id | 邊界類型 | 現有 R1 | 判定 | 依據規則 | 重讀 |
|---|---|---|---|---|---|
| x2608.28233 | 梯度的用途 | loops_v6.json：read.07／R1b read.01；loops.json：gradient / perturbation attribution | read.07，R1b read.01（梯度歸因值落在 SAE 特徵本身 → R1 取被歸因對象的類別，方法記 R1b） | 3 節優先規則第 1 條（R1-gradient-score-vs-direction） |  |
| x2610.17713-2 | 梯度的用途 | loops_v6.json：read.07／R1b read.01；loops.json：gradient / perturbation attribution | read.07，R1b read.01（梯度歸因值落在 SAE 特徵本身 → R1 取被歸因對象的類別，方法記 R1b） | 3 節優先規則第 1 條（R1-gradient-score-vs-direction） |  |
| x2602.17560 | 梯度的用途 | loops_v6.json：read.01／R1b read.06；loops.json：nonlinear probe | 重讀：梯度值被當作分數，用來排序、加權、挑選或遮罩輸入或內部單位 → read.01，R1b 記該方向、probe 或特徵的類別；梯度只用來決定 steering 或最佳化的方向，或當作局部線性映射 → R1 取該方向、probe 或特徵的類別，R1b read.01 | 3 節優先規則第 1 條（R1-gradient-score-vs-direction） | 是 |
| x2601.05547 | 梯度的用途 | loops_v6.json：read.01／R1b read.06；loops.json：nonlinear probe + gradient / perturbation attribution | 重讀：梯度值被當作分數，用來排序、加權、挑選或遮罩輸入或內部單位 → read.01，R1b 記該方向、probe 或特徵的類別；梯度只用來決定 steering 或最佳化的方向，或當作局部線性映射 → R1 取該方向、probe 或特徵的類別，R1b read.01 | 3 節優先規則第 1 條（R1-gradient-score-vs-direction） | 是 |
| x2611.01513 | 梯度的用途 | loops_v6.json：read.07；loops.json：sparse dictionary + gradient / perturbation attribution or Clarity Score | 重讀：梯度值被當作分數，用來排序、加權、挑選或遮罩輸入或內部單位 → read.01，R1b 記該方向、probe 或特徵的類別；梯度只用來決定 steering 或最佳化的方向，或當作局部線性映射 → R1 取該方向、probe 或特徵的類別，R1b read.01 | 3 節優先規則第 1 條（R1-gradient-score-vs-direction） | 是 |
| x2605.17231 | 梯度的用途 | loops_v6.json：read.01／R1b read.04；loops.json：gradient / perturbation attribution | 重讀：梯度值被當作分數，用來排序、加權、挑選或遮罩輸入或內部單位 → read.01，R1b 記該方向、probe 或特徵的類別；梯度只用來決定 steering 或最佳化的方向，或當作局部線性映射 → R1 取該方向、probe 或特徵的類別，R1b read.01 | 3 節優先規則第 1 條（R1-gradient-score-vs-direction） | 是 |
| x2603.15226 | 梯度的用途 | loops_v6.json：read.07／R1b read.01；loops.json：sparse dictionary + gradient / perturbation attribution | read.07（確認；歸因值落在 transcoder 特徵本身 → R1 取被歸因對象的類別，方法記 R1b） | 3 節優先規則第 1 條（R1-gradient-score-vs-direction） |  |
| x2603.15226-2 | 梯度的用途 | loops_v6.json：read.07／R1b read.01；loops.json：sparse dictionary + gradient / perturbation attribution | read.07（確認；歸因值落在 transcoder 特徵本身 → R1 取被歸因對象的類別，方法記 R1b） | 3 節優先規則第 1 條（R1-gradient-score-vs-direction） |  |
| x2602.12026 | 梯度的用途 | loops_v6.json：read.07／R1b read.01；loops.json：sparse dictionary + gradient / perturbation attribution | read.07（確認；歸因值落在 transcoder 特徵本身 → R1 取被歸因對象的類別，方法記 R1b） | 3 節優先規則第 1 條（R1-gradient-score-vs-direction） |  |
| dial-filt | read.04 的範圍 | loops_v6.json：read.10；loops.json：internal statistics | read.04（以有標籤類別平均為中心的最近中心距離，不論類別數；中心是 zero-shot pseudo-label 群平均與類別文字 embedding 的加權和；群組由標籤界定即可，不論標籤來源，含模型產生的 pseudo-label（使用者 2026-11-23 第五批決定 P5 (1)）；R3 form 依 6 節 R3 改記 contrastive samples，producer 依標籤來源（pseudo-label 由模型產生）；由重標處理，不改資料檔） | 3 節 read.04、優先規則「依讀數的定義分類」(5)（使用者 2026-11-23 第四批決定 D1）、第五批決定 P5 (1) |  |
| x2608.22363 | read.04 的範圍 | loops_v6.json：read.10／R1b read.04；loops.json：internal statistics | read.04（以有標籤類別平均為中心的最近中心距離，不論類別數；由重標處理，不改資料檔）；R1b 記 none：決定寫入值的 group-mean shift 方向與 R1 同屬 read.04，不另記同類的次值（依主值規則第 5 條另有其他類別的讀數時記該類） | 3 節 read.04、優先規則「依讀數的定義分類」(5)（使用者 2026-11-23 第四批決定 D1） |  |
| x2602.04925 | read.04 的範圍（第五批決定） | loops_v6.json：read.10／R1b read.08；loops.json：internal statistics | read.04（當下 hidden state 與失敗、成功兩個有標籤 centroid 鍵的 cosine 相似度，進入連續分數、沒有最近中心決策：用到兩個以上有標籤群組的中心 → read.04，P5 (2)；R1b read.08 不變；R3 form 已是 contrastive samples；由重標處理，不改資料檔） | 3 節 read.04、read.05、read.10、優先規則「依讀數的定義分類」(5)（使用者 2026-11-23 第五批決定 P5） |  |
| x2603.03163 | read.04 的範圍（第五批決定） | loops_v6.json：read.10；loops.json：internal statistics | 重讀：到 unsafe centroid 的 Mahalanobis 距離（shrinkage precision）與同一高斯模型的 unsafe posterior，以門檻 gate；依主結果所用的 gate 判定（P5 (2)）：只用 unsafe 單一有標籤群組的中心的距離 → read.10；以標籤擬合的高斯模型的 posterior 當分類器 → read.05（R3 依 6 節 R3：在逐筆標籤上擬合 → annotation／score） | 3 節 read.04、read.05、read.10、優先規則「依讀數的定義分類」(5)（使用者 2026-11-23 第五批決定 P5） | 是 |
| x2606.00011 | read.04 的範圍（第五批決定） | loops_v6.json：read.10；loops.json：internal statistics | 重讀：各類 median centroid 與 kNN 鄰域（label-supervised UMAP 上）給人預覽；各類 centroid 用到兩個以上有標籤群組的中心 → read.04（P5 (2)，R3 form 依 6 節 R3 加記 contrastive samples）；kNN 當分類器 → read.06；重讀確認 kNN 鄰域與 label-supervised UMAP 在決定中的角色，依 3 節主值規則取 R1 主值（同篇 loops_v6.json 的拆列 x2606.00011-s2 同此） | 3 節 read.04、read.05、read.10、優先規則「依讀數的定義分類」(5)（使用者 2026-11-23 第五批決定 P5） | 是 |
| x2609.02089-2-s2 | read.04 的範圍（第五批決定） | loops_v6.json：read.10／R1b read.04；loops.json： | read.04（在正、負有標籤群組內各做 K-means，再取當下激活最近的 centroid（nearest-cluster）：決策是有標籤群組之間的對比，分群只提供每類多個原型 → read.04，P5 (3)）；R1b 比照本表 x2608.22363 記 none（被選的方向池是 centroid 差，與 R1 同屬 read.04）；由重標處理，不改資料檔 | 3 節 read.04、read.05、read.10、優先規則「依讀數的定義分類」(5)（使用者 2026-11-23 第五批決定 P5） |  |
