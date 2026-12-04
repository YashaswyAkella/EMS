/* EMS · Make a dataset from a paper · marginal distributions: which shape each variable gets,
   how its parameters follow from the reported mean, SD, min and max, and its quantile function. */
(function (root) {
  "use strict";
  const M = root.EMSMake;
  const { normCdf, normInv, lgamma, betaInv } = M;

  const TYPES = {
    auto: "Auto (decide from the numbers)",
    normal: "Normal",
    lognormal: "Skewed, positive (lognormal)",
    zeros: "Many zeros, then skewed",
    bounded: "Between min and max (beta)",
    binary: "0/1 dummy",
    count: "Count 0, 1, 2, …",
    likert: "Rating scale (whole points)",
  };
  const DISCRETE = new Set(["binary", "count", "likert"]);
  const has = (v) => typeof v === "number" && isFinite(v);
  const fmt = (v) => (Math.abs(v) >= 100 ? v.toFixed(0) : Math.abs(v) >= 1 ? v.toFixed(2) : v.toPrecision(2));

  /* "Auto": a guess from the numbers alone. The page shows the guess so the student can overrule it. */
  function inferType(v) {
    const m = v.mean, s = v.sd, lo = v.min, hi = v.max;
    const unit = m > 0 && m < 1 && (!has(lo) || lo === 0) && (!has(hi) || hi === 1);
    if (!has(m)) return "normal";
    if (!has(s)) return unit ? "binary" : "normal"; // tables often print no SD ("N.A.") for dummies
    if (s <= 0) return "normal";
    if (unit) {
      // An SD that fits a 0/1 variable is weak evidence when the mean is extreme (for a mean of .01 almost
      // any SD near .1 fits), so there it also takes a 0–1 range or a label that says so.
      const sb = Math.sqrt(m * (1 - m));
      const cue = /dumm|indicator|binary|\b0\/1\b|=\s*1\b|\b1\s*=|\byes\b|whether/i.test(`${v.label || ""} ${v.name || ""}`);
      const sure = cue || (has(lo) && has(hi)) || (m >= 0.05 && m <= 0.95);
      if (sure && Math.abs(s - sb) <= 0.1 * sb + 0.006) return "binary";
    }
    if (/\b(number|count|no\.|#)/i.test(v.label || v.name || "") && (!has(lo) || lo >= 0) && m > 0 && s * s >= 0.8 * m && m < 500) return "count";
    if (has(lo) && has(hi) && hi > lo) {
      if (m <= lo || m >= hi || s * s >= (m - lo) * (hi - m)) return "normal";
      if (m - 3 * s >= lo && m + 3 * s <= hi) return "normal";
      if (hi - m > 3 * (m - lo) && s > 0.5 * (m - lo)) return "lognormal";
      return "bounded";
    }
    if (has(lo) && m > lo && m - lo < 2 * s) return "lognormal";
    return "normal";
  }

  function lognormalParams(meanAbove, sd) { // parameters of exp(mu + sig Z) with this mean and SD
    const s2 = Math.log(1 + (sd * sd) / (meanAbove * meanAbove));
    return { mu: Math.log(meanAbove) - s2 / 2, sig: Math.sqrt(s2) };
  }

  function discreteQuantile(cum, base) { // cum[k] = P(X <= base + k)
    return (u) => {
      let lo = 0, hi = cum.length - 1;
      while (lo < hi) { const mid = (lo + hi) >> 1; if (cum[mid] >= u) hi = mid; else lo = mid + 1; }
      return base + lo;
    };
  }

  /* Build the marginal for one variable. Returns {type, q(u), discrete, lo, hi, base, notes}. */
  function fitMarginal(v) {
    const notes = [];
    const auto = !v.type || v.type === "auto";
    let type = auto ? inferType(v) : v.type;
    const m = v.mean;
    let s = v.sd;
    let lo = has(v.min) ? v.min : NaN, hi = has(v.max) ? v.max : NaN;
    if (!has(m)) {
      notes.push("no mean given, so this column is standard normal (mean 0, SD 1)");
      return { type: "normal", q: (u) => normInv(u), discrete: false, lo: NaN, hi: NaN, mean: 0, sd: 1, notes };
    }
    if (!has(s) || s < 0) {
      if (type === "binary") {
        if (auto) notes.push("no SD given and the mean lies between 0 and 1, so this is treated as a 0/1 variable");
      } else {
        s = has(lo) && has(hi) && hi > lo ? (hi - lo) / 4 : m !== 0 ? Math.abs(m) / 2 : 1;
        notes.push("no SD given, so " + fmt(s) + " was assumed; enter the paper's SD in step 2 if it reports one");
      }
    }
    const out = { type, discrete: DISCRETE.has(type), lo, hi, mean: m, sd: s, base: NaN, notes };

    if (type === "lognormal") {
      let loc = has(lo) && lo < m ? lo : m > 0 ? 0 : m - 2 * s;
      if (has(lo) && lo >= m) notes.push("the minimum is not below the mean; the skewed shape starts at " + fmt(loc));
      if (!has(lo) && m <= 0) notes.push("a skewed positive shape needs a positive mean; it starts at " + fmt(loc));
      const { mu, sig } = lognormalParams(m - loc, s);
      out.base = loc;
      out.q = (u) => loc + Math.exp(mu + sig * normInv(u));
    } else if (type === "zeros") {
      const z0 = has(lo) ? lo : 0, ma = m - z0;
      if (!(ma > 0)) { notes.push("needs a mean above the minimum; switched to normal"); return fitMarginal({ ...v, type: "normal" }); }
      const bound = (s * s) / (s * s + ma * ma);
      let p0 = has(v.param) ? v.param : Math.min(0.5, 0.8 * bound);
      if (p0 >= bound) {
        p0 = 0.9 * bound;
        notes.push("share of zeros lowered to " + p0.toFixed(2) + " so that the mean and SD can both hold");
      }
      const mp = ma / (1 - p0), vp = (s * s + ma * ma) / (1 - p0) - mp * mp;
      const { mu, sig } = lognormalParams(mp, Math.sqrt(vp));
      out.base = z0; out.p0 = p0; out.lo = z0;
      out.q = (u) => (u <= p0 ? z0 : z0 + Math.exp(mu + sig * normInv((u - p0) / (1 - p0))));
    } else if (type === "bounded") {
      if (!(has(lo) && has(hi) && hi > lo && m > lo && m < hi)) {
        notes.push("needs a minimum and maximum around the mean; switched to normal");
        return fitMarginal({ ...v, type: "normal" });
      }
      const mm = (m - lo) / (hi - lo), vv = (s / (hi - lo)) ** 2;
      if (vv >= mm * (1 - mm)) {
        notes.push("the SD is too large for the range from min to max; switched to normal");
        return fitMarginal({ ...v, type: "normal", min: NaN, max: NaN });
      }
      const k = (mm * (1 - mm)) / vv - 1, a = mm * k, b = (1 - mm) * k;
      const Z0 = -8.5, STEP = 0.01, tab = new Float64Array(1701); // quantiles tabulated on a z grid
      for (let i = 0; i < tab.length; i++) tab[i] = lo + (hi - lo) * betaInv(normCdf(Z0 + i * STEP), a, b);
      out.q = (u) => {
        const z = Math.min(8.5, Math.max(-8.5, normInv(u)));
        const f = (z - Z0) / STEP, i = Math.min(tab.length - 2, Math.floor(f)), w = f - i;
        return tab[i] * (1 - w) + tab[i + 1] * w;
      };
    } else if (type === "binary") {
      let p = m;
      if (has(lo) && has(hi) && !(lo === 0 && hi === 1) && hi > lo) p = (m - lo) / (hi - lo);
      if (!(p > 0 && p < 1)) notes.push("a 0/1 variable needs a mean between 0 and 1");
      p = Math.min(0.9995, Math.max(0.0005, p));
      const sb = Math.sqrt(p * (1 - p));
      if (Math.abs(s - sb) > 0.1 * sb + 0.006) notes.push("the reported SD (" + fmt(s) + ") does not fit a 0/1 variable with this mean (" + fmt(sb) + ")");
      out.lo = 0; out.hi = 1; out.mean = p; out.sd = sb;
      out.q = (u) => (u > 1 - p ? 1 : 0);
    } else if (type === "count") {
      const base = has(lo) && lo > 0 ? Math.round(lo) : 0, mu = m - base, vr = s * s;
      if (!(mu > 0)) { notes.push("a count needs a mean above its minimum; switched to normal"); return fitMarginal({ ...v, type: "normal" }); }
      out.base = base; out.lo = base;
      if (mu > 500) { // large counts: a rounded skewed (or normal) shape is close enough and much faster
        const { mu: lm, sig } = lognormalParams(mu, s);
        out.q = (u) => base + Math.max(0, Math.round(Math.exp(lm + sig * normInv(u))));
      } else {
        let logpmf;
        if (vr > mu * 1.05) {
          const r = (mu * mu) / (vr - mu), pp = r / (r + mu), c = r * Math.log(pp) - lgamma(r), l1 = Math.log(1 - pp);
          logpmf = (k) => c + lgamma(k + r) - lgamma(k + 1) + k * l1;
          out.family = "negative binomial";
        } else {
          if (vr < mu * 0.95) notes.push("the SD is smaller than a Poisson count allows; Poisson used");
          const lmu = Math.log(mu);
          logpmf = (k) => -mu + k * lmu - lgamma(k + 1);
          out.family = "Poisson";
        }
        const cum = [];
        let acc = 0;
        for (let k = 0; k < 200000; k++) {
          acc += Math.exp(logpmf(k));
          cum.push(Math.min(acc, 1));
          if (acc >= 1 - 1e-12 && k > mu) break;
        }
        cum[cum.length - 1] = 1;
        out.q = discreteQuantile(cum, base);
      }
    } else if (type === "likert") {
      const L = has(lo) ? Math.round(lo) : 1;
      const K = has(v.param) ? Math.max(2, Math.round(v.param)) : has(hi) && hi > L ? Math.round(hi) - L + 1 : 7;
      const H = L + K - 1;
      let mt = Math.min(H - 0.01, Math.max(L + 0.01, m)), st = s;
      const smax = Math.sqrt((mt - L) * (H - mt)), fr = mt - Math.floor(mt), smin = Math.sqrt(fr * (1 - fr));
      if (st > 0.98 * smax) { st = 0.98 * smax; notes.push("SD lowered to " + fmt(st) + ", the most a " + L + "–" + H + " scale allows with this mean"); }
      if (st < smin * 1.02) { st = smin * 1.02; notes.push("SD raised to " + fmt(st) + ", the least whole-point answers allow with this mean"); }
      const probs = (a, b) => {
        const p = [];
        let prev = 0;
        for (let k = 0; k < K; k++) {
          const c = k === K - 1 ? 1 : normCdf((L + k + 0.5 - a) / b);
          p.push(c - prev); prev = c;
        }
        return p;
      };
      const moments = (p) => {
        let mu = 0, m2 = 0;
        p.forEach((pk, k) => { mu += pk * (L + k); m2 += pk * (L + k) ** 2; });
        return [mu, Math.sqrt(Math.max(0, m2 - mu * mu))];
      };
      const aFor = (b) => { // latent mean that gives the target mean, for a latent SD b
        let x0 = L - 10 * b - 5, x1 = H + 10 * b + 5;
        for (let i = 0; i < 80; i++) { const mid = (x0 + x1) / 2; if (moments(probs(mid, b))[0] < mt) x0 = mid; else x1 = mid; }
        return (x0 + x1) / 2;
      };
      let lb0 = -6, lb1 = 6;
      for (let i = 0; i < 60; i++) {
        const mid = (lb0 + lb1) / 2, b = Math.exp(mid);
        if (moments(probs(aFor(b), b))[1] < st) lb0 = mid; else lb1 = mid;
      }
      const b = Math.exp((lb0 + lb1) / 2), p = probs(aFor(b), b), cum = [];
      p.reduce((acc, pk) => { cum.push(acc + pk); return acc + pk; }, 0);
      cum[K - 1] = 1;
      out.lo = L; out.hi = H; out.base = L; out.points = K; out.probs = p;
      out.q = discreteQuantile(cum, L);
    } else {
      type = out.type = "normal";
      out.q = (u) => m + s * normInv(u);
    }
    if (type === "normal" && (has(lo) || has(hi))) {
      const below = has(lo) ? normCdf((lo - m) / s) : 0, above = has(hi) ? 1 - normCdf((hi - m) / s) : 0;
      if (below + above > 0.05) notes.push(Math.round(100 * (below + above)) + "% of a normal shape falls outside min–max and is cut off there; consider another type");
    }
    return out;
  }

  function clip(mg, x) {
    if (has(mg.lo) && x < mg.lo) return mg.lo;
    if (has(mg.hi) && x > mg.hi) return mg.hi;
    return x;
  }

  /* Values from latent standard normals: by probability (a random sample) or by rank (exact shape). */
  /* Values from latent normals. With byRank the observed rows get the shape's quantiles in the order of
     their latent values, so the shape is exact. Rows flagged in miss (1 = blank) stay empty (NaN). */
  function fromLatent(mg, z, byRank, miss) {
    const n = z.length, x = new Float64Array(n);
    if (!byRank) {
      for (let i = 0; i < n; i++) x[i] = miss && miss[i] ? NaN : clip(mg, mg.q(normCdf(z[i])));
      return x;
    }
    const idx = [];
    for (let i = 0; i < n; i++) if (miss && miss[i]) x[i] = NaN; else idx.push(i);
    idx.sort((a, b) => z[a] - z[b]);
    const m = idx.length;
    for (let s = 0; s < m;) { // tied latent values (variables fixed within a unit) share one value
      let e = s;
      while (e + 1 < m && z[idx[e + 1]] === z[idx[s]]) e++;
      const val = clip(mg, mg.q(((s + e) / 2 + 0.5) / m));
      for (let k = s; k <= e; k++) x[idx[k]] = val;
      s = e + 1;
    }
    return x;
  }

  /* Exact mean and SD for continuous shapes. Skewed shapes keep their floor (and their zeros): they are
     corrected with y = base + c (x - base)^g instead of a straight line. Discrete shapes are left alone. */
  function fixMoments(mg, x, target) {
    if (mg.discrete) return x;
    const T = { mean: target.mean, sd: target.sd };
    if (!(has(T.mean) && has(T.sd) && T.sd > 0)) return x;
    const n = x.length; // blank cells (NaN) stay blank; the moments are those of the observed values
    if (mg.type === "lognormal" || mg.type === "zeros") {
      const b = mg.base, d = Array.from(x, (v) => (v === v ? Math.max(0, v - b) : NaN));
      const tm = T.mean - b;
      if (!(tm > 0)) return x;
      const make = (g) => {
        let s = 0, k = 0;
        const y = d.map((v) => (v === v ? (v > 0 ? v ** g : 0) : NaN));
        for (const v of y) if (v === v) { s += v; k++; }
        const c = tm / (s / k);
        return y.map((v) => v * c);
      };
      const sdOf = (y) => M.describe(y).sd;
      let g0 = Math.log(0.25), g1 = Math.log(4);
      for (let i = 0; i < 50; i++) { const mid = (g0 + g1) / 2; if (sdOf(make(Math.exp(mid))) < T.sd) g0 = mid; else g1 = mid; }
      const y = make(Math.exp((g0 + g1) / 2));
      for (let i = 0; i < n; i++) x[i] = clip(mg, b + y[i]);
      return x;
    }
    for (let round = 0; round < 4; round++) {
      const d = M.describe(x);
      if (!(d.sd > 0)) break;
      for (let i = 0; i < n; i++) x[i] = clip(mg, T.mean + (T.sd * (x[i] - d.mean)) / d.sd);
    }
    return x;
  }

  function decimalsFor(v, mg) {
    if (mg && mg.discrete) return 0;
    if (has(v.decimals)) return Math.max(0, Math.min(8, Math.round(v.decimals)));
    const s = has(v.sd) && v.sd > 0 ? v.sd : 1;
    return Math.min(6, Math.max(2, 2 - Math.floor(Math.log10(s))));
  }

  Object.assign(M, { TYPES, DISCRETE, has, inferType, fitMarginal, fromLatent, fixMoments, decimalsFor, clip });
})(typeof window !== "undefined" ? window : globalThis);
