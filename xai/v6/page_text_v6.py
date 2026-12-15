"""第六版網頁的文字替換（建置代理 B，文字）。規格：handoff/checks/r23_page/PAGE_V6.md；設計：handoff/design_v6_2026-11-23.md。

用法（integrate_v6.py）：
    import page_text_v6
    s = page_text_v6.apply(s)      # s = xai/index.v3.html 的內容

apply(s) 依 REPLACEMENTS 的順序做精確字串替換；每條的 old 在當下的 s 中必須恰好出現一次，否則 AssertionError。
請在節號重編（05→06、06→07、07→08、08→09）與插入第 05 節之前或之後呼叫都可以：本檔不碰任何 <h2> 的節號，
也不碰第 04 節、舊第 06 節（屬性框架）的文字與 ATTR／DERIVED／RULES／PILOT 陣列、LAYERS 的 3B 群組、</style>、
</main> 之後的 <script> 開頭、papers.js 的注入點。

本檔涵蓋（建置代理 B 的範圍）：頁首導言；第 00 節（圖上的層次標籤、右側對照表、迴圈圖說明）；第 01 節（六條收錄
條件）；第 02 節（整節改寫成控制理論的定義與判定程序，含暖氣比喻、STEP 0–3、單一讀取判準、
三題測驗與結果文字、period 分頁、玩具折線圖的 L0 線與說明、依實作與依功能、不代表好壞、文獻用法不一致的立場、
推論期與訓練期閉環）；第 03 節導言與 LAYERS 第一層、第二層、第三層標頭與 3A 的字串（代號改為 S1–S7、Q1–Q5、
H1–H4，新增 S7）；舊第 05 節（相鄰但不收錄）導言；舊第 07 節（既有綜述）的導言、SURVEYS 陣列、分類軸說明卡、
新增社群用語對照表（COMM 陣列與 #comm-table）；W 引用表（GA2M、Zhang et al. 與新增文獻）。

給建置代理 A 的注意事項：
- 本檔把舊 integrate.py 第 3、7 步會替換的字串都改掉了（第 00 節「閉合度（屬性框架 #5）…」「優化適應壓力（屬性框架 #6）」、
  第 02 節「（屬性框架 #6 的…）」、舊第 07 節「#5 讀出時機與閉合度…」、第 01 節「只用外部提供的標籤…」、SURVEYS 的 #N 對照）。
  integrate_v6.py 不要再對這些舊字串做替換。
- 路線圖代號已改名：元素 id 由 L1.1–L6.2 改為 S1.1–S6.2（另有 S7.1、S7.2），M1–M5 改為 Q1–Q5，U1–U4 改為 H1–H4；
  group id 也改為 S1–S7、Q。3B 機制卡上的「訊號來源」若用 C("…") 連到第一層，請用新的 S 代號。
- 第一層、3A 卡片以 C("mech.01")…C("mech.08") 連到 3B 機制卡，所以 3B 卡片的 id 請用 "mech.01"–"mech.08"。
- 文字中的節號依舊 integrate.py 的重編：05 逐篇標註、06 相鄰但不收錄、07 分類標準（屬性框架）、08 既有綜述、09 引用文獻；
  連到這些節時另附錨點（#s-adj、#s-attr、#s-closure、#s-papers）。
- 第 03 節導言的舊新代號對照表必須寫出舊代號 C1–C8、L1–L6、M1–M5、U1–U4；這張表包在 <!--legacy-->…<!--/legacy--> 標記中，
  check_build_v6.py 檢查殘留舊代號時會排除。
- 新增的 id：comm-table（舊第 07 節，由本檔加的 COMM 繪製程式填入）。其餘 getElementById 用到的 id 全部保留。
"""

