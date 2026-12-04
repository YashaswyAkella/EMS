/* EMS · Make a dataset from a paper · the page: the three ways in, the editable grids and the sample settings.
   The results view is in make-view.js. */
(function () {
  "use strict";
  const M = window.EMSMake;
  const UI = (window.EMSMakeUI = window.EMSMakeUI || {});
  const $ = (s, r = document) => r.querySelector(s);
  const has = M.has;
  const STORE = "ems-make-blueprint-v1";
  // pdf.js ships with the site (assets/vendor); its folder is found from this script's own address.
  const SELF = (document.currentScript || document.querySelector('script[src*="make-ui.js"]') || {}).src || location.href;
  const PDFJS = new URL("vendor/pdfjs-4.10.38/", SELF).href;
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const show = (v) => (has(v) ? String(+v.toPrecision(10)) : "");
  const readNum = (s) => { const v = M.parseNum(String(s).trim()); return v === null ? NaN : v; };
  const SHORT = { auto: "Auto", normal: "Normal", lognormal: "Skewed (lognormal)", zeros: "Many zeros", bounded: "Min–max (beta)",
    binary: "0/1", count: "Count", likert: "Rating scale" };

  let state = M.normalizeBlueprint({ variables: [] });
  UI.state = () => state;

  /* ---------- tabs ---------- */
  function openTab(name) {
    document.querySelectorAll(".mk-tabs [role=tab]").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.tab === name)));
    document.querySelectorAll(".mk-panel").forEach((p) => { p.hidden = p.dataset.panel !== name; });
  }

  /* ---------- the variables grid ---------- */
  function renderVars() {
    const t = $("#mk-vars"), v = state.variables;
    const head = "<thead><tr><th>#</th><th>Name in the file</th><th>Label</th><th>Shape</th><th>Mean</th><th>SD</th>" +
      "<th>Min</th><th>Max</th><th>N</th><th>Extra</th><th class=\"mk-fixed-col\">Fixed</th><th></th></tr></thead>";
    const rows = v.map((x, i) => {
      const opts = Object.keys(M.TYPES).map((k) => `<option value="${k}"${x.type === k ? " selected" : ""}>${SHORT[k]}</option>`).join("");
      const auto = x.type === "auto" ? `<span class="mk-auto">${SHORT[M.inferType(x)]}</span>` : "";
      const num = (f, w) => `<td><input data-f="${f}" inputmode="decimal" size="${w || 7}" value="${esc(show(x[f]))}"></td>`;
      return `<tr data-i="${i}"><td class="mk-idx">${i + 1}</td>` +
        `<td><input data-f="name" size="14" value="${esc(x.name)}" spellcheck="false"></td>` +
        `<td><input data-f="label" size="22" value="${esc(x.label)}"></td>` +
        `<td><select data-f="type">${opts}</select>${auto}</td>` +
        num("mean", 9) + num("sd", 9) + num("min", 8) + num("max", 9) + num("n", 6) + num("param", 4) +
        `<td class="mk-fixed-col"><input type="checkbox" data-f="fixed"${x.fixed ? " checked" : ""} aria-label="fixed within unit"></td>` +
        `<td><button type="button" class="mk-x" data-act="del" title="Remove this variable" aria-label="Remove">×</button></td></tr>`;
    }).join("");
    t.innerHTML = head + "<tbody>" + (rows || '<tr><td colspan="12" class="mk-empty">No variables yet: use step 1, or add one.</td></tr>') + "</tbody>";
    t.classList.toggle("no-fixed", state.design.layout !== "panel");
  }

  function renderCorr() {
    const t = $("#mk-corr"), v = state.variables, R = state.correlations, p = v.length;
    if (p < 2) { t.innerHTML = '<tbody><tr><td class="mk-empty">Correlations appear here once there are two variables.</td></tr></tbody>'; return; }
    let h = "<thead><tr><th></th>" + v.map((_, j) => `<th>${j + 1}</th>`).join("") + "</tr></thead><tbody>";
    for (let i = 0; i < p; i++) {
      h += `<tr><th class="mk-rowlab" title="${esc(v[i].label)}">${i + 1}. ${esc(v[i].name)}</th>`;
      for (let j = 0; j < p; j++) {
        if (j < i) h += `<td><input data-i="${i}" data-j="${j}" inputmode="decimal" size="4" value="${esc(show(R[i][j]))}"></td>`;
        else if (j === i) h += '<td class="mk-diag">1</td>';
        else h += "<td></td>";
      }
      h += "</tr>";
    }
    t.innerHTML = h + "</tbody>";
  }

  function renderResults() {
    const t = $("#mk-results"), names = state.variables.map((v) => v.name);
    const rows = state.results.map((r, i) => {
      const outs = names.map((n) => `<option${n === r.outcome ? " selected" : ""}>${esc(n)}</option>`).join("");
      const missing = r.outcome && !names.includes(r.outcome) ? `<option selected>${esc(r.outcome)}</option>` : "";
      const sign = ["+", "-", "0"].map((s) => `<option value="${s}"${r.sign === s ? " selected" : ""}>${s === "+" ? "positive (+)" : s === "-" ? "negative (−)" : "no effect (0)"}</option>`).join("");
      return `<tr data-r="${i}"><td><select data-f="outcome">${missing}${outs}</select></td>` +
        `<td><input data-f="predictor" size="26" list="mk-names" value="${esc(r.predictor)}" spellcheck="false"></td>` +
        `<td><select data-f="sign">${sign}</select></td><td><input data-f="note" size="24" value="${esc(r.note)}"></td>` +
        `<td><button type="button" class="mk-x" data-act="del" aria-label="Remove">×</button></td></tr>`;
    }).join("");
    t.innerHTML = "<thead><tr><th>Outcome</th><th>Predictor</th><th>Sign in the paper</th><th>Where</th><th></th></tr></thead><tbody>" +
      (rows || '<tr><td colspan="5" class="mk-empty">No results listed.</td></tr>') + "</tbody>" +
      `<datalist id="mk-names">${names.map((n) => `<option value="${esc(n)}">`).join("")}</datalist>`;
  }

  function renderDesign() {
    const d = state.design, s = state.settings;
    $("#mk-layout").value = d.layout;
    $("#mk-n").value = has(d.n) ? d.n : "";
    $("#mk-units").value = has(d.units) ? d.units : "";
    $("#mk-periods").value = has(d.periods) ? d.periods : "";
    $("#mk-first").value = has(d.first_period) ? d.first_period : "";
    $("#mk-unit-label").value = d.unit_label && d.unit_label !== "unit" ? d.unit_label : "firm";
    $("#mk-time-label").value = d.time_label && d.time_label !== "period" ? d.time_label : "year";
    $("#mk-icc").value = has(d.icc) ? d.icc : 0.6;
    $("#mk-persist").value = has(d.persistence) ? d.persistence : 0.5;
    $("#mk-seed").value = s.seed ?? 2027;
    $("#mk-exact").checked = s.exact !== false;
    $("#mk-missing").checked = s.missing !== false;
    $("#mk-controls").value = s.controls === "all" ? "all" : "listed";
    $("#mk-citation").value = state.paper.citation || "";
    $("#mk-table").value = state.paper.table || "";
    const panel = d.layout === "panel";
    $("#mk-panel-fields").hidden = !panel;
    $("#mk-panel-note").hidden = !panel;
  }

  function renderAll() { renderDesign(); renderVars(); renderCorr(); renderResults(); }
  UI.renderAll = renderAll;

  let saveTimer = null;
  function save() {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => { try { localStorage.setItem(STORE, M.blueprintJSON(state)); } catch (e) { /* private mode */ } }, 300);
  }

  /* ---------- reading the page back into the blueprint ---------- */
  function readDesign() {
    const d = state.design, s = state.settings;
    d.layout = $("#mk-layout").value;
    d.n = readNum($("#mk-n").value);
    d.units = readNum($("#mk-units").value);
    d.periods = readNum($("#mk-periods").value);
    d.first_period = readNum($("#mk-first").value);
    d.unit_label = M.snake($("#mk-unit-label").value || "unit");
    d.time_label = M.snake($("#mk-time-label").value || "period");
    d.icc = readNum($("#mk-icc").value);
    d.persistence = readNum($("#mk-persist").value);
    s.seed = $("#mk-seed").value.trim() || "2027";
    s.exact = $("#mk-exact").checked;
    s.missing = $("#mk-missing").checked;
    s.controls = $("#mk-controls").value;
    state.paper.citation = $("#mk-citation").value.trim();
    state.paper.table = $("#mk-table").value.trim();
  }

  function loadBlueprint(bp, source) {
    state = bp;
    renderAll();
    save();
    const p = bp.variables.length;
    let k = 0;
    for (let i = 0; i < p; i++) for (let j = 0; j < i; j++) if (has(bp.correlations[i][j])) k++;
    return `${p} variable${p === 1 ? "" : "s"}, ${k} of ${(p * (p - 1)) / 2} correlations and ${bp.results.length} result${bp.results.length === 1 ? "" : "s"} from ${source}.`;
  }
  UI.loadBlueprint = loadBlueprint;

  function removeVar(i) {
    state.variables.splice(i, 1);
    state.correlations.splice(i, 1);
    state.correlations.forEach((r) => r.splice(i, 1));
  }

  /* ---------- 1a. a pasted table ---------- */
  let cands = [];
  function parsePaste() {
    const out = $("#mk-parse-out");
    cands = M.parseTable($("#mk-paste").value);
    if (!cands.length) {
      out.innerHTML = '<p class="mk-warn">No rows of numbers were found. Each row needs a label followed by its numbers.</p>';
      return;
    }
    const pick = cands.length > 1
      ? `<p>The text holds ${cands.length} tables. Use: <select id="mk-cand">${cands.map((c, i) =>
        `<option value="${i}">${esc(c.name || "Table " + (i + 1))} (${c.vars.length} variables)</option>`).join("")}</select></p>` : "";
    out.innerHTML = pick + '<div id="mk-cand-view"></div>';
    if (cands.length > 1) $("#mk-cand").onchange = () => showCandidate(+$("#mk-cand").value);
    showCandidate(0);
  }

  const ROLE_NAMES = { mean: "Mean", sd: "SD", min: "Min", max: "Max", n: "N", median: "Median (not used)", se: "SE (not used)", other: "Not used" };
  function showCandidate(ci) {
    const c = cands[ci], view = $("#mk-cand-view");
    const roleSel = c.roles.map((r, j) => `<label class="mk-inline">column ${j + 1} <select data-role="${j}">${
      Object.keys(ROLE_NAMES).map((k) => `<option value="${k}"${k === r ? " selected" : ""}>${ROLE_NAMES[k]}</option>`).join("")}</select></label>`).join(" ");
    const preview = c.vars.slice(0, 4).map((v) => `${esc(v.label)}: ${v.desc.map((x) => (has(x) ? x : "–")).join(", ")}`).join("<br>");
    view.innerHTML = `<div class="mk-card"><p><strong>${c.vars.length} variables</strong> and <strong>${c.nCorr}</strong> correlations ` +
      `(${{ "lower+diag": "lower triangle", lower: "lower triangle without the diagonal", "upper+diag": "upper triangle", upper: "upper triangle without the diagonal", full: "full matrix", none: "no correlations" }[c.shape] || c.shape}).</p>` +
      (c.roles.length ? `<p>What the descriptive columns hold: ${roleSel}</p>` : "<p>No descriptive columns were found: add means and SDs in step 2.</p>") +
      `<p class="note">${preview}${c.vars.length > 4 ? "<br>…" : ""}</p>` +
      c.notes.map((n) => `<p class="mk-warn">${esc(n)}</p>`).join("") +
      '<p><button type="button" class="btn" id="mk-use-cand">Use these numbers</button></p></div>';
    $("#mk-use-cand").onclick = () => {
      const roles = c.roles.map((_, j) => view.querySelector(`[data-role="${j}"]`).value);
      useCandidate(c, roles);
    };
  }

  function useCandidate(c, roles) {
    readDesign();
    const parts = M.candidateToParts(c, roles), merge = $("#mk-merge").checked && state.variables.length;
    const old = merge ? state.variables : [], p0 = old.length, p = p0 + parts.vars.length;
    const names = M.uniqueNames(old.map((v) => v.name).concat(parts.vars.map((v) => v.label))).slice(p0);
    const added = parts.vars.map((v, i) => ({ name: names[i], label: v.label, type: "auto", mean: v.mean ?? NaN, sd: v.sd ?? NaN,
      min: v.min ?? NaN, max: v.max ?? NaN, n: v.n ?? NaN, param: NaN, fixed: false, decimals: NaN, source: state.paper.table || "" }));
    const R = M.identity(p).map((r) => r.map((x) => (x === 1 ? 1 : NaN)));
    for (let i = 0; i < p0; i++) for (let j = 0; j < p0; j++) if (i !== j) R[i][j] = state.correlations[i][j];
    parts.R.forEach((row, i) => row.forEach((x, j) => { if (i !== j) R[p0 + i][p0 + j] = x; }));
    state.variables = old.concat(added);
    state.correlations = R;
    const ns = added.map((v) => v.n).filter(has);
    let msg = `Read ${added.length} variables${merge ? `, added to the ${p0} already there` : ""}.`;
    if (ns.length) { state.design.n = Math.max(...ns); msg += ` N set to ${state.design.n.toLocaleString("en-US")}, the largest N in the table.`; }
    else if (!merge) msg += " The table gives no N: enter the sample size in step 3.";
    if (!merge && state.results.length) {
      // Results listed for the previous variables no longer apply.
      const known = new Set(names), before = state.results.length, gone = before - state.results.filter((r) => known.has(r.outcome)).length;
      state.results = state.results.filter((r) => known.has(r.outcome));
      if (gone) msg += ` The ${gone} result${gone === 1 ? "" : "s"} listed for the previous variables ${gone === 1 ? "was" : "were"} removed.`;
    }
    renderAll(); save();
    $("#mk-parse-out").innerHTML = `<p class="mk-ok">${msg} Now check them in step 2.</p>`;
    $("#step-check").scrollIntoView({ behavior: "smooth", block: "start" });
  }

  /* ---------- 1b. the PDF, read locally with pdf.js ---------- */
  async function loadPdfJs() {
    if (UI.pdfjs) return UI.pdfjs;
    const lib = await import(PDFJS + "pdf.min.mjs");
    lib.GlobalWorkerOptions.workerSrc = PDFJS + "pdf.worker.min.mjs";
    UI.pdfjs = lib;
    return lib;
  }

  async function readPdf(data, onPage) {
    const lib = await loadPdfJs();
    const doc = await lib.getDocument({ data, isEvalSupported: false }).promise;
    const pages = [];
    for (let i = 1; i <= doc.numPages; i++) {
      if (onPage) onPage(i, doc.numPages);
      const page = await doc.getPage(i);
      const tc = await page.getTextContent();
      const sized = M.pdfLineObjects(tc.items), lines = sized.map((L) => L.s);
      pages.push(i <= 3 ? { num: i, lines, sized } : { num: i, lines }); // type sizes of the first pages: M.findListedPaper
    }
    await doc.destroy();
    return pages;
  }
  UI.readPdf = readPdf;

  /* A paper on the reading list: the raw data made for it are in this site's papers/ folder. */
  const SITE = new URL("../", SELF).href;
  function listedPapers() {
    if (!UI.paperIndex) {
      try { UI.paperIndex = JSON.parse($("#mk-paper-index").textContent); } catch (e) { UI.paperIndex = []; }
    }
    return UI.paperIndex;
  }

  function listedCard(hit) {
    const p = hit.paper, base = SITE + p.dir, n = p.files.length;
    const signs = [hit.title && `its title on page ${hit.title}`, hit.doi && `its DOI on page ${hit.doi}`].filter(Boolean);
    return '<div class="mk-card mk-listed">' +
      `<p><strong>${hit.sure ? "This paper is on the reading list." : "This PDF names a paper on the reading list."}</strong> ` +
      `${esc(p.cite)}: <em>${esc(p.short)}</em>. ${hit.sure ? "Its" : "If the PDF is that paper, its"} synthetic raw data are already made: ` +
      `${n} file${n === 1 ? "" : "s"}, with a data dictionary and exercises.</p>` +
      `<p class="mk-downloads"><a class="btn mk-small" href="${esc(base)}index.html#raw-data-preview" target="_blank" rel="noopener">Open the paper's page</a> ` +
      `<button type="button" class="btn ghost mk-small" id="mk-listed-zip">Download the data (ZIP, ${(p.bytes / 1048576).toFixed(1)} MB)</button> ` +
      '<span class="note" id="mk-listed-status" aria-live="polite"></span></p>' +
      '<div class="table-scroll"><table class="mk-files"><thead><tr><th>Raw file</th><th>Mimics</th><th>One row is</th><th>Rows × columns</th></tr></thead><tbody>' +
      p.files.map(([file, mimics, unit, rows, cols]) => `<tr><td><a href="${esc(base)}data/${esc(file)}" download><code>${esc(file)}</code></a></td>` +
        `<td>${esc(mimics)}</td><td>${esc(unit)}</td><td class="num">${esc(rows)} × ${esc(cols)}</td></tr>`).join("") +
      "</tbody></table></div>" +
      `<p class="note">${hit.sure ? `Recognised by ${signs.join(" and ")}.` : `Its title is on page ${hit.named}, but not set as this PDF's own title, so this may be another text that cites it.`} ` +
      "The reading list is part of this page: nothing about your PDF was sent anywhere. " +
      "To build a dataset of your own from the PDF's tables, carry on below.</p></div>";
  }

  // Fetches the paper's files from this site and hands them over as one ZIP, laid out like the paper's folder.
  async function downloadListed(p) {
    const btn = $("#mk-listed-zip"), status = $("#mk-listed-status"), base = SITE + p.dir;
    const paths = p.docs.concat(p.files.map((f) => "data/" + f[0])), files = [];
    btn.disabled = true;
    try {
      for (let i = 0; i < paths.length; i++) {
        status.textContent = `Fetching file ${i + 1} of ${paths.length}…`;
        const r = await fetch(base + paths[i]);
        if (!r.ok) throw new Error(`${paths[i]}: HTTP ${r.status}`);
        files.push({ name: `${p.id}/${paths[i]}`, content: new Uint8Array(await r.arrayBuffer()) });
      }
      if (UI.listedUrl) URL.revokeObjectURL(UI.listedUrl);
      UI.listedUrl = URL.createObjectURL(M.zipFiles(files));
      status.innerHTML = `<a href="${UI.listedUrl}" download="${esc(p.id)}.zip">${esc(p.id)}.zip</a> is ready (${paths.length} files). If the download did not start, click the name.`;
      status.querySelector("a").click();
    } catch (e) {
      status.innerHTML = `The files could not be fetched (${esc(e.message || e)}). Download them from <a href="${esc(base)}index.html#raw-data-preview" target="_blank" rel="noopener">the paper's page</a>.`;
    }
    btn.disabled = false;
  }

  function showPdf(pages, name) {
    const out = $("#mk-pdf-out"), tables = M.findTables(pages), sizes = M.findSampleSizes(pages);
    const hit = M.findListedPaper(pages, listedPapers());
    UI.pdfPages = pages;
    const good = tables.filter((t) => t.relevant), rest = tables.filter((t) => !t.relevant);
    const item = (t, i) => `<li><button type="button" class="btn ghost mk-small" data-t="${i}">Use this table</button> ` +
      `<strong>p. ${t.page}</strong> ${esc(t.caption)} <span class="note">(${t.rows} rows of numbers${t.where !== "below its caption" ? ", " + t.where : ""})</span></li>`;
    const all = good.concat(rest);
    out.innerHTML = `<p class="mk-ok">Read ${esc(name)}: ${pages.length} pages, ${tables.length} table captions.</p>` +
      (hit ? listedCard(hit) : "") +
      (good.length ? "<p>Tables that look like descriptives or correlations:</p>" : '<p class="mk-warn">No caption mentions descriptives or correlations. Try the tables below, or copy the table from the text.</p>') +
      `<ul class="mk-tablelist">${good.map((t, i) => item(t, i)).join("")}</ul>` +
      (rest.length ? `<details><summary>Other tables (${rest.length})</summary><ul class="mk-tablelist">${rest.map((t, i) => item(t, good.length + i)).join("")}</ul></details>` : "") +
      (sizes.length ? `<p>Sample sizes in the text (click one to use it as N): </p><p class="mk-chips">${sizes.map((s) =>
        `<button type="button" class="chip" data-n="${s.n}">${s.n.toLocaleString("en-US")} ${esc(s.what === "N =" ? "(N =)" : s.what)} · p. ${s.page}</button>`).join("")}</p>` : "") +
      `<details><summary>Text of every page</summary><pre class="mk-pdftext">${esc(pages.map((pg) => `--- page ${pg.num} ---\n` + pg.lines.join("\n")).join("\n"))}</pre></details>`;
    out.querySelectorAll("[data-t]").forEach((b) => { b.onclick = () => {
      $("#mk-paste").value = all[+b.dataset.t].text;
      openTab("paste");
      parsePaste();
      $("#mk-paste").scrollIntoView({ behavior: "smooth", block: "start" });
    }; });
    out.querySelectorAll("[data-n]").forEach((b) => { b.onclick = () => { state.design.n = +b.dataset.n; renderDesign(); save(); b.classList.add("on"); }; });
    if (hit) $("#mk-listed-zip").onclick = () => downloadListed(hit.paper);
  }
  UI.showPdf = showPdf;

  // The reader itself did not start: a different problem from a PDF that cannot be read.
  function pdfStartMessage(e, protocol = location.protocol) {
    return (protocol === "file:"
      ? "The PDF reader cannot start while this page is opened straight from a folder, because browsers block that. " +
        'Use <a href="https://yashaswyakella.github.io/EMS/make/">the page on the EMS website</a>, or run <code>python3 -m http.server</code> ' +
        "in the EMS folder and open <code>http://localhost:8000/make/</code>."
      : `The PDF reader could not start (${esc((e && e.message) || e)}). Reload the page and try again.`) +
      " Until then, copy the table into <em>Paste a table</em>, or use the AI route.";
  }
  UI.pdfStartMessage = pdfStartMessage;

  async function onPdfFile(file) {
    const out = $("#mk-pdf-out");
    out.innerHTML = '<p class="note">Loading the PDF reader…</p>';
    try { await loadPdfJs(); } catch (e) { out.innerHTML = `<p class="mk-warn">${pdfStartMessage(e)}</p>`; return; }
    try {
      const data = new Uint8Array(await file.arrayBuffer());
      const pages = await readPdf(data, (i, n) => { out.innerHTML = `<p class="note">Reading page ${i} of ${n}…</p>`; });
      showPdf(pages, file.name);
    } catch (e) {
      out.innerHTML = `<p class="mk-warn">This PDF could not be read (${esc(e.message || e)}). If it is a scanned image there is no text to read; ` +
        "copy the table by hand into <em>Paste a table</em>, or use the AI route.</p>";
    }
  }

  /* ---------- 1c. an AI chat's answer, the example, a saved blueprint ---------- */
  function fromJSONText(text, source, outSel) {
    const out = $(outSel);
    try {
      const bp = M.normalizeBlueprint(M.parseJSONLoose(text));
      if (!bp.variables.length) throw new Error("the answer lists no variables");
      const msg = loadBlueprint(bp, source);
      const shapeOf = (v) => (v.type === "auto" ? M.inferType(v) : v.type);
      const noStats = bp.variables.filter((v) => !has(v.mean) || (!has(v.sd) && shapeOf(v) !== "binary")).map((v) => v.name);
      out.innerHTML = `<p class="mk-ok">Loaded ${msg}</p>` +
        (noStats.length ? `<p class="mk-warn">No mean or SD for: ${esc(noStats.join(", "))}.</p>` : "") +
        (source.includes("AI") ? '<p class="mk-warn">Now check every number in step 2 against the paper\'s table before you go on.</p>' : "");
      $("#step-check").scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (e) {
      out.innerHTML = `<p class="mk-warn">That did not work: ${esc(e.message)}</p>`;
    }
  }
  UI.fromJSONText = fromJSONText;

  /* ---------- wiring ---------- */
  function wire() {
    document.querySelectorAll(".mk-tabs [role=tab]").forEach((b) => { b.onclick = () => openTab(b.dataset.tab); });
    $("#mk-parse").onclick = parsePaste;
    $("#mk-pdf").onchange = (e) => { if (e.target.files[0]) onPdfFile(e.target.files[0]); };
    $("#mk-copy-prompt").onclick = async () => {
      const ta = $("#mk-ai-prompt");
      try { await navigator.clipboard.writeText(ta.value); } catch (e) { ta.select(); document.execCommand("copy"); }
      $("#mk-copy-prompt").textContent = "Copied";
      setTimeout(() => { $("#mk-copy-prompt").textContent = "Copy the prompt"; }, 2000);
    };
    $("#mk-ai-load").onclick = () => fromJSONText($("#mk-ai-answer").value, "the AI answer", "#mk-ai-out");
    $("#mk-example").onclick = () => fromJSONText($("#mk-example-data").textContent, "the example", "#mk-example-out");
    $("#mk-bp-file").onchange = async (e) => { const f = e.target.files[0]; if (f) fromJSONText(await f.text(), f.name, "#mk-example-out"); };

    $("#mk-vars").addEventListener("change", (e) => {
      const tr = e.target.closest("tr[data-i]"), f = e.target.dataset.f;
      if (!tr || !f) return;
      const v = state.variables[+tr.dataset.i];
      if (f === "name") {
        const others = state.variables.filter((w) => w !== v).map((w) => w.name);
        let n = M.snake(e.target.value || v.label), k = 2;
        const base = n;
        while (others.includes(n)) n = base + "_" + k++;
        state.results.forEach((r) => {
          if (r.outcome === v.name) r.outcome = n;
          r.predictor = r.predictor.split(" × ").map((x) => (x === v.name ? n : x)).join(" × ");
        });
        v.name = n;
        renderAll();
      } else if (f === "label") v.label = e.target.value;
      else if (f === "type") { v.type = e.target.value; renderVars(); }
      else if (f === "fixed") v.fixed = e.target.checked;
      else {
        v[f] = readNum(e.target.value);
        e.target.classList.toggle("mk-bad", e.target.value.trim() !== "" && !has(v[f]));
        if (v.type === "auto") renderVars();
      }
      save();
    });
    $("#mk-vars").addEventListener("click", (e) => {
      if (e.target.dataset.act !== "del") return;
      removeVar(+e.target.closest("tr[data-i]").dataset.i);
      renderAll(); save();
    });
    $("#mk-corr").addEventListener("change", (e) => {
      const i = +e.target.dataset.i, j = +e.target.dataset.j;
      if (!(i >= 0)) return;
      const v = readNum(e.target.value);
      const bad = e.target.value.trim() !== "" && !(has(v) && Math.abs(v) <= 1);
      e.target.classList.toggle("mk-bad", bad);
      state.correlations[i][j] = state.correlations[j][i] = bad ? NaN : v;
      save();
    });
    $("#mk-results").addEventListener("change", (e) => {
      const tr = e.target.closest("tr[data-r]"), f = e.target.dataset.f;
      if (!tr || !f) return;
      state.results[+tr.dataset.r][f] = e.target.value.trim();
      save();
    });
    $("#mk-results").addEventListener("click", (e) => {
      if (e.target.dataset.act !== "del") return;
      state.results.splice(+e.target.closest("tr[data-r]").dataset.r, 1);
      renderResults(); save();
    });
    $("#mk-add-var").onclick = () => {
      const p = state.variables.length, name = M.uniqueNames(state.variables.map((v) => v.name).concat(["new_variable"]))[p];
      state.variables.push({ name, label: "", type: "auto", mean: NaN, sd: NaN, min: NaN, max: NaN, n: NaN, param: NaN, fixed: false, decimals: NaN, source: "" });
      state.correlations.forEach((r) => r.push(NaN));
      state.correlations.push(Array.from({ length: p + 1 }, (_, j) => (j === p ? 1 : NaN)));
      renderAll(); save();
    };
    $("#mk-add-res").onclick = () => {
      const n = state.variables.map((v) => v.name);
      state.results.push({ outcome: n[0] || "", predictor: n[1] || "", sign: "+", note: "" });
      renderResults(); save();
    };
    $("#mk-clear").onclick = () => {
      if (!confirm("Clear all variables, correlations and results?")) return;
      state = M.normalizeBlueprint({ variables: [] });
      renderAll(); save();
    };
    ["#mk-layout", "#mk-n", "#mk-units", "#mk-periods", "#mk-first", "#mk-unit-label", "#mk-time-label", "#mk-icc", "#mk-persist",
      "#mk-seed", "#mk-exact", "#mk-missing", "#mk-controls", "#mk-citation", "#mk-table"].forEach((sel) => {
      $(sel).addEventListener("change", () => {
        readDesign();
        if (sel === "#mk-layout") { renderDesign(); renderVars(); }
        if ((sel === "#mk-units" || sel === "#mk-periods") && has(state.design.units) && has(state.design.periods) && !has(state.design.n)) {
          state.design.n = state.design.units * state.design.periods; renderDesign();
        }
        save();
      });
    });
    $("#mk-go").onclick = () => { readDesign(); UI.make(state); };
  }

  function start() {
    if (!$("#mk-vars")) return;
    wire();
    let restored = false;
    try {
      const saved = localStorage.getItem(STORE);
      if (saved) { state = M.normalizeBlueprint(JSON.parse(saved)); restored = state.variables.length > 0; }
    } catch (e) { /* ignore */ }
    renderAll();
    if (restored) $("#mk-parse-out").innerHTML = '<p class="note">Your last blueprint was restored from this browser. <em>Start over</em> in step 2 clears it.</p>';
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
