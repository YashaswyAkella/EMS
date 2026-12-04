/* EMS · Make a dataset from a paper · PDF text, AI answers, blueprints, and the files to download. */
(function (root) {
  "use strict";
  const M = root.EMSMake;
  const has = M.has;

  /* ---------- PDF: text items (from pdf.js) into lines, tables and sample sizes ---------- */
  // The lines of a page, top to bottom. `runs` keeps the type size of each stretch of a line: [size, text].
  // A title often shares its lines with small print set beside it, and the sizes tell the two apart.
  function pdfLineObjects(items) {
    const groups = new Map();
    for (const it of items) {
      if (!it.str || !it.str.trim() || !it.transform) continue;
      const [a, b, c, d, e, f] = it.transform;
      const rot = Math.round(Math.atan2(b, a) / (Math.PI / 2)) * 90;
      const th = (rot * Math.PI) / 180, cs = Math.cos(th), sn = Math.sin(th);
      const h = Math.hypot(c, d) || it.height || 10;
      if (!groups.has(rot)) groups.set(rot, []);
      groups.get(rot).push({ s: it.str, u: e * cs + f * sn, v: -e * sn + f * cs, w: it.width || it.str.length * h * 0.5, h });
    }
    const out = [];
    for (const [, arr] of [...groups.entries()].sort((x, y) => y[1].length - x[1].length)) {
      arr.sort((x, y) => y.v - x.v || x.u - y.u);
      const lines = [];
      for (const it of arr) {
        const L = lines[lines.length - 1];
        if (L && Math.abs(L.v - it.v) < 0.5 * Math.min(L.h, it.h)) L.items.push(it);
        else lines.push({ v: it.v, h: it.h, items: [it] });
      }
      for (const L of lines) {
        L.items.sort((x, y) => x.u - y.u);
        let s = "", end = -Infinity;
        const runs = [];
        for (const it of L.items) {
          const gap = it.u - end;
          s += s && gap > 0.12 * it.h && !/\s$/.test(s) && !/^\s/.test(it.s) ? " " + it.s : it.s;
          end = Math.max(end, it.u + it.w);
          const size = Math.round(it.h * 2) / 2, last = runs[runs.length - 1];
          if (last && last[0] === size) last[1] += " " + it.s; else runs.push([size, it.s]);
        }
        s = s.replace(/\s+/g, " ").trim();
        if (s) out.push({ s, runs });
      }
    }
    return out;
  }
  const pdfPageLines = (items) => pdfLineObjects(items).map((L) => L.s);

  /* ---------- PDF: is it a paper on the reading list? ---------- */
  // Letters and digits only, so that line breaks, hyphens, ligatures, accents, capitals and punctuation make no difference.
  const unaccent = (s) => String(s ?? "").normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const flat = (s) => unaccent(s).replace(/&/g, "and").replace(/[^a-z0-9]+/g, "");

  /* What the first three pages show for each listed paper. Each sign is a page number, or 0.
       doi    its DOI, on page 1 or 2;
       title  its full title set as a title: in type clearly larger than the page's ordinary text, or at the very top
              of a page (a cover sheet, a typed manuscript) before any author's name;
       named  its full title anywhere on a page that also has the first author's name. Alone, this can be another
              text that cites the paper. */
  function listedPaperEvidence(pages, index) {
    const head = pages.slice(0, 3).filter((pg) => pg.sized && pg.sized.length).map((pg) => {
      const runs = pg.sized.flatMap((L) => L.runs).map(([h, s]) => [h, flat(s)]), chars = new Map();
      for (const [h, s] of runs) chars.set(h, (chars.get(h) || 0) + s.length);
      const body = [...chars.entries()].sort((x, y) => y[1] - x[1])[0][0]; // the size most of the page's text is set in
      const atLeast = (h) => runs.filter((r) => r[0] >= h).map((r) => r[1]).join("");
      return { num: pg.num, text: atLeast(0), large: [...chars.keys()].filter((h) => h >= 1.2 * body).map(atLeast),
        words: unaccent(pg.sized.map((L) => L.s).join(" ")).replace(/[^a-z0-9]+/g, " ") };
    });
    const found = [];
    for (const paper of index) {
      const t = flat(paper.title), d = flat(paper.doi), ev = { paper, doi: 0, title: 0, named: 0 };
      const first = unaccent(String(paper.cite).split(/[,&(]/)[0]).replace(/[^a-z0-9]+/g, " ").trim(); // first author's surname
      const author = new RegExp("(?:^|[^a-z])" + first + "(?:[^a-z]|$)");
      for (const pg of head) {
        if (d && pg.num <= 2 && !ev.doi && pg.text.includes(d)) ev.doi = pg.num;
        const at = t ? pg.text.indexOf(t) : -1;
        const opens = at >= 0 && at <= 60 && !pg.text.slice(0, at).includes(flat(first));
        if (t && !ev.title && (opens || pg.large.some((s) => s.includes(t)))) ev.title = pg.num;
        if (at >= 0 && !ev.named && author.test(pg.words)) ev.named = pg.num;
      }
      if (ev.doi || ev.title || ev.named) found.push(ev);
    }
    return found;
  }

  /* The one listed paper the PDF is, or null. `sure` is false when the only sign is `named`. */
  function findListedPaper(pages, index) {
    const found = listedPaperEvidence(pages, index || []);
    if (!found.length || found.length > 3) return null; // several listed papers named at the start: a reading list
    const score = (e) => (e.doi ? 2 : 0) + (e.title ? 2 : e.named ? 1 : 0);
    found.sort((x, y) => score(y) - score(x));
    if (found[1] && score(found[1]) === score(found[0])) return null;
    return Object.assign(found[0], { sure: score(found[0]) >= 2 });
  }

  const KEY = /(correlation|descriptive|summary statistics|means?,? (?:and )?(?:standard deviations|SDs?)|intercorrelation)/i;
  const numericCount = (l) => (l.match(/(^|\s)[-−–]?(\d[\d,]*\.\d+|\.\d+)/g) || []).length;

  function findTables(pages) {
    const found = [];
    pages.forEach((pg) => pg.lines.forEach((ln, i) => {
      if (!/^\s*table\s+[a-z]?\d+[a-z]?\b/i.test(ln)) return;
      const title = [ln, pg.lines[i + 1] || "", pg.lines[i + 2] || ""].join(" ").replace(/\s+/g, " ");
      let region = [];
      for (let j = i; j < Math.min(pg.lines.length, i + 90); j++) {
        if (j > i + 2 && /^\s*table\s+[a-z]?\d+/i.test(pg.lines[j])) break;
        region.push(pg.lines[j]);
        if (j > i + 3 && /^\s*(notes?\b|sources?:)/i.test(pg.lines[j])) break;
      }
      let rows = region.filter((l) => numericCount(l) >= 2).length, where = "below its caption";
      if (rows < 3) { // some journals print the caption under the table
        const above = pg.lines.slice(Math.max(0, i - 70), i);
        const r2 = above.filter((l) => numericCount(l) >= 2).length;
        if (r2 > rows) { region = above.concat([ln]); rows = r2; where = "above its caption"; }
      }
      found.push({ page: pg.num, caption: title.slice(0, 140), text: region.join("\n"), rows, where, relevant: KEY.test(title) && rows >= 2 });
    }));
    return found.sort((a, b) => b.relevant - a.relevant || a.page - b.page);
  }

  function findSampleSizes(pages) {
    const out = new Map();
    const pats = [
      /\b[Nn]\s*=\s*(\d{1,3}(?:,\d{3})+|\d{2,7})\b/g,
      /\b(\d{1,3}(?:,\d{3})+|\d{3,7})\s+(firm[- ]years?|firm[- ]quarters?|(?:unique\s)?observations|respondents|firms|companies|customers|consumers|participants|brands|products|stores|households|managers|CEOs|CMOs|deals|alliances|SKUs|countries|patents)\b/gi,
    ];
    pages.forEach((pg) => pg.lines.forEach((ln) => pats.forEach((re) => {
      re.lastIndex = 0;
      let m;
      while ((m = re.exec(ln))) {
        const n = +m[1].replace(/,/g, "");
        if (n < 20 || (n >= 1900 && n <= 2035 && !m[1].includes(","))) continue;
        const what = m[2] ? m[2].toLowerCase() : "N =";
        const key = n + "|" + what;
        if (!out.has(key)) out.set(key, { n, what, page: pg.num, count: 0 });
        out.get(key).count++;
      }
    })));
    return [...out.values()].sort((a, b) => b.count - a.count || b.n - a.n).slice(0, 8);
  }

  /* ---------- an AI chat's answer, or a saved blueprint, into the canonical blueprint ---------- */
  function parseJSONLoose(text) {
    let t = M.cleanText(text).replace(/[“”]/g, '"').trim();
    const fence = /```(?:json)?\s*([\s\S]*?)```/i.exec(t);
    if (fence) t = fence[1];
    const a = t.indexOf("{"), b = t.lastIndexOf("}");
    if (a < 0 || b < a) throw new Error("There is no JSON object ({ … }) in the text.");
    t = t.slice(a, b + 1);
    try { return JSON.parse(t); } catch (e) {
      const t2 = t.replace(/^\s*\/\/[^\n]*$/gm, "").replace(/,\s*([}\]])/g, "$1").replace(/\bNaN\b|\bundefined\b/g, "null");
      try { return JSON.parse(t2); } catch (e2) { throw new Error("The JSON could not be read: " + e2.message); }
    }
  }

  const toNum = (v) => {
    if (v === null || v === undefined || v === "") return NaN;
    if (typeof v === "number") return v;
    const p = M.parseNum(String(v));
    return p === null ? NaN : p;
  };

  function snake(label) {
    let s = String(label || "").normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase()
      .replace(/'s\b/g, "s").replace(/&/g, " and ").replace(/%/g, " pct ").replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "");
    if (s.length > 30) s = s.slice(0, 30).replace(/_[^_]*$/, "") || s.slice(0, 30);
    s = s.replace(/_+$/, "") || "var";
    return /^\d/.test(s) ? "v_" + s : s;
  }

  function uniqueNames(list) {
    const used = new Set();
    return list.map((x) => {
      const b = snake(x);
      let n = b, k = 2;
      while (used.has(n)) n = b + "_" + k++;
      used.add(n);
      return n;
    });
  }

  function typeAlias(t) {
    const s = String(t || "").toLowerCase();
    if (!s || s === "auto") return "auto";
    if (/zero|semi|hurdle/.test(s)) return "zeros";
    if (/log|skew/.test(s)) return "lognormal";
    if (/bin|dummy|0\/1|indicator|dichot/.test(s)) return "binary";
    if (/count|poisson|negative bin|integer/.test(s)) return "count";
    if (/likert|ordinal|rating|scale point/.test(s)) return "likert";
    if (/bound|beta|share|proportion|percent|ratio 0/.test(s)) return "bounded";
    if (/norm|contin|gauss/.test(s)) return "normal";
    return "auto";
  }

  const SIGNS = { "+": "+", positive: "+", pos: "+", "-": "-", "−": "-", negative: "-", neg: "-", "0": "0", ns: "0", "n.s.": "0", none: "0", null: "0", "no effect": "0" };
  const normSign = (s) => SIGNS[String(s || "").trim().toLowerCase()] || "+";

  function normalizeBlueprint(o) {
    o = o || {};
    const vin = Array.isArray(o.variables) ? o.variables : Array.isArray(o.vars) ? o.vars : [];
    const labels = vin.map((v, i) => String(v.label || v.name || v.variable || `Variable ${i + 1}`));
    const wanted = vin.map((v, i) => (v.name ? String(v.name) : labels[i]));
    const names = uniqueNames(wanted);
    const variables = vin.map((v, i) => ({
      name: names[i], label: labels[i], type: typeAlias(v.type || v.shape || v.distribution),
      mean: toNum(v.mean ?? v.m ?? v.average), sd: toNum(v.sd ?? v.std ?? v.std_dev ?? v.standard_deviation),
      min: toNum(v.min ?? v.minimum), max: toNum(v.max ?? v.maximum), n: toNum(v.n ?? v.obs ?? v.observations),
      param: toNum(v.param ?? v.points ?? v.scale_points ?? v.share_zeros ?? v.zero_share),
      fixed: !!(v.fixed ?? v.fixed_within_unit ?? v.time_invariant ?? false),
      decimals: toNum(v.decimals), source: String(v.source || v.table || ""),
    }));
    const p = variables.length;
    const find = (x) => {
      if (x === null || x === undefined) return -1;
      if (typeof x === "number") return x >= 0 && x < p ? x : -1;
      const s = String(x).trim(), k = M.keyOf(s);
      let j = variables.findIndex((v) => v.name === s);
      if (j < 0) j = variables.findIndex((v) => M.keyOf(v.label) === k || M.keyOf(v.name) === k);
      if (j < 0) { const m = /^(?:v|var|x)?\s*(\d+)$/i.exec(s); if (m && +m[1] >= 1 && +m[1] <= p) j = +m[1] - 1; }
      return j;
    };
    const R = M.identity(p).map((r) => r.map((v) => (v === 1 ? 1 : NaN)));
    const cin = o.correlations ?? o.correlation_matrix ?? o.corr ?? null;
    const mat = Array.isArray(cin) ? cin : cin && Array.isArray(cin.matrix) ? cin.matrix : null;
    if (mat && mat.length && Array.isArray(mat[0])) {
      const shift = p > 2 && mat.length === p - 1 && mat.every((row, i) => row.length === i + 1) ? 1 : 0; // rows 2..p only
      mat.forEach((row, i) => row.forEach((v, j) => {
        const ii = i + shift, jj = j;
        const r = toNum(v);
        if (ii < p && jj < p && ii !== jj && Number.isFinite(r)) R[ii][jj] = R[jj][ii] = r;
      }));
    } else {
      const pairs = Array.isArray(cin) ? cin : cin && Array.isArray(cin.pairs) ? cin.pairs : Array.isArray(o.pairs) ? o.pairs : [];
      for (const pr of pairs) {
        const [a, b, r] = Array.isArray(pr) ? pr : [pr.a ?? pr.var1 ?? pr.x ?? pr.from, pr.b ?? pr.var2 ?? pr.y ?? pr.to, pr.r ?? pr.value ?? pr.correlation];
        const i = find(a), j = find(b), v = toNum(r);
        if (i >= 0 && j >= 0 && i !== j && Number.isFinite(v)) R[i][j] = R[j][i] = v;
      }
    }
    const d = o.design || o.sample || {};
    const units = toNum(d.units ?? d.n_units), periods = toNum(d.periods ?? d.n_periods);
    const design = {
      layout: d.layout === "panel" || (d.layout !== "cross" && units > 1 && periods > 1) ? "panel" : "cross",
      n: toNum(d.n ?? d.N ?? d.observations ?? o.n), units, periods,
      first_period: toNum(d.first_period ?? d.start), unit_label: String(d.unit_label || d.unit || "unit").toLowerCase().replace(/[^a-z0-9]+/g, "_"),
      time_label: String(d.time_label || d.time || "period").toLowerCase().replace(/[^a-z0-9]+/g, "_"),
      icc: toNum(d.icc ?? d.between_share), persistence: toNum(d.persistence ?? d.ar1),
    };
    const nameOf = (x) => { const j = find(x); return j >= 0 ? variables[j].name : String(x || ""); };
    const results = (o.results || o.key_results || []).map((r) => ({
      outcome: nameOf(r.outcome ?? r.dv ?? r.y),
      predictor: String(r.predictor ?? r.iv ?? r.x ?? "").split(/\s*(?:×|\*|·|\bx\b|:)\s*/i).map(nameOf).join(" × "),
      sign: normSign(r.sign ?? r.expected_sign ?? r.direction), note: String(r.note || r.source || r.model || ""),
    })).filter((r) => r.outcome && r.predictor);
    const st = o.settings || {}, pa = o.paper || {};
    return {
      ems_blueprint: 1,
      paper: { citation: String(pa.citation || o.citation || ""), doi: String(pa.doi || o.doi || ""), table: String(pa.table || o.table || "") },
      design, variables, correlations: R, results,
      settings: { seed: st.seed ?? 2027, exact: st.exact !== false, missing: st.missing !== false, controls: st.controls === "all" ? "all" : "listed" },
    };
  }

  /* ---------- downloads ---------- */
  function fmt(v, d) {
    if (!(v === v)) return "";
    let s = v.toFixed(d);
    if (/^-0(\.0*)?$/.test(s)) s = s.slice(1);
    return s;
  }
  const csvCell = (s) => (/[",\n]/.test(String(s)) ? '"' + String(s).replace(/"/g, '""') + '"' : String(s));

  function idColumns(res) {
    const d = res.bp.design || {}, L = res.layout;
    if (!L.panel) return [{ name: "id", values: Array.from({ length: L.n }, (_, i) => String(i + 1)) }];
    const w = String(L.units).length, p0 = has(d.first_period) ? d.first_period : 1;
    return [
      { name: (d.unit_label || "unit") + "_id", values: Array.from(L.unit, (u) => "U" + String(u + 1).padStart(w, "0")) },
      { name: d.time_label || "period", values: Array.from(L.period, (t) => String(p0 + t)) },
    ];
  }

  function dataCSV(res, maxRows) {
    const ids = idColumns(res), dec = res.bp.variables.map((v, j) => M.decimalsFor(v, res.margs[j]));
    const n = Math.min(res.layout.n, maxRows || Infinity), lines = [ids.map((c) => c.name).concat(res.names).join(",")];
    for (let i = 0; i < n; i++) lines.push(ids.map((c) => c.values[i]).concat(res.columns.map((c, j) => fmt(c[i], dec[j]))).join(","));
    return lines.join("\n") + "\n";
  }

  const SHAPE_WORDS = { normal: "normal", lognormal: "skewed, positive (lognormal)", zeros: "many zeros, then skewed", bounded: "between min and max (beta)",
    binary: "0/1", count: "count", likert: "rating scale" };

  function codebookCSV(res) {
    const head = ["variable", "label", "shape", "fixed_within_unit", "target_mean", "target_sd", "target_min", "target_max", "target_n",
      "mean", "sd", "min", "max", "n", "source"];
    const rows = res.bp.variables.map((v, j) => {
      const a = res.achieved[j], mg = res.margs[j], g = (x) => (has(x) ? +x.toPrecision(6) : "");
      return [v.name, v.label, SHAPE_WORDS[mg.type] + (mg.family ? " (" + mg.family + ")" : ""), v.fixed && res.layout.panel ? "yes" : "no",
        g(v.mean), g(v.sd), g(v.min), g(v.max), g(v.n), g(a.mean), g(a.sd), g(a.min), g(a.max), a.n, v.source || ""];
    });
    return [head].concat(rows).map((r) => r.map(csvCell).join(",")).join("\n") + "\n";
  }

  function blueprintJSON(bp) {
    const clean = JSON.parse(JSON.stringify(bp, (k, v) => (typeof v === "number" && !Number.isFinite(v) ? null : v)));
    return JSON.stringify(clean, null, 1) + "\n";
  }

  function readmeMD(res, when) {
    const bp = res.bp, d = bp.design || {}, L = res.layout, pa = bp.paper || {};
    const src = pa.citation ? pa.citation + (pa.table ? `, ${pa.table}` : "") : pa.table || "the paper's tables";
    const r2 = (x) => (has(x) ? (+x.toPrecision(4)).toString() : "");
    const cs = M.clusterState(res), unitWord = d.unit_label || "unit";
    let gap = 0;
    for (let i = 0; i < res.names.length; i++) for (let j = 0; j < i; j++) gap = Math.max(gap, Math.abs(res.achievedR[i][j] - res.usedR[i][j]) || 0);
    const lines = [
      `# Synthetic practice data`, "",
      `Made on ${when || new Date().toISOString().slice(0, 10)} with EMS · Make a dataset (https://yashaswyakella.github.io/EMS/make/), from ${src}.`, "",
      "**These rows are synthetic.** They reproduce the summary statistics the paper reports (means, SDs, ranges and correlations), " +
      "not the authors' data, and contain no real firms or people. Use them to practise building and checking models. Do not report results from them as findings.", "",
      "## Files", "",
      `- \`data.csv\`: ${L.n.toLocaleString("en-US")} rows, ${res.names.length} variables` + (L.panel ? ` plus \`${(d.unit_label || "unit")}_id\` and \`${d.time_label || "period"}\`` : " plus `id`"),
      "- `codebook.csv`: each variable's shape, the target statistics and what the file achieves",
      "- `blueprint.json`: every number and setting used. Load it on the page to make the same file again.", "",
      "## Design", "",
      L.panel ? `- Panel: ${L.units} units × ${L.periods} periods${has(d.first_period) ? ` from ${d.first_period}` : ""}, ${L.n.toLocaleString("en-US")} rows` +
        `${L.n < L.units * L.periods ? " (unbalanced: units enter late or leave early)" : ""}; between-unit share of variance ${r2(d.icc ?? 0.6)}, persistence ${r2(d.persistence ?? 0.5)}`
        : `- Cross-section of ${L.n.toLocaleString("en-US")} rows`,
      `- Seed \`${bp.settings.seed}\`; ${res.exact ? "exact means, SDs and correlations (as far as the shapes allow)" : "a random sample (statistics vary like a real sample)"}`, "",
      "## Variables", "",
      "| variable | label | shape | target mean | target SD | mean | SD |", "|---|---|---|---|---|---|---|",
      ...bp.variables.map((v, j) => `| \`${v.name}\` | ${String(v.label).replace(/\|/g, "/")} | ${SHAPE_WORDS[res.margs[j].type]} | ${r2(v.mean)} | ${r2(v.sd)} | ${r2(res.achieved[j].mean)} | ${r2(res.achieved[j].sd)} |`),
      "", "## Checks", "",
      `- Largest gap between a target and an achieved correlation: ${gap.toFixed(3)}.`,
      ...res.adjustments.map((a) => `- ${res.names[a.i]} × ${res.names[a.j]}: ${a.from.toFixed(2)} became ${a.to.toFixed(2)} (${a.why === "shape" ? "the two shapes cannot reach it" : "so that all correlations can hold together"}).`),
      ...(cs === "all" ? [`- The regressions below are ordinary least squares, with standard errors clustered by ${unitWord}.`]
        : cs === "some" || cs === "none" ? [`- The regressions below are ordinary least squares. There are too few ${unitWord}s to cluster the standard errors` +
          `${cs === "some" ? " in every model" : ""}, so ${cs === "some" ? "some" : "the"} t-values are larger than they should be.`] : []),
      ...res.results.map((r) => `- ${r.outcome} on ${r.predictor}: the paper says ${r.sign === "0" ? "no effect" : r.sign}; here ${has(r.coef) ? `b = ${r.coef.toPrecision(3)}, t = ${r.t.toFixed(2)}` : "not estimated"} (${r.status}).`),
      "", "## What these data cannot do", "",
      "- They hold only what a table of means, SDs and correlations holds: no interaction or nonlinear effect is built in, and no dynamics beyond the persistence setting.",
      "- Skewed, bounded and 0/1 variables are still not related along straight lines, so a product or squared term can come out significant. That is a by-product of the shapes, not the paper's effect.",
      "- A regression on them reproduces the paper's estimates only as far as the correlations imply them. Where it does not, the difference is a lesson about the paper's model.",
      "",
    ];
    return lines.join("\n");
  }

  /* A minimal ZIP writer (stored, no compression), so the four files come as one download. */
  const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  const crc32 = (u8) => { let c = 0xffffffff; for (let i = 0; i < u8.length; i++) c = CRC[(c ^ u8[i]) & 0xff] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };

  function zipFiles(files) {
    const enc = new TextEncoder(), parts = [], central = [];
    const now = new Date(), dosTime = (now.getHours() << 11) | (now.getMinutes() << 5) | (now.getSeconds() >> 1);
    const dosDate = ((now.getFullYear() - 1980) << 9) | ((now.getMonth() + 1) << 5) | now.getDate();
    let offset = 0;
    for (const f of files) {
      const data = typeof f.content === "string" ? enc.encode(f.content) : f.content, name = enc.encode(f.name), crc = crc32(data);
      const loc = new Uint8Array(30 + name.length), lv = new DataView(loc.buffer);
      lv.setUint32(0, 0x04034b50, true); lv.setUint16(4, 20, true); lv.setUint16(6, 0x0800, true); lv.setUint16(8, 0, true);
      lv.setUint16(10, dosTime, true); lv.setUint16(12, dosDate, true); lv.setUint32(14, crc, true);
      lv.setUint32(18, data.length, true); lv.setUint32(22, data.length, true); lv.setUint16(26, name.length, true);
      loc.set(name, 30);
      const cen = new Uint8Array(46 + name.length), cv = new DataView(cen.buffer);
      cv.setUint32(0, 0x02014b50, true); cv.setUint16(4, 20, true); cv.setUint16(6, 20, true); cv.setUint16(8, 0x0800, true);
      cv.setUint16(12, dosTime, true); cv.setUint16(14, dosDate, true); cv.setUint32(16, crc, true);
      cv.setUint32(20, data.length, true); cv.setUint32(24, data.length, true); cv.setUint16(28, name.length, true);
      cv.setUint32(42, offset, true); cen.set(name, 46);
      parts.push(loc, data); central.push(cen);
      offset += loc.length + data.length;
    }
    const size = central.reduce((s, c) => s + c.length, 0), end = new Uint8Array(22), ev = new DataView(end.buffer);
    ev.setUint32(0, 0x06054b50, true); ev.setUint16(8, files.length, true); ev.setUint16(10, files.length, true);
    ev.setUint32(12, size, true); ev.setUint32(16, offset, true);
    return new Blob([...parts, ...central, end], { type: "application/zip" });
  }

  Object.assign(M, { pdfLineObjects, pdfPageLines, flat, listedPaperEvidence, findListedPaper, findTables, findSampleSizes, parseJSONLoose, normalizeBlueprint, snake, uniqueNames, typeAlias,
    idColumns, dataCSV, codebookCSV, blueprintJSON, readmeMD, zipFiles, crc32, SHAPE_WORDS });
})(typeof window !== "undefined" ? window : globalThis);
