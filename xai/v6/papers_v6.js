  /* ---------- 第六版（Google Material 3 / Scholar / Dataset Search / PAIR 風格）：動態內容 ---------- */
  (function () {
    var CB = window.__CB;
    var LV = ["L0", "L1", "L2"];
    var ARX = [["2510.04309", "Nguyen et al."], ["2606.00269", "CTRL-STEER"], ["2611.06418", "Fallah et al."], ["2406.05954", "RE-Control"], ["2509.00328", "Häon et al."]];
    var CATN = {
      "readout not interpretability": "readout 不是 interpretability 訊號",
      "pure diagnosis": "pure diagnosis（介入只為驗證因果，沒有改進實驗）",
      "efficiency threshold (B06)": "效率類的收錄門檻（B06：heuristic 重要度分數，沒有功能驗證）",
      "detection only": "只偵測、不改變產生的內容",
      "no improvement experiment": "沒有以改進模型為目標的實驗",
      "learned intervention, no interpretability readout": "學出的介入、沒有 interpretability 讀數",
      "attack / safety removal": "攻擊或移除安全機制",
      "withdrawn by authors": "作者撤稿",
      "other": "其他"
    };
    var AXBENCH = '<a href="https://arxiv.org/html/2501.17148#S5.T2">AxBench §5.2 Table 2</a> 在 Gemma-2-2B／9B 上的平均整體 steering 分數為 SAE 0.165、prompting 0.894。';
    var EXTRA_BIB = [{ link: "https://arxiv.org/abs/2412.09565", title: "Obfuscated Activations Bypass LLM Latent-Space Defenses", venue: "ICLR 2026" },
                     { link: "https://arxiv.org/abs/2506.14261", title: "RL-Obfuscation: Can Language Models Learn to Evade Latent-Space Monitors?", venue: "NeurIPS 2025 Mechanistic Interpretability Workshop" },
                     { link: "https://doi.org/10.1177/001316446002000104", title: "Cohen (1960), A Coefficient of Agreement for Nominal Scales", venue: "Educational and Psychological Measurement" }];

    function byId(id) { return document.getElementById(id); }
    function each(sel, fn) { Array.prototype.forEach.call(document.querySelectorAll(sel), fn); }
    function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
    function lst(v) { return v == null || v === "" ? [] : Array.isArray(v) ? v : [v]; }
    function setText(id, t) { var e = byId(id); if (e) { e.textContent = t; e.removeAttribute("data-load"); } }
    function setHTML(id, h) { var e = byId(id); if (e) { e.innerHTML = h; e.removeAttribute("data-load"); } }
    function tally(arr, f) { var m = {}; arr.forEach(function (x) { lst(f(x)).forEach(function (k) { m[k] = (m[k] || 0) + 1; }); }); return m; }
    function pct(a, b) { return b ? (Math.round(1000 * a / b) / 10) + "%" : "—"; }
    function ordered(keys, order) {
      order = order || [];
      return keys.slice().sort(function (a, b) { var i = order.indexOf(a), j = order.indexOf(b); if (i < 0) i = 1e6; if (j < 0) j = 1e6; return (i - j) || String(a).localeCompare(String(b)); });
    }
    function D(x) { return x.derived || {}; }
    function tag(l) { return l ? '<span class="tag t-' + (l === "L0" ? "open" : l === "L1" ? "l1" : "closed") + '">' + esc(l) + '</span>' : '<span class="muted">—</span>'; }
    var WARN_TITLE = "⚠：π3 = L2、M3 ∈ {model parameters, add-on memory}、M2 含 loss term 或 reward / preference signal，且 U1 為 training（U6 須為 direct differentiable 或 RL / preference）或 post-hoc";
    var WARN = ' <span class="tag t-warn" title="' + WARN_TITLE + '">⚠</span>';
    function mname(c) { return CB.MECH[c] ? CB.MECH[c][0] : ""; }
    function rname(c) { return CB.READ[c] ? CB.READ[c][0] : ""; }
    function chip(c, title) { return c ? '<a class="chip" href="#' + esc(c) + '"' + (title ? ' title="' + esc(title) + '"' : '') + '>' + esc(c) + '</a>' : '<span class="muted">—</span>'; }
    function mchip(c) { return chip(c, mname(c)); }
    function rchip(c) { return chip(c, rname(c)); }
    function vchip(c) { return chip(c, CB.VIEWS[c]); }
    function mlab(c) { return mchip(c) + ' ' + esc(mname(c)); }
    function rlab(c) { return rchip(c) + ' ' + esc(rname(c)); }
    function vlab(c) { return vchip(c) + ' ' + esc(CB.VIEWS[c] || ""); }

    var SN = {};
    function sbase(x) { return String(x.name || x.id).replace(/\s*—\s*boundary\s*$/, "").replace(/\s*\(#\d+[^)]*\)\s*$/, "").replace(/,\s*#\d+[^)]*\)\s*$/, ")"); }
    function shead(n) { var k = n.indexOf(": "); return k > 0 ? n.slice(0, k) : n; }
    function sname(x) {
      var n = sbase(x), h = shead(n);
      if (SN[h] === 1) n = h;
      return n.length > 42 ? n.slice(0, 40) + "…" : n;
    }
    function alink(x, text) { return x.link ? '<a href="' + esc(x.link) + '" target="_blank" rel="noopener" title="' + esc(x.name) + '">' + text + '</a>' : text; }
    function per(x) { return x.period && x.period !== "n/a" ? x.period : ""; }
    function pchip(x) {
      var d = D(x);
      return '<a class="pchip" href="' + esc(x.link) + '" target="_blank" rel="noopener" title="' + esc(x.name) + '">' + esc(sname(x)) + (d.pi3 === "L2" && per(x) ? '<small>・' + esc(per(x)) + '</small>' : '') + (d.warn ? WARN : '') + '</a>';
    }
    function byQuality(a, b) { return (a.grade > b.grade ? 1 : a.grade < b.grade ? -1 : 0) || (((b.pub_year || b.year) || 0) - ((a.pub_year || a.year) || 0)) || String(a.name).localeCompare(String(b.name)); }
    function chipList(arr, more) {
      if (!arr.length) return '<span class="muted">—</span>';
      var o = arr.slice().sort(byQuality);
      if (o.length <= 14) return o.map(pchip).join(" ");
      more.push(o.slice(12));
      return o.slice(0, 12).map(pchip).join(" ") + '<details class="more"><summary>再顯示 ' + (o.length - 12) + ' 個</summary></details>';
    }
    function secondOrder(m) { return m === "mech.02" ? CB.SECOND02 : m === "mech.03" ? CB.SECOND03.concat(["其他"]) : (CB.SECOND[m] || []).concat(["其他"]); }
    function list(m, order, fmt) {
      var ks = ordered(Object.keys(m), order).sort(function (a, b) { return m[b] - m[a]; });
      return ks.map(function (k) { return (fmt ? fmt(k) : esc(k)) + ' ' + m[k] + ' 個'; }).join("、");
    }
    function paperKey(x) {
      if (x.link) return String(x.link).replace(/^http:/, "https:").replace(/v\d+$/, "");
      return String(x.id || "").replace(/(?:-s\d+|-\d+)$/, "");
    }
    function isPublished(x) { return !!(x.venue && x.venue !== "arXiv"); }
    function formatCite(x) {
      var t = x.title || x.name || x.id;
      var v = x.venue || "arXiv";
      var y = x.pub_year || x.year || "";
      return t + ". " + v + (y ? " (" + y + ")" : "") + (x.link ? ". " + x.link : "");
    }
    function copyText(txt, btn, origLabel) {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(txt).then(function () {
          if (btn) { btn.textContent = "已複製 ✓"; setTimeout(function () { btn.textContent = origLabel; }, 1600); }
        }, function () {
          if (btn) { btn.textContent = "已選取"; setTimeout(function () { btn.textContent = origLabel; }, 1600); }
        });
      }
    }

    /* ---------- 章節路由（SPA Hash Router + 跨章錨點導航） ---------- */
    var CH_ORDER = ["overview", "scope", "closure", "candidates", "explorer", "landscape", "insights", "field", "codebook"];
    var CH_NAMES = {
      overview: "00｜導覽與核心迴圈",
      scope: "01｜研究範圍與閱讀路線",
      closure: "02｜如何判定一個 loop",
      explorer: "04｜論文檢索資料庫",
      landscape: "05｜樣本分布與比較",
      insights: "06｜主要發現與證據限制",
      field: "07｜與既有 XAI 研究的關係",
      codebook: "08｜一致性與來源查核",
      candidates: "03｜候選論文搜尋"
    };
    var currentCh = "overview";
    var loadState = "idle", applySearch = null;
    var pendingCharts = {};
    function showCharts() {
      if (!pendingCharts[currentCh]) return;
      pendingCharts[currentCh]();
      delete pendingCharts[currentCh];
    }
    function activateSubTab(tabId) {
      var btn = byId(tabId);
      if (!btn) return;
      var bar = btn.closest("[role='tablist']");
      if (!bar) return;
      Array.prototype.forEach.call(bar.querySelectorAll("[role='tab']"), function (b) {
        var on = b.id === tabId;
        b.setAttribute("aria-selected", on ? "true" : "false");
        var pid = b.getAttribute("aria-controls");
        if (pid && byId(pid)) byId(pid).hidden = !on;
      });
    }
    function openChapter(chId, anchorId, pushHistory) {
      if (CH_ORDER.indexOf(chId) < 0) chId = "overview";
      currentCh = chId;
      if (byId("pp-drawer") && !byId("pp-drawer").hidden) {
        byId("dr-close").click();
      }
      each(".ch-page", function (pg) { pg.hidden = pg.getAttribute("data-ch") !== chId; });
      each("#g-rail a[data-ch-go]", function (a) {
        var on = a.getAttribute("data-ch-go") === chId;
        a.classList.toggle("rail-active", on);
        if (on) a.setAttribute("aria-current", "page");
        else a.removeAttribute("aria-current");
      });
      var curLbl = byId("g-cur-ch");
      if (curLbl) curLbl.textContent = CH_NAMES[chId] || "";
      if (chId !== "candidates" && chId !== "overview" && loadState === "idle") loadPapers();
      showCharts();
      if (pushHistory && window.history && window.history.pushState) {
        try {
          var targetHash = anchorId ? "#" + anchorId : "#ch=" + chId;
          if (window.location.hash !== targetHash) {
            window.history.pushState(null, "", window.location.pathname + window.location.search + targetHash);
          }
        } catch (e) {}
      }
      if (anchorId) {
        var el = byId(anchorId);
        if (el) {
          var tp = el.closest("[role='tabpanel']");
          if (tp && tp.getAttribute("aria-labelledby")) activateSubTab(tp.getAttribute("aria-labelledby"));
          for (var disclosure = el.closest("details"); disclosure; disclosure = disclosure.parentElement.closest("details")) {
            disclosure.open = true;
          }
          if (el.closest("#layers")) window.revealXaiMapAnchor(el);
          el.scrollIntoView({ block: "start" });
          return;
        }
      }
      window.scrollTo(0, 0);
    }
    function syncFromHash(defaultToExplorer) {
      var h = (window.location.hash || "").replace(/^#/, "");
      if (h.indexOf("ch=") === 0) {
        openChapter(h.slice(3), null, false);
        return;
      }
      if (h && h !== "top") {
        var el = byId(h);
        if (el) {
          var pg = el.closest(".ch-page");
          if (pg) { openChapter(pg.getAttribute("data-ch"), h, false); return; }
        }
      }
      openChapter(defaultToExplorer ? "explorer" : "overview", null, false);
    }
    function initRailSpy() {
      var hq = byId("hero-q"), pq = byId("pf-q");
      var initial = new URLSearchParams(location.search).get("q") || "";
      if (hq && !hq.value) hq.value = initial;
      if (pq && !pq.value) pq.value = initial;
      function runHeroSearch() {
        if (!hq || !pq) return;
        pq.value = hq.value;
        openChapter("explorer", null, true);
        if (applySearch) applySearch(true);
      }
      if (byId("hero-go")) byId("hero-go").addEventListener("click", runHeroSearch);
      if (hq) hq.addEventListener("keydown", function (e) {
        if (e.key === "Enter" && !e.isComposing) { e.preventDefault(); runHeroSearch(); }
      });
      document.addEventListener("keydown", function (e) {
        if (e.key !== "/" || e.ctrlKey || e.metaKey || e.altKey || e.isComposing) return;
        if (e.composedPath()[0].matches("input, textarea, select, [contenteditable]") || !byId("pp-drawer").hidden) return;
        e.preventDefault();
        if (currentCh === "candidates") {
          byId("candidate-search-host")?.shadowRoot?.querySelector("#query")?.focus();
        } else {
          openChapter("explorer", null, true);
          if (pq) pq.focus();
        }
      });
      each("#s5-tabs [role='tab']", function (btn) {
        btn.addEventListener("click", function () { activateSubTab(btn.id); });
      });
      if (byId("jump-papers")) byId("jump-papers").addEventListener("click", function () { openChapter("explorer", null, true); });
      each("#ch2-tabs [role='tab']", function (btn) {
        btn.addEventListener("click", function () { activateSubTab(btn.id); });
      });
      document.addEventListener("click", function (e) {
        var c2 = e.target.closest("[data-ch2-tab]");
        if (c2) {
          e.preventDefault();
          activateSubTab(c2.getAttribute("data-ch2-tab"));
          var tb = byId("ch2-tabs");
          if (tb) tb.scrollIntoView({ block: "start" });
          return;
        }
        var btn = e.target.closest("[data-ch-go]");
        if (btn) {
          e.preventDefault();
          openChapter(btn.getAttribute("data-ch-go"), btn.getAttribute("data-anchor") || null, true);
          return;
        }
        var a = e.target.closest("a[href^='#']");
        if (a && !a.hasAttribute("data-ch-go")) {
          var h = (a.getAttribute("href") || "").slice(1);
          if (!h || h === "top") { e.preventDefault(); window.scrollTo(0, 0); return; }
          if (h.indexOf("ch=") === 0) { e.preventDefault(); openChapter(h.slice(3), null, true); return; }
          var el = byId(h);
          if (el) {
            var pg = el.closest(".ch-page");
            if (pg) {
              e.preventDefault();
              openChapter(pg.getAttribute("data-ch"), h, true);
            }
          }
        }
      });
      window.addEventListener("popstate", function () { syncFromHash(false); });
      window.addEventListener("hashchange", function () { syncFromHash(false); });
      var hasQuery = window.location.search && /[?&](q|mech|r1|pi3|year|pub_year|view|u1|u2|g1|mod|beh|gr|f1|r4|warn|o1|vtype)=/.test(window.location.search);
      syncFromHash(hasQuery);
    }

    /* ---------- 載入 ---------- */
    function fail(msg) {
      each("[data-load]", function (el) {
        var full = el.id === "pp-status" || el.tagName === "TD";
        el.innerHTML = '<span class="loaderr"' + (el.id === "pp-status" ? ' role="alert"' : '') + '>' + esc(full ? msg : el.tagName === "SPAN" ? "（載入失敗）" : "資料載入失敗，原因見第 04 章開頭。") + '</span>';
        el.removeAttribute("data-load");
      });
      var st = byId("pp-status"); if (st) st.hidden = false;
    }
    async function loadPapers() {
      loadState = "loading";
      var st = byId("pp-status");
      if (!CB || !window.fetch || !window.Promise || location.protocol === "file:") {
        loadState = "failed";
        fail(location.protocol === "file:" ? "請用 HTTP 伺服器開啟網站，瀏覽器無法直接讀取本機資料檔。" : "無法啟動論文庫，請重新整理網頁。");
        return;
      }
      var parts = ["data/loops.json"];
      function progress(done, total) {
        if (loadState === "loading") st.textContent = "正在載入論文資料（" + done + "／" + total + "）。可以先輸入關鍵字，載入後會自動搜尋。";
      }
      progress(0, parts.length);
      var pending = Array.from(document.querySelectorAll("[data-load]"), el => [el, el.innerHTML]);
      var data;
      try {
        data = await Promise.all([
          loadSurveyData(parts, progress),
          loadSurveyData(["data/excluded.json"]),
          loadSurveyData(["data/prelim.json"]),
          loadSurveyData(["data/excluded_loops.json"]).catch(() => []),
          loadSurveyData(["data/citations.json"]).catch(() => []),
          loadSurveyData(["data/venue_rank.json"]).catch(() => [])
        ]);
      } catch (error) {
        loadState = "failed";
        fail("論文資料未能載入，搜尋詞已保留。" + error.message + " ");
        var retry = document.createElement("button");
        retry.type = "button";
        retry.className = "btn-subtle";
        retry.textContent = "重新載入論文資料";
        retry.addEventListener("click", function () {
          pending.forEach(([el, html]) => { el.innerHTML = html; el.setAttribute("data-load", ""); });
          loadPapers();
        }, {once: true});
        st.append(retry);
        return;
      }
      loadState = "indexing";
      st.textContent = "正在建立搜尋索引，稍後會自動顯示結果。";
      await new Promise(resolve => setTimeout(resolve, 0));
      try {
        init(...data);
        loadState = "ready";
      } catch (error) {
        loadState = "failed";
        console.error(error);
        fail("頁面程式處理資料時出錯：" + error.message);
      }
    }
    if (CB) each(".cbv", function (e) { e.textContent = CB.VERSION; });
    if (CB) renderKappa();
    initRailSpy();

    /* ---------- 引用數與發表處等級（選用資料）的共用函式 ---------- */
    var RK = { cit: { items: {}, _meta: {} }, vr: { items: {}, _meta: {} }, hasCit: false, hasVr: false };
    var CORE_RANK = { "A*": 4, "A": 3, "B": 2, "C": 1 }, SJR_RANK = { "Q1": 4, "Q2": 3, "Q3": 2, "Q4": 1 };
    function dkey(x) { var m = /arxiv\.org\/abs\/(\d{4}\.\d{4,5})/.exec(x.link || ""); return m ? m[1] : (String(x.link || "").split("/").pop() || x.id); }
    function citationTitle(x) {
      const citation = RK.cit.items[dkey(x)];
      const source = citation.src || RK.cit._meta.source || "OpenAlex";
      const date = citation.fetched || RK.cit._meta.fetched;
      return date ? "引用數來源 " + source + "，查詢日期 " + date : "引用數來源 " + source;
    }
    function bibExtra(x) {
      var t = "";
      if (RK.hasCit && x._cite !== null) {
        t += ' · <span class="pp-cite" title="' + esc(citationTitle(x)) + '">引用 ' + x._cite + '</span>';
      }
      if (RK.hasVr && x._core) t += ' · <span class="pp-core" title="' + esc((x._core.name || x._core.acr || "") + "；" + (RK.vr._meta.source || "CORE")) + '">CORE ' + esc(x._core.rank) + (x._core.kind === "findings" ? "（Findings）" : "") + (x._core.track ? "（" + esc(x._core.track) + "）" : "") + '</span>';
      if (RK.hasVr && x._sjr) t += ' · <span class="pp-core" title="' + esc((x._sjr.name || "") + "；" + (RK.vr._meta.journal_source || "SCImago")) + '">SJR ' + esc(x._sjr.sjr) + '</span>';
      return t;
    }

    function init(ALL, EXC, PRE, EXCLOOPS, CIT, VR) {
      if (!Array.isArray(ALL)) throw new Error("data/loops.json 不是陣列");
      EXC = Array.isArray(EXC) ? EXC : [];
      PRE = Array.isArray(PRE) ? PRE : [];
      EXCLOOPS = Array.isArray(EXCLOOPS) ? EXCLOOPS : [];
      ALL.forEach(function (x, i) { x._i = i; if (!x.derived) x.derived = {}; });
      /* 引用數（OpenAlex）與會議等級（CORE ICORE）、期刊分區（SCImago）：選用資料，缺檔時整段功能不顯示 */
      CIT = CIT && CIT.items ? CIT : { items: {}, _meta: {} };
      VR = VR && VR.items ? VR : { items: {}, _meta: {} };
      RK.cit = CIT; RK.vr = VR;
      RK.hasCit = Object.keys(CIT.items).length > 0; RK.hasVr = Object.keys(VR.items).length > 0;
      ALL.forEach(function (x) {
        var k = dkey(x), c = CIT.items[k], v = VR.items[k];
        x._cite = c && typeof c.n === "number" ? c.n : null;
        x._core = v && CORE_RANK[v.rank] ? v : null;
        x._sjr = v && SJR_RANK[v.sjr] ? v : null;
      });
      (function () {
        var n = byId("pp-rank-note"); if (!n) return;
        var seen = {}, paperN = 0, cN = 0, vN = 0;
        ALL.forEach(function (x) { var k = dkey(x); if (seen[k]) return; seen[k] = 1; paperN++; if (x._cite !== null) cN++; if (x._core || x._sjr) vN++; });
        n.innerHTML += (RK.hasCit ? " 目前有引用數的論文 " + cN + "／" + paperN + " 篇（缺值顯示為「—」，引用來源及抓取日期可在各筆數字上查看）" : "") +
          (RK.hasVr ? "；有 CORE 等級或 SJR 分區的論文 " + vN + "／" + paperN + " 篇" : "") + "。";
      })();
      ALL.forEach(function (x) { var h = shead(sbase(x)); SN[h] = (SN[h] || 0) + 1; });
      var STAT = ALL.filter(function (x) { return (x.grade === "A" || x.grade === "B") && x.codebook_version === CB.VERSION; });
      mechCards(STAT);
      layerReads(STAT);
      matrix(STAT);
      papers(ALL, STAT, EXC, PRE, EXCLOOPS);
      biblio(ALL);
      each("[data-load]", function (el) { el.removeAttribute("data-load"); });
      var st = byId("pp-status"); if (st) st.hidden = true;
    }

    function renderKappa() {
      const box = byId("v6-kappa");
      if (!box) return;
      const report = CB.KAPPA;
      const blindPairs = report?.coder1_vs_coder2;
      if (!blindPairs || !Object.keys(blindPairs).length) {
        box.innerHTML = '<p class="muted">目前尚未載入第 25 輪的一致性檢驗結果。</p>';
        return;
      }
      const labels = {
        mech: "介入機制（程式推導）", R1: "R1 readout", pi3_derived: "π3 閉合度（L0／L1／L2，含程式推導）",
        pi3_L2: "π3 是否 L2（直接標註）", period: "period（兩份標註皆判為 L2）",
        U1: "U1 stage", U2: "U2 operation", R2: "R2 aggregation", R5: "R5 readout role", pi2: "π2 executor",
        M2: "M2 write surface（macro-κ）", behavior: "behavior（macro-κ）",
        remove_target: "remove_target", localize_only: "localize_only", edit_read: "edit_read",
        gen_operator: "gen_operator（兩份標註皆適用 B20）", modality: "modality",
        U6_override: "U6_override（是否覆寫）", exclude: "exclude"
      };
      const decimal = value => value == null ? "—" : value.toFixed(3);
      const fields = Object.keys(labels).filter(field => blindPairs[field]);
      const agreement = pair => {
        const rate = pair.agree ?? pair.exact_set_agree;
        return rate == null ? "—" : pct(rate, 1);
      };
      const blindRows = fields.map(field => {
        const pair = blindPairs[field];
        const interval = pair.ci95 ?? pair.ci95_macro;
        return `<tr data-field="${field}"><th scope="row">${labels[field]}</th>
          <td>${pair.n ?? "—"}</td><td>${agreement(pair)}</td>
          <td><b>${decimal(pair.kappa ?? pair.macro_code_kappa)}</b></td>
          <td>${interval ? interval.map(decimal).join(" – ") : "—"}</td></tr>`;
      }).join("");
      const referenceCell = (results, field) => {
        const pair = results?.[field];
        if (!pair) return "<td>—</td>";
        return `<td><b>${decimal(pair.kappa ?? pair.macro_code_kappa)}</b>
          <small>n = ${pair.n ?? "—"}</small></td>`;
      };
      const referenceRows = fields.map(field => `<tr data-field="${field}"><th scope="row">${labels[field]}</th>
        ${referenceCell(report.coder1_vs_data, field)}${referenceCell(report.coder2_vs_data, field)}</tr>`).join("");
      const unpairedRows = (report.unpaired || []).map(row =>
        `<tr><th scope="row"><code>${esc(row.loop_id)}</code></th><td>${esc(row.disposition)}</td><td>${esc(row.appendix_note)}</td></tr>`
      ).join("");
      const featured = [
        ["mech", "介入機制", "由兩份標註各自推導介入機制。"],
        ["R1", "讀數類別 R1", "比較兩位代理選擇的主要 readout 類別。"],
        ["pi3_derived", "閉合度 π3", "在原始判定上用程式補分 L0、L1，再與 L2 一起比較。"]
      ].filter(([field]) => blindPairs[field]).map(([field, label, description]) => {
        const pair = blindPairs[field];
        return `<div class="card review-metric">
          <h4>${label}</h4><p class="review-value"><small>κ</small> ${decimal(pair.kappa)}</p>
          <p>${description}</p><p class="muted">${agreement(pair)} 一致 · n = ${pair.n ?? "—"}</p>
        </div>`;
      }).join("");

      box.innerHTML = `<p class="review-sample"><b>${report.n_both_coded ?? "—"}／${report.n_sample ?? "—"} 個 loop 完成兩份盲標。</b> 每個 loop 的兩位代理使用同一模型。</p>
        <h3>三個主要分類欄位</h3>
        <div class="review-metrics">${featured}</div>
        <p class="review-limit">這些數字反映代理在此樣本與設定下的一致程度。分類是否正確、人類標註信度，以及兩個模型家族之間的一致性，各需要自己的驗證設計。</p>
        <details class="card chapter-disclosure" id="review-pair"><summary>查全部盲標欄位</summary>
          <p><code>n</code> 是該欄同時有兩份可比較標註的 loop 數。以 <code>period</code> 為例，只比較兩位代理都判為 L2 的 loop。</p>
          <div class="tbl review-table" tabindex="0" role="region" aria-label="兩位盲標代理的逐欄結果">
            <table><thead><tr><th scope="col">欄位</th><th scope="col">n</th><th scope="col">一致率</th>
                <th scope="col">κ</th><th scope="col">95% CI</th></tr></thead><tbody>${blindRows}</tbody></table>
          </div>
        </details>
        <details class="card chapter-disclosure" id="review-reference"><summary>查各位代理與資料檔的比較</summary>
          ${report.n_paired_final == null ? "" : `<p>${esc(report.reference_label || "正式資料")}以相同 loop ID 配對 ${report.n_paired_final}／${report.n_sample} 列，${report.n_sample - report.n_paired_final} 列無相同 ID。</p>`}
          <p>這組結果將各代理的盲標與重算 κ 時使用的正式收錄資料比較。每欄的 <code>n</code> 是同時有代理標註與正式資料的配對數。</p>
          <p>正式收錄資料的 <code>exclude</code> 都是 <code>none</code>。要看兩位代理對收錄與排除的判定是否一致，請查上方盲標表的 <code>exclude</code> 欄。</p>
          <div class="tbl review-table review-reference" tabindex="0" role="region" aria-label="各代理與正式收錄資料的逐欄結果">
            <table><thead><tr><th scope="col">欄位</th><th scope="col">代理 1 與資料檔 κ</th>
                <th scope="col">代理 2 與資料檔 κ</th></tr></thead><tbody>${referenceRows}</tbody></table>
          </div>
        </details>
        ${unpairedRows ? `<details class="card chapter-disclosure" id="review-unpaired">
          <summary>附表｜${report.unpaired.length} 列未配對 loop 的去向</summary>
          <p>這些舊 ID 均可追溯至合併或排除決定。主 κ 以相同 loop ID 配對。</p>
          <div class="tbl review-table review-unpaired" tabindex="0" role="region" aria-label="未配對 loop 的去向">
            <table><thead><tr><th scope="col">原 loop ID</th><th scope="col">處置</th>
              <th scope="col">保留列或排除理由</th></tr></thead><tbody>${unpairedRows}</tbody></table>
          </div>
        </details>` : ""}`;
    }

    /* ---------- 第 03 節：3B 機制卡與第一層讀數 ---------- */
    function examples(rs, k) {
      var g = {};
      rs.forEach(function (x) { var s = D(x).mech2 || "其他"; (g[s] = g[s] || []).push(x); });
      var keys = Object.keys(g).sort(function (a, b) { return g[b].length - g[a].length; });
      var idx = {};
      keys.forEach(function (s) { g[s].sort(byQuality); idx[s] = 0; });
      var out = [], seen = {}, progress = true;
      while (out.length < k && progress) {
        progress = false;
        keys.forEach(function (s) {
          if (out.length >= k) return;
          while (idx[s] < g[s].length) {
            var x = g[s][idx[s]++], key = x.link || x.id;
            if (!seen[key]) { seen[key] = 1; out.push(x); progress = true; break; }
          }
        });
      }
      return out;
    }
    function mechCards(STAT) {
      Object.keys(CB.MECH).forEach(function (m) {
        var rs = STAT.filter(function (x) { return D(x).mech === m; });
        var k = tally(rs, function (x) { return D(x).pi3; }), w = rs.filter(function (x) { return D(x).warn; }).length;
        each('.mstat[data-mech="' + m + '"]', function (el) {
          el.innerHTML = '<b>第 04 章計入統計的 ' + rs.length + ' 個 loop：</b>' + LV.map(function (l) { return tag(l) + ' ' + (k[l] || 0); }).join("　") + '　' + WARN + ' ' + w +
            (rs.length ? '<br><b>例子：</b>' + examples(rs, 5).map(function (x) { return tag(D(x).pi3) + ' ' + alink(x, esc(sname(x))) + ' <small class="muted">' + esc(D(x).mech2 || "") + '</small>'; }).join("、") : '');
          el.removeAttribute("data-load");
        });
        each('.mread[data-mech="' + m + '"]', function (el) {
          var r = tally(rs, function (x) { return x.R1; }), ks = Object.keys(r).sort(function (a, b) { return (r[b] - r[a]) || a.localeCompare(b); });
          var rest = ks.slice(4).reduce(function (s, c) { return s + r[c]; }, 0);
          el.innerHTML = rs.length ? '讀數類別（R1 主值）' + ks.slice(0, 4).map(function (c) { return rlab(c) + ' ' + r[c]; }).join("、") + (rest ? '；其他 ' + (ks.length - 4) + ' 類共 ' + rest + ' 個' : '') : '第 04 章目前沒有這一類的 loop';
          el.removeAttribute("data-load");
        });
      });
    }
    function layerReads(STAT) {
      each(".rdcount[data-reads]", function (el) {
        var rd = el.getAttribute("data-reads").split(",");
        var n = STAT.filter(function (x) { return rd.indexOf(x.R1) >= 0; }).length;
        el.textContent = "（第 04 章 R1 主值屬" + (rd.length > 1 ? "這些類別" : "這一類") + "的 loop：" + n + " 個）";
      });
    }

    /* ---------- 第 04 節：機制 × π3 ---------- */
    function matrix(STAT) {
      var MK = Object.keys(CB.MECH);
      setText("mx-n", STAT.length);
      var tb = document.querySelector("#matrix tbody");
      var more = [];
      if (tb) tb.innerHTML = MK.map(function (m) {
        var rs = STAT.filter(function (x) { return D(x).mech === m; });
        function cell(l) { var a = rs.filter(function (x) { return D(x).pi3 === l; }); return (a.length ? '<div class="mxn">' + a.length + ' 個</div>' : '') + chipList(a, more); }
        return '<tr><td>' + mlab(m) + ' <small class="muted">（' + rs.length + '）</small></td><td>' + cell("L0") + '</td><td>' + cell("L1") + '</td><td>' + cell("L2") + '</td></tr>';
      }).join("");
      if (tb) tb.querySelectorAll("details.more").forEach(function (details, i) {
        details.addEventListener("toggle", function expand() {
          if (!details.open) return;
          details.removeEventListener("toggle", expand);
          details.insertAdjacentHTML("beforeend", more[i].map(pchip).join(" "));
        });
      });
      var ft = document.querySelector("#matrix-func tbody");
      if (ft) {
        var tot = { L0: 0, L1: 0, L2: 0, ch: 0 };
        ft.innerHTML = MK.map(function (m) {
          var rs = STAT.filter(function (x) { return D(x).mech === m; }), a = tally(rs, function (x) { return D(x).pi3; }), b = tally(rs, function (x) { return D(x).pi3_functional; });
          var ch = rs.filter(function (x) { return D(x).pi3_functional !== D(x).pi3; }).length;
          LV.forEach(function (l) { tot[l] += b[l] || 0; }); tot.ch += ch;
          return '<tr><th>' + mlab(m) + '</th>' + LV.map(function (l) { var d = (b[l] || 0) - (a[l] || 0); return '<td>' + (b[l] || 0) + (d ? ' <small class="muted">（依實作 ' + (a[l] || 0) + '）</small>' : '') + '</td>'; }).join("") + '<td>' + ch + '</td></tr>';
        }).join("") + '<tr class="tot"><th>合計</th>' + LV.map(function (l) { return '<td>' + tot[l] + '</td>'; }).join("") + '<td>' + tot.ch + '</td></tr>';
      }
      var N = STAT.length, k = tally(STAT, function (x) { return D(x).pi3; });
      var share = MK.map(function (m) { var rs = STAT.filter(function (x) { return D(x).mech === m; }); return { m: m, n: rs.length, k: tally(rs, function (x) { return D(x).pi3; }) }; }).filter(function (s) { return s.n; });
      function top(l) { return share.slice().sort(function (a, b) { return (b.k[l] || 0) / b.n - (a.k[l] || 0) / a.n; })[0]; }
      var l2 = STAT.filter(function (x) { return D(x).pi3 === "L2"; }), u = tally(l2, function (x) { return x.U1; });
      var wk = STAT.filter(function (x) { return D(x).warn; }), wm = tally(wk, function (x) { return D(x).mech; });
      var chg = STAT.filter(function (x) { return D(x).pi3_functional !== D(x).pi3; }), cm = tally(chg, function (x) { return D(x).pi3 + " → " + D(x).pi3_functional; });
      var maj = share.filter(function (s) { return (s.k.L0 || 0) * 2 >= s.n; }).map(function (s) { return mchip(s.m) + "（" + s.k.L0 + " / " + s.n + "）"; });
      var noPi3 = N - (k.L0 || 0) - (k.L1 || 0) - (k.L2 || 0), noMech = STAT.filter(function (x) { return !D(x).mech; }).length;
      var notes = N ? [
        "依實作判定：L0 " + (k.L0 || 0) + " 個（" + pct(k.L0 || 0, N) + "）、L1 " + (k.L1 || 0) + " 個（" + pct(k.L1 || 0, N) + "）、L2 " + (k.L2 || 0) + " 個（" + pct(k.L2 || 0, N) + "），共 " + N + " 個" +
          (noPi3 ? "（π3 未定 " + noPi3 + " 個，不在上表）" : "") + "。" + (noMech ? "機制未推出（derived.mech 為空、送人工）的 " + noMech + " 個也不在上表。" : ""),
        share.length ? "L2 比例最高的機制是 " + mchip(top("L2").m) + "（" + (top("L2").k.L2 || 0) + " / " + top("L2").n + "）；L1 比例最高的是 " + mchip(top("L1").m) + "（" + (top("L1").k.L1 || 0) + " / " + top("L1").n + "）；L0 占一半以上的機制：" + (maj.length ? maj.join("、") : "沒有") + "。" : "",
        "L2 共 " + l2.length + " 個，依 U1 分：" + (l2.length ? list(u, CB.ORD.U1) : "—") + "。推論期方法（U1 = inference）的重讀可發生在執行時或校準建構階段。",
        "⚠ 共 " + wk.length + " 個" + (wk.length ? "，分布在 " + list(wm, Object.keys(CB.MECH), mchip) + "；其中 O1 = yes（原文檢驗過模型是否騙過讀數）" + wk.filter(function (x) { return x.O1 === "yes"; }).length + " 個，明細見第 05 節「⚠ 規避風險」分頁。" : "。"),
        "依功能計數（static_equivalent = yes、realization = run-time operator 的 loop 改計為併進權重版本的標籤，建構階段重讀例外保留 L2）時，" + chg.length + " 個 loop 的標籤改變" + (chg.length ? "：" + list(cm) : "") + "。"
      ] : ["目前沒有計入統計的 loop。"];
      setHTML("matrix-notes", notes.filter(Boolean).map(function (t) { return "<li>" + t + "</li>"; }).join(""));
    }

    /* ---------- 第 05 節：Google 風格工作台 ---------- */
    function papers(ALL, STAT, EXC, PRE, EXCLOOPS) {
      var C = ALL.filter(function (x) { return x.grade === "C"; }).length;
      var OTHERV = ALL.filter(function (x) { return (x.grade === "A" || x.grade === "B") && x.codebook_version !== CB.VERSION; }).length;
      var nPapers = Object.keys(tally(ALL, paperKey)).length;
      var nonArx = ALL.filter(isPublished).length, py = ALL.filter(function (x) { return x.pub_year; }).length;
      var statWarn = STAT.filter(function (x) { return D(x).warn; });

      var BY_PAPER = {};
      ALL.forEach(function (x) { var pk = paperKey(x); (BY_PAPER[pk] = BY_PAPER[pk] || []).push(x); });

      setText("pp-kpi-loops", ALL.length);
      setText("pp-kpi-stat", STAT.length);
      setText("pp-kpi-papers", nPapers);
      setText("pp-kpi-pub", new Set(ALL.filter(isPublished).map(paperKey)).size);
      setText("rail-b-papers", ALL.length);
      setText("s5-b-warn", statWarn.length);
      setText("s5-b-excl", EXC.length + PRE.length);

      setText("pp-n", ALL.length); setText("pp-nc", C); setText("pp-nstat", STAT.length); setText("pp-nver", OTHERV);
      setText("pp-pre", PRE.length); setText("pp-pre2", PRE.length);
      setText("pp-npap", nPapers);

      var B = CB.BUILD || {};
      var nEl = byId("pp-notice");
      var notices = [];
      if (B.preview_note) notices.push(B.preview_note);
      byId("pp-preview-label").hidden = !B.preview_note;
      if (STAT.length === 0 && ALL.length > 0) notices.push("資料版本提示：loops.json 內目前沒有符合頁面手冊版本（" + CB.VERSION + "）的 A/B 級列，因此統計樣本數為 0。");
      if (nEl && notices.length) { nEl.innerHTML = notices.map(esc).join("<br>"); nEl.hidden = false; }

      setHTML("pp-r22read", B.read_fulltext != null ? "標註紀錄中讀原文的有 " + B.read_fulltext + " 列（共 " + B.audit_rows + " 列有紀錄；依標註輸出的 read_fulltext 欄計算）" : "讀原文的列數沒有併入本頁");
      var found = ARX.map(function (a) { var rs = ALL.filter(function (x) { return String(x.link).indexOf(a[0]) >= 0; }); return { id: a[0], n: a[1], rs: rs }; });
      var fp = found.filter(function (f) { return f.rs.length; }), fl = fp.reduce(function (s, f) { return s + f.rs.length; }, 0);
      var wd = EXC.filter(function (e) { return e.category === "withdrawn by authors"; });
      var tdPub = ALL.filter(function (x) { return /^arXiv (v\d+ )?title:/.test(x.title_detail || ""); }).length,
          tdOld = ALL.filter(function (x) { return /(^|; )earlier title:/.test(x.title_detail || ""); }).length;
      setHTML("pp-r23", "補收 " + fp.length + " 篇、" + fl + " 個 loop：" + found.map(function (f) {
        return f.rs.length ? alink(f.rs[0], esc(f.n)) + "（arXiv " + f.id + "，" + f.rs.length + " 個 loop）" : esc(f.n) + "（arXiv " + f.id + "，本資料檔中沒有這篇）";
      }).join("、") + "。作者撤稿、移出本表 " + wd.length + " 篇" + (wd.length ? "（" + wd.map(function (e) { return '<a href="https://arxiv.org/abs/' + esc(e.id) + '" target="_blank" rel="noopener">' + esc(e.title || e.id) + '</a>'; }).join("、") + "），列在「初判與排除清單」分頁" : "") +
        "。目前 venue 不是 arXiv 的 loop " + nonArx + " 個、有 pub_year 的 " + py + " 個；標題依正式發表版（arXiv 標題記在 title_detail）的 " + tdPub + " 個，改用 arXiv 最新版的 " + tdOld + " 個。");

      setText("lim-venue", nonArx); setText("lim-pub", py); setText("lim-c", C); setText("lim-ver", OTHERV);
      var y26 = STAT.filter(function (x) { return x.year === 2026; }).length;
      setText("lim-2026", y26 + " / " + STAT.length + " 個（" + pct(y26, STAT.length) + "）" + (y26 * 2 > STAT.length ? "，整體比例主要反映 2026 年" : ""));
      var man = STAT.filter(function (x) { return D(x).pi3_manual; }).length;
      setText("lim-manual", man ? "另有 " + man + " 個 loop 的 L0／L1 依規則 (1′) 或 R2 = mixed 須人工判定，表中 π3 用標註值。" : "");

      /* ---------- 分頁切換（支援第 6 章子分頁＋跨章跳轉） ---------- */
      var tabBtns = Array.prototype.slice.call(document.querySelectorAll("#s5-tabs [role='tab']"));
      function activateTab(tabId, skipScroll) {
        if (tabId === "s5-t-papers") { openChapter("explorer", null, true); return; }
        if (tabId === "s5-t-stats") { openChapter("landscape", null, true); return; }
        if (currentCh !== "insights") openChapter("insights", null, true);
        tabBtns.forEach(function (btn) {
          var on = btn.id === tabId;
          btn.setAttribute("aria-selected", on ? "true" : "false");
          var pid = btn.getAttribute("aria-controls");
          var p = pid ? byId(pid) : null;
          if (p) p.hidden = !on;
        });
        if (!skipScroll) {
          var anchor = byId("s5-tabs");
          if (anchor) anchor.scrollIntoView({ block: "start" });
        }
      }

      /* ---------- 篩選器定義 ---------- */
      var FD = {
        "pf-mech": function (x) { var d = D(x); return d.mech ? [d.mech, d.mech + "::" + (d.mech2 || "其他")] : []; },
        "pf-r1": function (x) { return x.R1; }, "pf-pi3": function (x) { return D(x).pi3; },
        "pf-year": function (x) { return x.year == null ? [] : [String(x.year)]; },
        "pf-pub_year": function (x) { return x.pub_year == null ? [] : [String(x.pub_year)]; },
        "pf-view": function (x) { return D(x).views; },
        "pf-u1": function (x) { return x.U1; }, "pf-u2": function (x) { return x.U2; }, "pf-g1": function (x) { return x.G1; },
        "pf-mod": function (x) { return x.modality; }, "pf-beh": function (x) { return x.behavior; }, "pf-gr": function (x) { return x.grade; },
        "pf-f1": function (x) { return x.F1; }, "pf-r4": function (x) { return D(x).R4; },
        "pf-warn": function (x) { return D(x).warn ? "yes" : "no"; },
        "pf-o1": function (x) { return x.O1 || ""; },
        "pf-vtype": function (x) { return isPublished(x) ? "published" : "arxiv"; },
        "pf-core": function (x) { return x._core ? x._core.rank : ""; },
        "pf-sjr": function (x) { return x._sjr ? x._sjr.sjr : ""; }
      };
      var FLAB = {
        "pf-mech": "機制", "pf-r1": "R1", "pf-pi3": "π3", "pf-year": "首次公開年份", "pf-pub_year": "正式發表年份", "pf-view": "視圖",
        "pf-u1": "U1", "pf-u2": "U2", "pf-g1": "G1", "pf-mod": "modality", "pf-beh": "behavior",
        "pf-gr": "Grade", "pf-f1": "F1", "pf-r4": "R4", "pf-warn": "⚠ 風險", "pf-o1": "O1", "pf-vtype": "發表",
        "pf-core": "CORE", "pf-sjr": "SJR"
      };
      var FO = {
        "pf-r1": [Object.keys(CB.READ), rlabT], "pf-pi3": [LV], "pf-year": [[], function (y) { return y; }],
        "pf-pub_year": [[]],
        "pf-view": [Object.keys(CB.VIEWS), function (v) { return v + " " + (CB.VIEWS[v] || ""); }],
        "pf-u1": [CB.ORD.U1], "pf-u2": [CB.ORD.U2], "pf-g1": [CB.ORD.G1], "pf-mod": [CB.ORD.MOD],
        "pf-beh": [CB.ORD.BEH], "pf-gr": [CB.ORD.GRADE], "pf-f1": [CB.ORD.F1], "pf-r4": [CB.ORD.R4],
        "pf-core": [["A*", "A", "B", "C"]], "pf-sjr": [["Q1", "Q2", "Q3", "Q4"]]
      };
      function rlabT(c) { return c + " " + rname(c); }
      function opt(sel, v, baseLbl, cnt) {
        var o = document.createElement("option");
        o.value = v;
        o.setAttribute("data-lbl", baseLbl);
        o.textContent = baseLbl + "（" + cnt + "）";
        sel.appendChild(o);
      }
      Object.keys(FO).forEach(function (id) {
        var sel = byId(id); if (!sel) return;
        var t = tally(ALL, FD[id]);
        var ks = id === "pf-year" || id === "pf-pub_year" ? Object.keys(t).sort().reverse() : ordered(Object.keys(t), FO[id][0]);
        ks.forEach(function (v) { opt(sel, v, FO[id][1] ? FO[id][1](v) : v, t[v]); });
      });
      (function () {
        var sel = byId("pf-mech"); if (!sel) return;
        var t = tally(ALL, FD["pf-mech"]);
        ordered(Object.keys(t).filter(function (v) { return v.indexOf("::") < 0; }), Object.keys(CB.MECH)).forEach(function (m) {
          opt(sel, m, m + " " + mname(m), t[m]);
          var subs = Object.keys(t).filter(function (v) { return v.indexOf(m + "::") === 0; }).map(function (v) { return v.slice(m.length + 2); });
          ordered(subs, secondOrder(m)).forEach(function (s) { opt(sel, m + "::" + s, "　└ " + s, t[m + "::" + s]); });
        });
      })();
      // 為靜態選項補上 data-lbl 以支援動態計數
      ["pf-warn", "pf-o1", "pf-vtype"].forEach(function (id) {
        var sel = byId(id); if (!sel) return;
        Array.prototype.forEach.call(sel.options, function (o) { if (o.value) o.setAttribute("data-lbl", o.textContent); });
      });

      /* ---------- 搜尋索引建立 ---------- */
      function flatStrings(o) {
        return Object.keys(o).filter(function (k) { return k !== "_i"; }).map(function (k) {
          var v = o[k];
          if (typeof v === "boolean") return "";
          return v && typeof v === "object" && !Array.isArray(v) ? flatStrings(v) : lst(v).join(" ");
        }).join(" \u0001 ");
      }
      var IDX = ALL.map(function (x) {
        var d = D(x);
        var meta = [x.id, x.name, x.title, x.title_detail, x.venue, x.venue_detail, x.year, x.pub_year, x.link,
          x.R1, rname(x.R1), d.mech, mname(d.mech), d.mech2, x.U1, x.U2, d.pi3, x.period, x.G1,
          lst(x.modality).join(" "), lst(x.behavior).join(" "), lst(d.views).join(" ")].join(" ").toLowerCase();
        var exp = [x.P1, x.P2, x.P3, x.E, x.boundary].join(" ").toLowerCase();
        return { all: flatStrings(x).toLowerCase(), meta: meta, exp: exp };
      });

      function parseQuery(raw) {
        var tokens = [], m, re = /([a-z0-9_]+:)?(?:"([^"]+)"|(\S+))/gi;
        while ((m = re.exec(raw)) !== null) {
          var prefix = (m[1] || "").toLowerCase();
          var val = m[2] != null ? m[2] : m[3];
          var neg = false;
          if (!prefix && val.charAt(0) === "-" && val.length > 1) { neg = true; val = val.slice(1); }
          val = val.trim().toLowerCase();
          if (val) tokens.push({ field: prefix ? prefix.slice(0, -1) : "", val: val, neg: neg });
        }
        return tokens;
      }
      function fieldValueForPrefix(x, f) {
        var d = D(x);
        if (f === "venue" || f === "v") return (x.venue || "") + " " + (x.venue_detail || "");
        if (f === "id") return (x.id || "") + " " + (x.link || "");
        if (f === "year" || f === "y") return String(x.year || "") + " " + String(x.pub_year || "");
        if (f === "pub_year") return String(x.pub_year || "");
        if (f === "r1") return (x.R1 || "") + " " + rname(x.R1);
        if (f === "mech" || f === "m") return (d.mech || "") + " " + mname(d.mech) + " " + (d.mech2 || "");
        if (f === "pi3") return (d.pi3 || "") + " " + (d.pi3_functional || "");
        if (f === "pi3_functional") return d.pi3_functional || "";
        if (f === "pi1") return x.pi1 || "";
        if (f === "pi2") return x.pi2 || "";
        if (f === "grade" || f === "g") return x.grade || "";
        if (f === "u1") return x.U1 || "";
        if (f === "u2") return x.U2 || "";
        if (f === "u6") return d.U6 || "";
        if (f === "m3") return x.M3 || "";
        if (f === "r2") return x.R2 || "";
        if (f === "v1") return x.V1 || "";
        if (f === "g1") return x.G1 || "";
        if (f === "beh" || f === "behavior") return lst(x.behavior).join(" ");
        if (f === "mod" || f === "modality") return lst(x.modality).join(" ");
        if (f === "o1") return x.O1 || "";
        if (f === "core") return x._core ? x._core.rank : "";
        if (f === "sjr") return x._sjr ? x._sjr.sjr : "";
        return null;
      }
      function matchTokens(x, i, tokens, scope) {
        if (!tokens.length) return true;
        var hay = IDX[i][scope] || IDX[i].all;
        return tokens.every(function (tk) {
          if (tk.field) {
            var fv = fieldValueForPrefix(x, tk.field);
            if (fv != null) return fv.toLowerCase().indexOf(tk.val) >= 0;
          }
          var hit = hay.indexOf(tk.val) >= 0;
          return tk.neg ? !hit : hit;
        });
      }
      function posTerms(tokens) {
        return tokens.filter(function (t) { return !t.neg && !t.field && t.val.length >= 2; }).map(function (t) { return t.val; });
      }
      function hi(text, terms) {
        var safe = esc(text || "");
        if (!terms.length || !safe) return safe;
        var pat = terms.slice().sort(function (a, b) { return b.length - a.length; }).map(function (t) {
          return esc(t).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
        }).join("|");
        if (!pat) return safe;
        return safe.replace(new RegExp("(" + pat + ")", "gi"), "<mark>$1</mark>");
      }
      function findSnippet(x, terms) {
        if (!terms.length) return "";
        var titleLow = ((x.name || "") + " " + (x.title || "")).toLowerCase();
        var missing = terms.filter(function (t) { return titleLow.indexOf(t) < 0; });
        var use = missing.length ? missing : terms;
        var cands = [["P1 問題", x.P1], ["P2 結果", x.P2], ["P3 限制", x.P3], ["E 實驗", x.E], ["邊界", x.boundary]];
        Object.keys(x).forEach(function (k) { if (/_detail$/.test(k) && x[k]) cands.push([k.replace("_detail", ""), x[k]]); });
        for (var j = 0; j < cands.length; j++) {
          var lbl = cands[j][0], txt = String(cands[j][1] || "");
          if (!txt) continue;
          var low = txt.toLowerCase();
          for (var k = 0; k < use.length; k++) {
            var idx = low.indexOf(use[k]);
            if (idx >= 0) {
              var a = Math.max(0, idx - 48), b = Math.min(txt.length, idx + use[k].length + 76);
              var seg = (a > 0 ? "…" : "") + txt.slice(a, b) + (b < txt.length ? "…" : "");
              return '<div class="pp-snip"><span class="snip-lbl">命中（' + esc(lbl) + '）：</span>' + hi(seg, terms) + '</div>';
            }
          }
        }
        return "";
      }

      /* ---------- 排序（解耦單一維度比較器 ＋ 排序鏈） ---------- */
      var PI3_RANK = { L2: 3, L1: 2, L0: 1 };
      var GR_RANK = { A: 1, B: 2, C: 3 };
      var SORT_DIMS = {
        rel:   { label: "搜尋相關性", def: "desc", asc: "相關性低→高", desc: "相關性高→低" },
        cite:  { label: "引用數",     def: "desc", asc: "低→高",       desc: "高→低" },
        core:  { label: "CORE 會議",  def: "desc", asc: "C→A*",        desc: "A*→C" },
        sjr:   { label: "SJR 期刊",   def: "desc", asc: "Q4→Q1",       desc: "Q1→Q4" },
        year:  { label: "年份",       def: "desc", asc: "舊→新",       desc: "新→舊" },
        grade: { label: "核實 Grade", def: "asc",  asc: "A→C",         desc: "C→A" },
        pi3:   { label: "閉合度 π3",  def: "desc", asc: "L0→L2",       desc: "L2→L0" },
        pub:   { label: "發表狀態",   def: "desc", asc: "arXiv 優先",  desc: "已發表優先" },
        warn:  { label: "⚠ 風險",     def: "desc", asc: "無風險優先",  desc: "有風險優先" },
        name:  { label: "名稱",       def: "asc",  asc: "A→Z",         desc: "Z→A" },
        orig:  { label: "原始順序",   def: "asc",  asc: "預設順",      desc: "逆序" }
      };
      var SORT_PRESETS = {
        recommended: [{ key: "rel", dir: "desc" }, { key: "grade", dir: "asc" }, { key: "year", dir: "desc" }, { key: "pub", dir: "desc" }, { key: "cite", dir: "desc" }],
        year_desc:   [{ key: "year", dir: "desc" }],
        year_asc:    [{ key: "year", dir: "asc" }],
        pi3_desc:    [{ key: "pi3", dir: "desc" }, { key: "grade", dir: "asc" }],
        pi3_asc:     [{ key: "pi3", dir: "asc" }, { key: "grade", dir: "asc" }],
        cite_desc:   [{ key: "cite", dir: "desc" }],
        cite_asc:    [{ key: "cite", dir: "asc" }],
        core_desc:   [{ key: "core", dir: "desc" }, { key: "cite", dir: "desc" }],
        sjr_desc:    [{ key: "sjr", dir: "desc" }, { key: "cite", dir: "desc" }],
        grade_asc:   [{ key: "grade", dir: "asc" }, { key: "year", dir: "desc" }],
        warn_first:  [{ key: "warn", dir: "desc" }, { key: "grade", dir: "asc" }],
        name_asc:    [{ key: "name", dir: "asc" }],
        orig:        [{ key: "orig", dir: "asc" }]
      };
      var CMP = {
        rel:   function (a, b, dir, relMap) { var d = (relMap ? (relMap.get(b) || 0) - (relMap.get(a) || 0) : 0); return dir === "asc" ? -d : d; },
        grade: function (a, b, dir) { var d = (GR_RANK[a.grade] || 9) - (GR_RANK[b.grade] || 9); return dir === "desc" ? -d : d; },
        year:  function (a, b, dir) {
          var ya = a.pub_year || a.year || 0, yb = b.pub_year || b.year || 0;
          if (!ya && !yb) return 0; if (!ya) return 1; if (!yb) return -1;
          var d = (yb - ya) || ((b.year || 0) - (a.year || 0));
          return dir === "asc" ? -d : d;
        },
        pub:   function (a, b, dir) { var d = (isPublished(b) ? 1 : 0) - (isPublished(a) ? 1 : 0); return dir === "asc" ? -d : d; },
        cite:  function (a, b, dir) {
          var ca = a._cite, cb = b._cite;
          if (ca == null && cb == null) return 0; if (ca == null) return 1; if (cb == null) return -1;
          return dir === "asc" ? (ca - cb) : (cb - ca);
        },
        core:  function (a, b, dir) {
          var ra = a._core ? CORE_RANK[a._core.rank] : 0, rb = b._core ? CORE_RANK[b._core.rank] : 0;
          if (!ra && !rb) return 0; if (!ra) return 1; if (!rb) return -1;
          return dir === "asc" ? (ra - rb) : (rb - ra);
        },
        sjr:   function (a, b, dir) {
          var qa = a._sjr ? SJR_RANK[a._sjr.sjr] : 0, qb = b._sjr ? SJR_RANK[b._sjr.sjr] : 0;
          if (!qa && !qb) return 0; if (!qa) return 1; if (!qb) return -1;
          return dir === "asc" ? (qa - qb) : (qb - qa);
        },
        pi3:   function (a, b, dir) {
          var pa = PI3_RANK[D(a).pi3] || 0, pb = PI3_RANK[D(b).pi3] || 0;
          return dir === "asc" ? (pa - pb) : (pb - pa);
        },
        warn:  function (a, b, dir) {
          var wa = D(a).warn ? (a.O1 === "no" ? 3 : 2) : 0, wb = D(b).warn ? (b.O1 === "no" ? 3 : 2) : 0;
          return dir === "asc" ? (wa - wb) : (wb - wa);
        },
        name:  function (a, b, dir) {
          var d = String(a.name || a.id).localeCompare(String(b.name || b.id), "en");
          return dir === "desc" ? -d : d;
        },
        orig:  function (a, b, dir) { return dir === "desc" ? (b._i - a._i) : (a._i - b._i); }
      };
      function cloneChain(c) { return c.map(function (it) { return { key: it.key, dir: it.dir }; }); }
      function chainKey(c) { return c.map(function (it) { return it.key + ":" + it.dir; }).join(","); }
      function compareByChain(a, b, chain, relMap) {
        for (var i = 0; i < chain.length; i++) {
          var fn = CMP[chain[i].key];
          if (fn) { var d = fn(a, b, chain[i].dir, relMap); if (d !== 0) return d; }
        }
        return a._i - b._i;
      }

      /* ---------- 狀態與 URL 同步 ---------- */
      var FIDS = Object.keys(FD);
      var state = { view: "card", grp: "paper", sort: "recommended", sortChain: cloneChain(SORT_PRESETS.recommended), qscope: "all", psize: "25", page: 1, drawerIdx: -1 };
      var currentVis = [], currentStatVis = [];

      function matchPresetName(chain) {
        var k = chainKey(chain);
        var names = Object.keys(SORT_PRESETS);
        for (var i = 0; i < names.length; i++) {
          if (chainKey(SORT_PRESETS[names[i]]) === k) return names[i];
        }
        return "custom";
      }
      function setSortPreset(name) {
        var preset = SORT_PRESETS[name] || SORT_PRESETS.recommended;
        state.sort = SORT_PRESETS[name] ? name : "recommended";
        state.sortChain = cloneChain(preset);
        if (byId("pf-sort")) byId("pf-sort").value = state.sort;
        renderSortBuilder();
      }
      function setSortChain(chain) {
        var seen = {}, dedup = [];
        (chain || []).forEach(function (it) {
          if (it && SORT_DIMS[it.key] && !seen[it.key]) { seen[it.key] = 1; dedup.push({ key: it.key, dir: it.dir === "asc" ? "asc" : "desc" }); }
        });
        state.sortChain = dedup.length ? dedup.slice(0, 5) : cloneChain(SORT_PRESETS.recommended);
        state.sort = matchPresetName(state.sortChain);
        if (byId("pf-sort")) byId("pf-sort").value = state.sort;
        renderSortBuilder();
      }
      function renderSortBuilder() {
        var box = byId("pf-sort-levels"); if (!box) return;
        var qRaw = byId("pf-q") ? byId("pf-q").value.trim() : "";
        var hasPhrase = !!(qRaw && parseQuery(qRaw).some(function (t) { return !t.field && !t.neg; }));
        var html = state.sortChain.map(function (it, idx) {
          var dim = SORT_DIMS[it.key] || SORT_DIMS.year;
          var used = {};
          state.sortChain.forEach(function (other, j) { if (j !== idx) used[other.key] = 1; });
          var opts = Object.keys(SORT_DIMS).filter(function (k) { return k === it.key || !used[k]; }).map(function (k) {
            return '<option value="' + k + '"' + (k === it.key ? ' selected' : '') + '>' + esc(SORT_DIMS[k].label) + '</option>';
          }).join("");
          var dirTip = it.dir === "asc" ? dim.asc : dim.desc;
          var relNote = (it.key === "rel" && !hasPhrase) ? '<span class="pp-sb-note" title="目前無純文字搜尋關鍵字，此層全部同分">（需有搜尋字詞）</span>' : '';
          return '<div class="pp-sb-item" data-sidx="' + idx + '">' +
            '<span class="pp-sb-ord">' + (idx + 1) + '</span>' +
            '<select class="pp-sb-sel" aria-label="第 ' + (idx + 1) + ' 層排序維度">' + opts + '</select>' +
            '<button type="button" class="pp-sb-dir" title="' + esc(dirTip) + '（點擊切換方向）">' + (it.dir === "asc" ? "↑ " : "↓ ") + esc(dirTip) + '</button>' +
            relNote +
            (state.sortChain.length > 1 ? '<button type="button" class="pp-sb-rm" aria-label="移除此層排序">×</button>' : '') +
            '</div>';
        }).join("");
        if (state.sortChain.length < 5) {
          html += '<button type="button" id="pf-sort-add" class="btn-subtle">＋ 加入次排序</button>';
        }
        box.innerHTML = html;
      }

      function readStateFromURL() {
        if (!window.URLSearchParams) return;
        var sp = new URLSearchParams(window.location.search);
        if (sp.has("scope") && byId("pf-qscope")) { state.qscope = sp.get("scope"); byId("pf-qscope").value = state.qscope; }
        if (sp.has("sort")) {
          var rawS = sp.get("sort");
          if (SORT_PRESETS[rawS]) setSortPreset(rawS);
          else if (rawS.indexOf(":") > 0) {
            var parsed = rawS.split(",").map(function (p) {
              var kv = p.split(":");
              return SORT_DIMS[kv[0]] ? { key: kv[0], dir: kv[1] === "asc" ? "asc" : "desc" } : null;
            }).filter(Boolean);
            if (parsed.length) setSortChain(parsed);
          }
        }
        if (sp.has("view")) state.view = sp.get("view") === "table" ? "table" : "card";
        if (sp.has("grp")) state.grp = sp.get("grp") === "loop" ? "loop" : "paper";
        else if (["mech", "r1", "pi3"].some(k => sp.has(k))) state.grp = "loop";
        if (sp.has("psize") && byId("pf-psize")) { state.psize = sp.get("psize"); byId("pf-psize").value = state.psize; }
        FIDS.forEach(function (id) {
          var k = id.replace("pf-", "");
          if (sp.has(k) && byId(id)) byId(id).value = sp.get(k);
        });
        if (sp.has("tab")) {
          var t = byId("s5-t-" + sp.get("tab"));
          if (t) activateTab(t.id, true);
        }
      }
      function writeStateToURL() {
        if (!window.URLSearchParams || !window.history || !window.history.replaceState) return;
        try {
          var sp = new URLSearchParams();
          var q = byId("pf-q") ? byId("pf-q").value.trim() : "";
          if (q) sp.set("q", q);
          if (state.qscope !== "all") sp.set("scope", state.qscope);
          if (state.sort === "custom") sp.set("sort", chainKey(state.sortChain));
          else if (state.sort !== "recommended") sp.set("sort", state.sort);
          if (state.view !== "card") sp.set("view", state.view);
          if (state.grp !== "paper" || ["pf-mech", "pf-r1", "pf-pi3"].some(id => byId(id).value)) sp.set("grp", state.grp);
          if (state.psize !== "25") sp.set("psize", state.psize);
          FIDS.forEach(function (id) { var s = byId(id); if (s && s.value) sp.set(id.replace("pf-", ""), s.value); });
          var qs = sp.toString();
          window.history.replaceState(null, "", window.location.pathname + (qs ? "?" + qs : "") + window.location.hash);
        } catch (e) {}
      }

      /* ---------- 動態 Facet 計數（Google Dataset Search 核心體驗） ---------- */
      function updateFacetCounts(f, tokens) {
        var qMatches = [];
        ALL.forEach(function (x, i) { if (matchTokens(x, i, tokens, state.qscope)) qMatches.push(x); });
        var activeKeys = Object.keys(f);
        FIDS.forEach(function (id) {
          var sel = byId(id); if (!sel) return;
          var otherKeys = activeKeys.filter(function (k) { return k !== id; });
          var sub = otherKeys.length ? qMatches.filter(function (x) {
            return otherKeys.every(function (k) { return lst(FD[k](x)).indexOf(f[k]) >= 0; });
          }) : qMatches;
          var counts = tally(sub, FD[id]);
          Array.prototype.forEach.call(sel.options, function (o) {
            if (!o.value) return;
            var base = o.getAttribute("data-lbl") || o.value;
            var c = counts[o.value] || 0;
            o.textContent = base + "（" + c + "）";
          });
        });
        each("#pf-sidebar .facet-grp", function (grp) {
          var sum = grp.querySelector("summary"); if (!sum) return;
          var cnt = 0;
          grp.querySelectorAll("select[id]").forEach(function (s) { if (f[s.id]) cnt++; });
          var b = sum.querySelector(".facet-act-cnt");
          if (!b) { b = document.createElement("span"); b.className = "facet-act-cnt"; sum.appendChild(b); }
          b.textContent = cnt ? "（已選 " + cnt + "）" : "";
        });
      }

      /* ---------- 右側詳情抽屜（Google Dataset Search / M3 Side Sheet） ---------- */
      function fmtExpText(txt) {
        return esc(txt || "").replace(/(\bTable\s+\d+|\bFig(?:ure|\.)?\s+\d+|§\s*\d+(?:\.\d+)*|\bApp\.\s*[A-Z0-9.]+)/g, "<b>$1</b>");
      }
      let drawerTrigger = null;
      function openDrawer(allIdx) {
        var x = ALL[allIdx]; if (!x) return;
        const opening = byId("pp-drawer").hidden;
        if (opening) drawerTrigger = document.activeElement;
        state.drawerIdx = allIdx;
        var d = D(x);
        setText("dr-title", x.name || x.id);
        setHTML("dr-sub", esc(x.title || "") +
          '<br><span class="g-bib-line">' + esc(x.venue || "arXiv") + (x.pub_year ? " (" + esc(x.pub_year) + ")" : (x.year ? " (" + esc(x.year) + ")" : "")) +
          (x.pub_year && x.year && x.pub_year !== x.year ? " · 首次公開 " + esc(x.year) : "") + bibExtra(x) +
          " · 核實 " + esc(x.grade || "—") + " · <code>" + esc(x.id) + "</code></span>" +
          (currentVis.includes(x) ? "" : "<br>這個同篇 loop 目前未命中搜尋或篩選條件。"));
        var lnk = byId("dr-link");
        if (lnk) {
          if (x.link) { lnk.href = x.link; lnk.hidden = false; }
          else lnk.hidden = true;
        }
        // 同篇多 loop 切換器
        var sibs = BY_PAPER[paperKey(x)] || [];
        var sbox = byId("dr-siblings");
        if (sbox) {
          if (sibs.length > 1) {
            const matched = sibs.filter(sx => currentVis.includes(sx)).length;
            sbox.innerHTML = '<details class="dr-sibling-list"><summary>同篇 ' + sibs.length + ' 個 loop · 符合 ' + matched + ' 個</summary>' +
              '<select aria-label="切換同篇的 loop">' +
              sibs.map(function (sx, si) {
                var sd = D(sx);
                const outside = currentVis.includes(sx) ? "" : " · 未命中";
                return '<option value="' + sx._i + '"' + (sx._i === x._i ? ' selected' : '') + '>Loop ' + (si + 1) + ' · ' +
                  esc(sx.U1) + ' · ' + esc(sd.pi3 || "") + outside + ' · ' + esc(sx.name || sx.id) + '</option>';
              }).join("") + '</select></details>';
            sbox.hidden = false;
          } else { sbox.hidden = true; }
        }
        // Story Tab
        var story = '<div class="dr-flow-grid">' +
          '<div class="dr-fbox"><small>讀了什麼</small><div>' + rchip(x.R1) + ' ' + esc(rname(x.R1)) + '</div></div>' +
          '<div class="dr-fbox"><small>怎麼決定</small><div>' + esc(x.pi1) + ' <span class="muted">（' + esc(x.pi2) + '）</span></div></div>' +
          '<div class="dr-fbox"><small>改了哪裡</small><div>' + mchip(d.mech) + ' ' + esc(x.U2) + ' · ' + esc(x.U1) + '</div></div>' +
          '<div class="dr-fbox"><small>介入後是否重讀</small><div>' + tag(d.pi3) + (per(x) ? ' <span class="muted">' + esc(per(x)) + '</span>' : '') + (d.warn ? WARN : '') + '</div></div>' +
        '</div>';
        const method = [["讀數依據", x.R1_detail], ["控制器依據", x.pi1_detail], ["介入依據", x.U2_detail],
          ["閉合度依據", x.pi3_detail], ["邊界規則", x.boundary]].filter(([, value]) => value);
        if (method.length) story += '<details class="dr-card dr-method"><summary>依現有標註查判定依據</summary><dl>' +
          method.map(([key, value]) => '<dt>' + key + '</dt><dd>' + fmtExpText(value) + '</dd>').join("") + '</dl></details>';
        if (x.grade === "C") story += '<p class="card"><b>C 級</b>　本站只核實介入機制。這筆 loop 不計入第 05–06 章統計。</p>';
        if (x.P1) story += '<div class="dr-card dr-p1"><b>論文要回答什麼（P1）</b><p>' + esc(x.P1) + '</p></div>';
        if (x.P2) story += '<div class="dr-card dr-p2"><b>主要結果（P2）</b><p>' + fmtExpText(x.P2) + '</p></div>';
        if (x.E) story += '<details class="dr-card dr-method"><summary>實驗設定、數字與已註記的原文位置（E）</summary><p>' + fmtExpText(x.E) + '</p></details>';
        if (x.P3) story += '<details class="dr-card dr-method"><summary>限制與不一致（P3）</summary><p>' + fmtExpText(x.P3) + '</p></details>';
        setHTML("dr-p-story", story);

        // Codes Tab
        var rows = [], shown = { title_detail: 1, venue_detail: 1 };
        function val(v) { return lst(v).map(esc).join(" · "); }
        rows.push(["衍生欄（程式推出）", "機制 " + mlab(d.mech) + "（第二層：" + esc(d.mech2 || "—") + "）｜U6 " + esc(d.U6 || "—") + ' <small class="muted">規則 ' + esc(d.U6_rule || "") + '</small>' +
          "｜π3 " + tag(d.pi3) + ' <small class="muted">' + esc(d.pi3_rule || "") + (d.pi3_manual ? "，送人工" : "") + '</small>｜依功能 ' + tag(d.pi3_functional) + "｜R4 " + esc(d.R4 || "—") + "｜D2 " + esc(d.D2 || "—") +
          "｜D3 讀 " + esc(d.D3_read || "—") + "、寫 " + esc(d.D3_write || "—") + "｜社群視圖 " + (lst(d.views).length ? lst(d.views).map(vchip).join(" ") : "—") + (d.warn ? "｜" + WARN : "")]);
        CB.FIELDS.forEach(function (f) {
          var v = x[f], det = x[f + "_detail"];
          shown[f] = 1; shown[f + "_detail"] = 1;
          if (!lst(v).length && !det) return;
          var shownV = f === "R1" || f === "R1b" ? lst(v).map(function (c) { return CB.READ[c] ? rlab(c) : esc(c); }).join(" · ") : val(v);
          rows.push([esc(CB.FLABEL[f] || f), shownV + (det ? '<br><small class="muted">' + esc(det) + '</small>' : '')]);
        });
        Object.keys(x).filter(function (k) { return /_detail$/.test(k) && !shown[k] && x[k]; }).sort().forEach(function (k) { rows.push([esc(k), esc(x[k])]); });
        setHTML("dr-p-codes", '<dl class="ppdl">' + rows.map(function (r) { return "<dt>" + r[0] + "</dt><dd>" + r[1] + "</dd>"; }).join("") + '</dl>');

        // Prev/Next 狀態
        var pos = currentVis.findIndex(function (r) { return r._i === allIdx; });
        if (byId("dr-prev")) byId("dr-prev").disabled = pos <= 0;
        if (byId("dr-next")) byId("dr-next").disabled = pos < 0 || pos >= currentVis.length - 1;

        // 高亮目前選取卡
        each(".pp-card-active", function (el) { el.classList.remove("pp-card-active"); });
        var ac = document.querySelector('.pp-card[data-i="' + allIdx + '"]');
        if (ac) ac.classList.add("pp-card-active");

        if (byId("pp-drawer-bg")) byId("pp-drawer-bg").hidden = false;
        if (byId("pp-drawer")) byId("pp-drawer").hidden = false;
        if (opening) byId("dr-close").focus();
        byId("pp-drawer").querySelector(".dr-body").scrollTop = 0;
      }
      function closeDrawer() {
        state.drawerIdx = -1;
        if (byId("pp-drawer-bg")) byId("pp-drawer-bg").hidden = true;
        if (byId("pp-drawer")) byId("pp-drawer").hidden = true;
        each(".pp-card-active", function (el) { el.classList.remove("pp-card-active"); });
        if (drawerTrigger && drawerTrigger.isConnected) drawerTrigger.focus();
        drawerTrigger = null;
      }
      function stepDrawer(delta) {
        if (state.drawerIdx < 0 || !currentVis.length) return;
        var pos = currentVis.findIndex(function (r) { return r._i === state.drawerIdx; });
        var nxt = pos + delta;
        if (nxt >= 0 && nxt < currentVis.length) openDrawer(currentVis[nxt]._i);
      }
      if (byId("dr-close")) byId("dr-close").addEventListener("click", closeDrawer);
      if (byId("pp-drawer-bg")) byId("pp-drawer-bg").addEventListener("click", closeDrawer);
      if (byId("dr-prev")) byId("dr-prev").addEventListener("click", function () { stepDrawer(-1); });
      if (byId("dr-next")) byId("dr-next").addEventListener("click", function () { stepDrawer(1); });
      if (byId("dr-cite")) byId("dr-cite").addEventListener("click", function () {
        if (state.drawerIdx >= 0) copyText(formatCite(ALL[state.drawerIdx]), byId("dr-cite"), "複製書目");
      });
      if (byId("dr-siblings")) byId("dr-siblings").addEventListener("change", function (e) {
        if (e.target.tagName !== "SELECT") return;
        openDrawer(+e.target.value);
        const list = byId("dr-siblings").querySelector("details");
        list.open = true;
        list.querySelector("select").focus();
      });
      ["dr-t-story", "dr-t-codes"].forEach(function (tid) {
        var b = byId(tid); if (!b) return;
        b.addEventListener("click", function () {
          ["dr-t-story", "dr-t-codes"].forEach(function (xid) {
            var on = xid === tid;
            if (byId(xid)) byId(xid).setAttribute("aria-selected", on ? "true" : "false");
            var pid = byId(xid) ? byId(xid).getAttribute("aria-controls") : null;
            if (pid && byId(pid)) byId(pid).hidden = !on;
          });
        });
      });

      // 全域快捷鍵：/ 聚焦搜尋、Esc 關閉抽屜、↑/↓ 切換上下篇
      document.addEventListener("keydown", function (e) {
        const drawer = byId("pp-drawer");
        if (!drawer.hidden && e.key === "Tab") {
          const controls = Array.from(drawer.querySelectorAll("button:not([disabled]), a[href], select, summary"))
            .filter(el => el.getClientRects().length);
          const first = controls[0], last = controls[controls.length - 1];
          if (!drawer.contains(document.activeElement) || (e.shiftKey ? document.activeElement === first : document.activeElement === last)) {
            e.preventDefault();
            (e.shiftKey ? last : first).focus();
          }
          return;
        }
        var keyTarget = e.composedPath()[0];
        var tagN = (keyTarget && keyTarget.tagName || "").toLowerCase();
        var typing = tagN === "input" || tagN === "textarea" || tagN === "select";
        if (e.key === "Escape") {
          if (state.drawerIdx >= 0) closeDrawer();
        } else if (!drawer.hidden && !typing && (e.key === "ArrowDown" || e.key === "j")) {
          e.preventDefault(); stepDrawer(1);
        } else if (!drawer.hidden && !typing && (e.key === "ArrowUp" || e.key === "k")) {
          e.preventDefault(); stepDrawer(-1);
        }
      });

      /* ---------- 卡片與表格渲染（Google Scholar 降噪排版） ---------- */
      function trimText(t, max) {
        t = String(t || "").trim();
        return t.length <= max ? t : t.slice(0, max - 1) + "…";
      }
      function zeroRescueHTML(f, q, tokens) {
        var cands = [];
        if (q) {
          var nNoQ = ALL.filter(function (x) { return Object.keys(f).every(function (k) { return lst(FD[k](x)).indexOf(f[k]) >= 0; }); }).length;
          if (nNoQ > 0) cands.push('<button type="button" class="rescue-btn" data-clear="q">移除搜尋字詞「' + esc(q) + '」（可看 ' + nNoQ + ' 筆）</button>');
        }
        Object.keys(f).forEach(function (dropId) {
          var rest = Object.keys(f).filter(function (k) { return k !== dropId; });
          var cnt = 0;
          ALL.forEach(function (x, i) {
            if (matchTokens(x, i, tokens, state.qscope) && rest.every(function (k) { return lst(FD[k](x)).indexOf(f[k]) >= 0; })) cnt++;
          });
          if (cnt > 0) cands.push('<button type="button" class="rescue-btn" data-clear="' + esc(dropId) + '">移除「' + esc(FLAB[dropId] || dropId) + '：' + esc(f[dropId]) + '」（可看 ' + cnt + ' 筆）</button>');
        });
        return '<div class="card g-zero"><b>找不到符合全部條件的論文</b>' +
          (cands.length ? '<p class="muted">試著放寬以下單一條件：</p><div class="rescue-list">' + cands.slice(0, 5).join(" ") + '</div>' : '<p class="muted">請嘗試縮短搜尋關鍵字或清除篩選。</p>') +
          '<div><button type="button" class="btn-subtle" data-clear="__all__">重設所有篩選條件</button></div></div>';
      }

      function cardHTML(x, terms) {
        var d = D(x), pkCount = (BY_PAPER[paperKey(x)] || []).length;
        var snip = findSnippet(x, terms);
        var p1 = x.P1 ? trimText(x.P1, 165) : "";
        var p2 = x.P2 ? trimText(x.P2, 165) : "";
        var pub = isPublished(x);
        var bibLine = '<span class="' + (pub ? "g-bib-pub" : "g-bib-arx") + '">' + esc(x.venue || "arXiv") + (x.pub_year ? " (" + esc(x.pub_year) + ")" : (x.year ? " (" + esc(x.year) + ")" : "")) + '</span>' +
          (x.pub_year && x.year && x.pub_year !== x.year ? ' · 首次 ' + esc(x.year) : '') +
          bibExtra(x) +
          ' · Grade ' + esc(x.grade || "—") +
          (x.F1 && x.F1 !== "method" ? ' · ' + esc(x.F1) : '') +
          (pkCount > 1 ? ' · <span class="g-bib-sib">同篇 ' + pkCount + ' 個 loop</span>' : '');
        var alertTags = (d.warn ? WARN : '') + (x.O1 && x.O1 !== "N/A" ? ' <span class="tag ' + (x.O1 === "yes" ? "t-closed" : "t-warn") + '">O1 ' + esc(x.O1) + '</span>' : '');
        return '<article class="card pp-card' + (state.drawerIdx === x._i ? ' pp-card-active' : '') + '" data-i="' + x._i + '">' +
          '<div class="pp-c-top">' +
            '<h4 class="pp-c-name"><button type="button" class="pp-title-btn" data-open="' + x._i + '">' + hi(x.name || x.id, terms) + '</button>' + alertTags + '</h4>' +
            '<div class="pp-c-top-act">' +
              '<button type="button" class="pp-mini-btn" data-cite="' + x._i + '">複製書目</button>' +
              (x.link ? '<a class="pp-ext" href="' + esc(x.link) + '" target="_blank" rel="noopener">原文 ↗</a>' : '') +
            '</div>' +
          '</div>' +
          '<div class="g-bib-line">' + bibLine + (x.title ? ' — <span class="g-bib-title">' + hi(x.title, terms) + '</span>' : '') + '</div>' +
          '<div class="pp-flow">' +
            '<span class="flow-step"><small>R1</small> ' + esc(x.R1) + ' ' + esc(rname(x.R1)) + '</span>' +
            '<span class="flow-arr">→</span>' +
            '<span class="flow-step"><small>π</small> ' + esc(x.pi1) + ' <span class="muted">(' + esc(x.pi2) + ')</span></span>' +
            '<span class="flow-arr">→</span>' +
            '<span class="flow-step"><small>U</small> ' + esc(x.U2) + ' @ ' + esc(x.U1) + ' · <b>' + esc(d.mech || "") + '</b></span>' +
            '<span class="flow-arr">→</span>' +
            '<span class="flow-step">' + tag(d.pi3) + (per(x) ? ' <span class="muted">' + esc(per(x)) + '</span>' : '') + '</span>' +
          '</div>' +
          ((p1 || p2) ? '<div class="pp-c-p">' +
            (p1 ? '<div><b>問題：</b>' + hi(p1, terms) + '</div>' : '') +
            (p2 ? '<div><b>主要結果：</b>' + hi(p2, terms) + '</div>' : '') +
          '</div>' : '') +
          snip +
          '<div class="pp-c-foot">' +
            '<button type="button" class="btn-expand" data-open="' + x._i + '">查看方法與證據 ▸</button>' +
            '<span class="muted pp-c-id"><code>' + esc(x.id) + '</code></span>' +
          '</div>' +
        '</article>';
      }

      function renderCards(pageRows, terms, f, q, tokens) {
        var box = byId("pp-cards"); if (!box) return;
        if (!pageRows.length) { box.innerHTML = zeroRescueHTML(f, q, tokens); return; }
        if (state.grp === "paper") {
          box.innerHTML = pageRows.map(function (grp) {
            var lead = grp.loops[0];
            const total = BY_PAPER[grp.key].length;
            const loopRows = grp.loops.map(x => {
              const d = D(x);
              const lim = grp.loops.length === 1 ? 150 : 105;
              const p1 = x.P1 ? trimText(x.P1, lim) : "";
              const p2 = grp.loops.length === 1 && x.P2 ? trimText(x.P2, lim) : "";
              const sum = (p1 || p2) ? '<div class="pp-c-p pp-grp-sum">' +
                (p1 ? '<div><b>問題：</b>' + hi(p1, terms) + '</div>' : '') +
                (p2 ? '<div><b>結果：</b>' + hi(p2, terms) + '</div>' : '') +
                '</div>' : '';
              return '<div class="explorer-loop">' +
                '<button type="button" data-open="' + x._i + '">' + hi(x.name || x.id, terms) + '</button>' +
                '<small>' + esc(x.U1 || "") + ' · ' + esc(x.R1 || "") + ' · ' + esc(d.mech || "") + ' · 核實 ' + esc(x.grade || "—") + '</small>' +
                tag(d.pi3) + (d.warn ? WARN : '') +
                '</div>' + sum + findSnippet(x, terms);
            }).join("");
            return '<article class="card explorer-paper pp-paper-grp">' +
              '<div class="pp-grp-head">' +
                '<div>' +
                  '<h4 class="pp-c-name">' + hi(lead.title || lead.name, terms) + '</h4>' +
                  '<div class="g-bib-line">' + esc(lead.venue || "arXiv") +
                    (lead.year && lead.year !== lead.pub_year ? ' · 首次公開 ' + esc(lead.year) : '') + bibExtra(lead) +
                    ' · 符合 ' + grp.loops.length + '／' + total + ' 個 loop</div>' +
                '</div>' +
                '<div class="pp-c-top-act"><button type="button" class="pp-mini-btn" data-cite="' + lead._i + '">複製書目</button>' +
                (lead.link ? '<a class="pp-ext" href="' + esc(lead.link) + '" target="_blank" rel="noopener">原文 ↗</a>' : '') + '</div>' +
              '</div>' +
              loopRows + '</article>';
          }).join("");
        } else {
          box.innerHTML = pageRows.map(function (x) { return cardHTML(x, terms); }).join("");
        }
      }

      function renderTable(pageRows, terms) {
        var tb = document.querySelector("#pp-table tbody"); if (!tb) return;
        if (!pageRows.length) {
          tb.innerHTML = '<tr><td colspan="10" class="muted" style="text-align:center;padding:20px">沒有符合條件的 loop（切回卡片模式可看放寬條件建議）。</td></tr>';
          return;
        }
        function tableRow(x) {
          var d = D(x), pkCount = (BY_PAPER[paperKey(x)] || []).length;
          return '<tr class="pprow" data-i="' + x._i + '" tabindex="0">' +
            '<td><b>' + hi(x.name || x.id, terms) + '</b>' + (pkCount > 1 ? ' <span class="g-bib-sib">×' + pkCount + '</span>' : '') +
              '<br><small class="muted">' + hi(x.title || "", terms) + '</small>' +
              '<br><small class="muted">' + esc(x.venue || "arXiv") + (x.pub_year ? " (" + esc(x.pub_year) + ")" : "") + bibExtra(x) + '</small></td>' +
            '<td data-l="機制（第二層）">' + mlab(d.mech) + '<br><small class="muted">' + esc(d.mech2 || "") + '</small></td>' +
            '<td data-l="π3 closure">' + tag(d.pi3) + (per(x) ? ' <small class="muted">' + esc(per(x)) + '</small>' : '') + '</td>' +
            '<td data-l="R1 readout">' + rlab(x.R1) + '</td>' +
            '<td data-l="π1（π2）">' + esc(x.pi1) + ' <small class="muted">（' + esc(x.pi2) + '）</small></td>' +
            '<td data-l="U2 @ U1">' + esc(x.U2) + ' <small class="muted">@ ' + esc(x.U1) + '</small></td>' +
            '<td data-l="U6 · ⚠ · O1">' + esc(d.U6) + (d.warn ? WARN : '') + (x.O1 && x.O1 !== "N/A" ? ' <span class="tag ' + (x.O1 === "yes" ? "t-closed" : "t-warn") + '">O1 ' + esc(x.O1) + '</span>' : '') + '</td>' +
            '<td data-l="Year">' + esc(x.year) + (x.pub_year && x.pub_year !== x.year ? '<br><small class="muted">發表 ' + esc(x.pub_year) + '</small>' : '') + '</td>' +
            '<td data-l="引用"' + (RK.hasCit && x._cite !== null ? ' title="' + esc(citationTitle(x)) + '">' + x._cite : '>—') + '</td>' +
            '<td data-l="Grade">' + esc(x.grade) + '</td></tr>';
        }
        tb.innerHTML = state.grp === "paper" ? pageRows.map(grp => {
          const lead = grp.loops[0];
          return '<tr class="explorer-table-paper"><th colspan="10" scope="row">' + hi(lead.title || lead.name, terms) +
            ' · 符合 ' + grp.loops.length + '／' + BY_PAPER[grp.key].length + ' 個 loop</th></tr>' +
            grp.loops.map(tableRow).join("");
        }).join("") : pageRows.map(tableRow).join("");
      }

      /* ---------- 卡片與表格點擊事件 ---------- */
      if (byId("pp-cards")) {
        byId("pp-cards").addEventListener("click", function (e) {
          var clr = e.target.closest("button[data-clear]");
          if (clr) {
            var k = clr.getAttribute("data-clear");
            if (k === "__all__") { if (byId("pf-reset")) byId("pf-reset").click(); }
            else if (k === "q" && byId("pf-q")) { byId("pf-q").value = ""; apply(true); }
            else if (byId(k)) { byId(k).value = ""; apply(true); }
            return;
          }
          var ct = e.target.closest("button[data-cite]");
          if (ct) { copyText(formatCite(ALL[+ct.getAttribute("data-cite")]), ct, ct.textContent); return; }
          var ob = e.target.closest("button[data-open]");
          if (ob) { openDrawer(+ob.getAttribute("data-open")); return; }
          if (e.target.closest("a, button")) return;
          var card = e.target.closest("article.pp-card[data-i]");
          if (card) openDrawer(+card.getAttribute("data-i"));
        });
      }
      var tbl = document.querySelector("#pp-table tbody");
      if (tbl) {
        tbl.addEventListener("click", function (e) {
          if (e.target.closest("a")) return;
          var tr = e.target.closest("tr.pprow[data-i]");
          if (tr) openDrawer(+tr.getAttribute("data-i"));
        });
        tbl.addEventListener("keydown", function (e) {
          if ((e.key === "Enter" || e.key === " ") && e.target.classList && e.target.classList.contains("pprow")) {
            e.preventDefault(); openDrawer(+e.target.getAttribute("data-i"));
          }
        });
      }

      /* ---------- 分頁 ---------- */
      function renderPager(elId, page, totalPages, totalItems, unit) {
        var el = byId(elId); if (!el) return;
        if (totalPages <= 1) { el.innerHTML = totalItems ? '<span class="muted">顯示全部 ' + totalItems + ' ' + unit + '</span>' : ''; return; }
        var btns = ['<button type="button" data-pg="' + (page - 1) + '"' + (page <= 1 ? ' disabled' : '') + '>← 上一頁</button>'];
        var lo = Math.max(1, page - 2), hiP = Math.min(totalPages, page + 2);
        if (lo > 1) btns.push('<button type="button" data-pg="1">1</button>' + (lo > 2 ? '<span class="muted">…</span>' : ''));
        for (var p = lo; p <= hiP; p++) btns.push('<button type="button" data-pg="' + p + '"' + (p === page ? ' class="pg-cur" aria-current="page"' : '') + '>' + p + '</button>');
        if (hiP < totalPages) btns.push((hiP < totalPages - 1 ? '<span class="muted">…</span>' : '') + '<button type="button" data-pg="' + totalPages + '">' + totalPages + '</button>');
        btns.push('<button type="button" data-pg="' + (page + 1) + '"' + (page >= totalPages ? ' disabled' : '') + '>下一頁 →</button>');
        btns.push('<span class="muted pg-info">第 ' + page + ' / ' + totalPages + ' 頁（共 ' + totalItems + ' ' + unit + '）</span>');
        el.innerHTML = btns.join(" ");
      }
      function bindPager(elId) {
        var el = byId(elId); if (!el) return;
        el.addEventListener("click", function (e) {
          var b = e.target.closest("button[data-pg]"); if (!b || b.disabled) return;
          state.page = +b.getAttribute("data-pg") || 1;
          apply(false);
          var wb = byId("s-papers"); if (wb) wb.scrollIntoView({ block: "start" });
        });
      }
      bindPager("pf-pager-top");
      bindPager("pf-pager-bot");

      /* ---------- Active Chips & 預設篩選 ---------- */
      function renderActiveChips(f, q) {
        var box = byId("pf-active"); if (!box) return;
        var chips = [];
        if (q) chips.push('<button type="button" class="act-chip" data-clear="q">搜尋：' + esc(q) + ' ×</button>');
        Object.keys(f).forEach(function (id) {
          chips.push('<button type="button" class="act-chip" data-clear="' + esc(id) + '">' + esc(FLAB[id] || id) + '：' + esc(f[id]) + ' ×</button>');
        });
        box.innerHTML = chips.join(" ");
      }
      if (byId("pf-active")) {
        byId("pf-active").addEventListener("click", function (e) {
          var b = e.target.closest("button[data-clear]"); if (!b) return;
          var k = b.getAttribute("data-clear");
          if (k === "q" && byId("pf-q")) byId("pf-q").value = "";
          else if (byId(k)) byId(k).value = "";
          apply(true);
        });
      }
      function applyPreset(p) {
        if (p === "all") FIDS.forEach(function (id) { var s = byId(id); if (s) s.value = ""; });
        if (p === "l2" && byId("pf-pi3")) byId("pf-pi3").value = "L2";
        else if (p === "warn_open") { if (byId("pf-warn")) byId("pf-warn").value = "yes"; if (byId("pf-o1")) byId("pf-o1").value = "no"; }
        else if (p === "published" && byId("pf-vtype")) byId("pf-vtype").value = "published";
        else if (p === "grade_a" && byId("pf-gr")) byId("pf-gr").value = "A";
        apply(true);
      }
      if (byId("pf-presets")) byId("pf-presets").addEventListener("click", function (e) {
        var b = e.target.closest("button[data-preset]"); if (b) applyPreset(b.getAttribute("data-preset"));
      });
      function syncPresetButtons(f) {
        var keys = Object.keys(f), active = "";
        if (!keys.length) active = "all";
        else if (keys.length === 1 && f["pf-pi3"] === "L2") active = "l2";
        else if (keys.length === 2 && f["pf-warn"] === "yes" && f["pf-o1"] === "no") active = "warn_open";
        else if (keys.length === 1 && f["pf-vtype"] === "published") active = "published";
        else if (keys.length === 1 && f["pf-gr"] === "A") active = "grade_a";
        each("#pf-presets button[data-preset]", function (b) {
          b.setAttribute("aria-pressed", b.getAttribute("data-preset") === active ? "true" : "false");
        });
      }

      /* ---------- 表格表頭點擊排序（支援 Shift+點擊追加次排序） ---------- */
      each("#pp-table th .th-sort", function (b) {
        b.addEventListener("click", function (e) {
          var col = b.getAttribute("data-col");
          if (!SORT_DIMS[col]) return;
          var defDir = SORT_DIMS[col].def;
          if (e.shiftKey) {
            var chain = cloneChain(state.sortChain);
            var idx = -1;
            for (var i = 0; i < chain.length; i++) { if (chain[i].key === col) { idx = i; break; } }
            if (idx >= 0) chain[idx].dir = chain[idx].dir === "desc" ? "asc" : "desc";
            else if (chain.length < 5) chain.push({ key: col, dir: defDir });
            else chain[4] = { key: col, dir: defDir };
            setSortChain(chain);
          } else {
            var cur0 = state.sortChain.length === 1 && state.sortChain[0].key === col ? state.sortChain[0].dir : null;
            var nxtDir = cur0 ? (cur0 === "desc" ? "asc" : "desc") : defDir;
            setSortChain([{ key: col, dir: nxtDir }]);
          }
          apply(true);
        });
      });
      function syncTableSortArrows() {
        var multi = state.sortChain.length > 1;
        var nums = ["①", "②", "③"];
        each("#pp-table th .th-sort", function (b) {
          var col = b.getAttribute("data-col"), ind = b.querySelector(".sort-ind");
          if (!ind) return;
          var idx = -1;
          for (var i = 0; i < state.sortChain.length; i++) { if (state.sortChain[i].key === col) { idx = i; break; } }
          if (idx >= 0) {
            var arr = state.sortChain[idx].dir === "desc" ? "▼" : "▲";
            ind.textContent = multi ? (nums[idx] || (idx + 1) + ".") + arr : arr;
          } else {
            ind.textContent = "";
          }
        });
      }

      /* ---------- 視圖 / 分組 / 手機側欄 / 分享 ---------- */
      function syncViewButtons() {
        if (byId("view-card")) byId("view-card").setAttribute("aria-pressed", state.view === "card" ? "true" : "false");
        if (byId("view-table")) byId("view-table").setAttribute("aria-pressed", state.view === "table" ? "true" : "false");
        if (byId("pp-cards")) byId("pp-cards").hidden = state.view !== "card";
        if (byId("pp-table-wrap")) byId("pp-table-wrap").hidden = state.view !== "table";
        if (byId("grp-loop")) byId("grp-loop").setAttribute("aria-pressed", state.grp === "loop" ? "true" : "false");
        if (byId("grp-paper")) byId("grp-paper").setAttribute("aria-pressed", state.grp === "paper" ? "true" : "false");
      }
      if (byId("view-card")) byId("view-card").addEventListener("click", function () { state.view = "card"; apply(false); });
      if (byId("view-table")) byId("view-table").addEventListener("click", function () { state.view = "table"; apply(false); });
      if (byId("grp-loop")) byId("grp-loop").addEventListener("click", function () { state.grp = "loop"; apply(true); });
      if (byId("grp-paper")) byId("grp-paper").addEventListener("click", function () { state.grp = "paper"; apply(true); });
      if (byId("pf-facet-toggle")) byId("pf-facet-toggle").addEventListener("click", function () {
        var sb = byId("pf-left-col") || byId("pf-sidebar"); if (!sb) return;
        var open = sb.classList.toggle("facets-open");
        byId("pf-facet-toggle").setAttribute("aria-expanded", open ? "true" : "false");
        byId("pf-facet-toggle").textContent = open ? "收合條件 ▴" : "排序與篩選 ▾";
      });
      if (byId("pf-share")) byId("pf-share").addEventListener("click", function () {
        writeStateToURL();
        copyText(window.location.href, byId("pf-share"), "複製連結");
      });
      if (byId("pf-q-clear")) byId("pf-q-clear").addEventListener("click", function () {
        if (byId("pf-q")) { byId("pf-q").value = ""; byId("pf-q").focus(); }
        apply(true);
      });

      /* ---------- 交叉表與 SVG 圖表點擊跳轉 ---------- */
      var statsPanel = byId("s5-p-stats");
      if (statsPanel) {
        statsPanel.addEventListener("keydown", function (e) {
          if (!e.target.matches(".svg-row") || (e.key !== "Enter" && e.key !== " ")) return;
          e.preventDefault();
          e.target.dispatchEvent(new MouseEvent("click", { bubbles: true }));
        });
        statsPanel.addEventListener("click", function (e) {
          var hit = e.target.closest("[data-f1]"); if (!hit) return;
          FIDS.forEach(function (id) { var s = byId(id); if (s) s.value = ""; });
          var extraQ = [];
          [1, 2].forEach(function (n) {
            var fk = hit.getAttribute("data-f" + n), fv = hit.getAttribute("data-v" + n);
            if (!fk || !fv) return;
            if (fk.indexOf("pf-") === 0 && byId(fk)) byId(fk).value = fv;
            else if (fk.indexOf("q:") === 0) extraQ.push(fk.slice(2) + ':"' + fv + '"');
          });
          if (byId("pf-q")) byId("pf-q").value = extraQ.join(" ");
          state.grp = "loop";
          activateTab("s5-t-papers", false);
          apply(true);
          if (e.detail === 0 && byId("pf-q")) byId("pf-q").focus();
        });
      }

      /* ---------- ⚠ 表內篩選 ---------- */
      ["obf-f-all", "obf-f-no", "obf-f-yes"].forEach(function (bid) {
        var b = byId(bid); if (!b) return;
        b.addEventListener("click", function () {
          ["obf-f-all", "obf-f-no", "obf-f-yes"].forEach(function (xid) {
            if (byId(xid)) byId(xid).setAttribute("aria-pressed", xid === bid ? "true" : "false");
          });
          obf(currentStatVis);
        });
      });

      /* ---------- 核心 apply() ---------- */
      function apply(resetPage) {
        if (resetPage) state.page = 1;
        syncViewButtons();
        syncTableSortArrows();
        var f = {};
        FIDS.forEach(function (id) { var s = byId(id); if (s && s.value) f[id] = s.value; });
        var q = (byId("pf-q") ? byId("pf-q").value : "").trim();
        if (byId("pf-q-clear")) byId("pf-q-clear").hidden = !q;
        if (byId("hero-q") && document.activeElement !== byId("hero-q")) byId("hero-q").value = byId("pf-q") ? byId("pf-q").value : "";
        var tokens = parseQuery(q), terms = posTerms(tokens);
        renderSortBuilder();
        updateFacetCounts(f, tokens);

        var vis = [];
        ALL.forEach(function (x, i) {
          var ok = matchTokens(x, i, tokens, state.qscope) &&
            Object.keys(f).every(function (id) { return lst(FD[id](x)).indexOf(f[id]) >= 0; });
          if (ok) vis.push(x);
        });
        const phrase = tokens.filter(t => !t.field && !t.neg).map(t => t.val).join(" ");
        const relevance = new Map();
        if (phrase && state.sortChain.some(function (it) { return it.key === "rel"; })) {
          const escaped = phrase.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
          const whole = new RegExp("(^|[^a-z0-9])" + escaped + "($|[^a-z0-9])");
          vis.forEach(x => {
            const id = String(x.id || "").toLowerCase();
            const name = String(x.name || "").toLowerCase();
            const title = String(x.title || "").toLowerCase();
            const link = String(x.link || "").toLowerCase();
            relevance.set(x, [id, name, title].includes(phrase) ? 3
              : whole.test(name) || whole.test(title) || whole.test(link) ? 2
              : IDX[x._i].meta.includes(phrase) ? 1 : 0);
          });
        }
        vis.sort((a, b) => compareByChain(a, b, state.sortChain, relevance));
        currentVis = vis;

        var units;
        if (state.grp === "paper") {
          var gmap = {}, glist = [];
          vis.forEach(function (x) {
            var pk = paperKey(x);
            if (!gmap[pk]) { gmap[pk] = { key: pk, loops: [] }; glist.push(gmap[pk]); }
            gmap[pk].loops.push(x);
          });
          units = glist;
        } else {
          units = vis;
        }

        var perPage = state.psize === "all" ? Math.max(1, units.length) : (+state.psize || 25);
        var totalPages = Math.max(1, Math.ceil(units.length / perPage));
        if (state.page > totalPages) state.page = totalPages;
        var start = (state.page - 1) * perPage;
        var pageRows = units.slice(start, start + perPage);

        if (state.view === "card") renderCards(pageRows, terms, f, q, tokens);
        else renderTable(pageRows, terms);

        var unitName = state.grp === "paper" ? "篇論文" : "個 loop";
        renderPager("pf-pager-top", state.page, totalPages, units.length, unitName);
        renderPager("pf-pager-bot", state.page, totalPages, units.length, unitName);

        var sv = vis.filter(function (x) { return (x.grade === "A" || x.grade === "B") && x.codebook_version === CB.VERSION; });
        currentStatVis = sv;
        var vpCount = Object.keys(tally(vis, paperKey)).length;
        setText("pf-count", vpCount + " 篇論文 · " + vis.length + " 個符合的 loop（" + sv.length + " 個計入統計）");
        setText("pp-nx", sv.length);
        renderActiveChips(f, q);
        syncPresetButtons(f);
        // Each chapter needs only the latest filter result when it becomes visible.
        pendingCharts.landscape = function () { renderOverviewCharts(sv); xtabs(sv); };
        pendingCharts.insights = function () { obf(sv); };
        showCharts();
        writeStateToURL();
      }

      FIDS.forEach(function (id) { var s = byId(id); if (s) s.addEventListener("change", function () { apply(true); }); });
      if (byId("pf-sort")) byId("pf-sort").addEventListener("change", function () {
        var v = byId("pf-sort").value;
        if (v === "custom") {
          state.sort = "custom";
          renderSortBuilder();
          writeStateToURL();
          return;
        }
        setSortPreset(v);
        apply(true);
      });
      if (byId("pf-sort-reset")) byId("pf-sort-reset").addEventListener("click", function () { setSortPreset("recommended"); apply(true); });
      if (byId("pf-sort-levels")) {
        byId("pf-sort-levels").addEventListener("change", function (e) {
          var item = e.target.closest(".pp-sb-item"); if (!item) return;
          var idx = +item.getAttribute("data-sidx"), k = e.target.value;
          if (!SORT_DIMS[k]) return;
          var chain = cloneChain(state.sortChain);
          chain[idx] = { key: k, dir: SORT_DIMS[k].def };
          setSortChain(chain);
          apply(true);
        });
        byId("pf-sort-levels").addEventListener("click", function (e) {
          if (e.target.id === "pf-sort-add") {
            var chain = cloneChain(state.sortChain);
            var used = chain.map(function (it) { return it.key; });
            var cand = ["cite", "year", "core", "grade", "pi3", "name"].find(function (k) { return used.indexOf(k) < 0; }) || "year";
            chain.push({ key: cand, dir: SORT_DIMS[cand].def });
            setSortChain(chain);
            apply(true);
            return;
          }
          var item = e.target.closest(".pp-sb-item"); if (!item) return;
          var idx = +item.getAttribute("data-sidx");
          var chain = cloneChain(state.sortChain);
          if (e.target.classList.contains("pp-sb-dir")) {
            chain[idx].dir = chain[idx].dir === "desc" ? "asc" : "desc";
            setSortChain(chain);
            apply(true);
          } else if (e.target.classList.contains("pp-sb-rm") && chain.length > 1) {
            chain.splice(idx, 1);
            setSortChain(chain);
            apply(true);
          }
        });
      }
      if (byId("pf-qscope")) byId("pf-qscope").addEventListener("change", function () { state.qscope = byId("pf-qscope").value; apply(true); });
      if (byId("pf-psize")) byId("pf-psize").addEventListener("change", function () { state.psize = byId("pf-psize").value; apply(true); });
      var timer = null;
      if (byId("pf-q")) byId("pf-q").addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(function () { apply(true); }, 150); });
      if (byId("pf-reset")) byId("pf-reset").addEventListener("click", function () {
        FIDS.forEach(function (id) { var s = byId(id); if (s) s.value = ""; });
        if (byId("pf-q")) byId("pf-q").value = "";
        state.qscope = "all"; if (byId("pf-qscope")) byId("pf-qscope").value = "all";
        setSortPreset("recommended");
        apply(true);
      });

      renderSortBuilder();
      readStateFromURL();
      applySearch = apply;
      apply(true);
      findings(ALL, STAT);
      prelim(PRE);
      excluded(EXC, EXCLOOPS);
    }

    /* ---------- Google PAIR / Looker 3 張輕量 SVG 總覽圖 ---------- */
    function renderOverviewCharts(S) {
      // 1. 8 大機制堆疊橫向長條圖（L0/L1/L2）
      var elM = byId("svg-mech");
      if (elM) {
        var MK = Object.keys(CB.MECH);
        var data = MK.map(function (m) {
          var rs = S.filter(function (x) { return D(x).mech === m; });
          var k = tally(rs, function (x) { return D(x).pi3; });
          return { m: m, n: rs.length, L0: k.L0 || 0, L1: k.L1 || 0, L2: k.L2 || 0 };
        }).sort(function (a, b) { return b.n - a.n; });
        var maxM = Math.max(1, data[0] ? data[0].n : 1);
        var H = data.length * 26 + 22, W = 380, lbW = 76, barW = 246;
        var svg = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="group" aria-label="機制分布堆疊長條圖">';
        data.forEach(function (d, i) {
          var y = i * 26 + 4;
          var w2 = d.L2 / maxM * barW, w1 = d.L1 / maxM * barW, w0 = d.L0 / maxM * barW;
          svg += '<g class="svg-row" role="button" tabindex="0" data-f1="pf-mech" data-v1="' + esc(d.m) + '"><title>' + esc(d.m + " " + mname(d.m) + "：L2=" + d.L2 + ", L1=" + d.L1 + ", L0=" + d.L0) + '</title>' +
            '<text x="0" y="' + (y + 13) + '" class="svg-lbl">' + esc(d.m) + '</text>' +
            '<rect x="' + lbW + '" y="' + y + '" width="' + w2.toFixed(1) + '" height="16" rx="2" fill="var(--lp-closed)"/>' +
            '<rect x="' + (lbW + w2).toFixed(1) + '" y="' + y + '" width="' + w1.toFixed(1) + '" height="16" fill="var(--lp-l1)"/>' +
            '<rect x="' + (lbW + w2 + w1).toFixed(1) + '" y="' + y + '" width="' + w0.toFixed(1) + '" height="16" rx="2" fill="var(--lp-open)"/>' +
            '<text x="' + (lbW + w2 + w1 + w0 + 6).toFixed(1) + '" y="' + (y + 13) + '" class="svg-val">' + d.n + '</text></g>';
        });
        svg += '<g transform="translate(0,' + (H - 12) + ')" class="svg-leg">' +
          '<rect x="0" y="0" width="10" height="10" rx="2" fill="var(--lp-closed)"/><text x="14" y="9">L2 閉環</text>' +
          '<rect x="76" y="0" width="10" height="10" rx="2" fill="var(--lp-l1)"/><text x="90" y="9">L1 單次</text>' +
          '<rect x="150" y="0" width="10" height="10" rx="2" fill="var(--lp-open)"/><text x="164" y="9">L0 預設</text></g></svg>';
        elM.innerHTML = svg;
      }
      // 2. Top 8 R1 讀數橫向長條圖
      var elR = byId("svg-r1");
      if (elR) {
        var rt = tally(S, function (x) { return x.R1; });
        var rks = Object.keys(rt).sort(function (a, b) { return rt[b] - rt[a]; }).slice(0, 8);
        var maxR = Math.max(1, rks.length ? rt[rks[0]] : 1);
        var H2 = Math.max(1, rks.length) * 26 + 8, W2 = 380, lb2 = 76, bw2 = 246;
        var svg2 = '<svg viewBox="0 0 ' + W2 + ' ' + H2 + '" role="group" aria-label="Top 8 讀數類別分布">';
        rks.forEach(function (c, i) {
          var y = i * 26 + 4, w = rt[c] / maxR * bw2;
          svg2 += '<g class="svg-row" role="button" tabindex="0" data-f1="pf-r1" data-v1="' + esc(c) + '"><title>' + esc(c + " " + rname(c) + "：" + rt[c]) + '</title>' +
            '<text x="0" y="' + (y + 13) + '" class="svg-lbl">' + esc(c) + '</text>' +
            '<rect x="' + lb2 + '" y="' + y + '" width="' + w.toFixed(1) + '" height="16" rx="3" fill="var(--accent)" opacity=".82"/>' +
            '<text x="' + (lb2 + w + 6).toFixed(1) + '" y="' + (y + 13) + '" class="svg-val">' + rt[c] + '</text></g>';
        });
        svg2 += '</svg>';
        elR.innerHTML = rks.length ? svg2 : '<p class="muted">目前無資料</p>';
      }
      // 3. ⚠ 風險 × O1 比例條
      var elW = byId("svg-warn");
      if (elW) {
        var wk = S.filter(function (x) { return D(x).warn; });
        var yesN = wk.filter(function (x) { return x.O1 === "yes"; }).length;
        var noN = wk.filter(function (x) { return x.O1 === "no"; }).length;
        var othN = wk.length - yesN - noN;
        if (!wk.length) { elW.innerHTML = '<p class="muted">目前篩選無 ⚠ loop</p>'; return; }
        var bw = 340, wNo = noN / wk.length * bw, wYes = yesN / wk.length * bw, wOth = othN / wk.length * bw;
        elW.innerHTML = '<svg viewBox="0 0 360 110" role="group" aria-label="⚠ 規避風險 O1 檢驗比例">' +
          '<text x="0" y="18" class="svg-val">共 ' + wk.length + ' 個 ⚠ loop（點擊長條篩選）</text>' +
          (noN ? '<g class="svg-row" role="button" tabindex="0" data-f1="pf-warn" data-v1="yes" data-f2="pf-o1" data-v2="no"><title>O1 = no（未檢驗）：' + noN + '</title><rect x="0" y="30" width="' + wNo.toFixed(1) + '" height="26" rx="4" fill="var(--warn)"/></g>' : '') +
          (yesN ? '<g class="svg-row" role="button" tabindex="0" data-f1="pf-warn" data-v1="yes" data-f2="pf-o1" data-v2="yes"><title>O1 = yes（已檢驗）：' + yesN + '</title><rect x="' + wNo.toFixed(1) + '" y="30" width="' + wYes.toFixed(1) + '" height="26" fill="var(--lp-closed)"/></g>' : '') +
          (othN ? '<rect x="' + (wNo + wYes).toFixed(1) + '" y="30" width="' + wOth.toFixed(1) + '" height="26" fill="var(--muted)"/>' : '') +
          '<g transform="translate(0,76)" class="svg-leg">' +
            '<rect x="0" y="0" width="12" height="12" rx="2" fill="var(--warn)"/><text x="16" y="10">O1 = no 未檢驗：' + noN + '（' + pct(noN, wk.length) + '）</text>' +
            '<rect x="0" y="18" width="12" height="12" rx="2" fill="var(--lp-closed)"/><text x="16" y="28">O1 = yes 已檢驗：' + yesN + '（' + pct(yesN, wk.length) + '）</text>' +
          '</g></svg>';
      }
    }

    function xtab(SEL, id, rows, cols, rf, cf, o) {
      o = o || {};
      var el = byId(id); if (!el) return;
      var m = {}, rowN = {}, colN = {}, n = 0, maxV = 1;
      SEL.forEach(function (x) {
        var rs = lst(rf(x)), cs = lst(cf(x));
        if (rs.length && cs.length) n++;
        rs.forEach(function (r) {
          rowN[r] = (rowN[r] || 0) + 1;
          cs.forEach(function (c) { var k = r + "\u0001" + c; m[k] = (m[k] || 0) + 1; if (m[k] > maxV) maxV = m[k]; });
        });
        cs.forEach(function (c) { if (rs.length) colN[c] = (colN[c] || 0) + 1; });
      });
      var rk = ordered(Object.keys(rowN), rows), ck = o.hideEmpty ? ordered(Object.keys(colN), cols) : ordered(cols.concat(Object.keys(colN).filter(function (c) { return cols.indexOf(c) < 0; })), cols);
      if (!rk.length) { el.innerHTML = '<tbody><tr><td class="muted">篩選後沒有計入統計的 loop</td></tr></tbody>'; return; }
      var rl = o.rl || esc, cl = o.cl || esc;
      var h = '<thead><tr><th>' + (o.corner || "") + '</th>' + ck.map(function (c) { return '<th>' + cl(c) + '</th>'; }).join("") + '<th>n</th></tr></thead><tbody>';
      rk.forEach(function (r) {
        h += '<tr><th>' + rl(r) + '</th>' + ck.map(function (c) {
          var v = m[r + "\u0001" + c] || 0;
          var attrs = "", heat = "";
          if (v) {
            var lv = (0.14 + 0.74 * Math.sqrt(v / maxV)).toFixed(2);
            heat = ' style="--heat:' + lv + '"';
            if (o.rf || o.cf) {
              if (o.rf) attrs += ' data-f1="' + esc(o.rf) + '" data-v1="' + esc(r) + '"';
              if (o.cf) attrs += ' data-f' + (o.rf ? "2" : "1") + '="' + esc(o.cf) + '" data-v' + (o.rf ? "2" : "1") + '="' + esc(c) + '"';
              attrs += ' title="點擊篩選符合此格的 ' + v + ' 個 loop"';
            }
          }
          return '<td' + (v ? ' class="hit' + (attrs ? ' xjump' : '') + '"' : '') + heat + attrs + '>' +
            (attrs ? '<button type="button" aria-label="' + esc(r + " × " + c + "，篩選 " + v + " 個 loop") + '">' + v + '</button>' : (v || "·")) + '</td>';
        }).join("") + '<td>' + rowN[r] + '</td></tr>';
      });
      if (!o.multiRow) h += '<tr class="tot"><th>合計</th>' + ck.map(function (c) { return '<td>' + (colN[c] || 0) + '</td>'; }).join("") + '<td>' + n + '</td></tr>';
      el.innerHTML = h + '</tbody>';
    }
    function cooc(SEL) {
      var el = byId("x-views"); if (!el) return;
      var V = Object.keys(CB.VIEWS), m = {}, none = 0, maxV = 1;
      SEL.forEach(function (x) {
        var vs = lst(D(x).views); if (!vs.length) none++;
        vs.forEach(function (a) { vs.forEach(function (b) { var k = a + "|" + b; m[k] = (m[k] || 0) + 1; if (a !== b && m[k] > maxV) maxV = m[k]; }); });
      });
      el.innerHTML = '<thead><tr><th></th>' + V.map(function (v) { return '<th>' + vchip(v) + '</th>'; }).join("") + '</tr></thead><tbody>' + V.map(function (a) {
        return '<tr><th>' + vlab(a) + '</th>' + V.map(function (b) {
          var v = m[a + "|" + b] || 0;
          var attrs = v && a === b ? ' data-f1="pf-view" data-v1="' + esc(a) + '" title="點擊篩選 ' + esc(a) + '（' + v + ' 個）"' : '';
          var heat = v && a !== b ? ' style="--heat:' + (0.14 + 0.7 * Math.sqrt(v / maxV)).toFixed(2) + '"' : '';
          return '<td class="' + (a === b ? "diag" : v ? "hit" : "") + (attrs ? " xjump" : "") + '"' + heat + attrs + '>' +
            (attrs ? '<button type="button" aria-label="' + esc(a + "，篩選 " + v + " 個 loop") + '">' + v + '</button>' : (v || "·")) + '</td>';
        }).join("") + '</tr>';
      }).join("") + '</tbody>';
      var multi = SEL.filter(function (x) { return lst(D(x).views).length > 1; }).length;
      setHTML("x-views-note", "對角線是各視圖的 loop 數（可點擊跳轉），其他格依共現數量著熱力色階。這 " + SEL.length + " 個 loop 中，屬於兩個以上視圖的有 " + multi + " 個，不屬於任何視圖的有 " + none + " 個。");
    }
    function xtabs(S) {
      var MK = Object.keys(CB.MECH), RK = Object.keys(CB.READ), O = CB.ORD;
      function pi3(x) { return D(x).pi3; }
      function mech(x) { return D(x).mech; }
      xtab(S, "x-mech", MK, LV, mech, pi3, { rl: mlab, cl: tag, corner: "機制 ＼ π3", rf: "pf-mech", cf: "pf-pi3" });
      xtab(S, "x-func", LV, LV, pi3, function (x) { return D(x).pi3_functional; }, { rl: tag, cl: tag, corner: "依實作 ＼ 依功能", rf: "pf-pi3", cf: "q:pi3_functional" });
      xtab(S, "x-r1mech", RK, MK, function (x) { return x.R1; }, mech, { rl: rlab, cl: mchip, corner: "R1 ＼ 機制", rf: "pf-r1", cf: "pf-mech" });
      xtab(S, "x-r1pi3", RK, LV, function (x) { return x.R1; }, pi3, { rl: rlab, cl: tag, corner: "R1 ＼ π3", rf: "pf-r1", cf: "pf-pi3" });
      xtab(S, "x-u6", O.U6, LV, function (x) { return D(x).U6; }, pi3, { cl: tag, corner: "U6 ＼ π3", rf: "q:u6", cf: "pf-pi3" });
      xtab(S, "x-r2", O.R2, LV, function (x) { return x.R2; }, pi3, { cl: tag, corner: "R2 ＼ π3", rf: "q:r2", cf: "pf-pi3" });
      xtab(S, "x-m3", O.M3, LV, function (x) { return x.M3; }, pi3, { cl: tag, corner: "M3 ＼ π3", rf: "q:m3", cf: "pf-pi3" });
      xtab(S, "x-modmech", O.MOD, MK, function (x) { return x.modality; }, mech, { cl: mchip, corner: "modality ＼ 機制", rf: "pf-mod", cf: "pf-mech" });
      xtab(S, "x-behmech", O.BEH, MK, function (x) { return x.behavior; }, mech, { cl: mchip, corner: "behavior ＼ 機制", multiRow: true, rf: "pf-beh", cf: "pf-mech" });
      xtab(S, "x-g1", O.G1, LV, function (x) { return x.G1; }, pi3, { cl: tag, corner: "G1 ＼ π3", rf: "pf-g1", cf: "pf-pi3" });
      xtab(S, "x-year", [], LV, function (x) { return x.year == null ? null : String(x.year); }, pi3, { cl: tag, corner: "year ＼ π3", rf: "pf-year", cf: "pf-pi3" });
      xtab(S, "x-pu2", O.PI1, O.U2, function (x) { return x.pi1; }, function (x) { return x.U2; }, { hideEmpty: true, corner: "π1 ＼ U2", rf: "q:pi1", cf: "pf-u2" });
      xtab(S, "x-v1", RK, O.V1, function (x) { return x.R1; }, function (x) { return x.V1; }, { rl: rlab, corner: "R1 ＼ V1", rf: "pf-r1", cf: "q:v1" });
      cooc(S);
      var beh = S.filter(function (x) { return lst(x.behavior).length > 1; }).length;
      setText("x-beh-note", "behavior 可複選：一個 loop 會計入它的每一個 behavior 列，所以各列加總可能大於 loop 數（這 " + S.length + " 個 loop 中有 " + beh + " 個標了兩個以上的 behavior）。n 欄是該列的 loop 數。");
    }

    function obf(S) {
      var allW = S.filter(function (x) { return D(x).warn; }).sort(byQuality);
      setText("obf-n", allW.length);
      var rs = allW.filter(function (x) {
        var btnYes = byId("obf-f-yes"), btnNo = byId("obf-f-no");
        if (btnYes && btnYes.getAttribute("aria-pressed") === "true") return x.O1 === "yes";
        if (btnNo && btnNo.getAttribute("aria-pressed") === "true") return x.O1 === "no";
        return true;
      });
      var tb = document.querySelector("#obf-table tbody"); if (!tb) return;
      tb.innerHTML = rs.length ? rs.map(function (x) {
        var note = x.O1 === "yes" ? (x.O1_detail || x.P3 || "") : x.O1 === "no" ? "原文沒有檢驗模型是否騙過讀數" + (x.O1_detail ? "（" + x.O1_detail + "）" : "") : "O1 未填（⚠ 的 loop 應填 yes 或 no）";
        return '<tr><td>' + alink(x, esc(sname(x))) + '</td><td>' + esc(x.U1) + ' / ' + mchip(D(x).mech) + '</td><td>' + rlab(x.R1) + '</td><td>' + esc(D(x).U6) + '</td><td>' + (x.O1 === "yes" ? '<span class="tag t-closed">yes</span>' : '<span class="tag t-warn">' + esc(x.O1 || "—") + '</span>') + '</td><td>' + esc(note) + '</td></tr>';
      }).join("") : '<tr><td colspan="6" class="muted">目前篩選條件下沒有符合的 ⚠ loop</td></tr>';
    }

    function findings(ALL, S) {
      var N = S.length, O = CB.ORD, MK = Object.keys(CB.MECH);
      if (!N) {
        setHTML("pp-findings", "<li>目前沒有計入統計的 loop。</li>");
        setHTML("pp-findings-detail", "<li>目前沒有可列出的統計。</li>");
        return;
      }
      function pi3(x) { return D(x).pi3; }
      var mk = tally(S, function (x) { return D(x).mech; }), k = tally(S, pi3), kf = tally(S, function (x) { return D(x).pi3_functional; });
      var chg = S.filter(function (x) { return D(x).pi3_functional !== D(x).pi3; }).length;
      var ds = S.filter(function (x) { return x.R2 === "dataset-level" || x.R2 === "cross-model contrast"; }), dsk = tally(ds, pi3);
      var si = S.filter(function (x) { return x.R2 === "single instance"; }), sik = tally(si, pi3);
      var l2 = S.filter(function (x) { return pi3(x) === "L2"; }), l2u = tally(l2, function (x) { return x.U1; }), l2p = tally(l2, function (x) { return x.period; });
      var wk = S.filter(function (x) { return D(x).warn; }), wm = tally(wk, function (x) { return D(x).mech; }), wo = tally(wk, function (x) { return x.O1; });
      var r4 = tally(S, function (x) { return D(x).R4; }), cd = S.filter(function (x) { return D(x).R4 === "contrastive direction"; }), cdm = tally(cd, function (x) { return D(x).mech; });
      var mod = tally(S, function (x) { return x.modality; }), r1 = tally(S, function (x) { return x.R1; });
      var r1k = Object.keys(r1).sort(function (a, b) { return r1[b] - r1[a]; }).slice(0, 5);
      var sae = S.filter(function (x) { return x.R1 === "read.07"; }), saeC = sae.filter(function (x) { return x.V1 === "causal validation"; }).length;
      var vw = tally(S, function (x) { return D(x).views; }), vnone = S.filter(function (x) { return !lst(D(x).views).length; }).length;
      var f1 = tally(S, function (x) { return x.F1; }), p2 = tally(S, function (x) { return x.pi2; });
      function pc(m, key, tot) { return (m[key] || 0) + " 個（" + pct(m[key] || 0, tot) + "）"; }
      var noMech = S.filter(function (x) { return !D(x).mech; }).length, noPi3 = S.filter(function (x) { return !pi3(x); }).length;
      var mechOrder = MK.slice().sort(function (a, b) { return (mk[b] || 0) - (mk[a] || 0); });
      var top = mechOrder[0];
      var headline = [
        mk[top] ? "最常見的介入機制是 " + mchip(top) + " " + esc(mname(top)) + "，占 " + mk[top] + "／" + N + " 個 loop（" + pct(mk[top], N) + "）。" : "目前沒有可比較的機制標籤。",
        "依實作判定，" + (k.L2 || 0) + "／" + N + " 個 loop 屬於 L2（" + pct(k.L2 || 0, N) + "）。改用依功能計數後，有 " + chg + " 個 loop 的閉合度標籤改變。",
        wk.length ? "符合規避風險判準的 " + wk.length + " 個 loop 中，有 " + (wo.yes || 0) + " 個在原文做了規避檢驗。檢驗結果見<a href=\"#s5-p-warn\">規避風險</a>。" : "這批統計樣本沒有符合規避風險判準的 loop。"
      ];
      var items = [
        "計入統計的 " + N + " 個 loop（A、B 級，codebook_version " + esc(CB.VERSION) + "；C 級 " + ALL.filter(function (x) { return x.grade === "C"; }).length + " 個只列在表中）依機制分：" +
          mechOrder.map(function (m) { return mchip(m) + " " + esc(mname(m)) + " " + pc(mk, m, N); }).join("、") +
          (noMech ? "；機制未推出（derived.mech 為空、送人工）" + noMech + " 個" : "") + "。",
        "閉合度依實作判定：L0 " + pc(k, "L0", N) + "、L1 " + pc(k, "L1", N) + "、L2 " + pc(k, "L2", N) + (noPi3 ? "、π3 未定（derived.pi3 為空、送人工）" + noPi3 + " 個" : "") + "；依功能計數（static_equivalent = yes 的 loop 改計為併進權重版本的標籤，建構階段重讀例外保留 L2）：L0 " + (kf.L0 || 0) + "、L1 " + (kf.L1 || 0) + "、L2 " + (kf.L2 || 0) + "，共 " + chg + " 個 loop 的標籤不同。",
        "R2 aggregation 與閉合度：R2 為 dataset-level 或 cross-model contrast 的 " + ds.length + " 個 loop 中，L0 有 " + pc(dsk, "L0", ds.length) + "、L1 " + (dsk.L1 || 0) + " 個、L2 " + (dsk.L2 || 0) + " 個；R2 為 single instance 的 " + si.length + " 個中，L1 " + pc(sik, "L1", si.length) + "、L2 " + (sik.L2 || 0) + " 個、L0 " + (sik.L0 || 0) + " 個。",
        "L2 共 " + l2.length + " 個，其中推論期方法（U1 = inference）有 " + pc(l2u, "inference", l2.length) + "。這些方法的重讀可發生在執行時或校準建構階段。其他階段為 " + ["training", "post-hoc", "pre-training-data"].map(function (u) { return u + " " + (l2u[u] || 0) + " 個"; }).join("、") + "。L2 的 period 依數量是 " + list(l2p, O.PERIOD) + "。",
        "⚠ 共 " + wk.length + " 個" + (wk.length ? "（" + list(wm, MK, mchip) + "）" : "") + "，O1 = yes " + (wo.yes || 0) + " 個、no " + (wo.no || 0) + " 個" + ((wo["N/A"] || 0) ? "、未填 " + wo["N/A"] + " 個" : "") + "。明細與相關實證見「⚠ 規避風險」分頁。",
        "R4 interpretability grounding：" + ordered(Object.keys(r4), O.R4).map(function (r) { return esc(r) + " " + pc(r4, r, N); }).join("、") + "。" +
          (cd.length ? "contrastive direction 的 " + cd.length + " 個依機制分：" + list(cdm, MK, mchip) + "。" : ""),
        "R1 主值最多的五類：" + r1k.map(function (c) { return rlab(c) + " " + pc(r1, c, N); }).join("、") + "。",
        "R1 為 " + rlab("read.07") + " 的 " + sae.length + " 個 loop 中，V1 為 causal validation 的有 " + saeC + " 個。" + AXBENCH,
        "modality：" + ordered(Object.keys(mod), O.MOD).map(function (m) { return esc(m) + " " + pc(mod, m, N); }).join("、") + "。",
        "社群視圖（可重疊，加總不等於 100%）：" + Object.keys(CB.VIEWS).map(function (v) { return vchip(v) + " " + (vw[v] || 0); }).join("、") + "；不屬於任何視圖的 " + vnone + " 個。",
        "π2 executor：" + list(p2, O.PI2) + "。F1 framing：" + list(f1, O.F1) +
          (((f1.analysis || 0) + (f1.evaluation || 0)) ? "。上面的數字包含 " + ((f1.analysis || 0) + (f1.evaluation || 0)) + " 個 F1 為 analysis 或 evaluation 的 loop。在第 04 章可用 F1 篩選 method。" : "。")
      ];
      setHTML("pp-findings", headline.map(function (t) { return "<li>" + t + "</li>"; }).join(""));
      setHTML("pp-findings-detail", items.map(function (t) { return "<li>" + t + "</li>"; }).join(""));
    }

    function prelim(PRE) {
      var el = byId("pp-prelim"); if (!el) return;
      if (!PRE.length) { el.innerHTML = '<p class="muted">目前沒有只依題名或摘要初判、尚未讀原文的論文：初判為收錄的論文都已讀過原文，收錄的在論文列表，讀原文後排除的列在下方。</p>'; return; }
      el.innerHTML = '<p class="muted">這些候選只由模型依題名與摘要初篩，沒有讀原文、沒有核實，可能包含不合格的論文；不計入任何統計。</p><ul style="margin:4px 0 0;padding-left:1.2em">' + PRE.map(function (p) {
        return '<li><a href="' + esc(p.link) + '" target="_blank" rel="noopener">' + esc(p.title || p.link) + '</a> <small class="muted">' + esc(p.venue || "") + (p.note ? '｜初篩 ' + esc(p.note) : '') + '</small></li>';
      }).join("") + '</ul>';
    }
    function excluded(EXC, EXCLOOPS) {
      function renderExcl(q) {
        q = (q || "").trim().toLowerCase();
        var filt = q ? EXC.filter(function (e) {
          return ((e.title || "") + " " + (e.id || "") + " " + (e.reason || "") + " " + (e.category || "")).toLowerCase().indexOf(q) >= 0;
        }) : EXC;
        var by = {}; filt.forEach(function (e) { var c = e.category || "other"; (by[c] = by[c] || []).push(e); });
        var cats = Object.keys(by).sort(function (a, b) { return by[b].length - by[a].length; });
        setHTML("pp-exc-sum", (q ? "符合 " + filt.length + " / " : "共 ") + EXC.length + " 篇（每篇都讀過原文，理由由讀者記錄、經第二位讀者核對；作者撤稿的論文依收錄條件第 6 條移出）：" +
          (cats.length ? cats.map(function (c) { return esc(CATN[c] || c) + " " + by[c].length; }).join("、") : "沒有符合搜尋的排除論文") + "。點類別展開每篇的連結與理由。");
        setHTML("pp-exc", cats.map(function (c) {
          return '<details' + (q ? ' open' : '') + '><summary>' + esc(CATN[c] || c) + '（' + by[c].length + ' 篇）</summary><ul style="margin:4px 0 0;padding-left:1.2em">' + by[c].map(function (e) {
            return '<li><a href="https://arxiv.org/abs/' + esc(e.id) + '" target="_blank" rel="noopener">' + esc(e.title || ("arXiv " + e.id)) + '</a> <small class="muted">arXiv ' + esc(e.id) + '｜' + esc(e.reason) + '</small></li>';
          }).join("") + '</ul></details>';
        }).join(""));
      }
      renderExcl("");
      if (byId("exc-q")) {
        var et = null;
        byId("exc-q").addEventListener("input", function () {
          clearTimeout(et); et = setTimeout(function () { renderExcl(byId("exc-q").value); }, 150);
        });
      }
      if (!EXCLOOPS.length) {
        setText("pp-exc-loops-sum", "目前資料檔中沒有單獨移出的 loop（或尚未執行合併）。");
        setHTML("pp-exc-loops", "");
      } else {
        setText("pp-exc-loops-sum", "共 " + EXCLOOPS.length + " 個單一 loop 依 exclude ≠ none 或 B06 移出，但其所屬論文仍有其他收錄 loop。");
        setHTML("pp-exc-loops", '<details><summary>展開這 ' + EXCLOOPS.length + ' 個被移出的單一 loop</summary><ul style="margin:4px 0 0;padding-left:1.2em">' +
          EXCLOOPS.map(function (m) {
            return '<li><b>' + esc(m.former_loop_id || m.id) + '</b>（' + esc(CATN[m.category] || m.category || "") + '）：' + esc(m.title || "") + '<br><small class="muted">' + esc(m.reason || "") + '</small></li>';
          }).join("") + '</ul></details>');
      }
    }

    /* ---------- 第 08 章：補列論文庫與背景文獻 ---------- */
    function biblio(ALL) {
      var ol = byId("biblio"); if (!ol) return;
      var seen = {};
      Array.prototype.forEach.call(ol.querySelectorAll("a"), function (a) { seen[a.getAttribute("href").replace(/^http:/, "https:").replace(/v\d+$/, "")] = 1; });
      var add = [], surveyLinks = new Set(ALL.filter(function (x) { return x.link; }).map(paperKey));
      ALL.concat(EXTRA_BIB).forEach(function (x) {
        if (!x.link) return;
        var k = String(x.link).replace(/^http:/, "https:").replace(/v\d+$/, ""); if (seen[k]) return; seen[k] = 1; add.push(x);
      });
      add.sort(function (a, b) { return String(a.title || a.name).localeCompare(String(b.title || b.name), "en"); });
      const input = byId("bib-query");
      const more = byId("bib-more");
      const status = byId("bib-result");
      const pageSize = 30;
      const normalize = text => text.normalize("NFKC").toLowerCase();
      const entries = Array.from(ol.children, node => ({
        node,
        text: normalize(node.textContent + " " + node.querySelector("a").getAttribute("href"))
      }));
      for (const x of add) {
        const title = String(x.title || x.name);
        const label = title + (/[.?!]$/.test(title) ? " " : ". ") + (x.venue || "");
        const note = x.link.replace("https://", "") + (surveyLinks.has(paperKey(x)) ? "（第 04 章收錄）" : "（補充文獻）");
        entries.push({label, note, link: x.link, text: normalize(label + " " + note + " " + x.link)});
      }
      setText("bibcount", entries.length);
      function entryNode(entry) {
        if (entry.node) return entry.node;
        const li = document.createElement("li");
        li.innerHTML = '<a href="' + esc(entry.link) + '" target="_blank" rel="noopener">' + esc(entry.label) + '</a> <span class="muted">' + esc(entry.note) + '</span>';
        entry.node = li;
        return li;
      }
      let limit = pageSize;
      let matches = [];

      function showEntries() {
        const terms = normalize(input.value).trim().split(/\s+/).filter(Boolean);
        matches = entries.filter(entry => terms.every(term => entry.text.includes(term)));
        const shown = matches.slice(0, limit);
        ol.replaceChildren(...shown.map(entryNode));
        status.textContent = matches.length
          ? "顯示 " + shown.length + "／" + matches.length + " 筆文獻"
          : "找不到符合的文獻。可改用較短的題名或 arXiv、DOI 識別碼。";
        more.hidden = shown.length === matches.length;
      }

      input.addEventListener("input", () => {
        limit = pageSize;
        showEntries();
      });
      more.addEventListener("click", () => {
        const next = matches[limit];
        limit += pageSize;
        showEntries();
        next.node.querySelector("a").focus();
      });
      showEntries();
    }
  })();