REPLACEMENTS = [
    # ---- header-lead（頁首）
    ('header-lead',
'''  <p class="lead">這份 survey 整理 2024–2026 年把可解釋性訊號回饋給模型的論文：從模型內部讀出訊號（readout R），由規則、人或另一個模型決定怎麼用（controller π），再介入模型、輸入或輸出（intervention U）。改過的模型若再被讀一次，就是閉環。</p>
  <p><b>主體是第 05 節</b>的逐篇標註表（R × π × U × M，每列附實驗、發現的問題與解決的問題）。第 00–02 節定義迴圈、收錄條件與閉合度，第 04 節是路線 × 閉合度矩陣，第 07 節是標註手冊與一致性檢驗，第 08 節比較既有綜述的分類方式。第 03 節的三層路線圖（含只給人看、不回饋模型的路線）與第 06 節的相鄰研究是背景脈絡。 <a class="chip" href="#s-papers">跳到第 05 節</a></p>''',
'''  <p class="lead">這份 survey 整理 2024–2026 年把可解釋性訊號回饋給模型的論文。每篇論文拆成一個或多個 loop：從模型本身的計算讀出訊號（梯度、激活、注意力、權重，或由監控器讀的 CoT；readout R），由規則、人或另一個模型決定怎麼用（controller π），再寫入模型、訓練、輸入或輸出（intervention U）。</p>
  <p>分類標準是第六版（v6.0-draft5）。兩個主分類是<b>機制</b>（讀數決定的改動直接寫進哪裡、在哪個階段；mech.01–mech.08）與<b>讀數</b>（讀數類別 R1；read.01–read.13）。<b>閉合度</b> π3 是交叉軸：L0、L1 是開環，L2 是閉環，照控制理論判定。<b>社群視圖</b> view.01–view.09 是預先定義的篩選條件，讓讀者照熟悉的社群名稱找文獻；視圖可以重疊，不是分類面向。</p>
  <p><b>主體是第 04 章的論文檢索資料庫</b>。每列附分類代號、實驗結果與限制。第 02 章說明分類與判定規則，第 05 章可依篩選查看圖表，第 06 章整理全樣本規律、規避風險與排除紀錄。第 07 章介紹 XAI 背景與既有綜述，第 08 章呈現一致性檢驗與參考文獻。 <a class="chip" href="#s-papers">查論文與實驗證據</a></p>'''),
    # ---- s00-intro（00）
    ('s00-intro',
'''  <p>任何「讀出模型內部訊號、再拿來改模型」的方法，都能拆成三步：讀出、決定、介入。整張地圖的三層，正好對應這個迴圈的不同位置；開環還是閉環，則看最後那條「回到讀出」的箭頭有沒有接上。</p>''',
'''  <p>任何「讀出模型本身的計算、再拿來改模型」的方法，都能拆成三步：讀出、決定、介入（寫入）。第 04 章的每一列就是一個這樣的 loop。整張地圖的三層，正好對應這個迴圈的不同位置；開環還是閉環，則看最後那條「回到讀出」的箭頭有沒有接上。</p>'''),
    # ---- s00-svg-readout-label（00）
    ('s00-svg-readout-label',
'''          <text class="sub" x="315" y="70" text-anchor="middle">第一層：L1–L6</text>''',
'''          <text class="sub" x="315" y="70" text-anchor="middle">第一層：S1–S7</text>'''),
    # ---- s00-svg-intervention-label（00）
    ('s00-svg-intervention-label',
'''          <text class="sub" x="85" y="244" text-anchor="middle">第三層：3B（C1–C8）</text>''',
'''          <text class="sub" x="85" y="244" text-anchor="middle">3B：mech.01–mech.08</text>'''),
    # ---- s00-svg-controller-label（00）
    ('s00-svg-controller-label',
'''          <text id="l-ctrl2" x="325" y="160" class="sub">（M1–M5）</text>''',
'''          <text id="l-ctrl2" x="325" y="160" class="sub">（Q1–Q5）</text>'''),
    # ---- s00-map-table（00）
    ('s00-map-table',
'''      <tr><td><b>Readout R</b>：從模型讀出訊號</td><td>第一層 L1–L6：訊號從哪裡來（attribution、probe、SAE、circuit、training data attribution、CoT）</td></tr>
      <tr><td><b>訊號可不可信</b>：R 讀到的東西是不是真的</td><td>第二層 M1–M5：faithfulness、robustness 與 obfuscation 風險、理論邊界、human factors、法規</td></tr>
      <tr><td><b>Controller π 與 Intervention U</b>：拿訊號做什麼</td><td>第三層：給人用就是 3A（U1–U4，迴圈不回到模型）；回饋給模型就是 3B（C1–C8）</td></tr>
      <tr><td><b>回來的箭頭</b>：改過的模型有沒有再被讀</td><td>閉合度（屬性框架 #5）：無回饋、L0、L1、L2。見下一節</td></tr>
      <tr><td><b>優化器會不會因 R 而調整</b></td><td>優化適應壓力（屬性框架 #6）；和第二層 M2 的規避風險直接相關</td></tr>''',
'''      <tr><td><b>Readout R</b>：從模型讀出訊號</td><td>第一層路線 S1–S7：訊號從哪裡來（attribution、probe、SAE、circuit、training data attribution、CoT、內部統計）。第 04 章的每個 loop 另依讀數類別 R1（read.01–read.13）分類</td></tr>
      <tr><td><b>訊號可不可信</b>：R 讀到的東西是不是真的</td><td>第二層路線 Q1–Q5：faithfulness、robustness 與 obfuscation 風險、理論極限、human factors、法規</td></tr>
      <tr><td><b>Controller π 與 Intervention U</b>：拿訊號做什麼</td><td>第三層：給人用就是 3A（路線 H1–H4，迴圈不回到模型）；回饋給模型就是 3B，依讀數決定的改動直接寫入的位置與階段分成 8 個機制類別 mech.01–mech.08</td></tr>
      <tr><td><b>回來的箭頭</b>：改過的狀態有沒有再被讀、再影響寫入</td><td>閉合度 π3（交叉軸）：L0、L1 屬開環，L2 是閉環，照控制理論的定義判定，見第 02 節（沒有回饋的研究不收錄）</td></tr>
      <tr><td><b>用 readout 訓練模型時，為什麼會標 ⚠？</b></td><td><p><b>U6</b> 記錄 readout 怎麼影響訓練，例如把監控結果納入 reward。</p><p><b>⚠</b> 提醒讀者查驗規避風險。當 loss 或 reward 用到 readout，更新後的模型又產生新的 readout 來影響下一次更新（L2），模型可能學會讓監控器少報警，實際行為仍需獨立檢查。這項標記也適用於符合條件的 post-hoc 編輯。</p><p><b>實例</b>。Baker 等人讓 CoT monitor 的判定影響 RL reward。更新後，agent 產生新的 CoT，交由同一個 monitor 評分。獨立檢查仍發現作弊，monitor 對作弊的 recall 卻降到接近零。<b>O1</b> 記錄論文是否實際觀察到規避。 <a href="https://arxiv.org/html/2503.11926#S3.SS2">原文 §3.2，Figure 4</a></p></td></tr>'''),
    # ---- s01-inclusion（01）
    ('s01-inclusion',
'''      <p>讀出函數 R 必須讀取<b>模型本身的計算</b>：梯度、激活、注意力、權重，或模型對自身計算的說明（例如思維鏈）。R 可以讀系統中的另一個模型（教師模型、微調前的模型），但只限內部計算，不含它的文字輸出。</p>
      <p>只用外部提供的標籤、人寫的資料，或模型的任務輸出分數來改模型的，不算；這些列在「相鄰但不收錄」。</p>''',
'''      <p>標註單位是 <b>loop</b>：一個「讀數 → 決定 → 介入」的回饋迴圈。先依序檢查以下六項收錄條件。</p>
      <ol style="margin:0;padding-left:1.3em;display:grid;gap:6px">
        <li>讀數來自<b>模型自己的計算</b>：梯度、激活、注意力、權重、logit lens、probe、SAE 特徵、歸因，或由監控器讀的 CoT；若讀取另一個模型，必須在執行時讀取同一系統中該模型針對當前單位的內部計算，並用這個讀數決定寫入。離線使用現成外部 encoder 的輸出作為 pseudo-label 或篩選分數，屬外部標註。只用外部標籤、人寫的資料或任務輸出分數的不算；只用最後輸出分布的 entropy 或機率也不算。</li>
        <li>讀數<b>真的被用來改變東西</b>：進入離散決策、loss 或 reward、交給人或 learned controller，或作為另外算出的連續強度。只為驗證因果而做的介入（ablation、patching 後只量測，即 pure diagnosis）不收；只偵測、不改變這次產生內容的也不收。改變可以落在模型內部，也可以只落在輸入端（例如觸發檢索、改寫 prompt）或輸出端（例如解碼重加權、在候選間選擇、拒答）。</li>
        <li><b>目的是改進模型</b>；攻擊、jailbreak、移除安全機制不收。示範可控性的實驗（例如把輸出轉向某種內容來證明方向有效）不算攻擊，仍收錄；論文中以攻擊為目的的部分不計入，在 P3 註明。</li>
        <li>端到端學出的介入，而且沒有任何 interpretability 讀數參與決定的（例如 <a href="https://arxiv.org/abs/2404.03592">ReFT</a>），列為相鄰、不收。</li>
        <li>首次公開（year）或正式發表（pub_year）任一落在 2024–2026。</li>
        <li><b>沒有被作者撤稿</b>（arXiv comment 或出版方註明 withdrawn、retracted）；撤稿的論文列在第 06 章的排除清單，理由記「作者撤稿」。</li>
      </ol>
      <p>預先訓練一個通用 SAE 或 probe 不算讀出；針對目標任務呼叫讀數取得決策訊號才算。相鄰研究的例子見<a href="#s-adj">第 07 章</a>。</p><p>確認符合收錄條件後，再決定要記幾筆。若兩個介入的讀取訊號、觸發時機或運作彼此獨立，就各記一筆。同一方法的兩種設定如果用不同的介入機制或讀數類別，也各記一筆。</p>'''),
    # ---- s02-body（02）
    ('s02-body',
'''  <h2 id="s-closure"><span class="n">02</span>閉合度：開環和閉環怎麼分</h2>
  <div class="defs">
    <div class="def lnone"><b><span class="tag t-none">無回饋</span> pure diagnosis</b><p>讀出了訊號，但沒有拿它去改任何東西。地圖上的第一層、第二層與 3A 都屬於這一類。</p></div>
    <div class="def lopen"><b><span class="tag t-open">L0</span> fixed feedforward（固定前饋，開環）</b><p>介入開始之後，介入的內容不再依賴任何讀數。例如推論時一直加同一個向量，或一次改完權重。</p></div>
    <div class="def l1"><b><span class="tag t-l1">L1</span> instance-conditioned feedforward（讀一次、改一次，開環）</b><p>對眼前這個輸入讀一次訊號，依讀數決定怎麼介入，之後不再重讀。例如 CBM 測試期由人修正一次概念值。</p></div>
    <div class="def lclosed"><b><span class="tag t-closed">L2</span> closed loop（閉環）</b><p>被介入改變過的狀態會再被讀一次，而且新讀數會改變下一次的介入。要寫明一輪多長：層、token、回合、訓練步、人工回合。</p></div>
  </div>

  <div class="card" style="display:grid;gap:10px">
    <h3>判斷的關鍵</h3>
    <p>讀數有沒有被「使用」？本頁只承認三種使用方式：<b>(1) 進入離散決策</b>（要不要介入、選哪個候選、哪一層、哪個元件）；<b>(2) 進入優化目標或獎勵</b>；<b>(3) 交給人或可學習的控制器</b>決定怎麼介入。有使用、而且使用發生在「已被先前介入改過的狀態」上，才是閉環。</p>
    <p>介入的「建構過程」也算：反覆訓練探針再投影、逐層在已擦除的激活上擬合下一層、每輪在已剪枝的網路上重算歸因，都是 L2。</p>
  </div>

  <div class="card warnbox" style="display:grid;gap:10px">
    <h3>這是本研究的約定，不是控制理論的原意</h3>
    <p>在控制理論裡，只要控制動作依賴量測到的輸出，而且這個動作會影響之後的狀態，就是閉環；控制器本身可以只是固定的線性函數 u = −Kx（靜態狀態回饋）。照這個定義，「每個 token 都把激活在某方向上的投影減掉」也是閉環。</p>
    <p>本研究不這樣算。理由是：把固定投影 I − vvᵀ 插在前向計算裡，和一次把權重正交化，在推論時的輸出逐位元相同。如果前者標 L2、後者標 L0，同一個功能只因程式寫在哪裡就換了等級，這個欄位就失去意義。所以我們約定：<b>插在前向計算裡、不含任何決策的固定算子</b>（加固定向量、固定投影、閉式擦除矩陣、把特徵夾成固定值）<b>都算模型本身的一部分</b>，不算讀出，也不構成迴圈。</p>
    <p>代價也要說清楚：同一個帶門檻的條件式介入，用在單次前向的分類是 L1，用在逐 token 生成就是 L2，所以標註一律依論文主要實驗的設定。這個約定是和 Gemini 來回討論後定下的，控制理論的說法見 <a href="https://en.wikipedia.org/wiki/Closed-loop_controller">Closed-loop controller（Wikipedia）</a> 與 <a href="https://ocw.tudelft.nl/wp-content/uploads/Regeltechniek_lecture_11-slides.pdf">TU Delft 狀態回饋講義</a>。</p>
  </div>

  <h3>先用暖氣來想</h3>
  <div class="analogy">
    <div class="card"><span class="tag t-none">無回饋</span><b>只看溫度計</b><p>知道現在幾度，但什麼都沒做。</p></div>
    <div class="card"><span class="tag t-open">L0</span><b>定時開 30 分鐘</b><p>出門前就設好。今天特別冷或特別暖，暖氣都不會知道。</p></div>
    <div class="card"><span class="tag t-l1">L1</span><b>看一眼再決定開多久</b><p>出門前看一次溫度，決定開 20 還是 40 分鐘，之後不再看。</p></div>
    <div class="card"><span class="tag t-closed">L2</span><b>恆溫器</b><p>每隔一段時間量一次室溫，太冷就開、夠熱就關。量到的溫度，是上一輪開暖氣後的結果。</p></div>
  </div>

  <h3>為什麼閉環比較穩</h3>
  <p>假設某個不想要的特徵，每生成一個 token 就被外界推高一些，每次推高的量都不一樣：</p>
  <div class="card chart">
    <svg id="chart" viewBox="0 0 400 260" role="img" aria-label="三種做法下特徵強度隨 token 變化的示意折線圖"></svg>
    <div class="clegend" style="margin-top:8px">
      <span style="color:var(--lp-none)">無回饋：一路往上</span>
      <span style="color:var(--lp-open)">L0：每步固定扣 3</span>
      <span style="color:var(--lp-closed)">L2：讀當下值，超過 10 才扣 8（恆溫器）</span>
    </div>
  </div>
  <p class="muted">數字是示意用的玩具例子。L0 事先估「平均推高 3」，估得不準的部分會一路累積；L2 每一步都看當下的值再決定要不要扣，所以誤差不會累積。注意：如果改成「每步一律把值歸零」，那是固定算子，依上面的約定算模型的一部分，不是閉環。</p>

  <h3>三個問題，判斷一篇論文</h3>
  <div class="card quiz" id="quiz">
    <div class="q" id="q1"><p><b>問題 1</b>　論文有沒有真的拿訊號去改模型、改輸出或改訓練？</p>
      <div class="seg"><button type="button" id="q1y">有</button><button type="button" id="q1n">沒有</button></div></div>
    <div class="q" id="q2" hidden><p><b>問題 2</b>　介入開始後，讀數有沒有被「使用」：進入決策、進入損失或獎勵，或交給人或控制器？（只是插一個固定算子不算）</p>
      <div class="seg"><button type="button" id="q2y">有</button><button type="button" id="q2n">沒有</button></div></div>
    <div class="q" id="q3" hidden><p><b>問題 3</b>　讀數會不會在「已被前面介入改過的」狀態上再讀一次，再影響下一次介入？</p>
      <div class="seg"><button type="button" id="q3y">會</button><button type="button" id="q3n">不會，只讀一次</button></div></div>
    <div class="result" id="qres" hidden aria-live="polite"></div>
    <div><button type="button" id="qreset" class="linkbtn">重新判斷</button></div>
  </div>

  <h3>一定要講清楚「一輪」是多長</h3>
  <div class="seg" role="group" aria-label="迴圈的時間尺度">
    <button type="button" id="tab-token" aria-pressed="true">每個 token</button>
    <button type="button" id="tab-layer" aria-pressed="false">每一層</button>
    <button type="button" id="tab-round" aria-pressed="false">每一回合</button>
    <button type="button" id="tab-step" aria-pressed="false">每個訓練步</button>
    <button type="button" id="tab-human" aria-pressed="false">每一輪人工</button>
  </div>
  <div class="card tabs">
    <div class="panel" id="p-token"><p>生成一個 token，下一步的讀數就包含這個 token 的影響。</p>
      <div class="ex"><span class="tag t-closed">L2</span><span><b>DoLa</b>：每個 token 都重讀各早期層的詞表分佈，選出與末層差異最大的層再決定輸出。</span>
      <span class="tag t-closed">L2</span><span><b>AGD</b>：每個解碼步都算候選 token 的歸因，選歸因最高的。</span>
      <span class="tag t-open">L0</span><span><b>CAA</b>：每個 token 都加同一個事先算好的向量，不看當下狀態。</span></div></div>
    <div class="panel" id="p-layer" hidden><p>前一層的介入結果，成為後一層讀出的輸入。</p>
      <div class="ex"><span class="tag t-closed">L2</span><span><b>LEACE concept scrubbing</b>：從第一層開始，每一層的擦除器都在「已被前面層擦除過」的激活上擬合。</span></div></div>
    <div class="panel" id="p-round" hidden><p>做一輪介入，在介入後的狀態上重讀，再做下一輪。</p>
      <div class="ex"><span class="tag t-closed">L2</span><span><b>INLP</b>：訓練線性分類器、投影到零空間，再在投影後的表徵上重訓分類器，直到預測不出來。</span>
      <span class="tag t-closed">L2</span><span><b>依 LRP 迭代剪枝</b>：每輪剪 5%，下一輪在已剪枝的網路上重算相關度。</span></div></div>
    <div class="panel" id="p-step" hidden><p>每更新一次參數，就在新的參數上重新讀訊號。</p>
      <div class="ex"><span class="tag t-closed">L2</span><span><b>RRR</b>：每一步都對當前模型重算輸入梯度，再懲罰。</span>
      <span class="tag t-closed">L2</span><span><b>Obfuscation Atlas</b>：RL 的每一步都在當前策略上跑欺騙探針，分數直接當懲罰。</span>
      <span class="tag t-open">L0</span><span><b>CAFT</b>：方向在微調前選定，微調時當成固定投影層，從不重新判斷。</span></div></div>
    <div class="panel" id="p-human" hidden><p>人看解釋、提供修正、重訓，再看新模型的解釋。</p>
      <div class="ex"><span class="tag t-closed">L2</span><span><b>ProtoPDebug</b>：每輪檢視重訓後的原型，多輪進行。</span>
      <span class="tag t-open">L0</span><span><b>Schramowski et al. 的植物實驗</b>：專家只修正一輪。</span></div></div>
  </div>

  <h3>inference-time closed loop vs. training-time closed loop</h3>
  <div class="card" style="display:grid;gap:8px">
    <p>兩者都是閉環，風險卻很不一樣。推論期的閉環不更新參數，模型學不會規避。訓練期的閉環如果把讀數直接放進損失或獎勵（屬性框架 #6 的「直接可微」「強化／偏好」），優化器就會調整權重去迎合讀數，模型可能學會讓訊號「看起來」變好、實際行為卻沒變。</p>
    <p>這正是 3B 的 C8 在研究的現象：<a href="https://arxiv.org/abs/2503.11926">Baker et al.</a> 把 CoT 監控放進獎勵後，監控器的召回率在訓練後期降到接近零；<a href="https://arxiv.org/abs/2602.15515">Obfuscation Atlas</a> 把欺騙探針當懲罰，觀察到模型改寫內部表徵（混淆激活）或改寫輸出（混淆策略）來躲過探針。下一節矩陣中的 <span class="tag t-warn">⚠</span> 標的就是這類迴圈。</p>
  </div>''',
'''  <h2 id="s-closure"><span class="n">02</span>閉合度 π3：開環和閉環怎麼分</h2>
  <p>閉合度是第六版的交叉軸，描述一個 loop 裡「誰在何時量測什麼」。定義照控制理論：系統彼此連成環（interconnected in a cycle）就是閉環，把環斷開就是開環（<a href="http://www.cds.caltech.edu/~murray/books/AM08/pdf/am08-intro_30Jan08.pdf">Åström &amp; Murray, Feedback Systems 第 1 版 ch.1</a>，§1.1 與 Fig. 1.1，pp. 1–2）。國際電工詞彙也這樣定義：閉環控制是持續或依序量測受控變數、和參考變數比較、再據以調整的過程，特徵是受控變數在閉合的作用路徑中持續或依序影響自己；開環控制則是作用路徑開放，或雖有閉合路徑、輸出卻不會持續或依序影響自己（<a href="https://www.electropedia.org/iev/iev.nsf/display?openform&amp;ievref=351-47-01">IEC 60050-351:2013, 351-47-01 closed-loop control</a>、<a href="https://www.electropedia.org/iev/iev.nsf/display?openform&amp;ievref=351-47-02">351-47-02 open-loop control</a>）。本 survey 的 L2 對應「受控狀態在閉合路徑中影響自己」這個特徵，L0、L1 都屬開環；IEC 的閉環還要求和參考變數比較，本 survey 不另設這個條件——門檻、目標值算參考變數，沒有明確參考值的狀態相依算子則比照靜態狀態回饋 u = −Kx（參考值為 0）也判 L2。下面依序說明三個值、判定程序與「讀取」的判準；每個 loop 的判定結果在第 04 章。</p>
  <div class="defs">
    <div class="def lnone"><b><span class="tag t-none">無回饋</span> pure diagnosis（不收錄）</b><p>讀出了訊號，但沒有拿它去改模型、訓練、輸入或這次的輸出；只為驗證讀數的因果性而介入、之後只量測的也算這一類。地圖上的第一層、第二層與 3A 主要是這一類（第二層的 Baker et al. 與 Obfuscation Atlas 例外，它們也是收錄的 loop）。</p></div>
    <div class="def lopen"><b><span class="tag t-open">L0</span> open-loop, preset（開環、事先決定）</b><p>執行時沒有依當下受控狀態計算寫入值的讀取。決定是事先做好、所有單位共用的：例如每個 token 都加同一個向量，或在校準資料上一次選好層、head 或方向。事先選好方向、但執行時寫入量仍隨當下狀態而變的（例如沿固定方向投影移除），不是 L0。</p></div>
    <div class="def l1"><b><span class="tag t-l1">L1</span> open-loop, one measurement（開環、依單位量測）</b><p>每個單位在執行時讀取，寫入值由這次讀取決定；寫入之後沒有再影響寫入的讀取（寫入前可以反覆監測，觸發後才介入）。單位是一筆輸入、一筆訓練樣本或 batch、一個候選資料項、一次編輯請求，或一個人工案例。period 記 once per unit 的值，例如 once per input。</p></div>
    <div class="def lclosed"><b><span class="tag t-closed">L2</span> closed-loop（閉環）</b><p>某次讀取發生在這個 loop 的寫入之後、受這次寫入影響，而且改變了之後的寫入。period 必填，寫路徑經過的時間軸：layer、token、chunk、denoising step、reasoning step、retrieval round、agent step、iteration、training step、every k steps、edit round、round、human round。</p></div>
  </div>
  <p>控制理論把 L0 與 L1 都算開環。依量到的初始狀態算出、之後只依時間執行的最佳控制，仍是開環控制（<a href="https://arxiv.org/abs/2608.03496">Gammelli et al., Principles of Robot Autonomy</a>，Ch.4 Open-Loop Control &amp; Trajectory Optimization 的 Open-loop control 一段）；一次求解得到的是開環的狀態與控制軌跡，只套用一段、再從新量到的狀態重新求解並反覆進行，才形成回饋（<a href="http://www.cds.caltech.edu/~murray/books/AM08/pdf/obc-rhc_22Dec09.pdf">Murray, Optimization-Based Control ch.3</a>，§3.2，p. 3-8）。L0 與 L1 的差別是：決定由所有單位共用，還是每個單位各自依量測決定。</p>

  <h3>先用暖氣來想</h3>
  <div class="analogy">
    <div class="card"><span class="tag t-none">無回饋</span><b>只看溫度計</b><p>知道現在幾度，但什麼都沒做。</p></div>
    <div class="card"><span class="tag t-open">L0</span><b>每天定時開 30 分鐘</b><p>事先設好，每天都一樣。今天特別冷或特別暖，暖氣都不會知道。</p></div>
    <div class="card"><span class="tag t-l1">L1</span><b>每天出門前量一次再決定</b><p>每個單位（每一天）量一次室溫，決定今天開 20 還是 40 分鐘；開了之後就不再量。</p></div>
    <div class="card"><span class="tag t-closed">L2</span><b>恆溫器</b><p>每隔一段時間量一次室溫，太冷就開、夠熱就關。量到的溫度，是上一輪開暖氣後的結果。</p></div>
  </div>
  <p class="muted">「每次都把室溫調到 22 度」看起來像固定設定，但要加多少熱取決於當下溫度（22 減當下溫度），所以依下面的判準算讀取；每隔一段時間做一次，就是閉環。「把座標設成定值」算讀取，是同一個道理。</p>

  <div class="card" style="display:grid;gap:10px">
    <h3>判定程序：STEP 0–3</h3>
    <ol style="margin:0;padding-left:1.3em;display:grid;gap:8px">
      <li><b>STEP 0　先決定受控對象與單位。</b>受控狀態（M3）依序取第一個成立者：執行時由人判斷（π2 為 human）→ 人加模型的系統，單位是一個案例；推論期 → 生成狀態（有生成）或單次前向的激活，單位是一筆輸入；建訓練資料，或訓練期只改資料或輸入 → 被建的資料集，單位是一個候選資料項；訓練期或事後編輯寫入外掛模組、但沒有寫入模型參數、結構、初始化或參數／optimizer 重設 → add-on memory；其餘訓練期 → 這次訓練的參數，單位是一筆訓練樣本或 batch；其餘事後編輯 → 被編輯的模型，單位是一次編輯請求（或一次剪枝、量化作業）。例：<a href="https://arxiv.org/abs/2309.03883">DoLa</a> 在推論時改解碼，受控狀態是生成狀態，單位是一次生成。</li>
      <li><b>STEP 1　列出執行時對受控對象的讀取</b>（判準見下一張卡）。例：<a href="https://arxiv.org/abs/2312.06681">CAA</a> 每個 token 都加同一個向量，寫入量和當下狀態無關，沒有讀取。</li>
      <li><b>STEP 2　有沒有讀取發生在寫入之後、位於這次寫入的因果下游，而且改變了之後的寫入？</b>有 → L2。因果路徑可以經過同一次前向的後面幾層、之後生成的 token 或去噪步、代理迴圈中的環境或工具、下一個訓練步、下一輪編輯、剪枝或重訓，或人工修正。例：<a href="https://arxiv.org/abs/2509.26307">AGD</a> 每一步選出的 token 改變之後的前綴，下一步在新的前綴上重算歸因 → L2（token）。</li>
      <li><b>STEP 3　否則，寫入值由這個單位的執行時讀取決定 → L1；否則 → L0。</b>例：<a href="https://arxiv.org/abs/2409.05907">CAST</a> 只在 prefill 用條件向量檢查一次，再決定之後要不要加 steering 向量 → L1；CAA → L0。</li>
    </ol>
    <p><b>Transformer 的因果路徑：</b>第 l 層、第 t 個位置的寫入，會影響同一次前向中第 l 層以後的讀取，以及自迴歸生成中第 t 個位置以後所有位置、所有層的讀取；不會影響同一次前向中第 l 層以前、或第 l 層其他位置的讀取。所以生成中每個 token 都做的狀態相依算子，即使只在一層，也是 L2（token）；不生成、只在一層做一次是 L1；不生成但在多層都做、前層寫入影響後層讀取，是 L2（layer）。</p>
    <p><b>有多個重讀的時間軸時，period 只記一個：</b>先排除 iteration（單次介入內部的迭代）與 layer，只在沒有其他路徑時才記它們；再依受控狀態的主要時間軸取最前者，例如同時逐 token 與逐輪檢索重讀 → retrieval round。</p>
  </div>

  <div class="card" style="display:grid;gap:10px">
    <h3>什麼算「讀取」：單一判準</h3>
    <p><b>寫入量（寫入後減寫入前）隨當下受控狀態而變的，就算讀取。</b></p>
    <ul style="margin:0;padding-left:1.2em;display:grid;gap:6px">
      <li><b>算讀取：</b>投影移除（寫入量 −(x·v)v）、把座標設成定值或 zero／mean ablate（寫入量 c − x<sub>j</sub>）、clamp、乘在激活、注意力或 KV 上的固定 mask 或縮放、門檻加向量、probe 或監控器分數、寫入依當下 code 而定的 SAE 介入、注意力或激活統計、歸因、執行時依當下狀態計算的 learned gate，以及推論期依事先選定的 head 或位置固定保留、驅逐 KV（static KV policy）。訓練前向中每次都在當前激活上做的固定投影也算。</li>
      <li><b>不算讀取：</b>寫入量和當下狀態無關的介入，例如加常數向量、保留誤差項的 SAE 空間加法（decoder 為線性時等於加常數）；任務本身的 loss 或輸出 likelihood；訓練中固定的參數或梯度 mask、固定的梯度投影（讀數只決定哪些參數或方向可以更新，寫入對當下狀態的依賴只經過任務 loss 的梯度）。</li>
      <li><b>在其他輸入或其他模型上的讀取：</b>推論期在校準資料或其他模型上只對未經介入的模型事先算好、所有單位共用的讀取屬設計階段，不算執行時的讀取（→ L0）；但若校準建構時會逐層在已套用前層算子的激活上重估（例如逐層重算 steering 向量），或依序在已套用先前寫入的模型／context 上重算，則屬建構階段的重讀（→ L2）。事後編輯時，每次編輯請求或剪枝、量化作業在被編輯的模型上讀一次（含在校準資料上的讀取）再算出寫入，算對該單位的讀取（→ L1）。資料與訓練階段，對每個候選資料項或訓練樣本各讀一次、各自決定，即使再用共用門檻或 top-k 決定納入，也算對該單位的讀取（→ L1）；決定只來自資料集層級統計（例如整體 mixing weight）→ L0。</li>
    </ul>
    <p><b>為什麼只用一個判準：</b>把座標設成定值時，寫入量 c − x<sub>j</sub> 隨當下狀態改變，和投影移除的 −(x·v)v 一樣是靜態的狀態回饋。控制理論的狀態回饋 u = −Kx + k<sub>f</sub>r，即使增益 K 固定、事先算好，套上去得到的仍是閉環系統 dx/dt = (A − BK)x + Bk<sub>f</sub>r（<a href="http://www.cds.caltech.edu/~murray/books/AM08/pdf/fbs-statefbk_24Jul2020.pdf">Åström &amp; Murray, Feedback Systems 第 2 版 ch.7</a>，§7.2，式 (7.10)–(7.11)，pp. 7-9 至 7-10）。如果因為「可以一次併進權重」就把固定 mask 或覆寫排除在讀取之外，依同一理由投影移除也該排除，兩條規則會互相矛盾。所以第六版只用這一個判準；可以併進權重的另外記錄（見後面「依實作判定」）。第四版手冊（第 31 版網頁）把插在前向計算裡、不含決策的固定運算視為模型本身、不算讀取；第五版草案只把推論期的這類算子改算讀取，訓練前向仍沿用舊約定；第六版統一只用這一個判準。</p>
  </div>

  <div class="card" style="display:grid;gap:10px">
    <h3>單位表與非 L2 的 L0／L1 規則</h3>
    <p>L0 與 L1 的分界取決於「單位」：L1 是每個單位在執行時讀取、寫入值由這次讀取決定。單位依 STEP 0 的受控狀態（M3）決定；L1 的 period 記該列的 once per unit 值，L2 的 period 從該列的主要時間軸中取（設計檔 §4.1 單位表）：</p>
    <div class="tbl"><table>
      <thead><tr><th>受控狀態（M3）</th><th>單位</th><th>L1 的 period</th><th>L2 的主要時間軸</th></tr></thead>
      <tbody>
        <tr><td>forward activations · generation state</td><td>一筆輸入（一次查詢或一次生成）</td><td>once per input</td><td>layer · token · denoising step · chunk · reasoning step · agent step · retrieval round · iteration</td></tr>
        <tr><td>model parameters，U1 = training</td><td>一筆訓練樣本或一個 batch（依讀數實際計算的層級）</td><td>once per example · once per batch</td><td>training step · every k steps · round</td></tr>
        <tr><td>model parameters，U1 = post-hoc</td><td>一次編輯請求（或一次剪枝、量化作業）</td><td>once per edit request</td><td>edit round · round</td></tr>
        <tr><td>training dataset</td><td>一個候選資料項</td><td>once per data item</td><td>round · training step · every k steps</td></tr>
        <tr><td>human-in-the-loop system</td><td>一個案例</td><td>once per case</td><td>human round；另有不經過人的重讀路徑時，加上依 U1 對應列的時間軸</td></tr>
        <tr><td>add-on memory</td><td colspan="3">依 U1 套用上面 model parameters 的兩列（U1 = training 或 post-hoc）</td></tr>
      </tbody>
    </table></div>
    <p><b>非 L2 的 L0／L1 由程式依序推出（設計檔 §4.5）。</b>L2 依 STEP 2 逐列判定；不是 L2 的 loop，依序取第一條成立的規則：</p>
    <ul style="margin:0;padding-left:1.2em;display:grid;gap:6px">
      <li><b>(1)</b> U1 = inference，且 U2（介入操作）是依 STEP 1 算讀取的狀態相依算子：hidden-state optimization、projection removal、ablate、delete／prune、clamp／overwrite、rotation、affine map／adapter／flow、scale／mask／reweight、KV select／evict、KV budget、KV quantize、KV merge，以及推論期的激活 quantize（設計檔 §4.3 的 W/A 量化一列）→ L1。</li>
      <li><b>(1′)</b> U1 = inference 且 U2 = other → 人工判定：寫入量隨當下狀態而變 → L1，否則依規則 (3)。</li>
      <li><b>(2)</b> U1 = post-hoc：edit_read = per-unit（寫入值依該次編輯請求或剪枝、量化作業在被編輯模型上的讀取而定）→ L1；edit_read = shared → L0。</li>
      <li><b>(2′)</b> 邊界規則 B20 的 loop（讀數 steer 生成模型或教師，用來產生訓練資料或蒸餾目標）：生成時的算子 gen_operator 屬規則 (1) 的清單 → L1；gen_operator 為 add／subtract vector 或 n/a → 依規則 (3)。</li>
      <li><b>(3)</b> 其餘依 R2（決策用的讀數在哪個層級算出）：single instance → L1；dataset-level 或 cross-model contrast → L0；mixed → 人工判定。</li>
    </ul>
    <p>規則 (1)(2)(2′) 是為了和上面的單一讀取判準一致：R2 = dataset-level 只表示方向或位置是事先在資料集上算的，執行時若仍依當下狀態計算寫入值，就是對該單位的讀取。U1、U2、R2、edit_read、gen_operator 的定義見<a href="#s-fields">第 02 章的欄位定義</a>。B20 見<a href="#s-bounds">第 02 章的邊界規則</a>。</p>
  </div>

  <h3>三個問題，判斷一個 loop</h3>
  <div class="card quiz" id="quiz">
    <div class="q" id="q1"><p><b>問題 1</b>　有沒有真的拿讀數去改模型、訓練、輸入或這次的輸出？</p>
      <div class="seg"><button type="button" id="q1y">有</button><button type="button" id="q1n">沒有</button></div></div>
    <div class="q" id="q2" hidden><p><b>問題 2</b>　寫入量（寫入後減寫入前）會不會隨這個單位當下的狀態而變？包括由執行時讀到的 probe 分數、gate、內部統計或歸因決定要不要寫、寫多少。加一個事先算好的常數向量不算；訓練中固定的參數或梯度 mask 也不算。</p>
      <div class="seg"><button type="button" id="q2y">會</button><button type="button" id="q2n">不會</button></div></div>
    <div class="q" id="q3" hidden><p><b>問題 3</b>　寫入之後，有沒有讀取發生在這次寫入的下游（同一次前向的後面幾層、之後的 token、下一個訓練步、下一輪、環境或人的回饋），而且改變了之後的寫入？</p>
      <div class="seg"><button type="button" id="q3y">有</button><button type="button" id="q3n">沒有影響後續寫入的重讀</button></div></div>
    <div class="result" id="qres" hidden aria-live="polite"></div>
    <div><button type="button" id="qreset" class="linkbtn">重新判斷</button></div>
  </div>

  <h3>L2 一定要寫清楚「一輪」是多長（period）</h3>
  <p>period 是從寫入到下一次受影響的讀取，路徑經過的時間軸。下面的例子名稱都連到原文；只作背景說明的例子已另標年份。收錄仍依首次公開或正式發表年份判定。</p>
  <div class="seg" role="group" aria-label="迴圈的時間尺度">
    <button type="button" id="tab-token" aria-pressed="true">每個 token</button>
    <button type="button" id="tab-layer" aria-pressed="false">每一層</button>
    <button type="button" id="tab-round" aria-pressed="false">每一輪編輯或剪枝</button>
    <button type="button" id="tab-step" aria-pressed="false">每個訓練步</button>
    <button type="button" id="tab-human" aria-pressed="false">每一輪人工</button>
  </div>
  <div class="card tabs">
    <div class="panel" id="p-token"><p>生成一個 token，之後每一步的讀數都受這個 token 影響。</p>
      <div class="ex"><span class="tag t-closed">L2</span><span><b><a href="https://arxiv.org/abs/2309.03883">DoLa</a></b>：每個 token 都對一組候選層（依驗證集選定的層區段）讀出詞表分布，選出與末層 Jensen-Shannon divergence 最大的層，再用末層與該層 log 機率的差決定輸出（mech.06）。</span>
      <span class="tag t-closed">L2</span><span><b><a href="https://arxiv.org/abs/2509.26307">AGD</a></b>：每個解碼步取機率最高的幾個候選 token，用 AttnLRP 算每個候選對使用者指定區域（例如系統指令）的歸因，選歸因最高的；選出的 token 改變之後的前綴，下一步重算（mech.06）。</span>
      <span class="tag t-l1">L1</span><span><b><a href="https://arxiv.org/abs/2409.05907">CAST</a></b>：只在 prefill 用條件向量檢查一次，觸發後每個 token 都加 behavior 向量，不再檢查（mech.05，period once per input）。</span>
      <span class="tag t-open">L0</span><span><b><a href="https://arxiv.org/abs/2312.06681">CAA</a></b>：每個 token 都加同一個事先算好的向量，寫入量不隨當下狀態而變（mech.05）。</span></div></div>
    <div class="panel" id="p-layer" hidden><p>不生成時，前一層的寫入改變後一層的讀數。</p>
      <div class="ex"><span class="tag t-closed">L2</span><span><b><a href="https://arxiv.org/abs/2403.19647">SHIFT（Sparse Feature Circuits）</a></b>：分類器的單次前向中，在多層把選定的 SAE 特徵 zero-ablate；ablate 的寫入量隨當下的特徵值而變，算讀取，前層的寫入又改變後層的 SAE code（mech.05）。</span>
      <span class="tag t-closed">L2</span><span><b><a href="https://arxiv.org/abs/2510.04309">PID Steering</a></b>：校準時在已套用前層 steering 的激活上逐層重估對比群組的平均差 r(k)，再依式（18）算出各層的 steering vector u(k)（建構階段的重讀：推論期校準逐層重估，period layer）；執行時依 App. B 加常數向量，沒有其他 L2 路徑（mech.05）。方法名稱含 feedback controller，但本 survey 判為 L2 的依據是校準時的逐層重估，而非執行時控制。</span></div></div>
    <div class="panel" id="p-round" hidden><p>做一輪寫入，在寫入後的模型上重讀，再做下一輪。</p>
      <div class="ex"><span class="tag t-closed">L2</span><span><b><a href="https://arxiv.org/abs/2410.02355">AlphaEdit</a></b>：為連續編輯設計：每次編輯的 key 與殘差都在已編輯的模型上計算，並在求解式中納入先前編輯的 key（式 12；period edit round，mech.04）。</span>
      <span class="tag t-closed">L2</span><span><b><a href="https://arxiv.org/abs/1912.08881">依 LRP 迭代剪枝（Yeom et al.）</a></b>（2024 年以前）：每輪剪掉原始 filter 數的 5%，下一輪在已剪枝的網路上重算相關度（period round）。</span></div></div>
    <div class="panel" id="p-step" hidden><p>每更新一次參數，就在新的參數上重讀。</p>
      <div class="ex"><span class="tag t-closed">L2</span><span><b><a href="https://arxiv.org/abs/1703.03717">RRR</a></b>（2024 年以前）：每一步都對當前模型重算輸入梯度，再放進 loss 懲罰；讀數進 loss，符合 ⚠ 的條件（mech.02）。</span>
      <span class="tag t-closed">L2</span><span><b><a href="https://arxiv.org/abs/2602.15515">Obfuscation Atlas</a></b>：RLVR 的每一步都在當前策略的激活上跑 deception probe（probe 權重固定），分數直接當懲罰（mech.02，⚠）。</span>
      <span class="tag t-closed">L2</span><span><b><a href="https://arxiv.org/abs/2507.16795">CAFT</a></b>：方向在微調前選定，但每次訓練前向都在當前激活上把這些方向投影掉；投影移除算讀取 → L2（training step）。讀數不在 loss 式子裡，U6 是 structural constraint，沒有 ⚠（mech.03）。</span>
      <span class="tag t-closed">L2</span><span><b><a href="https://arxiv.org/abs/2502.06106">Circuit-tuning</a></b>：每 K 個 optimizer step 在當前參數上重跑 edge attribution patching、重選電路，只更新電路內的參數（period every k steps，mech.03）。</span>
      <span class="tag t-open">L0</span><span><b><a href="https://arxiv.org/abs/2410.12949">Mechanistic Unlearning</a></b>：依事先定位的 MLP 元件，只更新那些參數；固定的參數遮罩不算讀取（mech.03）。</span></div></div>
    <div class="panel" id="p-human" hidden><p>人看依上一次修正重算的解釋、再修正，再看新模型的解釋。</p>
      <div class="ex"><span class="tag t-closed">L2</span><span><b><a href="https://arxiv.org/abs/2205.15769">ProtoPDebug</a></b>（2024 年以前）：每輪人檢視重訓後的原型、再給回饋，多輪進行（period human round）。</span>
      <span class="tag t-l1">L1</span><span>每個案例只修正一次，而且沒有其他重讀路徑 → once per case。研究者在設計時一次選定的（例如逐一檢視特徵後挑選）不算人在迴路，π2 記 fixed rule，π3 依上面的程序判定。</span></div></div>
  </div>

  <h3>閉環在什麼情況下有用：一個玩具例子</h3>
  <p>假設某個不想要的特徵，每生成一個 token 就被外界推高一些，每次推高的量都不一樣，事先也不知道：</p>
  <div class="card chart">
    <svg id="chart" viewBox="0 0 400 260" role="img" aria-label="三種做法下特徵強度隨 token 變化的示意折線圖"></svg>
    <div class="clegend" style="margin-top:8px">
      <span style="color:var(--lp-none)">無回饋：一路往上</span>
      <span style="color:var(--lp-open)">L0：每步固定扣 2（事先決定，不看當下的值）</span>
      <span style="color:var(--lp-closed)">L2：讀當下值，超過 10 才扣 8（恆溫器）</span>
    </div>
  </div>
  <p class="muted">數字是示意用的玩具例子。L0 事先決定每步扣 2，比實際推高的量少，差額一路累積；L2 每一步都看當下的值再決定要不要扣，誤差不會累積。如果每步推高多少事先完全知道，事先排好的開環做法也可以一樣好（見下一張卡）。另外，「每步一律把值歸零」看起來沒有決策，但寫入量是 0 減當下值，隨當下狀態而變，依單一判準算讀取；每個 token 都做，就是閉環 L2（token）。</p>
  <div class="card" style="display:grid;gap:8px">
    <h3>閉合度不代表好壞</h3>
    <p>閉合度描述誰在何時量測什麼，不是方法好壞的排名。<a href="https://www.mit.edu/~dimitrib/DP_Slides_2015.pdf">Bertsekas 的 Dynamic Programming 講義</a>（「Significance of feedback」一頁與 forward DP 的說明）指出：在確定性的問題中，開環可以和閉環一樣好；隨機的問題才不能只用開環的控制序列。一次前向在輸入與權重固定時是確定的，所以本 survey 推論：在單次前向之內，L2 的好處只來自控制器對模型的估計不準；跨 token 取樣、跨訓練步或遇到新的輸入時，才多了不確定性帶來的好處。</p>
  </div>

  <div class="card" style="display:grid;gap:8px">
    <h3>依實作判定，另公布依功能計數</h3>
    <p>功能相同的實作可能拿到不同標籤：推論時每個 token 都做投影移除是 L2（token）；同一個投影事先併進權重（weight orthogonalization）就成了事後編輯，依編輯時有沒有在被編輯的模型上讀取記 L1 或 L0。第六版依實作判定 π3，另用兩欄記錄：realization（run-time operator／folded into weights）與 static_equivalent（這個狀態相依算子有沒有功能相同、可以併進權重或固定結構的版本，例如固定的 attention mask）。依功能計數時，static_equivalent = yes 且 realization = run-time operator 的 loop 改計為併進權重版本會得到的標籤：讀數在本模型上算 → L1；只在其他模型上算 → L0——例外是若 π3 = L2 來自建構階段的重讀（post-hoc 作業內重讀、沿用方法的逐層程序或推論期校準逐層重估／依序建構，且標記與 U1 相符），依功能計數仍維持 L2。第 04、05 節兩種計數都公布。</p>
    <p>依據：<a href="https://doi.org/10.1007/s40687-018-0172-y">E, Han &amp; Li（2019）</a>把權重看成整個輸入分布共用的控制量；一般訓練得到的是開環解，推論時沿用，權重不隨遇到的輸入而變（§4.3）。他們的回饋形式以整個輸入分布為狀態；把執行時依單一輸入的激活計算的算子看成狀態回饋，是本 survey 依這個架構的類推。</p>
  </div>

  <div class="card" style="display:grid;gap:8px">
    <h3>文獻用法不一致時，本 survey 的立場</h3>
    <p>幾篇 2025–2026 年的方法論文用控制理論描述 steering，但「開環」「閉環」的用法並不一致。多數把固定或事先算好的介入稱為開環、依當下狀態調整的稱為閉環：<a href="https://arxiv.org/abs/2604.19018">A-LQR</a>（ICML 2026）說依離線算好的控制訊號做的 PID 式 steering 實際上是開環解；<a href="https://arxiv.org/abs/2602.17560">ODESteer</a>（ICLR 2026）把 CAA、ITI 的常數向量場視為一種開環控制，並說自己的方向隨當下激活而變、因此引入回饋；<a href="https://arxiv.org/abs/2606.00269">CTRL-STEER</a>（CVPR 2026 Workshop）說固定係數的 steering 等於在開環下運作；<a href="https://arxiv.org/abs/2611.06418">Fallah et al.</a>（2026）把固定的刺激稱為開環。<a href="https://arxiv.org/abs/2510.04309">Nguyen et al.（PID Steering，ICLR 2026）</a>則是例外：它把 ActAdd、DirAblate、Mean-AcT 寫成以 difference-in-means 為追蹤誤差的 state-feedback P controller（§3.1）。</p>
    <p>本 survey 不沿用任何一篇論文的說法，只依上面的教科書定義與單一讀取判準。加常數向量（ActAdd、CAA）的寫入量不隨當下狀態而變，記 L0，和前四篇一致；Nguyen et al. 的「追蹤誤差」是在資料集上事先算好的平均差，不是執行時對當下狀態的量測，所以不採用。依同一判準，PID Steering 執行時雖依 App. B 判斷加常數向量，但它在校準階段會將前層已套用 steering 的激活往後傳並逐層重估 r(k)，屬建構階段的重讀，因此依 STEP 2 仍判 L2（layer）。投影移除（DirAblate 一類）的寫入量隨當下狀態而變，算讀取，依做的位置記 L1 或 L2。</p>
    <p>單次介入內部的迭代另外處理。<a href="https://arxiv.org/abs/2406.05954">RE-Control</a>（NeurIPS 2024）在每個 token 內對 value network 做多步梯度上升：這些內部迭代只重算 value network、不重跑語言模型，本身不構成 L2；但這個 token 的寫入改變下一個 token 的狀態，下一步再重讀，所以是 L2（token）。單次介入內部、每次迭代都在同一輸入上重跑網路並重讀讀數的，才記 L2（iteration）。這對應 iterative learning control 在試次之間的回饋：ILC 在單一試次內可以看成開環控制（用過去試次的資訊產生輸入，而不是即時處理誤差），整體則以試次與時間兩個變數分析（<a href="https://people.mines.edu/kmoore/wp-content/uploads/sites/186/2022/03/survey.pdf">Moore, Iterative Learning Control</a>，ch.9）。</p>
  </div>

  <h3>inference-time closed loop vs. training-time closed loop</h3>
  <div class="card" style="display:grid;gap:8px">
    <p>兩者都是閉環，風險卻很不一樣。推論期的閉環不更新參數，模型學不會規避。訓練期的閉環如果把讀數放進 loss 或 reward（U6 為 direct differentiable 或 RL／preference），最佳化器就會調整權重去迎合讀數，模型可能學會讓讀數「看起來」變好、實際行為卻沒變。第六版把這類 loop 標 <span class="tag t-warn">⚠</span>：π3 = L2，受控狀態 M3 為 model parameters 或 add-on memory，M2 含 loss term 或 reward / preference signal，且 U1 為 training（U6 須為 direct differentiable 或 RL／preference）或 post-hoc。</p>
    <p>社群視圖 view.08（safety-monitor feedback，讀數角色 R5 為 safety monitor）裡的訓練期 loop，正是這個問題的實證來源。<a href="https://arxiv.org/abs/2503.11926">Baker et al.</a> 把 CoT monitor 的判斷放進 RL reward 後，agent 仍以相當比例 reward hack，而 CoT monitor 的 recall 在訓練後期降到接近零（§3.2，Figure 4）。<a href="https://arxiv.org/abs/2602.15515">Obfuscation Atlas</a> 在 RLVR 中把 deception probe 的分數當懲罰（probe 權重固定），結果分成 honest 與兩種 obfuscation：obfuscated activations（輸出仍是欺騙，但內部表徵不再觸發 probe）與 obfuscated policy（輸出本身改寫成能躲過 probe 的樣子）；前者來自 RL 期間的 representation drift，不加 probe 懲罰也會出現，probe 懲罰只誘發後者（Abstract；§5.3，Figure 4）。第 05 章矩陣與第 06 章風險分頁中的 <span class="tag t-warn">⚠</span> 標的就是這類 loop；第 06 章另記原文有沒有檢驗模型會不會學會騙過讀數（O1）。</p>
  </div>'''),
    # ---- s03-intro（03）
    ('s03-intro',
'''  <p class="muted">本節是整個 XAI 領域的路線圖，用來標出 survey 主體（3B 回饋路線 C1–C8）在領域中的位置；第一、二層與 3A 不回饋模型，不屬於 survey 的收錄範圍。</p>''',
'''  <!--legacy-->
  <details class="legacy chapter-disclosure"><summary>查舊版路線代號</summary>
  <div class="card tbl"><table style="min-width:0"><thead><tr><th>舊代號（第 31 版以前）</th><th>第六版</th></tr></thead><tbody>
    <tr><td>第一層 L1–L6（子項 L1.1 等）</td><td>S1–S6（子項 S1.1 等）；新增 S7 internal-state statistics（注意力、激活、不確定度統計）</td></tr>
    <tr><td>第二層 M1–M5</td><td>Q1–Q5</td></tr>
    <tr><td>3A U1–U4</td><td>H1–H4</td></tr>
    <tr><td>3B 路線 C1–C8</td><td>3B 改為 8 個機制類別 mech.01–mech.08。照社群名稱找文獻改用社群視圖：C1 → view.01、C2 → view.02（收窄為執行時由人判斷、且 π3 為 L1 或 L2）、C3 → view.03、C4 → view.04、C5 → view.05、C6 → view.06、C7 → view.07（自適應檢索與重新提示另立 view.09）、C8 → view.08</td></tr>
  </tbody></table></div>
  </details>
  <!--/legacy-->'''),
    # ---- s06-adjacent-intro（06（舊 05））
    ('s06-adjacent-intro',
'''  <p>這些方法也會改進模型，但沒有讀取模型本身的計算。建議在 survey 的範圍界定章節明確排除，並說明理由。</p>''',
'''  <p>改了訓練資料或 activation 時，先找決定這項改動的訊號。以下兩種做法依第 01 章的收錄條件列為相鄰研究。</p>
  <div class="chapter-paths">
    <div class="card chapter-note">
      <h3>人工改寫訓練樣本</h3>
      <p>Kaushik et al. 請人按指定的反事實標籤改寫文本，再用改寫後的資料訓練分類器。資料改動由標籤與人工編輯決定。<a href="https://openreview.net/references/pdf?id=s0wJmtxr">CAD 原文</a></p>
    </div>
    <div class="card chapter-note">
      <h3>用任務目標學出介入</h3>
      <p>LoReFT 凍結基礎模型，用下游任務的 loss 學出如何改動 hidden representation。這個做法由任務目標訓練介入；hidden representation 是介入作用的位置。<a href="https://proceedings.neurips.cc/paper_files/paper/2024/file/75008a0fba53bf13b0bb3b7bff986e0e-Paper-Conference.pdf">ReFT 原文 §3</a></p>
    </div>
  </div>'''),
    # ---- s08-surveys-intro（08（舊 07））
    ('s08-surveys-intro',
'''  <p>下表只列查證過原文或摘要的分類方式。最後一欄對照本頁的屬性框架。</p>''',
'''  <p>讀到 <b>dynamic activation steering</b> 時，可以先問介入如何隨輸入改變，再問介入後是否會根據受影響的狀態調整下一次介入。兩個問題分別對應綜述的術語和本 survey 的閉合度欄位。</p>
  <div class="card chapter-note">
    <p><b>不同輸入會改變什麼？</b>Wehner et al. 用 dynamic activation steering 討論因應輸入或當前狀態調整介入的方法，例如決定是否啟用 steering，或調整介入強度。<a href="https://arxiv.org/abs/2502.19649">Wehner et al. §6.1.2</a></p>
    <p><b>下一次介入會用新的讀數嗎？</b>以 CAST 為例，系統在第一次 forward pass 檢查條件。若觸發，後續每一步都套用同一個 steering 向量，沿用第一次的判斷。本 survey 將這個流程記為 <b>L1</b>。要判為 <b>L2</b>，先確認介入改變了哪個狀態，再找系統何時從受影響的狀態讀出新訊號，最後確認下一次介入是由新訊號決定。<a href="https://arxiv.org/abs/2409.05907">CAST Fig. 11</a> · <a href="#s-closure">閉合度判定</a></p>
  </div>
  <details class="card chapter-disclosure"><summary>查完整的綜述分類與術語對照</summary>
  <h3>綜述的分類軸</h3>
  <p>表中列出可由原文或摘要查證的分類，最後一欄標出相近的第六版欄位。<a href="#s-fields">欄位定義</a></p>'''),
    # ---- s08-surveys-axes-card（08（舊 07））
    ('s08-surveys-axes-card',
'''  <div class="card" style="display:grid;gap:6px">
    <h3>本框架裡沒有在上表出現的分類軸</h3>
    <p>#5 讀出時機與閉合度、#6 優化適應壓力。這只代表上表這些綜述沒有把它們當成分類軸，不代表整個領域都沒人用過。</p>
  </div>''',
'''  <div class="card" style="display:grid;gap:8px">
    <h3>怎麼讀欄位對照</h3>
    <p><b>π3 closure 按介入的因果順序分類。</b>即使部署時用固定算子，仍需檢查算子建構時是否曾從受先前介入影響的狀態重新讀取，並以新讀數決定後續介入。可參考控制觀點的介入方法。<a href="#s-closure">閉合度判定</a> · <a href="https://arxiv.org/abs/2406.05954">RE-Control</a> · <a href="https://arxiv.org/abs/2510.04309">PID Steering</a></p>
    <p><b>U6 optimization pressure 看讀數怎麼影響最佳化。</b>表中 Gao et al. 的 explanation regularization 和 Teso et al. 的 auxiliary loss，可以對照讀數直接進入 loss 的情形。解釋導向資料擴增或加資料重訓，對照讀數透過資料間接影響最佳化的情形。<a href="#s-fields">U6 欄位</a> · <a href="https://arxiv.org/abs/2507.11473">Korbak et al.</a></p>
    <p><b>R2 aggregation 看決策用讀數的計算層級。</b>例如單一實例或整批資料。表中 Murdoch et al. 和 Sokol &amp; Flach 等研究，則以類似的尺度描述解釋涵蓋的範圍。<a href="#s-fields">R2 欄位</a></p>
  </div>
  <h3>與各社群用語的對照</h3>
  <p>下表用「≈」標示概略對應。要按社群名稱找論文，可使用第 04 章的社群視圖（<code>view.01–view.09</code>）。<a href="#s-papers">論文庫</a></p>
  <div class="card tbl"><table id="comm-table" style="min-width:0"><thead><tr><th>社群用語（出處）</th><th>第六版</th></tr></thead><tbody></tbody></table></div>
  </details>'''),
    # ---- s08-surveys-thead（08（舊 07））
    ('s08-surveys-thead',
'''<th>分類軸</th><th>對應本框架</th>''',
'''<th>分類軸</th><th>對應第六版</th>'''),
    # ---- 相鄰方法卡片（06）
    ('field-adj-cards',
'''    ["人工撰寫的反事實資料", ["cad"], "反事實由人撰寫，沒有讀模型。"],
    ["推理過程監督與理由蒸餾", ["star", "sbs", "prm", "hase"], "把推理文字或人工步驟標註當監督資料，不要求文字反映模型內部計算。"],
    ["無語意讀出的擦除與遺忘", ["esd", "rmu", "cb"], "ESD 用的是條件與無條件預測的分數差；RMU 與 Circuit Breakers 把激活推向隨機或正交方向，都沒有讀出可解釋的概念方向。"],
    ["非定位式知識編輯", ["mend", "serac"], "用元學習或外部記憶編輯，不依賴可解釋性定位。"]''',
'''    ["人工撰寫的反事實資料", ["cad"], "反事實標籤與人工改寫決定訓練資料。"],
    ["推理過程監督與理由蒸餾", ["star", "sbs", "prm", "hase"], "這些例子把推理文字、步驟標註或人工理由用作訓練監督。收錄時要進一步找讀數如何判讀目標模型，再據以介入。"],
    ["以預測分數或表徵約束進行擦除與遺忘", ["esd", "rmu", "cb"], "ESD 用條件與無條件預測的分數差設定訓練目標。RMU 使用固定的隨機目標向量，Circuit Breakers 對原始表徵施加方向約束。"],
    ["透過學得的編輯器或外部記憶修改知識", ["mend", "serac"], "MEND 學習如何轉換編輯樣本的梯度。SERAC 把編輯存入外部記憶，並判定輸入是否落在編輯範圍。"]'''),
    # ---- W-ga2m（W）
    ('W-ga2m',
'''ga2m: ["GA2M（Caruana et al., KDD 2015）", doi("10.1145/2783258.2788613")],''',
'''ga2m: ["GA2M（Lou, Caruana, Gehrke & Hooker, KDD 2013）", doi("10.1145/2487575.2487579")], ga2mmed: ["GA2M 醫療應用（Caruana et al., KDD 2015）", doi("10.1145/2783258.2788613")],'''),
    # ---- W-sfc（W）
    ('W-sfc',
'''sfc: ["Sparse Feature Circuits（Marks et al., 2024）", ax("2403.19647")],''',
'''sfc: ["Sparse Feature Circuits（Marks et al., ICLR 2025）", ax("2403.19647")],'''),
    # ---- W-caft（W）
    ('W-caft',
'''caft: ["CAFT, 2025", ax("2507.16795")]''',
'''caft: ["CAFT, ICML 2026", ax("2507.16795")]'''),
    # ---- W-caa（W）
    ('W-caa',
'''caa: ["CAA, 2023", ax("2312.06681")]''',
'''caa: ["CAA, ACL 2024", ax("2312.06681")]'''),
    # ---- W-dola（W）
    ('W-dola',
'''dola: ["DoLa, 2023", ax("2309.03883")]''',
'''dola: ["DoLa, ICLR 2024", ax("2309.03883")]'''),
    # ---- W-seakr（W）
    ('W-seakr',
'''seakr: ["SeaKR, 2024", ax("2406.19215")],''',
'''seakr: ["SeaKR, ACL 2025", ax("2406.19215")],'''),
    # ---- W-new-entries（W）
    ('W-new-entries',
'''    // 綜述''',
'''    // 第六版新增：第 02 節的教科書與例子、第 03 節路線圖、第 08 節對照表、頁尾
    fbs1: ["Åström & Murray, Feedback Systems 第 1 版 ch.1（Princeton UP, 2008；作者網站電子版）", "http://www.cds.caltech.edu/~murray/books/AM08/pdf/am08-intro_30Jan08.pdf"],
    fbs7: ["Åström & Murray, Feedback Systems 第 2 版 ch.7 State Feedback（電子版 v3.1.5, 2020）", "http://www.cds.caltech.edu/~murray/books/AM08/pdf/fbs-statefbk_24Jul2020.pdf"],
    obc3: ["Murray, Optimization-Based Control ch.3 Receding Horizon Control（Caltech 講義 draft v2.1a, 2010）", "http://www.cds.caltech.edu/~murray/books/AM08/pdf/obc-rhc_22Dec09.pdf"],
    gammelli: ["Gammelli, Lorenzetti, Luo, Zardini & Pavone, Principles of Robot Autonomy（Cambridge UP 出版前版本, 2026）", ax("2608.03496")],
    ehl: ["E, Han & Li, Research in the Mathematical Sciences 2019", doi("10.1007/s40687-018-0172-y")],
    moore: ["Moore, Iterative Learning Control（ch.9，作者公開 PDF）", "https://people.mines.edu/kmoore/wp-content/uploads/sites/186/2022/03/survey.pdf"],
    bertsekas: ["Bertsekas, Dynamic Programming 講義（MIT 6.231, 2015）", "https://www.mit.edu/~dimitrib/DP_Slides_2015.pdf"],
    iec351a: ["IEC 60050-351:2013, International Electrotechnical Vocabulary, 351-47-01 closed-loop control（Electropedia）", "https://www.electropedia.org/iev/iev.nsf/display?openform&ievref=351-47-01"],
    iec351b: ["IEC 60050-351:2013, International Electrotechnical Vocabulary, 351-47-02 open-loop control（Electropedia）", "https://www.electropedia.org/iev/iev.nsf/display?openform&ievref=351-47-02"],
    pidsteer: ["PID Steering（Nguyen et al.）, ICLR 2026", ax("2510.04309")], odesteer: ["ODESteer（Zhao et al.）, ICLR 2026", ax("2602.17560")],
    alqr: ["A-LQR（Skifstad et al.）, ICML 2026", ax("2604.19018")], ctrlsteer: ["CTRL-STEER（Babu et al.）, CVPR 2026 Workshop on Visual Concepts", ax("2606.00269")],
    fallah: ["Fallah et al., 2026", ax("2611.06418")], recontrol: ["RE-Control（Kong et al.）, NeurIPS 2024", ax("2406.05954")],
    cast: ["CAST（Lee et al.）, ICLR 2025", ax("2409.05907")], alphaedit: ["AlphaEdit, ICLR 2025", ax("2410.02355")],
    ctune: ["Circuit-tuning（Fine-Tuning is Subgraph Search）, 2025", ax("2502.06106")],
    stream: ["StreamingLLM, ICLR 2024", ax("2309.17453")], razor: ["RazorAttention, ICLR 2025", ax("2407.15891")], duo: ["DuoAttention, ICLR 2025", ax("2410.10819")],
    didae: ["DiDAE-CFKD, 2026", ax("2610.00895")], reft: ["ReFT, NeurIPS 2024", ax("2404.03592")], korbak: ["Korbak et al.（CoT monitorability）, 2025", ax("2507.11473")],
    kundisch: ["Kundisch et al., Business & Information Systems Engineering 2022", doi("10.1007/s12599-021-00723-x")],
    montgomery: ["Montgomery, Issue Tracking Ecosystems: Context and Best Practices（博士論文，University of Hamburg, 2025；§2.4 轉引 Nickerson et al. 2013 的結束條件）", ax("2507.06704")],
    nickerson: ["Nickerson, Varshney & Muntermann, European Journal of Information Systems 2013", doi("10.1057/ejis.2012.26")],
    bartoszcze: ["Bartoszcze et al.（RepE 綜述）, 2025", ax("2502.17601")], likv: ["Li et al.（KV cache 綜述）, TMLR 2025", ax("2412.19442")],
    liang24: ["Liang et al.（controllable text generation 綜述）, 2024", ax("2408.12599")], si26: ["Si et al.（training-free trustworthy LLM）, 2026", ax("2604.15789")],
    pan25: ["Pan et al.（training-free alignment 綜述）, Findings of EMNLP 2025", doi("10.18653/v1/2025.findings-emnlp.238")],
    lertvit: ["Lertvittayakumjorn & Toni, TACL 2021", doi("10.1162/tacl_a_00440")], ren25: ["Ren et al.（unlearning SoK）, 2025", ax("2506.09227")],
    han24: ["Han et al.（PEFT 綜述）, TMLR 2024", ax("2403.14608")], cheng24: ["Cheng et al.（pruning 綜述）, IEEE TPAMI 2024", doi("10.1109/TPAMI.2024.3447085")],
    orgad26: ["Orgad et al., ICML 2026", ax("2605.11161")], albalak24: ["Albalak et al.（data selection 綜述）, TMLR 2024", "https://openreview.net/forum?id=XfHWcNTSHp"],
    // 綜述'''),
    # ---- W-zhang26（W）
    ('W-zhang26',
'''zhang26: ["Zhang et al., ACL Findings 2026", "https://aclanthology.org/2026.findings-acl.502/"],''',
'''zhang26: ["Zhang et al., Computer Science Review 62 (2026；同題另刊 Findings of ACL 2026)", doi("10.1016/j.cosrev.2026.101011")], zhang26acl: ["Zhang et al.（Locate, Steer, and Improve 的 ACL 版）, Findings of ACL 2026", "https://aclanthology.org/2026.findings-acl.502/"],'''),
    # ---- LAYERS-layer1（03）
    ('LAYERS-layer1',
'''    { id: "layer1", t: "第一層　解釋訊號從哪裡來", q: "這一層只回答「訊號怎麼產生」。產生解釋本身不算改模型，所以這層沒有 ●；有回饋子方向的標 ◐，並指向 3B 的哪條路線。", groups: [
      { id: "L1", t: "L1 Interpretable-by-design architectures", r: [
        { id: "L1.1", n: "Transparent additive &amp; rule models（GAM、EBM、NAM、CORELS）", m: "part", ask: "直接用人看得懂的模型。Rudin 主張高風險決策應直接用這類模型。", w: ["rudin", "ga2m", "ebm", "nam", "corels"], fb: "人工編輯加性模型的形狀函數（" + L("gamc") + "）→ " + C("C2") },
        { id: "L1.2", n: "Concept Bottleneck Models（CBM、CEM）", m: "part", ask: "先預測人定義的概念，再由概念預測答案。", w: ["cbm", "cem"], fb: "測試期概念干預 → " + C("C7") + "；干預感知訓練（" + L("intcem") + "）→ " + C("C1") },
        { id: "L1.3", n: "Prototype networks（ProtoPNet）", m: "part", ask: "用「像訓練資料裡的哪一塊」解釋判斷。", w: ["protop"], fb: L("protopd") + " → " + C("C2") },
        { id: "L1.4", n: "Self-explaining &amp; aligned architectures（SENN、B-cos）", m: "part", ask: "設計解釋與計算一致的網路。", w: ["senn", "bcos"], fb: "以 B-cos 解釋引導訓練（" + L("rao") + "）→ " + C("C1") },
        { id: "L1.5", n: "Selective rationalization", m: "part", ask: "模型先從輸入挑出一段理由，只看這段做預測。", w: ["lei", "fresh", "invrat"], fb: "InvRat 對模型自己抽出的理由施加不變性約束" },
        { id: "L1.6", n: "Neuro-symbolic architectures", m: "adj", ask: "把符號邏輯嵌入神經網路的建模與損失。", w: ["dpl", "ltn"], fb: "核心建模本身不讀出解釋再回饋；與 XIL 的交集見 " + L("stammer") + " → " + C("C2") }
      ]},
      { id: "L2", t: "L2 Post-hoc local attribution", r: [
        { id: "L2.1", n: "Gradient &amp; path-integral attribution（Saliency、Grad-CAM、IG）", m: "part", ask: "用輸出對輸入的梯度衡量重要性。", w: ["sal", "gradcam", "ig", "sg"], fb: "RRR、HINT、Teney et al. → " + C("C1") + "；AGD → " + C("C7") },
        { id: "L2.2", n: "Propagation-based attribution（LRP、DeepLIFT）", m: "part", ask: "把輸出分數逐層往回分配到輸入。", w: ["lrp", "deeplift"], fb: "ClArC → " + C("C3") + "；LRP 剪枝與量化 → " + C("C4") },
        { id: "L2.3", n: "Perturbation &amp; local surrogates（Occlusion、LIME、SHAP）", m: "part", ask: "擾動輸入看輸出變化，或用簡單模型局部近似。", w: ["occl", "lime", "shap"], fb: "OAR、SHAP 引導 actor-critic → " + C("C1") },
        { id: "L2.4", n: "Local rules（Anchors）", m: "nil", ask: "用「滿足這些條件預測就不變」的規則描述單一預測。", w: ["anchors"], fb: "只給人看" },
        { id: "L2.5", n: "Counterfactual explanations", m: "adj", ask: "輸入要改成怎樣，結果才會不同？", w: ["wachter", "dice"], fb: "主要給受決策影響的人做追索 → " + C("U2") }
      ]},
      { id: "L3", t: "L3 Post-hoc global analysis", r: [
        { id: "L3.1", n: "Concept discovery &amp; testing（TCAV、ACE、CRAFT）", m: "part", ask: "模型內部對某個人類概念有多敏感？", w: ["netdis", "tcav", "ace", "craft"], fb: "以概念向量補償偽影（ClArC）→ " + C("C3") },
        { id: "L3.2", n: "Feature-effect curves（PDP、ICE、ALE）", m: "nil", ask: "某個特徵整體上如何影響預測？", w: ["pdp", "ice", "ale"], fb: "只給人看" },
        { id: "L3.3", n: "Global surrogate models", m: "nil", ask: "用可讀模型近似整個黑盒。", w: ["sdt"], fb: "只給人看" },
        { id: "L3.4", n: "Feature visualization", m: "nil", ask: "什麼輸入會讓某個神經元最活躍？", w: ["featvis"], fb: "只給人看" }
      ]},
      { id: "L4", t: "L4 Data-centric explanation", r: [
        { id: "L4.1", n: "Training data attribution（influence functions、TracIn、TRAK）", m: "part", ask: "每筆訓練資料對某個預測影響多大？", w: ["inf", "rep", "dshap", "tracin", "trak", "dtrak"], fb: "資料清洗與挑選 → " + C("C5") },
        { id: "L4.2", n: "Prototypes &amp; criticisms", m: "nil", ask: "挑出最有代表性與最不典型的樣本。", w: ["mmd"], fb: "只給人看" },
        { id: "L4.3", n: "Failure-slice discovery", m: "part", ask: "找出模型系統性出錯的資料子群。", w: ["domino", "jain23"], fb: "依切片補資料或修正 → " + C("C5") }
      ]},
      { id: "L5", t: "L5 Representation &amp; mechanistic analysis", r: [
        { id: "L5.1", n: "Probing &amp; representation geometry", m: "part", ask: "內部表徵有沒有編碼某個性質、以什麼幾何形式？", w: ["probe", "belinkov", "lrh"], fb: "概念擦除 → " + C("C3") + "；steering → " + C("C7") + "；探針懲罰 → " + C("C8") },
        { id: "L5.2", n: "Sparse dictionary learning（SAE、transcoder）", m: "part", ask: "把激活拆成大量可命名的稀疏特徵。", w: ["sae", "templeton", "trans"], fb: "特徵電路消融 → " + C("C3") + "；特徵夾制與條件式護欄 → " + C("C7") },
        { id: "L5.3", n: "Circuit discovery &amp; causal tracing", m: "part", ask: "哪些元件負責這個行為？", w: ["ioi", "acdc", "sfc"], fb: "定位後編輯或遺忘 → " + C("C6") },
        { id: "L5.4", n: "Causal abstraction &amp; alignment（DAS）", m: "part", ask: "模型內部是否實作了某個高階因果模型？", w: ["cabs", "das"], fb: "IIT 把它變成訓練目標 → " + C("C1") },
        { id: "L5.5", n: "Layer-wise decoding（logit lens、tuned lens）", m: "part", ask: "中間層「已經想到」哪個答案？", w: ["logitlens", "tuned"], fb: "對比解碼（DoLa）→ " + C("C7") },
        { id: "L5.6", n: "Model diffing（crosscoder）", m: "part", ask: "微調前後，模型內部改了什麼？", w: ["xcoder", "adl"], fb: "多數用於審計 → " + C("U1") + "；Delta-Crosscoder 以負向 steering 抑制 → " + C("C7") }
      ]},
      { id: "L6", t: "L6 Language-level explanation", r: [
        { id: "L6.1", n: "Natural-language explanations", m: "adj", ask: "讓模型輸出文字解釋，或拿人寫的解釋當監督。", w: ["esnli", "cage", "hase"], fb: "解釋多來自人類標註，不是讀模型 → 見「相鄰但不收錄」" },
        { id: "L6.2", n: "CoT monitoring", m: "part", ask: "讀模型自己的思維鏈，偵測不當行為。", w: ["baker"], fb: "監控結果進 RL 獎勵 → " + C("C8") }
      ]}
    ]},''',
'''    { id: "layer1", t: "第一層　解釋訊號從哪裡來", q: "這一層只回答「訊號怎麼產生」。產生解釋本身不算改模型，所以這層沒有 ●；有回饋子方向的標 ◐，並舉出它流向 3B 的主要機制類別與社群視圖（不是完整清單；每個 loop 的分類見第 04 章）。每組標題後註明對應的讀數類別 R1（定義見第 02 章）。", groups: [
      { id: "S1", t: "S1 Interpretable-by-design architectures（讀數類別 read.13）", r: [
        { id: "S1.1", n: "Transparent additive &amp; rule models（GAM、EBM、NAM、CORELS）", m: "part", ask: "直接用人看得懂的模型。Rudin 主張高風險決策應直接用這類模型。", w: ["rudin", "ga2m", "ga2mmed", "ebm", "nam", "corels"], fb: "人檢視並直接編輯加性模型的形狀函數，改動存進模型（" + L("gamc") + "）→ " + C("mech.04") },
        { id: "S1.2", n: "Concept Bottleneck Models（CBM、CEM）", m: "part", ask: "先預測人定義的概念，再由概念預測答案。", w: ["cbm", "cem"], fb: "測試期由人（或以概念真值模擬的人）修正概念值 → " + C("mech.05") + "（view.02）；以固定規則覆寫概念值做 steering → " + C("mech.05") + "（view.07）；干預感知訓練（" + L("intcem") + "）→ view.01" },
        { id: "S1.3", n: "Prototype networks（ProtoPNet）", m: "part", ask: "用「像訓練資料裡的哪一塊」解釋判斷。", w: ["protop"], fb: "人每輪檢視重訓後的原型、標出要忘掉或保留的原型（" + L("protopd") + "）→ view.01、view.02" },
        { id: "S1.4", n: "Self-explaining &amp; aligned architectures（SENN、B-cos）", m: "part", ask: "設計解釋與計算一致的網路。", w: ["senn", "bcos"], fb: "以 B-cos 解釋引導訓練、解釋進 loss（" + L("rao") + "）→ " + C("mech.02") + "（view.01）" },
        { id: "S1.5", n: "Selective rationalization", m: "part", ask: "模型先從輸入挑出一段理由，只看這段做預測。", w: ["lei", "fresh", "invrat"], fb: "InvRat 把「理由要讓同一個 predictor 在不同環境都最佳」的不變性約束寫進訓練目標 → view.01" },
        { id: "S1.6", n: "Neuro-symbolic architectures", m: "part", ask: "把符號邏輯嵌入神經網路的建模與損失。", w: ["dpl", "ltn"], fb: "核心建模本身不讀出解釋再回饋；依 neuro-symbolic 模型的物件層級語意解釋修正模型（" + L("stammer") + "）→ view.01" }
      ]},
      { id: "S2", t: "S2 Post-hoc local attribution（讀數類別 read.01、read.02）", r: [
        { id: "S2.1", n: "Gradient &amp; path-integral attribution（Saliency、Grad-CAM、IG）", m: "part", ask: "用輸出對輸入或中間特徵圖的梯度衡量重要性：Saliency 取輸入梯度，Grad-CAM 以最後一個卷積層特徵圖的梯度加權該特徵圖，IG 沿基準點到輸入的直線路徑積分梯度。", w: ["sal", "gradcam", "ig", "sg"], fb: L("rrr") + "、" + L("hint") + "、" + L("teney") + " 把梯度解釋寫進 loss → " + C("mech.02") + "（view.01）；以梯度或 IG 選出要編輯或遺忘的層與神經元、只改那些位置 → view.06" },
        { id: "S2.2", n: "Propagation-based attribution（LRP、DeepLIFT）", m: "part", ask: "把輸出分數逐層往回分配到輸入。", w: ["lrp", "deeplift"], fb: L("clarc") + " 以概念向量移除偽影 → view.03；LRP 剪枝與量化（" + L("prune") + "、" + L("ecqx") + "）→ view.04；" + L("cdep") + " 懲罰 contextual decomposition 解釋 → " + C("mech.02") + "（view.01）；" + L("agd") + " 每個解碼步依 AttnLRP 歸因選下一個 token → " + C("mech.06") + "（view.07）" },
        { id: "S2.3", n: "Perturbation &amp; local surrogates（Occlusion、LIME、SHAP）", m: "part", ask: "擾動輸入看輸出變化，或用簡單模型局部近似。", w: ["occl", "lime", "shap"], fb: L("oar") + " 以遮罩 token 的擾動量測重塑 RL advantage → " + C("mech.02") + "（view.01）；" + L("rsa2c") + " → view.01；" + L("xil") + " 以 LIME 解釋讓人提供反例、加進訓練資料 → " + C("mech.01") + "（view.02、view.05）" },
        { id: "S2.4", n: "Local rules（Anchors）", m: "nil", ask: "用 if-then 規則描述單一預測：滿足規則中的條件時，其餘特徵怎麼變，預測都以高機率不變（high precision）。", w: ["anchors"], fb: "只給人看" },
        { id: "S2.5", n: "Counterfactual explanations", m: "part", ask: "輸入要改成怎樣，結果才會不同？", w: ["wachter", "dice"], fb: "主要給受決策影響的人做追索 → " + C("H2") + "；以模型的反事實解釋產生訓練資料再微調（" + L("didae") + "）→ " + C("mech.01") + "（view.05）" }
      ]},
      { id: "S3", t: "S3 Post-hoc global analysis（讀數類別依收錄方法逐一對應，多為 read.04、read.07、read.08）", r: [
        { id: "S3.1", n: "Concept discovery &amp; testing（TCAV、ACE、CRAFT）", m: "part", ask: "模型內部有哪些人類可理解的概念（Network Dissection、ACE、CRAFT）？預測對某個概念有多敏感（TCAV）？", w: ["netdis", "tcav", "ace", "craft"], fb: L("clarc") + " 以概念向量移除偽影 → view.03" },
        { id: "S3.2", n: "Feature-effect curves（PDP、ICE、ALE）", m: "nil", ask: "某個特徵整體上如何影響預測？", w: ["pdp", "ice", "ale"], fb: "只給人看" },
        { id: "S3.3", n: "Global surrogate models", m: "nil", ask: "用可讀模型近似整個黑盒。", w: ["sdt"], fb: "只給人看" },
        { id: "S3.4", n: "Feature visualization", m: "nil", ask: "什麼輸入會讓某個神經元最活躍？", w: ["featvis"], fb: "只給人看" }
      ]},
      { id: "S4", t: "S4 Data-centric explanation（讀數類別 read.03）", r: [
        { id: "S4.1", n: "Training data attribution（influence functions、TracIn、TRAK）", m: "part", ask: "每筆訓練資料對某個預測（或對模型整體表現，例如 Data Shapley）影響多大？", w: ["inf", "rep", "dshap", "tracin", "trak", "dtrak"], fb: "依資料歸因挑選、清洗或補充訓練資料（例如 " + L("less") + "）→ " + C("mech.01") + "（view.05）" },
        { id: "S4.2", n: "Prototypes &amp; criticisms", m: "nil", ask: "挑出最有代表性與最不典型的樣本。", w: ["mmd"], fb: "只給人看" },
        { id: "S4.3", n: "Failure-slice discovery", m: "adj", ask: "例如 Domino 用 cross-modal embedding 和模型的預測錯誤找出表現差、又有共同特徵的資料子群。", w: ["domino", "jain23"], fb: "此處的案例依外部 embedding 和預測結果診斷。若用子群決定補哪些資料，仍要檢查決策訊號是否來自對目標模型的 interpretability readout。<a href='#s-def'>收錄條件</a>" }
      ]},
      { id: "S5", t: "S5 Representation &amp; mechanistic analysis（讀數類別 read.04–read.09）", r: [
        { id: "S5.1", n: "Probing &amp; representation geometry", m: "part", ask: "內部表徵有沒有編碼某個性質、以什麼幾何形式？", w: ["probe", "belinkov", "lrh"], fb: "概念擦除 → view.03；steering → " + C("mech.05") + "（view.07）；deception probe 的分數進訓練 reward（" + L("obfus") + "）→ " + C("mech.02") + "（view.01、view.08）" },
        { id: "S5.2", n: "Sparse dictionary learning（SAE、transcoder）", m: "part", ask: "把激活（SAE）或 MLP 子層的輸入到輸出映射（transcoder）改寫成大量可命名的稀疏特徵。", w: ["sae", "templeton", "trans"], fb: "特徵電路消融（" + L("sfc") + " 的 SHIFT：研究者看過特徵後挑出要 ablate 的）→ " + C("mech.05") + "（view.03、view.07）；特徵 steering、夾制與條件式護欄（例如 " + L("dsg") + "）→ " + C("mech.05") + "（view.07）" },
        { id: "S5.3", n: "Circuit discovery &amp; causal tracing", m: "part", ask: "哪些元件負責這個行為？", w: ["ioi", "acdc", "sfc"], fb: "定位後只改定位處的編輯或遺忘 → view.06；以因果定位決定剪掉、量化或保留哪些 head 或 layer（例如 " + L("duo") + " 的 KV 保留）→ view.04" },
        { id: "S5.4", n: "Causal abstraction &amp; alignment（DAS）", m: "part", ask: "模型內部是否實作了某個高階因果模型？", w: ["cabs", "das"], fb: L("iit") + " 把對齊高階因果模型寫成訓練目標 → " + C("mech.02") + "（view.01）" },
        { id: "S5.5", n: "Layer-wise decoding（logit lens、tuned lens）", m: "part", ask: "logit lens 使用模型的輸出投影。tuned lens 用學得的轉換把各層表徵映射到輸出空間。", w: ["logitlens", "tuned"], fb: "對比解碼（" + L("dola") + "）→ " + C("mech.06") + "（view.07）；把 logit-lens 讀數寫進 loss 或 reward → view.01；以 logit lens 找出要編輯的層或神經元 → view.06" },
        { id: "S5.6", n: "Model diffing（crosscoder）", m: "part", ask: "微調前後，模型內部改了什麼？", w: ["xcoder", "adl"], fb: "常用於審計（例如 " + L("adl") + "）→ " + C("H1") + "；" + L("delta") + " 以負向 steering 抑制 → " + C("mech.05") + "（view.07）；以 model diffing 找到的 SAE 特徵做擦除 → view.03" }
      ]},
      { id: "S6", t: "S6 Language-level explanation（讀數類別 read.12）", r: [
        { id: "S6.1", n: "Natural-language explanations", m: "adj", ask: "讓模型輸出文字解釋，或拿人寫的解釋當監督。", w: ["esnli", "cage", "hase"], fb: "拿人寫的解釋當監督會改模型，但訊號來自人類標註，不是讀模型本身的計算 → 見「相鄰但不收錄」" },
        { id: "S6.2", n: "CoT monitoring", m: "part", ask: "由另一個模型（CoT monitor）讀思維鏈，偵測不當行為。", w: ["baker"], fb: L("baker") + " 把 CoT monitor 的判斷放進 RL reward → " + C("mech.02") + "（view.08）；推論期依監控結果拒絕樣本（test-time rejection sampling）→ " + C("mech.06") + "（view.08）" }
      ]},
      { id: "S7", t: "S7 Internal-state statistics（讀數類別 read.10、read.11）", r: [
        { id: "S7.1", n: "Attention &amp; activation statistics", m: "part", ask: "不依學得方向的內部統計：注意力分數、激活大小或頻率、activation×weight、相似度與距離。", w: ["stream", "razor"], fb: "依注意力統計決定 KV cache 的保留或驅逐（" + L("stream") + " 的 attention sink、" + L("razor") + " 的 retrieval head）→ " + C("mech.08") + "（view.04）" },
        { id: "S7.2", n: "Internal uncertainty", m: "part", ask: "由中間層狀態或注意力算出、表示模型對這次輸出不確定度的量；只用最後輸出分布的 entropy 或機率不算讀數。", w: ["seakr"], fb: "依內部不確定度決定要不要檢索（" + L("seakr") + "）→ " + C("mech.07") + "（view.09）" }
      ]}
    ]},'''),
    # ---- LAYERS-layer2（03）
    ('LAYERS-layer2',
'''    { id: "layer2", t: "第二層　訊號可不可信、對人有沒有用", q: "橫跨所有方法的元層。這些研究本身不改模型，但決定了回饋會不會修錯東西。", groups: [
      { id: "M", t: "M Evaluation, reliability &amp; human factors", r: [
        { id: "M1", n: "Faithfulness evaluation", m: "adj", ask: "解釋有沒有反映模型真正依賴的東西？注意力與思維鏈的忠實度爭論也在這裡。", w: ["sanity", "roar", "jain", "wieg", "turpin", "lanham"], fb: "閉環的前提：讀出不忠實，回饋就是在修錯的東西" },
        { id: "M2", n: "Robustness, manipulation &amp; optimization risk（obfuscation）", m: "adj", ask: "解釋能不能被改變而行為不變？拿它當優化目標會不會被規避？", w: ["ghor", "domb", "heo", "slack", "fairwash", "baker", "obfus"], fb: "直接對應訓練期閉環的規避風險" },
        { id: "M3", n: "Axioms &amp; theoretical limits", m: "adj", ask: "歸因方法應滿足哪些性質、做得到什麼？", w: ["ig", "bilodeau"], fb: "界定歸因當成訓練先驗的理論極限" },
        { id: "M4", n: "Human-centered studies", m: "adj", ask: "人能不能正確理解解釋、避免過度依賴？", w: ["doshi", "kulesza", "bansal", "bucinca"], fb: "決定人在迴路時修正的品質 → " + C("C2") },
        { id: "M5", n: "Regulation &amp; right to explanation", m: "nil", ask: "法規要求什麼樣的解釋？", w: ["gdpr"], fb: "外部規範，不進入模型回饋" }
      ]}
    ]},''',
'''    { id: "layer2", t: "第二層　訊號可不可信、對人有沒有用", q: "這一層的研究目的是檢驗訊號是否可信、對人有沒有用，多數研究本身不改模型。其中 Baker et al. 與 Obfuscation Atlas 同時是第 04 章收錄的回饋 loop（把監控器讀數放進訓練 reward）。Q1–Q4 決定回饋會不會修錯東西，Q5 是外部規範。", groups: [
      { id: "Q", t: "Q Evaluation, reliability &amp; human factors", r: [
        { id: "Q1", n: "Faithfulness evaluation", m: "adj", ask: "研究可以隨機化權重以檢查 saliency map，也可以改動提示或推理文字以檢查 chain of thought。", w: ["sanity", "roar", "jain", "wieg", "turpin", "lanham"], fb: "用這些研究評估 readout 反映模型行為的程度。判讀介入結果時可另外檢查目標行為與副作用。<a href='#s-fields'>查 V1–V3</a>" },
        { id: "Q2", n: "Robustness, manipulation &amp; optimization risk（obfuscation）", m: "adj", ask: "可觀察模型是否學會降低監控器分數，同時保留監控器要偵測的行為。", w: ["ghor", "domb", "heo", "slack", "fairwash", "baker", "obfus"], fb: "Baker et al. 與 Obfuscation Atlas 也提供把 monitor 或 probe 的讀數寫入訓練 reward 的案例。<a href='#s5-p-warn'>第 06 章的 ⚠ 定義與實證</a>" },
        { id: "Q3", n: "Axioms &amp; theoretical limits", m: "adj", ask: "Bilodeau et al. 證明，在足夠豐富的模型類別中，complete 且 linear 的 attribution 可能無法比隨機猜測更好地推斷某些模型行為，例如對輸入做小幅改動時的反應。", w: ["ig", "bilodeau"], fb: "若 controller 用 attribution 來推斷這類行為，可另用模型實際的反應檢查推斷。<a href='#s-fields'>查 V1 readout evidence</a>" },
        { id: "Q4", n: "Human-centered studies", m: "adj", ask: "人能不能正確理解解釋、避免過度依賴？", w: ["doshi", "kulesza", "bansal", "bucinca"], fb: "決定人在迴路時修正的品質 → view.02" },
        { id: "Q5", n: "Regulation &amp; right to explanation", m: "nil", ask: "法規要求什麼樣的解釋？", w: ["gdpr"], fb: "外部規範，不進入模型回饋" }
      ]}
    ]},'''),
    # ---- LAYERS-layer3-header-and-3A（03）
    ('LAYERS-layer3-header-and-3A',
'''    { id: "layer3", t: "第三層　訊號拿來做什麼", q: "訊號流出模型後，要嘛給人或外部系統用（3A），要嘛回饋給模型（3B）。3B 依研究社群與技術傳統分路線，不依介入階段分，以免和屬性框架重複。", groups: [
      { id: "3A", t: "3A For humans or external systems（給人或外部系統用）", r: [
        { id: "U1", n: "Model auditing &amp; safety evaluation", m: "adj", ask: "找出偏誤、捷徑或隱藏目標；常是 3B 修正的前一步。", w: ["spray", "audit", "adl"], fb: "只診斷不修正" },
        { id: "U2", n: "Recourse &amp; decision support", m: "nil", ask: "告訴受影響的人怎麼改條件才能得到不同結果。", w: ["wachter", "dice"], fb: "回饋對象是人" },
        { id: "U3", n: "Scientific discovery &amp; knowledge extraction", m: "nil", ask: "從模型中萃取關於資料領域的知識。", w: ["murdoch"], fb: "Murdoch et al. 把可解釋機器學習定義為萃取領域關係的知識" },
        { id: "U4", n: "Interactive editing of generated content", m: "nil", ask: "操作內部表徵改變單次生成結果，不改進模型。", w: ["p2p"], fb: "對象是生成內容" }''',
'''    { id: "layer3", t: "第三層　訊號拿來做什麼", q: "訊號流出模型後，要嘛給人或外部系統用（3A），要嘛回饋給模型（3B）。3B 依讀數決定的改動直接寫入的位置分成 8 個機制類別：同一個位置在不同時間寫入時用階段 U1 區分，訓練期再依讀數進入參數最佳化的方式（U6）分成 mech.01–mech.03（定義見第 02 章）。3B 卡片上的 ⚠ 依第 02 章的衍生規則計算，相關實證見第 06 章。", groups: [
      { id: "3A", t: "3A For humans or external systems（給人或外部系統用）", r: [
        { id: "H1", n: "Model auditing &amp; safety evaluation", m: "adj", ask: "找出偏誤、捷徑或隱藏目標；常是 3B 修正的前一步。", w: ["spray", "audit", "adl"], fb: "只診斷不修正" },
        { id: "H2", n: "Recourse &amp; decision support", m: "adj", ask: "告訴受影響的人怎麼改條件才能得到不同結果。", w: ["wachter", "dice"], fb: "回饋對象是人" },
        { id: "H3", n: "Scientific discovery &amp; knowledge extraction", m: "nil", ask: "從模型中萃取關於資料領域的知識。", w: ["murdoch"], fb: "Murdoch et al. 把可解釋機器學習定義為：從機器學習模型萃取相關知識，這些知識關於資料中含有的、或模型學到的關係" },
        { id: "H4", n: "Interactive editing of generated content", m: "adj", ask: "Prompt-to-Prompt 把原圖生成時的 cross-attention map 注入編輯流程，依使用者改寫的 prompt 編輯圖像。", w: ["p2p"], fb: "這裡按研究用途把它放在內容編輯。要對照模型介入，可查依 readout 選擇方向或特徵的推論案例 " + C("mech.05") }'''),
    # ---- SURVEYS-and-COMM（08（舊 07））
    ('SURVEYS-and-COMM',
'''  var SURVEYS = [
    ["lipton", "對人的透明性（可模擬、可分解、演算法透明）vs. 事後解釋", "—"],
    ["guidotti", "面對的問題、解釋器形式、黑盒類型、資料類型", "#12 存取需求（已併入衍生欄 D3）"],
    ["murdoch", "模型本身可解釋 vs. 事後；子類稀疏、模組化、可模擬；PDR 評估準則", "#11(a) 忠實度"],
    ["sokol", "功能、操作、可用性、安全、驗證五個維度", "#4 控制器（互動方式）、#11"],
    ["speith", "整理出四種分類做法：依運作方式、依產出結果、概念式（階段、適用性、範圍）、混合式", "#2 讀出機制"],
    ["rauker", "解釋網路的哪個部分（權重、神經元、子網路、表徵）× 訓練中或訓練後", "#1 讀取對象、#9 結構位置"],
    ["zhao24", "LLM 訓練範式（微調、提示）× 局部或全域", "—"],
    ["nauta", "12 個評估解釋品質的概念屬性（Co-12）", "#11 驗證嚴謹度"],
    ["weber", "改動訓練迴圈的部位：資料、中間特徵、損失、梯度、模型；改進性質另有分類", "#8 介入對象、#10 介入目標"],
    ["gao", "全域 vs. 局部引導；解釋監督、解釋正則化、解釋導向資料擴增", "#8 介入對象、#3 目標規格"],
    ["friedrich", "XIL 的四個模組：Select、Explain、Obtain、Revise", "#4 控制器、#8 介入對象"],
    ["teso", "解釋的預期用途 × 互動的結構方式", "#4 控制器、#10 介入目標"],
    ["yao", "修改參數 vs. 保留參數（外部記憶、額外參數）", "D2 持續性、#8"],
    ["wangke", "外部記憶、全域優化、局部修改", "D2 持續性、#9 結構位置"],
    ["hamm", "訓練資料歸因：重新訓練式 vs. 梯度式", "#2 讀出機制"],
    ["zhang26", "可解釋物件 × 定位或引導；應用分對齊、能力、效率", "#2、#9、#10"],
    ["cai26", "應用目標、可解釋目標（token、表徵、層、head、神經元、電路）、可解釋方法、可行動介入（steering、編輯、抑制、增強、剪枝）", "#10、#9、#2、#8"],
    ["wehner", "表徵工程（RepE）的 pipeline 三面向：Representation Identification（用資料或評分函數找出概念在激活中的表徵，例如 CAA 的正負樣本平均差）、Representation Operationalization（概念算子的形狀與意義，例如一個方向）、Representation Control（推論時改激活或改權重）", "R1 readout mechanism、U2 form、U1 stage"],
    ["lee25", "安全導向：§3 解釋方法（歸因到訓練過程、找關鍵輸入 token、推論時內部狀態的 probing／擾動／以語言解讀、自我解釋）；§4 用解釋增強安全（注意相關輸入 token、修改內部：steer latent vectors／調變 neuron／編輯有害元件、輸出前驗證、自我推理）；§5 工具", "R1、M2、U2、G1"]
  ];''',
'''  var SURVEYS = [
    ["lipton", "對人的透明性（可模擬、可分解、演算法透明）vs. 事後解釋", "—"],
    ["guidotti", "面對的問題（model explanation、outcome explanation 等）、解釋器形式、黑盒類型、資料類型", "R2 aggregation（outcome vs. model explanation）、R1 readout family（解釋器形式）、D3 minimum access（只對應 model-agnostic 與特定模型之分）"],
    ["murdoch", "模型本身可解釋（稀疏、可模擬、模組化、依領域知識的特徵工程、依模型的特徵工程）vs. 事後（dataset-level vs. prediction-level）；PDR 評估準則（predictive accuracy、descriptive accuracy、relevancy）", "V1 readout evidence、R2 aggregation（dataset-level vs. prediction-level）"],
    ["sokol", "功能、操作、可用性、安全、驗證五個維度", "π2 executor（互動方式）、V1–V3 evidence、R2 aggregation（local／cohort／global）"],
    ["speith", "整理出四種分類做法：依運作方式、依產出結果、概念式（階段、適用性、範圍）、混合式", "R1 readout family、R2 aggregation（範圍）"],
    ["rauker", "解釋網路的哪個部分（權重、神經元、子網路、表徵）× 訓練中或訓練後", "M1 read surface、U4 granularity"],
    ["zhao24", "LLM 訓練範式（微調、提示）× 局部或全域", "R2 aggregation（局部 vs. 全域）"],
    ["nauta", "12 個評估解釋品質的概念屬性（Co-12）", "V1–V3 evidence"],
    ["weber", "改動訓練迴圈的部位：資料、中間特徵、損失、梯度、模型；另依改進的性質（performance、convergence、robustness、efficiency、reasoning、equality）、人的參與程度、是否 model-agnostic 比較", "M2 write surface（對應機制類別）、G1 primary goal、π2 executor、D3 minimum access"],
    ["gao", "全域 vs. 局部引導；解釋監督、解釋正則化、解釋導向資料擴增", "M2 write surface、R3 target specification、R2 aggregation（全域 vs. 局部）"],
    ["friedrich", "XIL 的四個模組：Select、Explain、Obtain、Revise", "R1 readout family（Explain）、R3 target specification（Obtain）、M2 write surface（Revise）"],
    ["teso", "目標（從頭學、編輯、除錯）× 機器解釋類型（input attribution、example attribution、rules、concept attribution）× 人類回饋類型 × 併入方式（直接更新參數、加資料重訓、auxiliary loss）（§2.5、Table 1）；原則 (1) 要求互動反覆進行", "R1 readout family（解釋類型）、M2 write surface（併入方式）、π2 executor、G1 primary goal"],
    ["yao", "修改參數 vs. 保留參數（外部記憶、額外參數）", "D2 persistence、M2 write surface"],
    ["wangke", "外部記憶、全域優化、局部修改", "D2 persistence、U4 granularity"],
    ["hamm", "訓練資料歸因：重新訓練式 vs. 梯度式", "R1 readout family（read.03 training-data attribution 之內的細分）"],
    ["zhang26", "可解釋物件 × 定位或引導；應用分對齊、能力、效率", "R1 readout family、U2 operation、U4 granularity、G1 primary goal"],
    ["cai26", "應用目標、可解釋目標（token、表徵、層、head、神經元、電路）、可解釋方法、可行動介入（steering、編輯、抑制、增強、剪枝）", "G1 primary goal、U4 granularity、R1 readout family、U2 operation"],
    ["wehner", "表徵工程（RepE）的 pipeline 三面向：Representation Identification（找出概念在激活中的表徵：input reading，例如 CAA 的正負樣本平均差；output optimization，用評分函數最佳化激活；unsupervised feature learning，例如 SAE）、Representation Operationalization（概念算子的形狀與意義，例如一個方向）、Representation Control（推論時改激活，或一次性改權重）；activation steering 另依是否隨輸入而變區分（§6.1.2）", "R1 readout family、U2 operation、U1 stage、π1 control law、π3（只分得出事先固定與依輸入而變）"],
    ["lee25", "安全導向：§3 解釋方法（歸因到訓練過程、找關鍵輸入 token、推論時內部狀態的 probing／擾動／以語言解讀、自我解釋）；§4 用解釋增強安全（注意相關輸入 token、修改內部：steer latent vectors／調變 neuron／編輯有害元件、輸出前驗證、自我推理）；§5 工具", "R1 readout family、M2 write surface、U2 operation、G1 primary goal"]
  ];
  // 第六版：各社群用語與本標準的對照（設計檔 §11）；[用語, [出處], 本標準]
  var COMM = [
    ["constant vs. dynamic steering", ["bartoszcze"], "constant／dynamic 描述 steering 在執行時是否調整。判 π3 時也要檢查建構與執行中的重讀。"],
    ["dynamic activation steering（§6.1.2）", ["wehner"], "依輸入或狀態調整是否介入、介入強度等。判 L1／L2 時檢查受介入影響的新讀數是否用來決定後續介入。"],
    ["static vs. dynamic KV selection", ["likv"], "static（只在 prefill 篩選）≈ L1；prefill 時定下的保留樣式若在生成中每步套用 → L2（token）（本標準依讀取判準把固定 KV 樣式也算讀取；依功能計數時計為併進結構版本的標籤）；dynamic（解碼中持續重選）≈ L2（token）"],
    ["prompt engineering／latent space manipulation／decoding-time intervention", ["liang24"], "mech.07／mech.05／mech.06"],
    ["input／internal／output level", ["si26"], "mech.07／mech.05（含 mech.08）／mech.06"],
    ["pre-／in-／post-decoding", ["pan25"], "mech.07／mech.05 加上 mech.06 的 token 層級／mech.06 的序列層級與拒答"],
    ["loss vs. gradient augmentation", ["weber"], "mech.02／mech.03"],
    ["model／data／training update", ["lertvit"], "mech.04（或 mech.05）／mech.01／mech.02、mech.03"],
    ["preserve vs. modify parameters", ["yao"], "D2 persistence"],
    ["locate-then-edit", ["zhang26", "yao"], "view.06 且 mech.04"],
    ["removal vs. suppression", ["ren25"], "remove_target 與 U2（可在 P3 註記）"],
    ["selective PEFT with masks", ["han24"], "訓練時以遮罩限制參數更新 → mech.03。若每 k 步從受前次介入影響的狀態重讀，並用它決定下一個遮罩 → L2（every k steps）。"],
    ["when to prune", ["cheng24"], "訓練前或訓練中 → mech.03；訓練後 → mech.04；執行時 → mech.05"],
    ["leverage points：data／input／training／direct control", ["orgad26"], "mech.01／mech.07／mech.02、mech.03／mech.04、mech.05"],
    ["data mixing", ["albalak24"], "mech.01（取樣比例）；每筆樣本的 loss 權重 → mech.02（邊界規則 B19）"]
  ];'''),
    # ---- surveys-render-and-COMM（08（舊 07））
    ('surveys-render-and-COMM',
'''  document.querySelector("#survey-table tbody").innerHTML = SURVEYS.map(function (s) {
    return "<tr><td>" + L(s[0]) + "</td><td>" + W[s[0]][0].split(", ").slice(1).join(", ") + "</td><td>" + s[1] + "</td><td>" + s[2] + "</td></tr>";
  }).join("");''',
'''  document.querySelector("#survey-table tbody").innerHTML = SURVEYS.map(function (s) {
    return "<tr><td>" + L(s[0]) + "</td><td>" + W[s[0]][0].split(", ").slice(1).join(", ") + "</td><td>" + s[1] + "</td><td>" + s[2] + "</td></tr>";
  }).join("");
  document.querySelector("#comm-table tbody").innerHTML = COMM.map(function (c) {
    return "<tr><td>" + c[0] + '<br><span class="muted">' + Ls(c[1]) + "</span></td><td>" + c[2] + "</td></tr>";
  }).join("");'''),
    # ---- loop-diagram-captions（00）
    ('loop-diagram-captions',
'''    none: "只有讀出：訊號給人看或做分析，沒有人或演算法拿它去改模型。地圖上的第一層、第二層與 3A 都在這裡。",
    open: "有控制器和介入，但介入之後的模型不會再被讀一次（左邊虛線）。L0 與 L1 都屬於開環。",
    closed: "介入改變了模型，改變後的模型再被讀一次，新讀數決定下一次怎麼介入。這條回來的箭頭就是閉環的「環」。"''',
'''    none: "只有讀出：訊號給人看或做分析，沒有拿它去改模型、輸入或輸出，不收錄。地圖上的第一層、第二層與 3A 主要在這裡。",
    open: "有讀數、控制器和寫入，但寫入之後沒有讀取再影響寫入（左邊虛線）。L0（事先決定、所有單位共用）與 L1（每個單位依自己的量測決定一次）都屬於開環。",
    closed: "寫入改變了受控狀態；之後的讀取受這次寫入影響，而且改變了之後的寫入（L2）。這條回來的箭頭就是閉環的「環」。"'''),
    # ---- toy-chart-L0-line（02）
    ('toy-chart-L0-line',
'''    open.push(Math.max(0, open[i] + d - 3));''',
'''    open.push(open[i] + d - 2);'''),
    # ---- quiz-results（02）
    ('quiz-results',
'''  document.getElementById("q1n").addEventListener("click", function () { qs("q2", false); qs("q3", false); result("none", "無回饋（pure diagnosis）：只有讀出，沒有介入。屬於第一層、第二層或 3A。"); });
  document.getElementById("q1y").addEventListener("click", function () { res.hidden = true; qs("q2", true); qs("q3", false); });
  document.getElementById("q2n").addEventListener("click", function () { qs("q3", false); result("open", "L0 fixed feedforward：介入開始後不再使用任何讀數（插入 fixed operator 也算這一類）。"); });
  document.getElementById("q2y").addEventListener("click", function () { res.hidden = true; qs("q3", true); });
  document.getElementById("q3n").addEventListener("click", function () { result("l1", "L1 instance-conditioned feedforward：讀數決定了這一次的介入，但不再重讀。"); });
  document.getElementById("q3y").addEventListener("click", function () { result("closed", "L2 closed loop：下一次介入取決於被改過之後的讀數。記得寫明一輪的單位（period）。"); });''',
'''  document.getElementById("q1n").addEventListener("click", function () { qs("q2", false); qs("q3", false); result("none", "無回饋（pure diagnosis）：只有讀出，沒有寫入，不收錄。屬於第一層、第二層或 3A。"); });
  document.getElementById("q1y").addEventListener("click", function () { res.hidden = true; qs("q2", true); qs("q3", false); });
  document.getElementById("q2n").addEventListener("click", function () { qs("q3", false); result("open", "L0 open-loop, preset：執行時沒有依當下狀態計算寫入值的讀取；決定是事先做好、所有單位共用的（例如加固定向量、在校準資料上一次選好的層或方向）。"); });
  document.getElementById("q2y").addEventListener("click", function () { res.hidden = true; qs("q3", true); });
  document.getElementById("q3n").addEventListener("click", function () { result("l1", "L1 open-loop, one measurement：寫入值由這個單位的執行時讀取決定，寫入之後沒有再影響寫入的讀取。period 記 once per unit，例如 once per input。"); });
  document.getElementById("q3y").addEventListener("click", function () { result("closed", "L2 closed-loop：之後的寫入取決於受這次寫入影響的讀數。記得寫明 period，例如 layer、token、training step。"); });'''),
]


def apply(s):
    """依序套用 REPLACEMENTS；每條 old 必須恰好出現一次。"""
    for label, old, new in REPLACEMENTS:
        n = s.count(old)
        assert n == 1, 'page_text_v6: %s matched %d times (expected exactly 1)' % (label, n)
        s = s.replace(old, new, 1)
    return s


if __name__ == '__main__':
    import os, sys
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, '..', 'index.v3.html')
    s0 = open(src, encoding='utf-8').read()
    s1 = apply(s0)
    print('ok: %d replacements applied, %d -> %d chars' % (len(REPLACEMENTS), len(s0), len(s1)))
    if len(sys.argv) > 1:
        open(sys.argv[1], 'w', encoding='utf-8', newline='\n').write(s1)
        print('wrote', sys.argv[1])
