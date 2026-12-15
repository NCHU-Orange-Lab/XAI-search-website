# 分類標準與可參考設計（文獻搜尋結果，2026-11-23）

五個方向各一個代理搜尋、另一個代理逐條打開來源核對（123 個來源：成立 101、部分成立 20、無法驗證 2）。原始紀錄：`handoff/checks/refs_r22/*.json`（含 URL 與核對意見）。

## 結論：沒有公認的分類標準
- 正式標準只有一份在分類 explainability 方法：ISO/IEC TS 6254:2025（JTC 1/SC 42，Technical Specification，2025-09-05 發布）。它的分類自稱 non-exhaustive，軸是利害關係人目標、解釋需求、解釋形式、技術方法與限制，全都是「給人看的解釋」；公開摘要與預覽沒有涵蓋把解釋回饋去改模型。
- 其他標準分類的是別的東西：ISO/IEC 12792:2025（要揭露哪些資訊）、IEEE 7001-2021（對各類利害關係人的透明度等級）、IEEE P2976（可解釋程度，仍是 Active PAR、未發布）、IEEE 2894-2024（指南，方法類型清單不公開）、NIST IR 8312（四原則）。SC 42 的在研清單沒有 explainability 項目（2026-11-22 查）。
- 控制術語的正式來源：IEC 60050-351:2013（國際電工詞彙 Part 351），有 closed-loop control（feedback control）與 open-loop control 兩個詞條；詞條全文代理沒讀到（網站 403），引用前要查實。
- 被引用最多的 XAI 分類都是綜述，不是標準：Arrieta et al. 2020（Semantic Scholar 約 10,500 次）、Guidotti et al. 2018、Adadi & Berrada 2018（各約 5,700 次）。Speith（FAccT 2022）整理 XAI 分類法後的結論是：彼此競爭，沒有單一一種夠用。
- 「用 interpretability 改模型」沒有跨社群公認的分類；各子社群各有綜述，連社群內部都不一致：knowledge editing 有三種互不相容的最上層分法（Yao 2023：保留或修改參數；Wang 2024：外部記憶、全域最佳化、局部修改；Zhang 2024：認知階段），同一個 MEND 在不同綜述歸到不同類；unlearning 綜述也各用技術家族、model-based vs input-based、階段、removal vs suppression 不同的分法。
- 依「閉環／開環」分類介入方法：沒有任何標準或綜述這樣做。2025–2026 的方法論文各自使用這組詞、彼此矛盾：Nguyen et al.（ICLR 2026）把固定的 difference-in-means steering 稱為 state-feedback P controller；ODESteer（ICLR 2026）說 CAA、ITI 的固定方向等於開環；A-LQR（ICML 2026）說 PID Steering 因訊號離線算好而等於開環。

## 可參考的設計
### 整體結構
- NIST AI 100-2 E2025（Adversarial ML 的分類與術語）：鄰近領域的政府分類。主分類加多個 facet（生命週期階段、攻擊目標、能力、知識），每個類別有穩定、不帶語意的代號 → 可借來做「階段 × 改哪裡」加標籤，並用穩定代號避免撞號。
- Faceted classification（Hjørland，ISKO Encyclopedia）：可複選標籤就是 facet。檢驗：每個 facet 只用一個分類特徵；第五版主軸用了兩個（何時、改哪裡），要拆成兩個 facet 或說明合併的理由。
- Nickerson, Varshney & Muntermann（EJIS 2013，約 1,290 次引用）的分類建構法：先定 meta-characteristic（這裡是「機制」），每個維度內互斥、整體涵蓋，並有簡潔、穩健、可擴充等結束條件；Kundisch et al. 的更新版要求不互斥時逐維說明理由。Usman et al.（軟體工程 270 個分類）發現 86.5% 沒寫出分類程序 → 第五版應公開推導規則。
- Nauta et al.（ACM CSUR 2023，Co-12）：明說每個維度可複選、數量加總不等於 100%、並報告標註一致性 → 社群標籤的寫法先例。
- Parasuraman, Sheridan & Wickens（2000）：自動化分四個功能階段（取得資訊、分析、決策、執行），每個階段各有自動化等級 → 對應 R、π、U，可逐階段記錄是人還是自動。
- SAE J3016（自駕等級）：等級依設計意圖定義、指定到每個功能而不是整台車 → 第五版已是每個 loop 標一個閉合度。
- Krupitzer et al.（self-adaptive systems 分類，5W+1H：when／why／where／what／who／how）：軟體工程的回饋迴圈分類，結構和「何時 × 改哪裡」相近。

