/* EMS · Make a dataset from a paper · the generator (a Gaussian copula, also called NORTA) and the checks.
   Each column gets its own shape (make-dist.js); the latent normal correlations are tuned until the
   generated columns show the paper's correlations. */
(function (root) {
  "use strict";
  const M = root.EMSMake;
  const { has } = M;
  const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
  const CAP = 0.9995; // largest latent correlation the tuning may use
  const transpose = (A) => A[0].map((_, j) => A.map((r) => r[j]));

  function matMul(A, B) {
    return A.map((r) => B[0].map((_, j) => r.reduce((s, v, k) => s + v * B[k][j], 0)));
  }

  function lowerInverse(C) {
    const p = C.length, X = M.zeros(p);
    for (let j = 0; j < p; j++) {
      X[j][j] = 1 / C[j][j];
      for (let i = j + 1; i < p; i++) {
        let s = 0;
        for (let k = j; k < i; k++) s += C[i][k] * X[k][j];
        X[i][j] = -s / C[i][i];
      }
    }
    return X;
  }

  function normalCols(rng, p, n) {
    return Array.from({ length: p }, () => {
      const c = new Float64Array(n);
      for (let i = 0; i < n; i++) c[i] = rng.normal();
      return c;
    });
  }

  function mixCols(cols, T) { // out_j = sum_k cols_k * T[k][j]
    const n = cols[0].length;
    return T[0].map((_, j) => {
      const o = new Float64Array(n);
      for (let k = 0; k < cols.length; k++) {
        const t = T[k][j], c = cols[k];
        if (t !== 0) for (let i = 0; i < n; i++) o[i] += c[i] * t;
      }
      return o;
    });
  }

  /* Centre the columns in place and return W such that the columns times W have identity covariance. */
  function whitener(cols) {
    const p = cols.length, n = cols[0].length;
    for (const c of cols) {
      let s = 0;
      for (let i = 0; i < n; i++) s += c[i];
      s /= n;
      for (let i = 0; i < n; i++) c[i] -= s;
    }
    if (n <= p + 1) return M.identity(p);
    const S = M.zeros(p);
    for (let a = 0; a < p; a++) for (let b = 0; b <= a; b++) {
      let s = 0;
      const ca = cols[a], cb = cols[b];
      for (let i = 0; i < n; i++) s += ca[i] * cb[i];
      S[a][b] = S[b][a] = s / (n - 1);
    }
    const C = M.cholesky(S);
    return C ? transpose(lowerInverse(C)) : M.identity(p);
  }

  function safeCorr(L) {
    const C = M.cholesky(L);
    if (C) return { L, C };
    const Lp = M.nearestCorr(L, { eps: 1e-6 }).matrix;
    return { L: Lp, C: M.cholesky(Lp) || M.cholesky(M.makePD(Lp, 1e-4)) };
  }

  /* ---------- the rows: a cross-section, or a (possibly unbalanced) panel ---------- */
  function buildLayout(design, rng, warnings) {
    if (design.layout !== "panel") {
      const n = Math.max(3, Math.round(design.n || 0));
      return { panel: false, n, unit: null, period: null };
    }
    const U = Math.max(2, Math.round(design.units || 0)), T = Math.max(1, Math.round(design.periods || 0));
    const full = U * T, minLen = T >= 3 ? 2 : 1;
    let n = has(design.n) && design.n > 0 ? Math.round(design.n) : full;
    if (n > full) { warnings.push(`N (${n}) is larger than units × periods (${full}); the panel is balanced with ${full} rows.`); n = full; }
    if (n < U * minLen) { warnings.push(`N (${n}) is too small for ${U} units; it was raised to ${U * minLen}.`); n = U * minLen; }
    const start = new Int32Array(U), end = new Int32Array(U).fill(T - 1), open = Array.from({ length: U }, (_, i) => i);
    for (let k = full - n; k > 0 && open.length;) { // unbalanced: units enter late or leave early
      const pick = rng.int(open.length), u = open[pick];
      if (rng() < 0.5) start[u]++; else end[u]--;
      k--;
      if (end[u] - start[u] + 1 <= minLen) { open[pick] = open[open.length - 1]; open.pop(); }
    }
    const unit = [], period = [];
    for (let u = 0; u < U; u++) for (let t = start[u]; t <= end[u]; t++) { unit.push(u); period.push(t); }
    return { panel: true, n: unit.length, units: U, periods: T, unit: Int32Array.from(unit), period: Int32Array.from(period) };
  }

  /* ---------- latent normals with a given correlation matrix ---------- */
  function crossBase(rng, p, n, exact) {
    const G = normalCols(rng, p, n);
    return { G, W: exact ? whitener(G) : M.identity(p) };
  }

  function latentCross(base, L) {
    const { C } = safeCorr(L);
    return mixCols(base.G, matMul(base.W, transpose(C)));
  }

  function panelBase(rng, p, layout, fixed, persistence, exact) {
    const tv = fixed.map((f, j) => (f ? -1 : j)).filter((j) => j >= 0);
    const A = normalCols(rng, p, layout.units);
    const E = normalCols(rng, tv.length, layout.n), phi = clamp(persistence || 0, 0, 0.99), w = Math.sqrt(1 - phi * phi);
    for (const c of E) for (let i = 1; i < layout.n; i++) { // AR(1) within each unit's spell
      if (layout.unit[i] === layout.unit[i - 1]) c[i] = phi * c[i - 1] + w * c[i];
    }
    return { A, E, tv, WA: exact ? whitener(A) : M.identity(p), WE: tv.length ? (exact ? whitener(E) : M.identity(tv.length)) : null };
  }

  /* Exact pooled correlations for a panel: re-colour the latent columns. Variables fixed within a unit go
     first, so the triangular transform mixes them only with each other and they stay fixed. */
  function recolor(Z, L, fixed) {
    const order = fixed.map((f, j) => [f ? 0 : 1, j]).sort((a, b) => a[0] - b[0] || a[1] - b[1]).map((x) => x[1]);
    const cols = order.map((j) => Z[j]);
    const W = whitener(cols);
    const C = safeCorr(order.map((i) => order.map((j) => L[i][j]))).C;
    const out = mixCols(cols, matMul(W, transpose(C)));
    const res = new Array(Z.length);
    order.forEach((j, k) => { res[j] = out[k]; });
    return res;
  }

  function latentPanel(base, L, fixed, icc, layout, exact) {
    const p = L.length, si = Math.sqrt(icc);
    const Lb = L.map((r, i) => r.map((v, j) => {
      if (i === j) return 1;
      if (fixed[i] !== fixed[j]) return clamp(v / si, -CAP, CAP);
      return v;
    }));
    // Fixed variables go first in the triangular transform, so their unit-level values depend only on the
    // correlations among themselves and stay put while the tuning moves the other pairs.
    const order = fixed.map((f, j) => [f ? 0 : 1, j]).sort((x, y) => x[0] - y[0] || x[1] - y[1]).map((x) => x[1]);
    const AoutO = mixCols(base.A, matMul(base.WA, transpose(safeCorr(order.map((i) => order.map((j) => Lb[i][j]))).C)));
    const Aout = new Array(p);
    order.forEach((j, k) => { Aout[j] = AoutO[k]; });
    let Eout = null;
    if (base.tv.length) {
      const Lw = base.tv.map((i) => base.tv.map((j) => L[i][j]));
      Eout = mixCols(base.E, matMul(base.WE, transpose(safeCorr(Lw).C)));
    }
    const a = Math.sqrt(icc), b = Math.sqrt(1 - icc), unit = layout.unit;
    const Z = Array.from({ length: p }, (_, j) => {
      const z = new Float64Array(layout.n), Aj = Aout[j];
      if (fixed[j]) for (let i = 0; i < layout.n; i++) z[i] = Aj[unit[i]];
      else {
        const Ej = Eout[base.tv.indexOf(j)];
        for (let i = 0; i < layout.n; i++) z[i] = a * Aj[unit[i]] + b * Ej[i];
      }
      return z;
    });
    return exact ? recolor(Z, L, fixed) : Z;
  }

  /* ---------- tune the latent correlations until the generated columns hit the targets ----------
     One safeguarded secant search per pair: each pair keeps a bracket of latent values known to give too
     low and too high a correlation, and a step that would leave the bracket bisects it instead. */
  function tune(R, margs, targets, makeLatent, { start, maxIt = 12, tol = 0.002, fix = true, lam, miss } = {}) {
    const p = R.length, trace = [], frozen = new Set(), pulled = new Map();
    const lo = R.map((r) => r.map(() => -CAP)), hi = R.map((r) => r.map(() => CAP));
    let L = M.copyM(start || R), prevL = null, prevR = null, best = null;
    for (let it = 0; it <= maxIt; it++) {
      const used = safeCorr(L).L;
      // A pair that the positive-definite repair keeps pulling back cannot reach its target with these
      // shapes. Freeze the worst such pair (one per round) so the other pairs can still converge.
      let bi = -1, bj = -1, bd = 0.002;
      for (let i = 0; i < p; i++) for (let j = 0; j < i; j++) {
        const k = i * p + j, d = Math.abs(L[i][j] - used[i][j]);
        pulled.set(k, d > 0.002 ? (pulled.get(k) || 0) + 1 : 0);
        if (it >= 3 && !frozen.has(k) && pulled.get(k) >= 2 && d > bd) { bd = d; bi = i; bj = j; }
      }
      if (bi >= 0) frozen.add(bi * p + bj);
      const Z = makeLatent(used);
      const X = margs.map((mg, j) => {
        const x = M.fromLatent(mg, Z[j], true, miss && miss[j]);
        return fix ? M.fixMoments(mg, x, targets[j]) : x;
      });
      const Rh = M.corrMatrix(X);
      let err = 0, errFree = 0, sum = 0, wi = 0, wj = 0;
      for (let i = 0; i < p; i++) for (let j = 0; j < i; j++) {
        const e = Math.abs(R[i][j] - Rh[i][j]) || 0;
        sum += e;
        if (e > err) { err = e; wi = i; wj = j; }
        if (!frozen.has(i * p + j)) errFree = Math.max(errFree, e);
      }
      const score = errFree + sum / Math.max(1, (p * (p - 1)) / 2);
      trace.push([+err.toFixed(4), wi, wj, +used[wi][wj].toFixed(4), +Rh[wi][wj].toFixed(4), frozen.size]);
      if (!best || score < best.score) best = { X, Rh, L: used, err, errFree, score, it, frozenNow: [...frozen] };
      if (errFree < tol || p < 2 || it === maxIt) break;
      const Ln = M.copyM(used);
      for (let i = 0; i < p; i++) for (let j = 0; j < i; j++) {
        if (frozen.has(i * p + j)) continue;
        const e = R[i][j] - Rh[i][j], u = used[i][j];
        if (!(Math.abs(e) > tol / 2)) continue;
        if (e > 0) lo[i][j] = Math.max(lo[i][j], u); else hi[i][j] = Math.min(hi[i][j], u);
        if (hi[i][j] - lo[i][j] < 0.002) { // the other pairs moved this pair's curve: start a new bracket here
          lo[i][j] = e > 0 ? u : -CAP; hi[i][j] = e > 0 ? CAP : u;
        }
        let slope = lam ? Math.max(0.15, lam[i] * lam[j]) : 1;
        if (prevL) {
          const dl = u - prevL[i][j], dr = Rh[i][j] - prevR[i][j];
          if (Math.abs(dl) > 0.002 && dr / dl > 0.05) slope = dr / dl;
        }
        let c = u + e / slope;
        if (!(c > lo[i][j] && c < hi[i][j])) c = (lo[i][j] + hi[i][j]) / 2;
        Ln[i][j] = Ln[j][i] = c;
      }
      prevL = used; prevR = Rh; L = Ln;
    }
    best.trace = trace;
    best.frozen = best.frozenNow.map((k) => [Math.floor(k / p), k % p]);
    return best;
  }

  /* Range of correlations two shapes allow (same-order and reverse-order pairing of their quantiles). */
  function feasibleRange(margs, n = 4000) {
    const grids = margs.map((mg) => Float64Array.from({ length: n }, (_, k) => M.clip(mg, mg.q((k + 0.5) / n))));
    const zg = Float64Array.from({ length: n }, (_, k) => M.normInv((k + 0.5) / n));
    const lam = grids.map((g) => M.corrPair(zg, g) || 0.15);
    const p = margs.length, lo = M.zeros(p), hi = M.zeros(p);
    for (let i = 0; i < p; i++) for (let j = 0; j < i; j++) {
      const rev = grids[j].slice().reverse();
      hi[i][j] = hi[j][i] = M.corrPair(grids[i], grids[j]);
      lo[i][j] = lo[j][i] = M.corrPair(grids[i], rev);
    }
    return { lo, hi, lam };
  }

  /* ---------- the whole pipeline: a normalised blueprint in, columns and diagnostics out ---------- */
  function generate(bp) {
    const t0 = Date.now(), warnings = [], adjustments = [];
    const vars = bp.variables, p = vars.length, set = bp.settings || {};
    const seed = set.seed === undefined || set.seed === null || set.seed === "" ? "ems" : String(set.seed);
    const exact = set.exact !== false, rng = M.makeRng(seed);
    if (!p) throw new Error("Add at least one variable.");
    const names = vars.map((v) => v.name);
    const margs = vars.map((v) => M.fitMarginal(v));
    const targets = vars.map((v, j) => ({ mean: margs[j].discrete ? NaN : v.mean, sd: margs[j].discrete ? NaN : v.sd }));

    // 1. the target correlations: missing ones become 0, impossible ones are moved into range
    const R0 = bp.correlations, R = M.identity(p);
    let missing = 0;
    for (let i = 0; i < p; i++) for (let j = 0; j < i; j++) {
      const v = R0 && R0[i] ? R0[i][j] : NaN;
      if (has(v)) R[i][j] = R[j][i] = clamp(v, -0.999, 0.999);
      else missing++;
    }
    if (missing) warnings.push(`${missing} correlation${missing > 1 ? "s were" : " was"} not given and ${missing > 1 ? "are" : "is"} set to 0.`);
    const range = feasibleRange(margs);
    for (let i = 0; i < p; i++) for (let j = 0; j < i; j++) {
      const a = range.lo[i][j] + 0.01, b = range.hi[i][j] - 0.01;
      if (R[i][j] > b || R[i][j] < a) {
        const to = clamp(R[i][j], a, b);
        adjustments.push({ i, j, from: R[i][j], to, why: "shape" });
        R[i][j] = R[j][i] = to;
      }
    }
    // Only a set that cannot hold (or almost cannot) is repaired; the repair keeps a small margin so the
    // latent correlations have room to differ from the targets.
    const nc = M.minEig(R) < 0.001 ? M.nearestCorr(R, { eps: 0.02 }) : { changed: false, minEigBefore: M.minEig(R), maxChange: 0 };
    let psd = { ok: !nc.changed, minEig: nc.minEigBefore, maxChange: nc.maxChange };
    if (nc.changed) {
      for (let i = 0; i < p; i++) for (let j = 0; j < i; j++) {
        if (Math.abs(nc.matrix[i][j] - R[i][j]) >= 0.005) adjustments.push({ i, j, from: R[i][j], to: nc.matrix[i][j], why: "together" });
      }
      for (let i = 0; i < p; i++) for (let j = 0; j < i; j++) R[i][j] = R[j][i] = nc.matrix[i][j];
    }

    // 2. tune the latent correlations on a large sample of independent rows
    const nCal = Math.max(4000, Math.min(20000, Math.floor(300000 / p)));
    const cal = crossBase(M.makeRng(seed + "|calibration"), p, nCal, true);
    const calFit = tune(R, margs, targets, (L) => latentCross(cal, L), { fix: false, lam: range.lam });

    // 3. the actual rows
    const layout = buildLayout(bp.design || {}, rng, warnings);
    const design = bp.design || {};
    const fixed = vars.map((v) => !!(layout.panel && v.fixed));
    const icc = clamp(has(design.icc) ? design.icc : 0.6, 0.01, 0.99);
    let makeLatent;
    if (layout.panel) {
      const base = panelBase(rng, p, layout, fixed, has(design.persistence) ? design.persistence : 0.5, exact);
      makeLatent = (L) => latentPanel(base, L, fixed, icc, layout, exact);
    } else {
      const base = crossBase(rng, p, layout.n, exact);
      makeLatent = (L) => latentCross(base, L);
    }
    // 4. blank cells, so each variable keeps the paper's N. They are chosen completely at random and
    //    before the fit, so in exact mode the observed values still hit the targets.
    const nMissing = vars.map(() => 0), miss = vars.map(() => null);
    if (set.missing !== false) {
      const mr = M.makeRng(seed + "|missing");
      vars.forEach((v, j) => {
        if (!has(v.n) || v.n >= layout.n || v.n < 3) return;
        const k = layout.n - Math.round(v.n), idx = Array.from({ length: layout.n }, (_, i) => i), m = new Uint8Array(layout.n);
        for (let s = 0; s < k; s++) { const r = s + mr.int(layout.n - s); [idx[s], idx[r]] = [idx[r], idx[s]]; m[idx[s]] = 1; }
        miss[j] = m; nMissing[j] = k;
      });
    }

    let X, used, trace = calFit.trace, frozen = calFit.frozen;
    if (exact) {
      const fit = tune(R, margs, targets, makeLatent, { start: calFit.L, maxIt: 15, tol: 0.002, lam: range.lam, miss });
      X = fit.X; used = fit.L; trace = fit.trace; frozen = fit.frozen;
    } else {
      used = calFit.L;
      const Z = makeLatent(used);
      X = margs.map((mg, j) => M.fromLatent(mg, Z[j], false, miss[j]));
    }

    const achieved = X.map((x) => M.describe(x));
    const result = {
      bp, names, margs, columns: X, layout, warnings, adjustments, psd, exact,
      targetR: R0, usedR: R, achievedR: M.corrMatrix(X), latentR: used, achieved, nMissing,
      seconds: (Date.now() - t0) / 1000, trace, calTrace: calFit.trace, frozen,
    };
    result.results = checkResults(bp, result);
    return result;
  }

  /* ---------- do the synthetic data reproduce the paper's key result signs? ---------- */
  const INTER = /\s*(?:×|\*|·|\bx\b|:)\s*/i;

  function checkResults(bp, res) {
    const out = [], rows = (bp.results || []).filter((r) => r.outcome && r.predictor);
    const col = (name) => { const j = res.names.indexOf(name); return j >= 0 ? res.columns[j] : null; };
    const outcomes = [...new Set(rows.map((r) => r.outcome))];
    for (const y of outcomes) {
      const yc = col(y);
      const mine = rows.filter((r) => r.outcome === y);
      if (!yc) { mine.forEach((r) => out.push({ ...r, status: "unknown", why: `No variable called “${y}”.` })); continue; }
      const terms = [], termOf = {}, partsOf = new Map();
      const addTerm = (key, parts) => { if (!(key in termOf)) { termOf[key] = terms.length; terms.push(parts); } };
      for (const r of mine) {
        const parts = r.predictor.split(INTER).map((s) => s.trim()).filter(Boolean);
        partsOf.set(r, parts);
        parts.forEach((pt) => addTerm(pt, [pt]));
        if (parts.length > 1) addTerm(parts.join(" × "), parts);
      }
      if ((bp.settings || {}).controls === "all") res.names.forEach((nm) => { if (nm !== y && !outcomes.includes(nm)) addTerm(nm, [nm]); });
      const bad = terms.flat().filter((nm) => !col(nm));
      const X = terms.filter((t) => t.every((nm) => col(nm))).map((t) => {
        if (t.length === 1) return col(t[0]);
        const c = new Float64Array(yc.length).fill(1); // product of mean-centred parts, so main effects are at the means
        t.forEach((nm) => { const v = col(nm), mu = M.describe(v).mean; for (let i = 0; i < c.length; i++) c[i] *= v[i] - mu; });
        return c;
      });
      const kept = terms.filter((t) => t.every((nm) => col(nm)));
      const fit = X.length ? M.ols(yc, X, res.layout && res.layout.panel ? res.layout.unit : null) : null; // a panel's rows cluster by unit
      for (const r of mine) {
        const parts = partsOf.get(r), key = parts.join(" × ");
        const k = kept.findIndex((t) => t.join(" × ") === key);
        const base = { outcome: r.outcome, predictor: r.predictor, sign: r.sign, note: r.note || "" };
        if (bad.length && k < 0) { out.push({ ...base, status: "unknown", why: `No variable called “${bad[0]}”.` }); continue; }
        if (!fit || k < 0) { out.push({ ...base, status: "unknown", why: "The regression could not be estimated." }); continue; }
        const b = fit.coef[k], t = fit.t[k], inter = parts.length > 1;
        const r1 = inter ? NaN : M.corrPair(yc, col(parts[0]));
        const want = r.sign === "+" ? 1 : r.sign === "-" || r.sign === "−" ? -1 : 0;
        let status, why;
        if (want === 0) {
          status = Math.abs(t) < 1.96 ? "match" : "differs";
          why = status === "match" ? "Not significant, as in the paper." : "Significant here, while the paper reports no effect.";
        } else if (Math.sign(b) === want) {
          status = Math.abs(t) >= 1.96 ? "match" : "weak";
          why = status === "match" ? "Same sign, significant." : "Same sign, but not significant at this N.";
        } else if (inter) {
          status = "differs";
          why = "A correlation table says nothing about interactions, so none is built in. " + (Math.abs(t) >= 1.96
            ? "This estimate comes from the variables' shapes: skewed, bounded and 0/1 variables are not related along straight lines, and a product term picks that up."
            : "The estimate is not significant here.");
        } else if (Math.sign(r1) === want) {
          status = "differs";
          why = "The simple correlation has the paper's sign, but holding the other predictors fixed flips it. The paper's model must contain something the table does not show (fixed effects, lags, instruments, a different sample).";
        } else {
          status = "differs";
          why = "Even the simple correlation in the table has the other sign. The paper's estimate comes from its model, not from the correlations it reports.";
        }
        if (inter && status !== "differs") why += " (Note: no interaction is built in. A product term can still pick up the curvature that skewed, bounded or 0/1 variables bring, so this agreement says little about the paper's result.)";
        out.push({ ...base, status, why, coef: b, t, r: r1, n: fit.n, clusters: fit.clusters, model: kept.map((t2) => t2.join(" × ")) });
      }
    }
    return out;
  }

  /* How the result check treated a panel's repeated rows: every model clustered by unit ("all"), "some", "none"
     (too few units for the cluster estimator), or "na" when no unit has more than one row. */
  function clusterState(res) {
    const L = res.layout, done = (res.results || []).filter((r) => has(r.coef));
    if (!L || !L.panel || !(L.n > L.units) || !done.length) return "na";
    const k = done.filter((r) => r.clusters > 0).length;
    return k === done.length ? "all" : k ? "some" : "none";
  }

  Object.assign(M, { VERSION: "1.0", buildLayout, feasibleRange, tune, generate, checkResults, clusterState });
})(typeof window !== "undefined" ? window : globalThis);
