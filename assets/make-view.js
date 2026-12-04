/* EMS · Make a dataset from a paper · making the file, and showing what it does and does not reproduce. */
(function () {
  "use strict";
  const M = window.EMSMake;
  const UI = (window.EMSMakeUI = window.EMSMakeUI || {});
  const $ = (s, r = document) => r.querySelector(s);
  const has = M.has;
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const sig = (x, d = 3) => (has(x) ? (Math.abs(x) >= 1e4 ? Math.round(x).toLocaleString("en-US") : String(+x.toPrecision(d))) : "–");
  const r2 = (x) => (has(x) ? x.toFixed(2).replace(/^(-?)0\./, "$1.") : "–");
  // Print a number with d decimals and thousands separators; never "-0.00".
  const fixed = (x, d) => {
    if (!has(x)) return "–";
    const r = Math.round(x * 10 ** d) / 10 ** d;
    return (r === 0 ? 0 : r).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
  };
  // Decimals of a number as the student typed it (the paper's precision), or enough for 3 significant digits.
  const autoDec = (x) => (has(x) && x !== 0 ? Math.max(0, Math.min(6, 2 - Math.floor(Math.log10(Math.abs(x))))) : 0);
  const decOf = (x) => {
    const s = String(+x.toPrecision(10));
    if (s.includes("e")) return autoDec(x);
    const m = s.match(/\.(\d+)$/);
    return m ? Math.min(6, m[1].length) : 0;
  };
  // The paper's number and the file's, both printed to the paper's decimals. A table prints a variable's mean and SD
  // to the same decimals, so `other` (the SD for a mean, the mean for an SD) brings back a trailing zero: .10, not .1.
  const pair = (paper, file, other) => {
    const d = has(paper) ? Math.max(decOf(paper), has(other) ? decOf(other) : 0) : autoDec(file);
    return [fixed(paper, d), fixed(file, d)];
  };
  let urls = [];

  function validate(bp) {
    const errs = [], p = bp.variables.length, d = bp.design;
    if (!p) errs.push("Add at least one variable (step 1 or 2).");
    bp.variables.forEach((v) => {
      if (has(v.sd) && v.sd < 0) errs.push(`${v.name}: an SD cannot be negative.`);
      if (has(v.min) && has(v.max) && v.min >= v.max) errs.push(`${v.name}: the minimum must be below the maximum.`);
      if (has(v.mean) && ((has(v.min) && v.mean < v.min) || (has(v.max) && v.mean > v.max))) errs.push(`${v.name}: the mean lies outside min–max.`);
    });
    for (let i = 0; i < p; i++) for (let j = 0; j < i; j++) {
      const r = bp.correlations[i][j];
      if (has(r) && Math.abs(r) > 1) errs.push(`The correlation of ${bp.variables[i].name} and ${bp.variables[j].name} is above 1 in size.`);
    }
    let n = d.n;
    if (d.layout === "panel") {
      if (!(d.units >= 2)) errs.push("Give the number of units in step 3.");
      if (!(d.periods >= 1)) errs.push("Give the number of periods in step 3.");
      if (!has(n)) n = d.units * d.periods;
    } else if (!(n >= 3)) errs.push("Give the number of rows (N) in step 3.");
    if (n > 200000) errs.push("Keep N at or below 200,000 rows.");
    if (n * p > 4e6) errs.push("That is more than 4 million cells: use fewer rows or variables.");
    return errs;
  }

  UI.make = function (state) {
    const status = $("#mk-status"), btn = $("#mk-go");
    const bp = M.normalizeBlueprint(JSON.parse(M.blueprintJSON(state))); // a snapshot: later edits do not change this file
    const errs = validate(bp);
    const bad = document.querySelectorAll("#mk-vars .mk-bad, #mk-corr .mk-bad").length;
    if (bad) errs.unshift(`${bad} cell${bad > 1 ? "s" : ""} in step 2 ${bad > 1 ? "are" : "is"} marked in red: every cell must hold a number, and a correlation must lie between −1 and 1.`);
    if (errs.length) { status.innerHTML = errs.map((e) => `<span class="mk-warn">${esc(e)}</span>`).join("<br>"); return; }
    status.textContent = "Making the dataset…";
    btn.disabled = true;
    setTimeout(() => {
      try {
        const res = M.generate(bp);
        UI.lastResult = res;
        render(res);
        status.textContent = `Done in ${res.seconds.toFixed(1)} s.`;
        $("#mk-out").scrollIntoView({ behavior: "smooth", block: "start" });
      } catch (e) {
        status.innerHTML = `<span class="mk-warn">Something went wrong: ${esc(e.message)}</span>`;
        console.error(e);
      } finally { btn.disabled = false; }
    }, 40);
  };

  function baseName(bp) {
    const c = bp.paper.citation || "", a = /^[^\s,(&]+/.exec(c), y = /(19|20)\d\d/.exec(c);
    return a && y ? M.snake(a[0] + "_" + y[0]) + "_synthetic" : "ems_synthetic";
  }

  function render(res) {
    const out = $("#mk-out"), bp = res.bp, L = res.layout, p = res.names.length, d = bp.design;
    urls.forEach((u) => URL.revokeObjectURL(u));
    urls = [];
    const files = [
      { name: "data.csv", content: M.dataCSV(res), type: "text/csv" },
      { name: "codebook.csv", content: M.codebookCSV(res), type: "text/csv" },
      { name: "blueprint.json", content: M.blueprintJSON(bp), type: "application/json" },
      { name: "README.md", content: M.readmeMD(res), type: "text/markdown" },
    ];
    const link = (blob, name, label, cls) => {
      const u = URL.createObjectURL(blob);
      urls.push(u);
      return `<a class="btn ${cls || "ghost"} mk-small" href="${u}" download="${esc(name)}">${esc(label)}</a>`;
    };
    const downloads = `<p class="mk-downloads">${link(M.zipFiles(files), baseName(bp) + ".zip", "Download all four (ZIP)", " ")} ` +
      files.map((f) => link(new Blob([f.content], { type: f.type }), f.name, f.name)).join(" ") + "</p>";

    const unit = d.unit_label || "unit", time = d.time_label || "period";
    const summary = `<p class="mk-summary"><strong>${L.n.toLocaleString("en-US")} rows × ${p} variables</strong>` +
      (L.panel ? ` · ${L.units} ${esc(unit)}s over ${L.n < L.units * L.periods ? "up to " : ""}${L.periods} ${esc(time)}s${L.n < L.units * L.periods ? " (unbalanced)" : ""}` : "") +
      ` · seed ${esc(bp.settings.seed)} · ${res.exact ? "exact statistics" : "a random sample"}</p>`;

    // things the student should know
    const warn = [];
    res.warnings.forEach((w) => warn.push(esc(w)));
    res.margs.forEach((mg, j) => mg.notes.forEach((n) => warn.push(`<code>${esc(res.names[j])}</code>: ${esc(n)}.`)));
    if (!res.psd.ok) warn.push((res.psd.minEig < 0
      ? `The correlations as entered cannot all hold at once (smallest eigenvalue ${res.psd.minEig.toFixed(3)}). `
      : `The correlations as entered can only just hold together (smallest eigenvalue ${res.psd.minEig.toFixed(4)}). `) +
      `The nearest set with a little room was used (largest change ${r2(res.psd.maxChange)}). ` +
      "Check the cells listed below for typos; tables built with pairwise deletion can also do this.");
    res.adjustments.filter((a) => a.why === "shape").forEach((a) => warn.push(`<code>${esc(res.names[a.i])}</code> × <code>${esc(res.names[a.j])}</code>: ` +
      `a correlation of ${r2(a.from)} is impossible for these two shapes; ${r2(a.to)} was used. (Two rare dummies, for instance, cannot correlate strongly.)`));
    const SKEW = new Set(["lognormal", "zeros", "count"]);
    (res.frozen || []).forEach(([i, j]) => warn.push(`<code>${esc(res.names[i])}</code> × <code>${esc(res.names[j])}</code> stays short of its target. ` +
      (SKEW.has(res.margs[i].type) || SKEW.has(res.margs[j].type)
        ? "With very skewed variables a high correlation needs their largest values to line up, which this generator cannot force. Papers often log such variables for the same reason."
        : "Together with the other correlations it sits at the edge of what can hold, so it could not be reached exactly.")));
    const warnings = warn.length ? `<div class="mk-card mk-warnbox"><p><strong>Read this first</strong></p><ul>${warn.map((w) => `<li>${w}</li>`).join("")}</ul></div>` : "";

    // preview
    const lines = M.dataCSV(res, 8).trim().split("\n").map((l) => l.split(","));
    const preview = `<h3>The first rows</h3><div class="table-scroll"><table class="preview"><thead><tr>${lines[0].map((h) => `<th>${esc(h)}</th>`).join("")}</tr></thead><tbody>` +
      lines.slice(1).map((r) => "<tr>" + r.map((c) => (c === "" ? '<td class="na"></td>' : `<td>${esc(c)}</td>`)).join("") + "</tr>").join("") + "</tbody></table></div>";

    // targets against the file
    const statRows = bp.variables.map((v, j) => {
      const a = res.achieved[j], mg = res.margs[j];
      const offM = has(v.mean) && has(a.mean) && Math.abs(a.mean - v.mean) > Math.max(0.005 * Math.abs(v.mean), 0.02 * (v.sd || 1));
      const offS = has(v.sd) && has(a.sd) && v.sd > 0 && Math.abs(a.sd - v.sd) / v.sd > 0.03;
      const shape = M.SHAPE_WORDS[mg.type] + (v.type === "auto" ? " (auto)" : "") + (mg.family ? `, ${mg.family}` : "");
      const [pm, fm] = pair(v.mean, a.mean, v.sd), [ps, fs] = pair(v.sd, a.sd, v.mean), [pl, fl] = pair(v.min, a.min), [ph, fh] = pair(v.max, a.max);
      return `<tr><td><code>${esc(v.name)}</code><br><span class="note">${esc(shape)}</span></td>` +
        `<td class="num">${pm}</td><td class="num${offM ? " mk-off" : ""}">${fm}</td><td class="num">${ps}</td><td class="num${offS ? " mk-off" : ""}">${fs}</td>` +
        `<td class="num">${pl} / ${fl}</td><td class="num">${ph} / ${fh}</td><td class="num">${a.n.toLocaleString("en-US")}${res.nMissing[j] ? ` <span class="note">(${res.nMissing[j]} blank)</span>` : ""}</td></tr>`;
    }).join("");
    const stats = `<h3>Targets and the file</h3><p class="note">Paper's number, then the file's, both printed to the paper's decimals. Shaded cells differ by more than rounding; rare 0/1 and count variables cannot hit every mean exactly.</p>` +
      `<div class="table-scroll"><table><thead><tr><th>Variable and shape</th><th>Mean (paper)</th><th>Mean (file)</th><th>SD (paper)</th><th>SD (file)</th><th>Min paper / file</th><th>Max paper / file</th><th>N</th></tr></thead><tbody>${statRows}</tbody></table></div>`;

    // correlations
    const gaps = [];
    let worst = { g: 0 };
    for (let i = 0; i < p; i++) for (let j = 0; j < i; j++) {
      const entered = bp.correlations[i][j], used = res.usedR[i][j], got = res.achievedR[i][j];
      const g = Math.abs(got - (has(entered) ? entered : 0));
      if (g > worst.g) worst = { g, i, j };
      if (g > (res.exact ? 0.015 : 0.05)) {
        const adj = res.adjustments.find((a) => (a.i === i && a.j === j) || (a.i === j && a.j === i));
        const fr = (res.frozen || []).some(([a, b]) => (a === i && b === j) || (a === j && b === i));
        const disc = res.margs[i].discrete || res.margs[j].discrete, tight = res.psd.minEig < 0.05 || (res.frozen || []).length > 0;
        const why = fr ? "out of reach for these shapes" : adj ? (adj.why === "shape" ? "impossible for these shapes" : "changed so all correlations hold together")
          : !has(entered) ? "not given (treated as 0)" : !res.exact ? "sampling variation"
          : tight ? "the set is at the edge of what can hold, so this pair is traded off against others"
          : disc ? "0/1, count and rating values move in steps, so a small sample cannot hit every pair"
          : "rounding in a small or very skewed sample";
        gaps.push({ i, j, entered, used, got, why, g });
      }
    }
    gaps.sort((a, b) => b.g - a.g);
    const corr = `<h3>Correlations</h3><p>The largest gap between the paper and the file is <strong>${worst.g.toFixed(3)}</strong>` +
      (worst.i !== undefined ? ` (<code>${esc(res.names[worst.i])}</code> × <code>${esc(res.names[worst.j])}</code>)` : "") + ".</p>" +
      (gaps.length ? `<div class="table-scroll"><table><thead><tr><th>Pair</th><th>Paper</th><th>Target used</th><th>File</th><th>Why</th></tr></thead><tbody>` +
        gaps.slice(0, 25).map((g) => `<tr><td><code>${esc(res.names[g.i])}</code> × <code>${esc(res.names[g.j])}</code></td><td>${r2(g.entered)}</td><td>${r2(g.used)}</td><td class="mk-off">${r2(g.got)}</td><td>${esc(g.why)}</td></tr>`).join("") +
        `</tbody></table></div>${gaps.length > 25 ? `<p class="note">and ${gaps.length - 25} more.</p>` : ""}` : `<p class="mk-ok">Every correlation is within ${res.exact ? "0.015" : "0.05"} of the paper.</p>`) +
      (!res.exact ? '<p class="note">This is a random sample, so its correlations scatter around the paper\'s the way a second sample of the same size would. Skewed variables scatter most.</p>' : "");

    // results
    let results = "";
    if (res.results.length) {
      const badge = { match: '<span class="mk-badge ok">✓ same sign</span>', weak: '<span class="mk-badge mid">~ same sign, not significant</span>',
        differs: '<span class="mk-badge no">✗ differs</span>', unknown: '<span class="mk-badge">?</span>' };
      const models = [...new Map(res.results.filter((r) => r.model).map((r) => [r.outcome, r.model])).entries()];
      const cs = M.clusterState(res);
      results = "<h3>The paper's results in these data</h3><p class=\"note\">Ordinary least squares on the synthetic rows" +
        (cs === "all" ? `, with standard errors clustered by ${esc(unit)} because a ${esc(unit)}'s rows resemble each other` : "") + ". " +
        (cs === "some" || cs === "none" ? `There are too few ${esc(unit)}s to cluster the standard errors${cs === "some" ? " in every model" : ""}, ` +
          `so ${cs === "some" ? "some" : "the"} t-values are larger than they should be. ` : "") +
        "The data hold only what the table holds, " +
        "so this shows which results follow from the reported correlations alone and which need something else in the authors' model.</p>" +
        `<div class="table-scroll"><table><thead><tr><th>Outcome</th><th>Predictor</th><th>Paper</th><th>Here: b (t)</th><th></th><th>Why</th></tr></thead><tbody>` +
        res.results.map((r) => `<tr><td><code>${esc(r.outcome)}</code></td><td><code>${esc(r.predictor)}</code>${r.note ? `<br><span class="note">${esc(r.note)}</span>` : ""}</td>` +
          `<td>${r.sign === "0" ? "no effect" : r.sign === "-" ? "−" : "+"}</td><td>${has(r.coef) ? `${sig(r.coef)} (${r.t.toFixed(2)})` : "–"}</td>` +
          `<td>${badge[r.status] || ""}</td><td>${esc(r.why)}</td></tr>`).join("") + "</tbody></table></div>" +
        models.map(([y, m]) => `<p class="note">Model for <code>${esc(y)}</code>: ${m.map((t) => `<code>${esc(t)}</code>`).join(", ")}${m.some((t) => t.includes("×")) ? " (interaction parts mean-centred)" : ""}.</p>`).join("");
    }

    out.innerHTML = summary + warnings + "<h3>Download</h3>" + downloads +
      '<p class="note">Open <code>README.md</code> first: it says where the numbers came from and what the file cannot do.</p>' +
      preview + stats + corr + results;
    out.hidden = false;
  }
  UI.render = render;
})();
