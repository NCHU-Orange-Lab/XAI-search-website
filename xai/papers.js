  /* ---------- 05 2024–2026 papers ---------- */
  (function () {
    var ALL = window.__LOOPS || [], LP = ALL.filter(function (x) { return x.grade !== "C"; }), PRE = window.__PRELIM || [];
    var RNAME = {}; LAYERS[2].groups[1].r.forEach(function (r) { RNAME[r.id] = r.n; });
    function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
    function rfam(s) {
      s = s.toLowerCase();
      var rules = [["model-as-judge", "model-as-judge"], ["sparse", "SAE / dictionary"], ["decomposition", "decomposition (LRP)"], ["training data attribution", "training data attribution"],
        ["logit lens", "logit lens"], ["uncertainty", "uncertainty statistics"], ["internal statistic", "internal statistics"], ["nonlinear", "nonlinear probe"], ["trained probe", "linear direction / probe"], ["causal", "causal localization"],
        ["gradient", "gradient / perturbation attr."], ["perturbation", "gradient / perturbation attr."], ["attention-score", "internal statistics"], ["activation statistic", "internal statistics"],
        ["activation×weight", "internal statistics"], ["linear", "linear direction / probe"], ["architecture", "architecture-built-in"]];
      for (var i = 0; i < rules.length; i++) if (s.indexOf(rules[i][0]) >= 0) return rules[i][1];
      return "other / uncertain";
    }
    function pfam(s) {
      // π1 priority rule (2026-11-22): whether > objective > which > how much > fixed amount
      var PRI = [["threshold gate", "conditional routing"], ["becomes objective"], ["selection / ranking"], ["continuous proportional", "closed-form solve", "iterative search / optimization"], ["fixed operator", "constant"]];
      s = s.toLowerCase();
      for (var g = 0; g < PRI.length; g++) {
        var best = null, pos = 1e9;
        PRI[g].forEach(function (x) { var p = s.indexOf(x); if (p >= 0 && p < pos) { pos = p; best = x; } });
        if (best) return best;
      }
      return "other";
    }
    function u6f(s) { s = s.toLowerCase(); if (s.indexOf("indirect") >= 0) return "indirect via data"; if (s.indexOf("rl / preference") >= 0 || s === "rl") return "RL / preference"; if (s.indexOf("direct differentiable") >= 0) return "direct differentiable"; if (s.indexOf("structural") >= 0) return "structural constraint"; return "none"; }
    function m3f(s) { s = s.toLowerCase(); if (s.indexOf("parameter") >= 0) return "model parameters"; if (s.indexOf("generation") >= 0) return "generation state"; if (s.indexOf("dataset") >= 0) return "training dataset"; if (s.indexOf("human") >= 0) return "human-in-the-loop"; if (s.indexOf("frozen") >= 0) return "frozen representations"; return "forward activations"; }
    function r2f(s) { s = s.toLowerCase(); if (s.indexOf("cross-model") >= 0) return "cross-model contrast"; if (s.indexOf("single") >= 0) return "single instance"; return "dataset-level"; }
    function v1f(s) { s = s.toLowerCase(); if (s.indexOf("causal") >= 0) return "causal validation"; if (s.indexOf("correl") >= 0 || s.indexOf("qualit") >= 0) return "correlational / qualitative"; if (s.indexOf("cites") >= 0) return "cites prior work"; return "none / not recorded"; }
    function locf(x) { var m = String(x.M2 || "").toLowerCase(); if (/^(decoding|output(?! head)|generation)/.test(m)) return "output / decoding"; if (/^input/.test(m)) return "input / context"; return "model internals / training"; }
    function tag(l) { return '<span class="tag t-' + (l === "L0" ? "open" : l === "L1" ? "l1" : "closed") + '">' + l + '</span>'; }

    document.getElementById("pp-n").textContent = ALL.length; var n2 = document.getElementById("pp-n2"); if (n2) n2.textContent = LP.length;
    ["pp-nstat", "pp-nstat2"].forEach(function (id) { var e = document.getElementById(id); if (e) e.textContent = LP.length; });
    ["pp-nc"].forEach(function (id) { var e = document.getElementById(id); if (e) e.textContent = ALL.length - LP.length; });
    document.getElementById("pp-pre").textContent = PRE.length;
    document.getElementById("pp-pre2").textContent = PRE.length;
    var routes = Array.from(new Set(ALL.map(function (x) { return x.route; }))).sort();
    var sel = document.getElementById("pf-route");
    routes.forEach(function (r) { var o = document.createElement("option"); o.value = r; o.textContent = r + " " + (RNAME[r] || ""); sel.appendChild(o); });

    var tb = document.querySelector("#pp-table tbody");
    tb.innerHTML = ALL.map(function (x, i) {
      var main = '<tr class="pprow" data-i="' + i + '" tabindex="0"><td><b>' + esc(x.name) + '</b>' + (x.framing && x.framing !== "method" ? ' <span class="tag t-l1">' + x.framing + '</span>' : '') + '<br><small class="muted">' + esc(x.title || '') + '</small></td><td data-l="Route"><a class="chip" href="#' + x.route + '">' + x.route + '</a></td><td data-l="π3 closure">' + tag(x.pi3) + (x.period ? ' <small class="muted">' + esc(x.period) + '</small>' : '') +
        '</td><td data-l="R1 readout">' + esc(x.R1) + '</td><td data-l="π1 mapping（π2）">' + esc(x.pi1) + ' <small class="muted">（' + esc(x.pi2) + '）</small></td><td data-l="U2 @ U1">' + esc(x.U2) + ' <small class="muted">@ ' + esc(x.U1) + '</small></td><td data-l="U6 pressure">' + esc(x.U6) +
        (x.obf ? ' <span class="tag ' + (x.obf === "yes" ? "t-closed" : "t-warn") + '">obf. check: ' + x.obf + '</span>' : '') + '</td><td data-l="Year">' + x.year + '</td><td data-l="Grade">' + x.grade + '</td></tr>';
      var det = '<tr class="ppdet" data-i="' + i + '" hidden><td colspan="9"><div class="ppd">' +
        '<div><b>Venue／link：</b>' + esc(x.venue) + '｜<a href="' + esc(x.link) + '">' + esc(x.link.replace("https://", "")) + '</a></div>' +
        '<div><b>M1 read：</b>' + esc(x.M1) + '｜<b>M2 write：</b>' + esc(x.M2) + '｜<b>M3 state：</b>' + esc(x.M3) + '</div>' +
        '<div><b>R4 interpretability grounding：</b>' + esc(x.R4 || "") + '｜<b>U7 intervention locus（衍生）：</b>' + locf(x) + (x.grade === "C" ? '｜<b>C 級：不計入統計</b>' : '') + '</div>' +
        '<div><b>F1 framing：</b>' + esc(x.framing || "method") + '｜<b>O1 obfuscation check：</b>' + (x.obf ? esc(x.obf) : "N/A") + '｜<b>N nesting：</b>' + esc(x.N || "") + '</div>' +
        '<div><b>R3 target specification：</b>' + esc(x.R3 || "") + '｜<b>U3 polarity：</b>' + esc(x.U3 || "") + '｜<b>U4 granularity：</b>' + esc(x.U4 || "") + '｜<b>U5 scope：</b>' + esc(x.U5 || "") + '｜<b>V2 target metric：</b>' + esc(x.V2 || "") + '</div>' +
        '<div><b>R2：</b>' + esc(x.R2) + '｜<b>G1 goal：</b>' + esc(x.G1) + '｜<b>V1：</b>' + esc(x.V1) + '｜<b>V3 side effects：</b>' + esc(x.V3) + '</div>' +
        '<div><b>E（實驗）：</b>' + esc(x.E) + '</div>' +
        '<div><b>P1 發現的問題：</b>' + esc(x.P1) + '</div><div><b>P2 解決的問題：</b>' + esc(x.P2) + '</div><div><b>P3 未解決／新問題：</b>' + esc(x.P3) + '</div>' +
        '</div></td></tr>';
      return main + det;
    }).join("");
    tb.addEventListener("click", function (e) {
      var tr = e.target.closest("tr.pprow"); if (!tr || e.target.closest("a")) return;
      var d = tb.querySelector('tr.ppdet[data-i="' + tr.getAttribute("data-i") + '"]'); d.hidden = !d.hidden;
    });
    tb.addEventListener("keydown", function (e) { if (e.key === "Enter" && e.target.classList.contains("pprow")) e.target.click(); });
    function filt() {
      var r = sel.value, c = document.getElementById("pf-cl").value, g = document.getElementById("pf-gr").value, fr = document.getElementById("pf-fr").value, r4 = document.getElementById("pf-r4").value, lc = document.getElementById("pf-loc").value, q = document.getElementById("pf-q").value.toLowerCase(), n = 0;
      ALL.forEach(function (x, i) {
        var hay = JSON.stringify(x).toLowerCase();
        var ok = (!r || x.route === r) && (!c || x.pi3 === c) && (!g || x.grade === g) && (!fr || (x.framing || "method") === fr) && (!r4 || x.R4 === r4) && (!lc || locf(x) === lc) && (!q || hay.indexOf(q) >= 0);
        tb.querySelector('tr.pprow[data-i="' + i + '"]').hidden = !ok;
        if (!ok) tb.querySelector('tr.ppdet[data-i="' + i + '"]').hidden = true; else n++;
      });
      document.getElementById("pf-count").textContent = n + " / " + ALL.length + " loops";
    }
    ["pf-route", "pf-cl", "pf-gr", "pf-fr", "pf-r4", "pf-loc"].forEach(function (id) { document.getElementById(id).addEventListener("change", filt); });
    document.getElementById("pf-q").addEventListener("input", filt);
    filt();

    function xtab(id, rows, cols, rf, cf) {
      var m = {}; rows.forEach(function (r) { m[r] = {}; cols.forEach(function (c) { m[r][c] = 0; }); });
      LP.forEach(function (x) { var r = rf(x), c = cf(x); if (m[r] && m[r][c] !== undefined) m[r][c]++; });
      var h = "<thead><tr><th></th>" + cols.map(function (c) { return "<th>" + c + "</th>"; }).join("") + "<th>n</th></tr></thead><tbody>";
      rows.forEach(function (r) {
        var tot = 0; var cells = cols.map(function (c) { tot += m[r][c]; return "<td" + (m[r][c] ? ' class="hit"' : "") + ">" + (m[r][c] || "·") + "</td>"; }).join("");
        if (tot) h += "<tr><th>" + r + "</th>" + cells + "<td>" + tot + "</td></tr>";
      });
      document.getElementById(id).innerHTML = h + "</tbody>";
    }
    var CL = ["L0", "L1", "L2"];
    xtab("x-route", routes, CL, function (x) { return x.route; }, function (x) { return x.pi3; });
    xtab("x-u6", CL, ["none", "indirect via data", "structural constraint", "direct differentiable", "RL / preference"], function (x) { return x.pi3; }, function (x) { return u6f(x.U6); });
    var RF = ["linear direction / probe", "SAE / dictionary", "gradient / perturbation attr.", "decomposition (LRP)", "causal localization", "logit lens", "model-as-judge", "uncertainty statistics", "internal statistics", "nonlinear probe", "training data attribution", "other / uncertain"];
    var PF = ["constant", "fixed operator", "threshold gate", "selection / ranking", "continuous proportional", "closed-form solve", "iterative search / optimization", "becomes objective"];
    xtab("x-rpi", RF, PF, function (x) { return rfam(x.R1); }, function (x) { return pfam(x.pi1); });
    xtab("x-m3", ["forward activations", "generation state", "model parameters", "training dataset", "human-in-the-loop", "frozen representations"], CL, function (x) { return m3f(x.M3); }, function (x) { return x.pi3; });
    xtab("x-r2", ["dataset-level", "cross-model contrast", "single instance"], CL, function (x) { return r2f(x.R2); }, function (x) { return x.pi3; });
    var R4S = ["explicit method", "contrastive direction", "heuristic statistic"], LOCS = ["model internals / training", "input / context", "output / decoding"];
    xtab("x-r4", R4S, CL, function (x) { return x.R4; }, function (x) { return x.pi3; });
    xtab("x-r4route", routes, R4S, function (x) { return x.route; }, function (x) { return x.R4; });
    xtab("x-loc", LOCS, CL, function (x) { return locf(x); }, function (x) { return x.pi3; });
    xtab("x-v1", RF, ["causal validation", "correlational / qualitative", "cites prior work", "none / not recorded"], function (x) { return rfam(x.R1); }, function (x) { return v1f(x.V1); });

    var risky = LP.filter(function (x) { var u = x.U6.toLowerCase(); return x.pi3 === "L2" && x.M3.indexOf("parameter") >= 0 && (u.indexOf("rl / preference") >= 0 || u.indexOf("direct differentiable") >= 0) && u.indexOf("indirect") < 0; });
    document.querySelector("#obf-table tbody").innerHTML = risky.map(function (x) {
      return "<tr><td>" + esc(x.name) + "</td><td>" + esc(x.R1) + "</td><td>" + esc(x.U6) + "</td><td>" + (x.obf === "yes" ? '<span class="tag t-closed">yes</span>' : '<span class="tag t-warn">no</span>') + "</td><td>" + esc(x.obf === "yes" ? x.P3 : "原文沒有檢驗模型是否操弄讀數") + "</td></tr>";
    }).join("");

    var c = { L0: 0, L1: 0, L2: 0 }; LP.forEach(function (x) { c[x.pi3]++; });
    var dsL0 = LP.filter(function (x) { return r2f(x.R2) !== "single instance"; });
    var dsL0n = dsL0.filter(function (x) { return x.pi3 === "L0"; }).length;
    var l2 = LP.filter(function (x) { return x.pi3 === "L2"; });
    var l2inf = l2.filter(function (x) { return x.U1.indexOf("inference") >= 0; }).length;
    var sae = LP.filter(function (x) { return rfam(x.R1) === "SAE / dictionary"; });
    var saeCausal = sae.filter(function (x) { return v1f(x.V1) === "causal validation"; }).length;
    var check = risky.filter(function (x) { return x.obf === "yes"; }).length;
    /* ---------- 04 matrix and 03 route cards from the verified loops ---------- */
    function sname(x) { var n = String(x.name).replace(/\s*\(#\d+[^)]*\)\s*$/, "").replace(/\s*—\s*boundary\s*$/, ""); var k = n.indexOf(": "); if (k > 0) n = n.slice(0, k); return n.length > 40 ? n.slice(0, 38) + "…" : n; }
    function isRisky(x) { var u = x.U6.toLowerCase(); return x.pi3 === "L2" && x.M3.indexOf("parameter") >= 0 && (u.indexOf("rl / preference") >= 0 || u.indexOf("direct differentiable") >= 0) && u.indexOf("indirect") < 0; }
    function pchip(x) {
      return '<a class="pchip" href="' + esc(x.link) + '" title="' + esc(x.name) + '">' + esc(sname(x)) + (x.pi3 === "L2" && x.period ? '<small>・' + esc(String(x.period).replace(/^\(/, "").split(" (")[0].split(";")[0].slice(0, 26)) + '</small>' : '') + (isRisky(x) ? ' <span class="tag t-warn">⚠</span>' : '') + '</a>';
    }
    function chipList(arr) {
      if (!arr.length) return '<span class="muted">—</span>';
      var ord = arr.slice().sort(function (a, b) { return (a.grade > b.grade ? 1 : a.grade < b.grade ? -1 : 0) || (b.year - a.year); });
      if (ord.length <= 14) return ord.map(pchip).join(" ");
      return ord.slice(0, 12).map(pchip).join(" ") + '<details class="more"><summary>再顯示 ' + (ord.length - 12) + ' 個</summary>' + ord.slice(12).map(pchip).join(" ") + '</details>';
    }
    var mxRoutes = routes.filter(function (r) { return /^C\d/.test(r); });
    document.getElementById("mx-n").textContent = LP.length;
    document.querySelector("#matrix tbody").innerHTML = mxRoutes.map(function (r) {
      var rs = LP.filter(function (x) { return x.route === r; });
      function cell(lv) { var a = rs.filter(function (x) { return x.pi3 === lv; }); return (a.length ? '<div class="mxn">' + a.length + ' 個</div>' : '') + chipList(a); }
      return '<tr><td><a class="chip" href="#' + r + '">' + r + '</a> ' + (RNAME[r] || "") + ' <small class="muted">（' + rs.length + '）</small></td><td>' + cell("L0") + '</td><td>' + cell("L1") + '</td><td>' + cell("L2") + '</td></tr>';
    }).join("");
    (function () {
      var share = mxRoutes.map(function (r) { var rs = LP.filter(function (x) { return x.route === r; }); var k = { L0: 0, L1: 0, L2: 0 }; rs.forEach(function (x) { k[x.pi3]++; }); return { r: r, n: rs.length, k: k }; });
      var mostlyL0 = share.filter(function (s) { return s.n && s.k.L0 / s.n >= 0.75; }).map(function (s) { return s.r + "（" + s.k.L0 + "/" + s.n + "）"; });
      var l2top = share.slice().sort(function (a, b) { return b.k.L2 - a.k.L2; }).slice(0, 3).map(function (s) { return s.r + " " + s.k.L2 + " 個"; });
      var rk = LP.filter(isRisky), rkR = {}; rk.forEach(function (x) { rkR[x.route] = (rkR[x.route] || 0) + 1; });
      var l2all = LP.filter(function (x) { return x.pi3 === "L2"; }), l2inf = l2all.filter(function (x) { return x.U1.indexOf("inference") >= 0; });
      var c8 = share.filter(function (s) { return s.r === "C8"; })[0];
      document.getElementById("matrix-notes").innerHTML = [
        "L0 為主（≥ 75%）的路線：" + mostlyL0.join("、") + "。這些路線的讀數多半只用來決定「改哪裡」（選元件、選資料、選方向），改完不再重讀。",
        "L2 最多的路線是 " + l2top.join("、") + "。L2 共 " + l2all.length + " 個，其中 " + l2inf.length + " 個在 inference（逐 token、chunk、reasoning step 或 retrieval round 重讀），不更新參數。",
        (c8 ? (c8.k.L0 === 0 ? "C8 沒有 L0（L1 " + c8.k.L1 + "、L2 " + c8.k.L2 + "）：監控訊號本來就是針對每個輸入或每個訓練步重新讀。"
          : "C8 以 L2 為主（L0 " + c8.k.L0 + "、L1 " + c8.k.L1 + "、L2 " + c8.k.L2 + "）：讀數在訓練期使用（多數進入 reward 或 loss，少數用來篩資料、修補環境或觸發重置），通常每個訓練步重讀。") : ""),
        "帶 ⚠ 的 " + rk.length + " 個分布在 " + Object.keys(rkR).sort().map(function (r) { return r + " " + rkR[r]; }).join("、") + "，其中 " + rk.filter(function (x) { return x.obf === "yes"; }).length + " 個做過 obfuscation 檢驗（明細見第 05 節）。"
      ].filter(Boolean).map(function (t) { return "<li>" + t + "</li>"; }).join("");
      mxRoutes.forEach(function (r) {
        var card = document.getElementById(r); if (!card) return;
        var rs = LP.filter(function (x) { return x.route === r; }), k = { L0: 0, L1: 0, L2: 0 }; rs.forEach(function (x) { k[x.pi3]++; });
        var ex = rs.slice().sort(function (a, b) { var o = { L2: 0, L1: 1, L0: 2 }; return (o[a.pi3] - o[b.pi3]) || (a.grade > b.grade ? 1 : a.grade < b.grade ? -1 : 0); }).filter(function (x, i, arr) { return arr.findIndex(function (y) { return sname(y).split(" (")[0] === sname(x).split(" (")[0]; }) === i; }).slice(0, 5);
        var p = document.createElement("p"); p.className = "loopline";
        p.innerHTML = '<b>π3（第 05 節核實 ' + rs.length + ' 個 loop）：</b>' + tag("L0") + ' ' + k.L0 + '　' + tag("L1") + ' ' + k.L1 + '　' + tag("L2") + ' ' + k.L2 + (rkR[r] ? '　<span class="tag t-warn">⚠</span> ' + rkR[r] : '') +
          '<br><b>2024–2026 例子：</b>' + ex.map(function (x) { return tag(x.pi3) + ' <a href="' + esc(x.link) + '" title="' + esc(x.name) + '">' + esc(sname(x)) + '</a>'; }).join("、");
        card.insertBefore(p, card.querySelector(".rel"));
      });
    })();

    /* ---------- extra cross-tabs ---------- */
    function u2f(s) {
      s = s.toLowerCase();
      var rules = [[/closed-form|weight edit/, "closed-form weight edit"], [/quantiz|kv compress/, "quantize / KV compress"], [/data/, "select / augment / delete data"],
        [/early exit|change selection|choose layer|select \d|conditional routing/, "change selection / early exit"], [/decoding/, "reweight decoding"],
        [/gradient|dpo|grpo|retrain|train all/, "gradient update (incl. masked)"], [/projection|orthogonal/, "projection removal"],
        [/add .*vector|add \/ subtract|subtract|shift/, "add / subtract vector"], [/augment/, "augment context / re-prompt"], [/delete|prune/, "delete / prune"],
        [/overwrite|clamp|replace|bypass/, "overwrite / clamp"], [/mask|reweight|dampen|scale|zero/, "mask / reweight"],
        [/affine|adapter|flow on|low-rank update/, "affine map / adapter / flow"]];  // round 19 (2026-11-22): learned or closed-form map on the representation, added trainable module
      for (var i = 0; i < rules.length; i++) if (rules[i][0].test(s)) return rules[i][1];
      return "other";
    }
    var U2F = ["add / subtract vector", "projection removal", "overwrite / clamp", "mask / reweight", "delete / prune", "closed-form weight edit", "gradient update (incl. masked)", "select / augment / delete data", "augment context / re-prompt", "change selection / early exit", "reweight decoding", "quantize / KV compress", "affine map / adapter / flow", "other"];
    xtab("x-pu2", PF, U2F, function (x) { return pfam(x.pi1); }, function (x) { return u2f(x.U2); });
    var YRS = Array.from(new Set(LP.map(function (x) { return String(x.year); }))).sort();
    xtab("x-year", YRS, CL, function (x) { return String(x.year); }, function (x) { return x.pi3; });
    function g1f(s) { s = String(s).toLowerCase(); var k = ["general capability", "safety", "factual knowledge", "controllability", "efficiency", "shortcut / ood", "fairness", "privacy / unlearning"]; for (var i = 0; i < k.length; i++) if (s.indexOf(k[i]) === 0) return k[i]; return "other"; }
    xtab("x-g1", ["general capability", "safety", "factual knowledge", "controllability", "efficiency", "shortcut / ood", "fairness", "privacy / unlearning", "other"], CL, function (x) { return g1f(x.G1); }, function (x) { return x.pi3; });
    (function () {
      var m = {};
      LP.forEach(function (x) { var k = rfam(x.R1) + "|" + pfam(x.pi1) + "|" + u2f(x.U2); (m[k] = m[k] || []).push(x); });
      var top = Object.keys(m).sort(function (a, b) { return m[b].length - m[a].length; }).slice(0, 8);
      document.getElementById("pp-pipes").innerHTML = top.map(function (k) {
        var a = k.split("|"), xs = m[k], c = { L0: 0, L1: 0, L2: 0 }; xs.forEach(function (x) { c[x.pi3]++; });
        return "<li><b>" + esc(a[0]) + "</b> → <b>" + esc(a[1]) + "</b> → <b>" + esc(a[2]) + "</b>：" + xs.length + " 個（" + ["L0", "L1", "L2"].filter(function (l) { return c[l]; }).map(function (l) { return l + " " + c[l]; }).join("、") + "）。例：" +
          xs.slice(0, 3).map(function (x) { return '<a href="' + esc(x.link) + '" title="' + esc(x.name) + '">' + esc(sname(x)) + "</a>"; }).join("、") + "</li>";
      }).join("");
      var covered = top.reduce(function (s, k) { return s + m[k].length; }, 0);
      document.getElementById("pp-pipes-n").textContent = Object.keys(m).length + " 種組合中，前 8 種涵蓋 " + covered + " / " + LP.length + " 個 loop。";
    })();

    document.getElementById("pp-findings").innerHTML = [
      "計入統計的 " + LP.length + " 個 loop（A、B 級；C 級 " + (ALL.length - LP.length) + " 個只列在表中、不計入任何統計）中，L0 有 " + c.L0 + " 個、L1 有 " + c.L1 + " 個、L2 有 " + c.L2 + " 個。「回饋給模型」多數是讀一次就決定，不會在介入後重讀。",
      "用 dataset-level 或 cross-model 讀數的 " + dsL0.length + " 個 loop 中，有 " + dsL0n + " 個是 L0；L1／L2 幾乎都用 single-instance 讀數。",
      "L2 共 " + l2.length + " 個，其中 " + l2inf + " 個在 inference（逐 layer、token、chunk、retrieval round 重讀，沒有更新參數的 optimizer，不會被學會規避）；" + (function () {
        // round 21: breakdown of the non-inference L2 loops computed from U1
        var rest = l2.filter(function (x) { return x.U1.indexOf("inference") < 0; }), k = function (p) { return rest.filter(function (x) { return x.U1.indexOf(p) === 0; }).length; };
        return "其餘 " + rest.length + " 個中，training " + k("training") + " 個（讀數在訓練中重讀），post-hoc one-shot " + k("post-hoc") + " 個（sequential editing 逐輪編輯、逐輪剪枝等，每輪在已修改的模型上重讀），pre-training-data " + k("pre-training-data") + " 個（依讀數篩選或重加權資料後重新訓練）。";
      })() + "在資料集上學一次 mask 再固定的 loop（DuoAttention、Llama See Llama Do）依約定算 L0。",
      "training-time L2 且讀數進入 RL／可微 objective 的 loop 共 " + risky.length + " 個，只有 " + check + " 個做過 obfuscation 檢驗。Obfuscation Atlas、Baker et al.、Cundy & Gleave 都觀察到某種規避（obfuscated policy、obfuscated activations 或 monitor recall 下降）；ProFIL 把 probe 放在 frozen base model 上讀 policy 的文字，訓練前、中、後 probe AUROC 都是 1.000，沒有觀察到 gaming，但只測了 LiveCodeBench 一個 domain。BLOCK-EM 在多個 epoch 的長時間 fine-tuning 下觀察到 feature rerouting（改用同層其他 latent 或上游層），被擋住的 misalignment 會重新出現；MI-CoT（arXiv 2602.18297）發現只加 CoT monitor reward 會加重 obfuscation，加上 trace 與 output 的 mutual-information reward 後，MBPP 的 hacking rate 由 71.99% 降到 11.94%，但部分 Reasoning Gym run 仍學到 CoT suppression 或 steganography。EGL 評測（EXPLAINS 2026）則發現 attribution 約束主要提高 explanation 的 plausibility，模型依賴 shortcut 的程度幾乎沒變，也就是被最佳化的是解釋本身而不是行為；Explanation Regularisation through the Lens of Attributions（COLING 2025）也發現只用 top-layer attention 引導時，被引導的 attribution 變得 plausible、沒被引導的 attribution 幾乎不變。" +
        // round 20: list generated from the data (obf = yes among the risky loops), so new checks need no manual edit here
        "做過檢驗的 " + check + " 個 loop（由資料自動列出）：" + risky.filter(function (x) { return x.obf === "yes"; }).map(function (x) { return '<a href="' + esc(x.link) + '">' + esc(sname(x)) + '</a>'; }).join("、") + "。",
      "SAE 讀出的 " + sae.length + " 個 loop 中，只有 " + saeCausal + " 個有 causal validation；AxBench（ICML 2025）的 steering 評比中，SAE 平均分 0.315，遠低於 prompting 的 0.905。",
      "F1 framing：method " + LP.filter(function (x) { return (x.framing || "method") === "method"; }).length + " 個，analysis " + LP.filter(function (x) { return x.framing === "analysis"; }).length + " 個（分析為主、附帶改進實驗），evaluation " + LP.filter(function (x) { return x.framing === "evaluation"; }).length + " 個（比較或評測型）。上面的數字都包含這三類；用 Framing 篩選可以只看 method。",
      (function () { var k = {}; LP.forEach(function (x) { k[x.R4] = (k[x.R4] || 0) + 1; }); var c7 = LP.filter(function (x) { return x.route === "C7"; }), k7 = {}; c7.forEach(function (x) { k7[x.R4] = (k7[x.R4] || 0) + 1; }); return "R4 interpretability grounding：explicit method " + (k["explicit method"] || 0) + " 個、contrastive direction " + (k["contrastive direction"] || 0) + " 個、heuristic statistic " + (k["heuristic statistic"] || 0) + " 個。contrastive direction 指只用正負樣本激活的平均差、PCA 或 SVD 得到方向、又沒有 trained probe 或 causal validation 的讀數；它們集中在 C7（" + (k7["contrastive direction"] || 0) + " / " + c7.length + "），要只看明確可解釋性方法時，用上方 R4 篩選。"; })(),
      (function () { var k = {}; LP.forEach(function (x) { var l = locf(x); k[l] = (k[l] || 0) + 1; }); return "U7 intervention locus：改模型內部或訓練 " + (k["model internals / training"] || 0) + " 個，只改輸入端 " + (k["input / context"] || 0) + " 個，只改輸出端或解碼 " + (k["output / decoding"] || 0) + " 個。後兩類沒有改變模型本身的計算，但讀數決定了這次產生什麼，依第 01 節的定義仍收錄。"; })(),
      "attribution 類讀數（gradient、LRP、causal localization、TDA）多半配 selection / ranking：讀數用來挑元件、權重、資料或 token，再交給 mask、刪除或改選擇。"
    ].map(function (t) { return "<li>" + t + "</li>"; }).join("");

    var byR = {}; PRE.forEach(function (p) { (byR[p.route] = byR[p.route] || []).push(p); });
    // round 20: entries from the arXiv-API screen carry an arXiv id in n and a screening note instead of a π3 guess
    if (PRE.length) document.getElementById("pp-prelim").innerHTML = '<p class="muted">這些候選來自第二十輪的 arXiv API 檢索，只由模型依題名與摘要初篩（likely／maybe 與一句理由，路線是初篩時的猜測），沒有讀原文、沒有核實，可能包含不合格的論文；不計入任何統計。likely 的候選已全部讀過原文，所以這裡主要是 maybe 的候選。</p>' + Object.keys(byR).sort().map(function (r) {
      return "<div><b>" + r + " " + (RNAME[r] || "") + "（" + byR[r].length + "）</b><ul style=\"margin:4px 0 0;padding-left:1.2em\">" + byR[r].map(function (p) {
        return '<li>' + (/^\d+$/.test(String(p.n)) ? '#' + p.n + ' ' : '') + '<a href="' + esc(p.link) + '">' + esc(p.title) + '</a> <small class="muted">' + esc(p.venue) + (p.note ? '｜初篩 ' + esc(p.note) : '｜初判 ' + esc(p.pi3)) + '</small></li>';
      }).join("") + "</ul></div>";
    }).join("");
    // round 20: papers read in full and excluded, grouped by exclusion category (data: xai/data/r20_excluded.json)
    var EXC = window.__R20EXC || [], exEl = document.getElementById("pp-r20exc");
    if (exEl && EXC.length) {
      var CATN = { "readout not interpretability": "readout 不是 interpretability 訊號", "pure diagnosis": "pure diagnosis（介入只為驗證因果，沒有改進實驗）", "C4 heuristic importance": "C4 嚴格規則（heuristic 重要度分數，沒有功能驗證）",
        "detection only": "只偵測、不改變產生的內容", "no improvement experiment": "沒有以改進模型為目標的實驗", "learned intervention, no interpretability readout": "學出的介入、沒有 interpretability 讀數",
        "attack / safety removal": "攻擊或移除安全", "other": "其他" };
      var byC = {}; EXC.forEach(function (e) { (byC[e.category || "other"] = byC[e.category || "other"] || []).push(e); });
      exEl.innerHTML = Object.keys(byC).sort(function (a, b) { return byC[b].length - byC[a].length; }).map(function (c) {
        return '<details><summary>' + esc(CATN[c] || c) + '（' + byC[c].length + ' 篇）</summary><ul style="margin:4px 0 0;padding-left:1.2em">' + byC[c].map(function (e) {
          return '<li><a href="https://arxiv.org/abs/' + esc(e.id) + '">' + esc(e.title || e.id) + '</a> <small class="muted">arXiv ' + esc(e.id) + '｜' + esc(e.reason) + '</small></li>';
        }).join("") + '</ul></details>';
      }).join("");
    }
  })();

  (function () {
    var LP = window.__LOOPS || [], ol = document.getElementById("biblio"), seen = {};
    Array.prototype.forEach.call(ol.querySelectorAll("a"), function (a) { seen[a.getAttribute("href").replace(/^http:/, "https:").replace(/v\d+$/, "")] = 1; });
    var add = [];
    LP.concat([{ link: "https://arxiv.org/abs/2412.09565", title: "Obfuscated Activations Bypass LLM Latent-Space Defenses", venue: "ICLR 2026" },
               { link: "https://arxiv.org/abs/2506.14261", title: "RL-Obfuscation: Can Language Models Learn to Evade Latent-Space Monitors?", venue: "NeurIPS 2025 Mechanistic Interpretability Workshop" }])
      .forEach(function (x) { var k = x.link.replace(/^http:/, "https:"); if (seen[k]) return; seen[k] = 1; add.push(x); });
    add.sort(function (a, b) { return (a.title || a.name).localeCompare(b.title || b.name, "en"); });
    add.forEach(function (x) { var li = document.createElement("li"); li.innerHTML = '<a href="' + x.link + '">' + (x.title || x.name).replace(/[<>&]/g, "") + ". " + x.venue.replace(/[<>&]/g, "") + '</a> <span class="muted">' + x.link.replace("https://", "") + '（第 05 節）</span>'; ol.appendChild(li); });
    document.getElementById("bibcount").textContent = ol.children.length;
  })();
