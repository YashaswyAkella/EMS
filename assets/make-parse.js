/* EMS · Make a dataset from a paper · reading a pasted table of descriptives and correlations.
   Handles tab-separated pastes (Excel, Word) and space-separated text copied from PDFs: numbered or
   unnumbered rows, labels that wrap onto several lines, rows that wrap, lower or upper triangles with or
   without a diagonal, descriptives in rows under the matrix, and two tables pasted one after the other. */
(function (root) {
  "use strict";
  const M = root.EMSMake;

  const LIG = { "ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl", "ﬅ": "st" };
  function cleanText(t) {
    return String(t || "")
      .replace(/[ﬀ-ﬅ]/g, (c) => LIG[c] || c)
      .replace(/[    ]/g, " ")
      .replace(/[‘’ʼ]/g, "'")
      .replace(/\r\n?/g, "\n");
  }

  /* ---------- one cell ---------- */
  const DASH = "-−–‒‐‑⫺﹣－";
  const MISSING = /^(?:[—―–‒−-]{1,2}|n\.?\s?a\.?|n\/a|\.|…|·)$/i;
  function parseNum(tok) {
    let s = String(tok).trim();
    if (!s) return null;
    if (MISSING.test(s)) return NaN; // a missing cell, such as a dash on the diagonal
    s = s.replace(/^\((.*)\)$/, "$1").replace(/[*†‡§¶#]+$/, "").replace(/(\d)[a-e]$/, "$1");
    let neg = false;
    if (DASH.includes(s[0]) || s[0] === "+") { neg = s[0] !== "+"; s = s.slice(1); }
    s = s.replace(/%$/, "");
    if (/^\d{1,3}(,\d{3})+(\.\d*)?$/.test(s)) s = s.replace(/,/g, "");
    else if (/^\d*,\d+$/.test(s) && !/^\d{1,3},\d{3}$/.test(s)) s = s.replace(",", ".");
    if (!/^(\d+\.?\d*|\.\d+)(e[+-]?\d+)?$/i.test(s)) return null;
    const v = parseFloat(s);
    return neg ? -v : v;
  }

  /* ---------- one line: optional row number, label, then the numbers ---------- */
  function tokenize(line) {
    if (line.includes("\t")) {
      const cells = line.split("\t").map((c) => c.trim());
      while (cells.length && cells[cells.length - 1] === "") cells.pop();
      return cells.map((c) => (c === "" ? "—" : c)); // an empty cell inside a row is a missing value
    }
    const raw = line.trim().split(/\s+/).filter(Boolean), out = [];
    for (let i = 0; i < raw.length; i++) { // "– .03": a detached minus sign belongs to the number after it
      if (raw[i].length === 1 && "-−–‒".includes(raw[i]) && i + 1 < raw.length &&
          parseNum(raw[i + 1]) !== null && !Number.isNaN(parseNum(raw[i + 1])) && !DASH.includes(raw[i + 1][0])) {
        out.push("-" + raw[i + 1]); i++;
      } else out.push(raw[i]);
    }
    return out;
  }

  const STAT_WORDS = [
    [/^(m|mean|means|avg\.?|average)$/i, "mean"],
    [/^(sd|s\.d\.|std\.?|std\.?dev\.?|stdev|st\.dev\.?|σ)$/i, "sd"],
    [/^(min\.?|minimum)$/i, "min"],
    [/^(max\.?|maximum)$/i, "max"],
    [/^(n|obs\.?|observations|count|freq\.?)$/i, "n"],
    [/^(median|mdn|med\.?)$/i, "median"],
    [/^(se|s\.e\.)$/i, "se"],
  ];
  const statOf = (tok) => { for (const [re, role] of STAT_WORDS) if (re.test(tok)) return role; return null; };

  function readHeader(tokens) { // a header lists statistics and/or column numbers 1..k, and has no decimals
    const stats = [], ints = [];
    let words = 0;
    for (let i = 0; i < tokens.length; i++) {
      const t = tokens[i].replace(/[:,]$/, ""), next = tokens[i + 1] || "";
      if (/^(std\.?|standard|st\.?|s\.)$/i.test(t) && /^(dev\.?|deviation|d\.)$/i.test(next)) { stats.push("sd"); i++; continue; }
      const st = statOf(t);
      if (st) { stats.push(st); continue; }
      const m = /^\(?(\d{1,2})\)?\.?$/.exec(t);
      if (m) { ints.push(+m[1]); continue; }
      if (/\d\.\d|\.\d/.test(t)) return null;
      words++;
    }
    const consecutive = ints.length > 0 && ints.every((v, i) => v === i + 1);
    if (stats.length >= 2) return { stats, nums: consecutive ? ints.length : 0 };
    if (stats.length === 1 && consecutive) return { stats, nums: ints.length };
    if (stats.length === 0 && consecutive && ints.length >= 2 && words <= 1) return { stats, nums: ints.length };
    return null;
  }

  function splitLine(line) {
    const tokens = tokenize(line);
    let k = tokens.length;
    while (k > 0 && parseNum(tokens[k - 1]) !== null) k--;
    let label = tokens.slice(0, k).join(" ").trim(), num = null;
    const m = /^\(?(\d{1,3})[.)]\)?\s+(\S.*)$/.exec(label);
    if (m && parseNum(m[2].split(" ")[0]) === null) { num = +m[1]; label = m[2]; }
    return { num, label, values: tokens.slice(k).map(parseNum), tokens };
  }

  const ENDS = /^\s*(notes?\b|sources?:|\*+\s*p\s*[<≤]|p\s*[<≤]\s*\.|a\s*the\s|=== page)/i;
  const CAPTION = /^\s*table\s+[a-z]?\d+[a-z]?\b/i;
  const JUNK = /(^\d+\s*\/\s)|(\s\/\s*\d*\s*$)|\bjournal of\b|^=== page/i; // running heads and page footers

  /* ---------- rows into blocks ---------- */
  function readRows(text) {
    const lines = cleanText(text).split("\n").map((l) => l.replace(/\s+$/, "")).filter((l) => l.trim());
    const blocks = [];
    let blk = null, cur = null, pending = null, lastNum = 0, ended = false;
    const newBlock = (name, header) => {
      blk = { name: name || "", header: header || null, rows: [], statRows: {}, colNames: null };
      blocks.push(blk); cur = null; lastNum = 0;
    };
    for (const line of lines) {
      if (ENDS.test(line)) { if (blk && blk.rows.length) ended = true; cur = null; pending = null; continue; }
      if (CAPTION.test(line)) { ended = false; pending = line.trim(); continue; }
      if (JUNK.test(line)) continue;
      const sp = splitLine(line);
      const header = sp.values.length === 0 || sp.values.every((v) => Number.isInteger(v) && v > 0 && v < 100)
        ? readHeader(sp.tokens) : null;
      if (header) {
        if (!blk || blk.rows.length) newBlock(pending, header); else blk.header = header;
        pending = null; ended = false; continue;
      }
      if (ended) continue;
      if (!sp.values.length && sp.tokens.length >= 3 && sp.tokens.every((t) => /^[A-Z][\w&/-]{0,7}$/.test(t)) &&
          sp.tokens.some((t) => /^[A-Z][A-Z0-9&/-]+$/.test(t))) { // a row of short column names (abbreviations such as ROA, R&D)
        if (!blk || blk.rows.length) newBlock(pending, null);
        blk.colNames = sp.tokens.slice(); pending = null; continue;
      }
      const role = statOf(sp.label);
      if (role && blk && sp.values.length >= 2 && sp.num === null) { blk.statRows[role] = sp.values; cur = null; continue; }
      if (sp.label && sp.values.length) {
        if (!blk) newBlock(pending, null);
        if (sp.num !== null && sp.num <= lastNum && blk.rows.length) newBlock(pending, blk.header);
        let label = sp.label;
        if (pending && (/^[a-z(]/.test(label) || (pending.split("(").length > pending.split(")").length))) label = pending + " " + label;
        else if (pending && !blk.rows.length && !blk.name) blk.name = pending;
        cur = { num: sp.num, label, values: sp.values.slice() };
        blk.rows.push(cur);
        if (sp.num !== null) lastNum = sp.num;
        pending = null;
      } else if (sp.label) { // words only
        if (sp.num !== null) {
          if (!blk) newBlock(pending, null);
          if (sp.num <= lastNum && blk.rows.length) newBlock(pending, blk.header);
          if (pending && !blk.rows.length && !blk.name) blk.name = pending;
          cur = { num: sp.num, label: sp.label, values: [] };
          blk.rows.push(cur); lastNum = sp.num; pending = null;
        } else if (cur && cur.values.length === 0) cur.label += " " + sp.label;
        else if (blk && blk.colNames && blk.colNames.includes(sp.label)) { // first row of an abbreviated matrix
          cur = { num: null, label: sp.label, values: [] }; blk.rows.push(cur);
        } else pending = pending && !CAPTION.test(pending) && pending.length < 60 ? pending + " " + sp.label : sp.label;
      } else if (sp.values.length) { // numbers only: they continue the current row, or start the pending label's row
        if (cur && (cur.values.length === 0 || !pending)) cur.values.push(...sp.values);
        else if (pending) {
          if (!blk) newBlock("", null);
          cur = { num: null, label: pending, values: sp.values.slice() }; blk.rows.push(cur); pending = null;
        }
      }
    }
    return blocks.filter((b) => b.rows.length);
  }

  /* ---------- the shape of the matrix: how many descriptive columns, which triangle, a diagonal? ---------- */
  function shapeOf(counts, D0) {
    const k = counts.length, opts = [];
    const Ds = D0 !== null ? [D0] : [0, 1, 2, 3, 4, 5, 6, 7, 8];
    for (const D of Ds) {
      const pats = {
        "lower+diag": (i) => D + i + 1, "lower": (i) => D + i, "upper+diag": (i) => D + k - i,
        "upper": (i) => D + k - i - 1, "full": () => D + k, "none": () => D,
      };
      for (const [name, f] of Object.entries(pats)) {
        let hit = 0;
        counts.forEach((c, i) => { if (c === f(i)) hit++; });
        opts.push({ D, name, hit, f });
      }
    }
    // A header naming fewer statistics than the rows have numbers, with no triangle: extra descriptive
    // columns (means by group, say). D0 + k numbers per row would be a full matrix instead.
    if (D0 !== null && D0 > 0) {
      for (let D = D0 + 1; D <= D0 + 8; D++) {
        if (D === D0 + k) continue;
        let hit = 0;
        counts.forEach((c) => { if (c === D) hit++; });
        opts.push({ D, name: "none", hit, f: () => D });
      }
    }
    const pref = ["lower+diag", "lower", "none", "full", "upper+diag", "upper"];
    opts.sort((a, b) => b.hit - a.hit || pref.indexOf(a.name) - pref.indexOf(b.name) || a.D - b.D);
    return opts[0];
  }

  function guessRoles(D, rows) {
    if (D === 0) return [];
    const firstInts = rows.every((r) => Number.isInteger(r.values[0]) && r.values[0] >= 10);
    const base = { 1: ["mean"], 2: ["mean", "sd"], 3: firstInts ? ["n", "mean", "sd"] : ["mean", "sd", "other"],
      4: firstInts ? ["n", "mean", "sd", "other"] : ["mean", "sd", "min", "max"],
      5: firstInts ? ["n", "mean", "sd", "min", "max"] : ["mean", "sd", "min", "median", "max"],
      6: firstInts ? ["n", "mean", "sd", "min", "median", "max"] : ["mean", "sd", "se", "min", "median", "max"] }[D];
    return base || Array.from({ length: D }, (_, i) => (i === 0 ? "mean" : i === 1 ? "sd" : "other"));
  }

  /* One block into a candidate: variables with their descriptive cells, plus a correlation matrix. */
  function blockToCandidate(blk) {
    const rows = blk.rows, k = rows.length, notes = [];
    const hdr = blk.header;
    const D0 = hdr && hdr.stats.length ? hdr.stats.length : hdr && hdr.nums ? 0 : null;
    const shape = shapeOf(rows.map((r) => r.values.length), D0);
    const R = M.identity(k).map((r) => r.map((v) => (v === 1 ? 1 : NaN)));
    const desc = [];
    let odd = 0;
    rows.forEach((r, i) => {
      const want = shape.f(i), vals = r.values.slice();
      if (vals.length !== want) odd++;
      const cor = vals.length > shape.D ? vals.slice(Math.max(shape.D, vals.length - (want - shape.D))) : [];
      desc.push(vals.slice(0, Math.min(shape.D, vals.length)));
      const put = (j, v) => { if (j !== i && j >= 0 && j < k && Number.isFinite(v)) R[i][j] = R[j][i] = v; };
      if (shape.name.startsWith("lower")) cor.forEach((v, j) => put(j, v));
      else if (shape.name === "upper+diag") cor.forEach((v, j) => put(i + j, v));
      else if (shape.name === "upper") cor.forEach((v, j) => put(i + 1 + j, v));
      else if (shape.name === "full") cor.forEach((v, j) => { if (j < i || !Number.isFinite(R[i][j])) put(j, v); });
    });
    if (odd) notes.push(`${odd} row${odd > 1 ? "s do" : " does"} not fit the pattern (${shape.name}, ${shape.D} descriptive column${shape.D === 1 ? "" : "s"}); check them in the grid.`);
    let roles = hdr && hdr.stats.length ? hdr.stats.slice(0, shape.D) : guessRoles(shape.D, rows);
    while (roles.length < shape.D) roles.push("other"); // extra columns the header does not name as statistics
    if (blk.colNames && Object.keys(blk.statRows).length) { // descriptives given as rows under the matrix
      const order = rows.map((r) => blk.colNames.indexOf(r.label));
      const statRoles = Object.keys(blk.statRows);
      rows.forEach((r, i) => { desc[i] = statRoles.map((role) => (order[i] >= 0 ? blk.statRows[role][order[i]] : NaN)); });
      roles = statRoles;
    }
    const vars = rows.map((r, i) => ({ num: r.num, label: r.label.replace(/\s+/g, " ").trim(), desc: desc[i] }));
    const nCorr = (() => { let c = 0; for (let i = 0; i < k; i++) for (let j = 0; j < i; j++) if (Number.isFinite(R[i][j])) c++; return c; })();
    return { name: blk.name || "", vars, roles, R, shape: shape.name, D: shape.D, nCorr, notes };
  }

  const keyOf = (label) => label.toLowerCase().replace(/\(.*?\)/g, "").replace(/[^a-z0-9]+/g, "");

  /* Merge a descriptives-only table with a correlations-only table that lists the same variables. */
  function mergeCandidates(a, b) {
    const map = b.vars.map((v, i) => {
      let j = a.vars.findIndex((w) => keyOf(w.label) === keyOf(v.label));
      if (j < 0) j = a.vars.findIndex((w) => keyOf(w.label).startsWith(keyOf(v.label).slice(0, 8)) && keyOf(v.label).length >= 4);
      if (j < 0 && a.vars.length === b.vars.length) j = i;
      return j;
    });
    if (map.some((j) => j < 0)) return null;
    const k = a.vars.length, R = M.identity(k).map((r) => r.map((v) => (v === 1 ? 1 : NaN)));
    b.vars.forEach((_, i) => b.vars.forEach((__, j) => { if (i !== j && Number.isFinite(b.R[i][j])) R[map[i]][map[j]] = b.R[i][j]; }));
    return { name: [a.name, b.name].filter(Boolean).join(" + "), vars: a.vars, roles: a.roles, R, shape: b.shape, D: a.D,
      nCorr: b.nCorr, notes: a.notes.concat(b.notes, ["Descriptives and correlations came from two tables and were matched by name."]) };
  }

  function parseTable(text) {
    const blocks = readRows(text);
    let cands = blocks.map(blockToCandidate).filter((c) => c.vars.length);
    if (cands.length === 2) {
      const [a, b] = cands, hasD = (c) => c.D > 0 || c.roles.length, hasR = (c) => c.nCorr > 0;
      const m = hasD(a) && !hasR(a) && hasR(b) && !hasD(b) ? mergeCandidates(a, b)
        : hasD(b) && !hasR(b) && hasR(a) && !hasD(a) ? mergeCandidates(b, a) : null;
      if (m) cands = [m];
    }
    return cands;
  }

  /* A candidate plus a choice of column roles into blueprint variables and a correlation matrix. */
  function candidateToParts(c, roles) {
    roles = roles || c.roles;
    const vars = c.vars.map((v) => {
      const out = { label: v.label, num: v.num };
      roles.forEach((role, j) => { if (["mean", "sd", "min", "max", "n"].includes(role) && Number.isFinite(v.desc[j])) out[role] = v.desc[j]; });
      return out;
    });
    return { vars, R: c.R.map((r) => r.slice()) };
  }

  Object.assign(M, { cleanText, parseNum, tokenize, splitLine, readHeader, readRows, parseTable, candidateToParts, keyOf });
})(typeof window !== "undefined" ? window : globalThis);