### 和第五版機制主軸對得上的綜述
- Orgad et al., Position: Interpretability Can Be Actionable（ICML 2025 Actionable Interpretability workshop 主辦人所寫）：列出的槓桿點（資料篩選、模型輸入、訓練決策、直接控制）幾乎一一對應第五版的類別。
- Weber et al.（Information Fusion 2023）：loss（§3.3）與 gradient（§3.4）分開 → 對應 train-objective 與 train-constraint；§3.5 改模型 → posthoc-edit 加壓縮。
- Lertvittayakumjorn & Toni（TACL 2021）：更新對象分 model／data／training，流程分一次或反覆 → 對應機制主軸與閉合度。
- Gao et al.（ACM CSUR 2024）：global vs local guidance 就是 R2（也證實網頁第 08 節的說法自相矛盾）。
- Liang et al. 可控文字生成綜述：推論期分 prompt engineering／latent space manipulation／decoding-time intervention → 對應 infer-input／infer-internal／infer-output；Si et al.（2026）也分 input／internal／output。
- Qiu et al. unlearning 綜述：階段 ×（怎麼更新、改哪些參數）— 和第五版最相容。
- Han et al. PEFT 綜述（TMLR 2024，約 1,190 次）：依讀數選 mask 的 selective PEFT 就是 train-constraint；Fish-Dip 每個訓練週期重算 mask 是 L2 的例子。
- KV cache 綜述（Li et al.）：static vs dynamic selection → infer-kv 的 L1 與 L2。
- Welleck et al. 解碼綜述：token-level vs sequence-level，可當 infer-output 的第二層。
- Ren et al. SoK（unlearning）：removal vs suppression，可當 C3、C6 的結果標籤。
- Bartoszcze et al.（RepE 綜述）的「constant vs dynamic」與 Wehner et al. 的 dynamic activation steering：社群裡最接近 π3 的說法，但不分 L1 與 L2。
- Korbak et al.（2025，CoT monitorability）：把讀數造成的優化壓力分成 direct／indirect 等級 → 可核對 U6。

### 閉合度（控制理論來源）
- Åström & Murray, Feedback Systems：系統在迴路中互相連成環就是閉環；u = −Kx 的狀態回饋即使 K 是固定的也是閉環 → 支持「每層或每個 token 都做的固定算子算 L2」。
- Murray, Optimization-Based Control（receding horizon control）：從一次量測解出的最佳化控制是開環軌跡；回饋來自用新量測重新求解，不是求解器內部的迭代 → 支持 L1；也**挑戰第五版第 2 點**（見下）。
- Gammelli et al., Principles of Robot Autonomy（Stanford）：u*(t) = l(x(t0), t) 依量到的初始狀態計算，仍是開環 → 支持 L1 的命名。
- E, Han & Li（2019，深度學習的 mean-field optimal control）：權重是控制量；併進權重的是開環控制，執行時依激活計算的算子是狀態回饋 → 支持「功能相同、實作不同就標不同」的處理。
- Bertsekas（Dynamic Programming 講義）：確定性問題中開環和閉環一樣好 → 單次確定性前向傳遞裡，L2 的好處只來自模型不準。

## 對第五版的影響
1. **第 2 點要修**：單次介入內部的迭代最佳化，如果每次迭代只在被改過的向量上重算 probe 或 value 函數、沒有重跑模型，照 MPC 的說法是在「算一個開環控制」，應標 L1；只有迭代時真的重跑模型、在新狀態上重讀（iterative learning control 的情形），或在逐 token／逐層傳下去後再讀，才是 L2。第五版原本把 15 個這類 loop 全改 L2，需逐列判定。
2. 頁面要明說立場：文獻對「閉環」用法互相矛盾；本 survey 依 IEC 60050-351 與 Åström & Murray 的定義（引用前查實詞條全文）。
3. 主軸用了兩個特徵（何時、改哪裡），依 faceted classification 的檢驗，要拆成兩個 facet，或說明合併成 8 類的理由。
4. 類別與標籤改用穩定代號（NIST AI 100-2 的做法），公開推導規則與邊界列。
5. 可能漏收：Nguyen et al. 2510.04309（ICLR 2026）、CTRL-STEER（2606.00269，CVPR 2026 workshop）、Fallah et al.（2611.06418）都不在表中，也不在第二十輪的篩選清單；是否符合收錄條件還沒讀原文確認。
