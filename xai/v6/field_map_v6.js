  // Runs inside the background bibliography script, which supplies LAYERS, W and Ls.
  (() => {
    const layers = document.getElementById("layers");
    const nav = document.getElementById("map-nav");
    const groupField = document.getElementById("map-group-field");
    const groupFilter = document.getElementById("map-group");
    const query = document.getElementById("map-query");
    const status = document.getElementById("map-status");
    const reset = document.getElementById("map-reset");
    const empty = document.getElementById("map-empty");

    const groups = {
      S1: "模型架構內建的解釋", S2: "單筆預測的 attribution", S3: "事後分析整體行為",
      S4: "從資料找線索", S5: "分析內部表徵與 circuits", S6: "自然語言解釋", S7: "模型內部統計",
      Q: "檢驗解釋的方法",
      "3A": "用於稽核、決策支援或內容編輯", "3B": "把讀數用於模型介入"
    };
    // The first sentence of each card is a reading prompt; the sourced detail follows below it.
    const copy = {
      "S1.1": ["可讀的加性模型與規則", "用各特徵的貢獻或明確的規則解讀預測。"],
      "S1.2": ["模型預測了哪些概念？", "讀出鳥喙形狀等人定義的概念，再看概念如何參與分類。"],
      "S1.3": ["預測和哪些訓練樣本相似？", "用與訓練樣本的局部原型相似之處解讀預測。"],
      "S1.4": ["把解釋納入模型設計", "透過架構設計，讓解釋對應到模型用來做預測的計算。"],
      "S1.5": ["模型選了哪一段文字作為理由？", "先選出輸入中的一段文字，再用選到的內容做預測。"],
      "S1.6": ["把符號規則納入模型", "將邏輯規則接到神經網路的建模或訓練流程。"],
      "S2.1": ["哪些輸入或特徵影響這筆預測？", "用梯度估計預測對輸入或中間特徵的敏感度。"],
      "S2.2": ["把預測分數往回分配", "沿著網路逐層將預測分數或分數差分配到輸入。"],
      "S2.3": ["遮掉部分輸入時，預測會怎麼變？", "觀察擾動後的變化，或用簡單模型近似這筆預測附近的行為。"],
      "S2.4": ["什麼條件下通常會得到同一個預測？", "找一組可讀的 if–then 條件，描述預測在擾動下維持一致的範圍。"],
      "S2.5": ["輸入改哪裡，預測才會改變？", "找一筆改動後的輸入，使模型給出不同預測。"],
      "S3.1": ["模型編碼了哪些可辨認的概念？", "從表徵找概念，或測試特定概念和模型預測的關係。"],
      "S3.2": ["特徵值變動時，預測如何改變？", "用曲線比較預測隨單一特徵變動的規律。"],
      "S3.3": ["用簡單模型近似黑盒", "用較容易檢視的模型近似原模型的預測行為。"],
      "S3.4": ["什麼輸入會讓神經元變得活躍？", "找出能提高某個內部元件激活值的輸入。"],
      "S4.1": ["哪些訓練資料和這筆預測有關？", "以 data attribution 估計樣本對預測或整體表現的影響。"],
      "S4.2": ["哪些樣本能代表資料，哪些是例外？", "挑出具代表性的樣本，以及代表性樣本漏掉的情形。"],
      "S4.3": ["模型在哪些資料子群常出錯？", "找出有共同特徵且錯誤集中的資料子群。"],
      "S5.1": ["內部表徵能讀出哪種性質？", "用 probe 或幾何分析，測試表徵是否含有可解碼的資訊。"],
      "S5.2": ["把表徵拆成稀疏特徵", "學一組特徵來重建激活，或近似某個 MLP 子層的計算。"],
      "S5.3": ["哪些元件對行為有因果影響？", "改動或替換候選元件的狀態，再量測行為怎麼變。"],
      "S5.4": ["網路的計算能否對應到因果模型？", "測試對網路與高階因果模型做對應的介入，結果能否互相預測。"],
      "S5.5": ["從中間層能解碼出哪些預測？", "把中間層表徵投影到可比較的輸出分布。"],
      "S5.6": ["微調前後，表徵改了什麼？", "比較不同模型或 checkpoint 的特徵與激活。"],
      "S6.1": ["用文字說明預測理由", "研究模型生成的理由，或用人寫的理由監督模型。"],
      "S6.2": ["監控模型的 chain of thought", "用 monitor 判讀推理文字，偵測特定行為。"],
      "S7.1": ["量測 attention 與 activation", "從內部狀態直接算出注意力分數、激活頻率或其他統計量。"],
      "S7.2": ["從內部狀態估計不確定度", "用中間層表徵或注意力等訊號，估計模型對當次輸出的不確定度。"],
      Q1: ["解釋是否反映模型實際用到的訊號？", "用反事實或干預檢驗模型是否依賴解釋指出的訊號。"],
      Q2: ["監控分數可能被規避嗎？", "檢驗解釋與行為能否分離，以及訓練使用監控分數後會發生什麼變化。"],
      Q3: ["方法能保證哪些性質？", "查歸因方法的公理，以及這些性質對推論模型行為的限制。"],
      Q4: ["使用者如何理解並使用解釋？", "用使用者研究觀察解釋如何影響理解、決策或依賴程度。"],
      Q5: ["哪些規範涉及提供解釋？", "查與自動化決策及提供資訊有關的法規文本。"],
      H1: ["用解釋稽核模型", "找出模型在哪裡依賴捷徑、表現不公平或暴露安全問題。"],
      H2: ["用解釋支援決策與行動", "向受影響者說明哪些條件變動可能得到不同決策。"],
      H3: ["從模型找研究線索", "用模型學到的關係產生可進一步驗證的領域假設。"],
      H4: ["依使用者要求編輯生成內容", "操控當次生成，讓結果符合使用者指定的編輯。"],
      "mech.01": ["改訓練資料或環境", "用讀數挑選、重取樣或補充訓練資料，也可據此修改訓練環境。"],
      "mech.02": ["改訓練的 loss 或 reward", "把讀數或由讀數決定的量寫入訓練目標。"],
      "mech.03": ["限制訓練時如何更新", "用讀數決定可更新的參數、初始化方式或訓練時套用的算子。"],
      "mech.04": ["部署前編輯模型", "在部署前將讀數決定的改動寫入模型參數或結構。"],
      "mech.05": ["改推論中的內部計算", "在 forward pass 中改 activation、attention、概念值或其他內部狀態。"],
      "mech.06": ["改解碼或選擇輸出", "改解碼分布、挑選候選輸出，或依讀數決定提早結束、拒答等行為。"],
      "mech.07": ["改推論輸入或 context", "依讀數檢索、重寫 prompt，或調整輸入的 token 與上下文。"],
      "mech.08": ["改存回 KV cache 的內容", "調整 cache 的保留項目或內容，讓後續生成讀到改過的狀態。"]
    };
    const relation = { core: "收錄的介入機制", part: "有回饋應用", adj: "相關研究", nil: "解釋或分析" };

    layers.innerHTML = LAYERS.map(layer =>
      '<div class="layer map-layer" id="' + layer.id + '" tabindex="-1" role="region" aria-label="' + layer.t + '">' +
        layer.groups.map(group =>
          '<div class="family map-family" id="map-family-' + group.id + '" data-g="' + group.id + '" tabindex="-1">' +
            '<header><h3>' + groups[group.id] + '</h3>' +
              (group.rd ? '<p class="map-read">' + group.rd + '</p>' : '') + '</header>' +
            '<div class="map-routes">' + group.r.map(route => {
              const [name, lead] = copy[route.id];
              return '<article class="map-route" id="' + route.id + '" tabindex="-1" data-m="' + route.m + '">' +
                '<header><h4>' + name + '</h4><code>' + route.id + '</code></header>' +
                '<p class="map-lead">' + lead + '</p>' +
                '<details class="map-route-details"><summary>' +
                  (route.x ? '定義、案例與論文庫統計' : '方法、代表作與收錄關聯') + '</summary>' +
                  '<div class="map-route-body"><p class="map-term">' + route.n + '</p><p>' + route.ask + '</p>' +
                    (route.w.length ? '<p><b>代表作</b> ' + Ls(route.w) + '</p>' : '') +
                    (route.x || '') +
                    '<p><b>' + (route.x ? '論文庫的讀數分布' : relation[route.m]) + '</b> ' + route.fb + '</p>' +
                    (route.x ? '<a class="map-library-link" href="?mech=' + route.id + '#ch=explorer">到第 04 章查此機制的論文</a>' : '') +
                  '</div></details></article>';
            }).join("") + '</div></div>'
        ).join("") + '</div>'
    ).join("");

    function normalize(text) {
      return text.normalize("NFKC").toLowerCase().replace(/[‐‑–—]/g, "-");
    }

    const sections = LAYERS.map(layer => ({
      id: layer.id,
      el: document.getElementById(layer.id),
      groups: layer.groups.map(group => {
        const el = document.getElementById("map-family-" + group.id);
        return {
          id: group.id, el,
          routes: group.r.map(route => {
            const node = document.getElementById(route.id);
            const references = route.w.map(key => W[key][0]).join(" ");
            return { node, text: normalize([node.textContent, references, group.t, group.rd?.replace(/<[^>]+>/g, " ")].join(" ")) };
          })
        };
      })
    }));
    const layerButtons = [...nav.querySelectorAll("button")];
    let active = sections[0];

    function update() {
      const terms = normalize(query.value).trim().split(/\s+/).filter(Boolean);
      let visible = 0;
      for (const group of active.groups) {
        const included = !groupFilter.value || group.id === groupFilter.value;
        for (const route of group.routes) {
          route.node.hidden = !included || !terms.every(term => route.text.includes(term));
          if (!route.node.hidden) visible++;
        }
        group.el.hidden = !group.routes.some(route => !route.node.hidden);
      }
      status.textContent = visible ? "顯示 " + visible + " 條路線" : "";
      empty.hidden = visible > 0;
      reset.hidden = !terms.length && !groupFilter.value;
    }

    function select(section) {
      active = section;
      for (const item of sections) item.el.hidden = item !== active;
      for (const button of layerButtons) button.setAttribute("aria-pressed", String(button.dataset.layer === active.id));
      groupField.hidden = active.groups.length === 1;
      groupFilter.replaceChildren(new Option("所有分類", ""));
      for (const group of active.groups) groupFilter.add(new Option(groups[group.id], group.id));
      update();
    }

    for (const button of layerButtons) {
      const section = sections.find(item => item.id === button.dataset.layer);
      button.addEventListener("click", () => {
        if (section !== active) select(section);
      });
    }
    query.addEventListener("input", update);
    groupFilter.addEventListener("change", update);
    reset.addEventListener("click", () => {
      query.value = "";
      groupFilter.value = "";
      update();
      query.focus();
    });

    // The chapter router also calls this for links in the map and incoming hashes.
    window.revealXaiMapAnchor = target => {
      const section = sections.find(item => item.el.contains(target));
      if (!section) return;
      if (section !== active) select(section);
      const route = target.closest(".map-route");
      const group = target.closest(".map-family");
      if (target === section.el || (route && route.hidden) || (group && group.hidden)) {
        query.value = "";
        groupFilter.value = "";
        update();
      }
      if (route) route.querySelector("details").open = true;
      target.focus({preventScroll: true});
    };
    select(active);
  })();
