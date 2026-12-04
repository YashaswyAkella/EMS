/* EMS · Make a dataset from a paper · numerical routines (no DOM).
   Part of https://github.com/yashaswyakella/EMS (MIT licence). Everything runs in the browser. */
(function (root) {
  "use strict";
  const M = (root.EMSMake = root.EMSMake || {});

  /* ---------- seeded random numbers: sfc32 seeded with a cyrb128 hash of the seed text ---------- */
  function seedState(seed) {
    const s = String(seed);
    let h1 = 1779033703, h2 = 3144134277, h3 = 1013904242, h4 = 2773480762;
    for (let i = 0; i < s.length; i++) {
      const k = s.charCodeAt(i);
      h1 = h2 ^ Math.imul(h1 ^ k, 597399067);
      h2 = h3 ^ Math.imul(h2 ^ k, 2869860233);
      h3 = h4 ^ Math.imul(h3 ^ k, 951274213);
      h4 = h1 ^ Math.imul(h4 ^ k, 2716044179);
    }
    h1 = Math.imul(h3 ^ (h1 >>> 18), 597399067);
    h2 = Math.imul(h4 ^ (h2 >>> 22), 2869860233);
    h3 = Math.imul(h1 ^ (h3 >>> 17), 951274213);
    h4 = Math.imul(h2 ^ (h4 >>> 19), 2716044179);
    h1 ^= h2 ^ h3 ^ h4; h2 ^= h1; h3 ^= h1; h4 ^= h1;
    return [h1 >>> 0, h2 >>> 0, h3 >>> 0, h4 >>> 0];
  }

  function makeRng(seed) {
    let [a, b, c, d] = seedState(seed);
    const next = function () {
      a >>>= 0; b >>>= 0; c >>>= 0; d >>>= 0;
      let t = (a + b) | 0;
      a = b ^ (b >>> 9);
      b = (c + (c << 3)) | 0;
      c = (c << 21) | (c >>> 11);
      d = (d + 1) | 0;
      t = (t + d) | 0;
      c = (c + t) | 0;
      return ((t >>> 0) + 0.5) / 4294967296; // strictly inside (0, 1)
    };
    for (let i = 0; i < 20; i++) next();
    let spare = null;
    next.normal = function () { // Marsaglia polar method
      if (spare !== null) { const s = spare; spare = null; return s; }
      let u, v, s;
      do { u = 2 * next() - 1; v = 2 * next() - 1; s = u * u + v * v; } while (s >= 1 || s === 0);
      const f = Math.sqrt(-2 * Math.log(s) / s);
      spare = v * f;
      return u * f;
    };
    next.int = (n) => Math.floor(next() * n);
    return next;
  }

  /* ---------- normal distribution ---------- */
  function normCdf(x) { // Hart (1968) double-precision algorithm, as given by West (2005)
    const z = Math.abs(x);
    let c = 0;
    if (z <= 37) {
      const e = Math.exp(-z * z / 2);
      if (z < 7.07106781186547) {
        let n = 3.52624965998911e-2 * z + 0.700383064443688;
        n = n * z + 6.37396220353165; n = n * z + 33.912866078383; n = n * z + 112.079291497871;
        n = n * z + 221.213596169931; n = n * z + 220.206867912376;
        let d = 8.83883476483184e-2 * z + 1.75566716318264;
        d = d * z + 16.064177579207; d = d * z + 86.7807322029461; d = d * z + 296.564248779674;
        d = d * z + 637.333633378831; d = d * z + 793.826512519948; d = d * z + 440.413735824752;
        c = e * n / d;
      } else {
        let f = z + 0.65; f = z + 4 / f; f = z + 3 / f; f = z + 2 / f; f = z + 1 / f;
        c = e / f / 2.506628274631;
      }
    }
    return x <= 0 ? c : 1 - c;
  }

  const IA = [-3.969683028665376e1, 2.209460984245205e2, -2.759285104469687e2, 1.38357751867269e2, -3.066479806614716e1, 2.506628277459239];
  const IB = [-5.447609879822406e1, 1.615858368580409e2, -1.556989798598866e2, 6.680131188771972e1, -1.328068155288572e1];
  const IC = [-7.784894002430293e-3, -3.223964580411365e-1, -2.400758277161838, -2.549732539343734, 4.374664141464968, 2.938163982698783];
  const ID = [7.784695709041462e-3, 3.224671290700398e-1, 2.445134137142996, 3.754408661907416];

  function normInv(p) { // Acklam's rational approximation plus one Halley step
    if (!(p > 0)) return -Infinity;
    if (!(p < 1)) return Infinity;
    if (p > 0.5) return -normInv(1 - p);
    let x;
    if (p < 0.02425) {
      const q = Math.sqrt(-2 * Math.log(p));
      x = (((((IC[0] * q + IC[1]) * q + IC[2]) * q + IC[3]) * q + IC[4]) * q + IC[5]) /
          ((((ID[0] * q + ID[1]) * q + ID[2]) * q + ID[3]) * q + 1);
    } else {
      const q = p - 0.5, r = q * q;
      x = (((((IA[0] * r + IA[1]) * r + IA[2]) * r + IA[3]) * r + IA[4]) * r + IA[5]) * q /
          (((((IB[0] * r + IB[1]) * r + IB[2]) * r + IB[3]) * r + IB[4]) * r + 1);
    }
    const e = normCdf(x) - p;
    const u = e * Math.sqrt(2 * Math.PI) * Math.exp(x * x / 2);
    return x - u / (1 + x * u / 2);
  }

  /* ---------- special functions ---------- */
  const LG = [0.99999999999980993, 676.5203681218851, -1259.1392167224028, 771.32342877765313,
    -176.61502916214059, 12.507343278686905, -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7];

  function lgamma(x) { // Lanczos approximation
    if (x < 0.5) return Math.log(Math.PI / Math.abs(Math.sin(Math.PI * x))) - lgamma(1 - x);
    x -= 1;
    let a = LG[0];
    const t = x + 7.5;
    for (let i = 1; i < 9; i++) a += LG[i] / (x + i);
    return 0.5 * Math.log(2 * Math.PI) + (x + 0.5) * Math.log(t) - t + Math.log(a);
  }

  function betacf(a, b, x) { // continued fraction for the incomplete beta function (modified Lentz)
    const FPMIN = 1e-300, qab = a + b, qap = a + 1, qam = a - 1;
    let c = 1, d = 1 - qab * x / qap;
    if (Math.abs(d) < FPMIN) d = FPMIN;
    d = 1 / d;
    let h = d;
    for (let m = 1; m <= 400; m++) {
      const m2 = 2 * m;
      let aa = m * (b - m) * x / ((qam + m2) * (a + m2));
      d = 1 + aa * d; if (Math.abs(d) < FPMIN) d = FPMIN;
      c = 1 + aa / c; if (Math.abs(c) < FPMIN) c = FPMIN;
      d = 1 / d; h *= d * c;
      aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2));
      d = 1 + aa * d; if (Math.abs(d) < FPMIN) d = FPMIN;
      c = 1 + aa / c; if (Math.abs(c) < FPMIN) c = FPMIN;
      d = 1 / d;
      const del = d * c;
      h *= del;
      if (Math.abs(del - 1) < 3e-15) break;
    }
    return h;
  }

  function betaI(a, b, x) { // regularized incomplete beta I_x(a, b)
    if (x <= 0) return 0;
    if (x >= 1) return 1;
    const lbt = lgamma(a + b) - lgamma(a) - lgamma(b) + a * Math.log(x) + b * Math.log(1 - x);
    if (x < (a + 1) / (a + b + 2)) return Math.exp(lbt) * betacf(a, b, x) / a;
    return 1 - Math.exp(lbt) * betacf(b, a, 1 - x) / b;
  }

  function betaInv(p, a, b) { // bisection on the logit scale, so tiny and huge quantiles both resolve
    if (p <= 0) return 0;
    if (p >= 1) return 1;
    let lo = -60, hi = 60;
    for (let i = 0; i < 90; i++) {
      const mid = (lo + hi) / 2, x = 1 / (1 + Math.exp(-mid));
      if (betaI(a, b, x) < p) lo = mid; else hi = mid;
      if (hi - lo < 1e-11) break;
    }
    return 1 / (1 + Math.exp(-(lo + hi) / 2));
  }

  /* ---------- linear algebra (small dense symmetric matrices as arrays of rows) ---------- */
  const zeros = (n, m = n) => Array.from({ length: n }, () => new Array(m).fill(0));
  const identity = (n) => zeros(n).map((r, i) => { r[i] = 1; return r; });
  const copyM = (A) => A.map((r) => r.slice());

  function eigSym(Ain) { // cyclic Jacobi; returns eigenvalues and eigenvectors (as columns of V)
    const n = Ain.length, A = copyM(Ain), V = identity(n);
    for (let sweep = 0; sweep < 100; sweep++) {
      let off = 0, tot = 0;
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const s = A[i][j] * A[i][j]; tot += s; if (i !== j) off += s; }
      if (off <= 1e-26 * Math.max(tot, 1e-300)) break;
      for (let p = 0; p < n - 1; p++) {
        for (let q = p + 1; q < n; q++) {
          const apq = A[p][q];
          if (Math.abs(apq) < 1e-300) continue;
          const theta = (A[q][q] - A[p][p]) / (2 * apq);
          const t = (theta >= 0 ? 1 : -1) / (Math.abs(theta) + Math.sqrt(theta * theta + 1));
          const c = 1 / Math.sqrt(t * t + 1), s = t * c;
          for (let k = 0; k < n; k++) {
            const akp = A[k][p], akq = A[k][q];
            A[k][p] = c * akp - s * akq; A[k][q] = s * akp + c * akq;
          }
          for (let k = 0; k < n; k++) {
            const apk = A[p][k], aqk = A[q][k];
            A[p][k] = c * apk - s * aqk; A[q][k] = s * apk + c * aqk;
          }
          for (let k = 0; k < n; k++) {
            const vkp = V[k][p], vkq = V[k][q];
            V[k][p] = c * vkp - s * vkq; V[k][q] = s * vkp + c * vkq;
          }
        }
      }
    }
    return { values: A.map((r, i) => r[i]), vectors: V };
  }

  function fromEig(values, V) { // V diag(values) V'
    const n = values.length, out = zeros(n);
    for (let i = 0; i < n; i++) for (let j = i; j < n; j++) {
      let s = 0;
      for (let k = 0; k < n; k++) s += V[i][k] * values[k] * V[j][k];
      out[i][j] = out[j][i] = s;
    }
    return out;
  }

  const minEig = (A) => Math.min(...eigSym(A).values);

  function cholesky(A) { // lower-triangular L with A = L L'; null if A is not positive definite
    const n = A.length, L = zeros(n);
    for (let i = 0; i < n; i++) {
      for (let j = 0; j <= i; j++) {
        let s = A[i][j];
        for (let k = 0; k < j; k++) s -= L[i][k] * L[j][k];
        if (i === j) {
          if (!(s > 1e-12)) return null;
          L[i][i] = Math.sqrt(s);
        } else L[i][j] = s / L[j][j];
      }
    }
    return L;
  }

  function toUnitDiag(C) {
    const d = C.map((r, i) => Math.sqrt(Math.max(r[i], 1e-300)));
    return C.map((r, i) => r.map((v, j) => (i === j ? 1 : v / (d[i] * d[j]))));
  }

  function makePD(C, eps = 1e-6) { // clip eigenvalues at eps and restore the unit diagonal
    const { values, vectors } = eigSym(C);
    return toUnitDiag(fromEig(values.map((v) => Math.max(v, eps)), vectors));
  }

  /* Nearest correlation matrix (Higham 2002): alternating projections with Dykstra's correction. */
  function nearestCorr(A, { tol = 1e-8, maxit = 300, eps = 1e-6 } = {}) {
    const n = A.length;
    const before = minEig(A);
    if (before >= eps) return { matrix: copyM(A), changed: false, minEigBefore: before, maxChange: 0 };
    let Y = copyM(A), dS = zeros(n);
    for (let it = 0; it < maxit; it++) {
      const R = Y.map((r, i) => r.map((v, j) => v - dS[i][j]));
      const { values, vectors } = eigSym(R);
      const X = fromEig(values.map((v) => Math.max(v, 0)), vectors);
      dS = X.map((r, i) => r.map((v, j) => v - R[i][j]));
      let diff = 0, norm = 0;
      const Yn = X.map((r, i) => r.map((v, j) => (i === j ? 1 : v)));
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { diff += (Yn[i][j] - Y[i][j]) ** 2; norm += Yn[i][j] ** 2; }
      Y = Yn;
      if (Math.sqrt(diff / norm) < tol) break;
    }
    const out = makePD(Y, eps);
    let maxChange = 0;
    for (let i = 0; i < n; i++) for (let j = 0; j < i; j++) maxChange = Math.max(maxChange, Math.abs(out[i][j] - A[i][j]));
    return { matrix: out, changed: true, minEigBefore: before, maxChange };
  }

  /* ---------- statistics on columns (Float64Array, NaN = missing) ---------- */
  function describe(x) {
    let n = 0, s = 0, mn = Infinity, mx = -Infinity;
    for (const v of x) if (v === v) { n++; s += v; if (v < mn) mn = v; if (v > mx) mx = v; }
    const mean = n ? s / n : NaN;
    let ss = 0;
    for (const v of x) if (v === v) ss += (v - mean) ** 2;
    return { n, mean, sd: n > 1 ? Math.sqrt(ss / (n - 1)) : NaN, min: n ? mn : NaN, max: n ? mx : NaN };
  }

  function corrPair(x, y) { // pairwise-complete Pearson correlation
    let n = 0, sx = 0, sy = 0;
    for (let i = 0; i < x.length; i++) if (x[i] === x[i] && y[i] === y[i]) { n++; sx += x[i]; sy += y[i]; }
    if (n < 3) return NaN;
    const mx = sx / n, my = sy / n;
    let sxy = 0, sxx = 0, syy = 0;
    for (let i = 0; i < x.length; i++) {
      if (x[i] === x[i] && y[i] === y[i]) {
        const a = x[i] - mx, b = y[i] - my;
        sxy += a * b; sxx += a * a; syy += b * b;
      }
    }
    return sxx > 0 && syy > 0 ? sxy / Math.sqrt(sxx * syy) : NaN;
  }

  function corrMatrix(cols) {
    const p = cols.length, R = identity(p);
    for (let i = 0; i < p; i++) for (let j = 0; j < i; j++) R[i][j] = R[j][i] = corrPair(cols[i], cols[j]);
    return R;
  }

  function invert(A) { // Gauss-Jordan with partial pivoting; null if singular
    const n = A.length, M2 = A.map((r, i) => r.concat(identity(n)[i]));
    for (let c = 0; c < n; c++) {
      let piv = c;
      for (let r = c + 1; r < n; r++) if (Math.abs(M2[r][c]) > Math.abs(M2[piv][c])) piv = r;
      if (Math.abs(M2[piv][c]) < 1e-12) return null;
      [M2[c], M2[piv]] = [M2[piv], M2[c]];
      const d = M2[c][c];
      for (let k = 0; k < 2 * n; k++) M2[c][k] /= d;
      for (let r = 0; r < n; r++) {
        if (r === c) continue;
        const f = M2[r][c];
        if (f !== 0) for (let k = 0; k < 2 * n; k++) M2[r][k] -= f * M2[c][k];
      }
    }
    return M2.map((r) => r.slice(n));
  }

  /* OLS with an intercept; rows with any missing value are dropped. Columns are standardised
     internally for numerical stability, and the coefficients are returned in original units.
     With `groups` (one id per row, such as the firm), the standard errors are cluster-robust:
     the rows of one group may resemble each other, as the rows of a panel do. */
  function ols(y, X, groups) {
    const rows = [];
    for (let i = 0; i < y.length; i++) if (y[i] === y[i] && X.every((c) => c[i] === c[i])) rows.push(i);
    const n = rows.length, k = X.length + 1;
    if (n <= k + 1) return null;
    const mu = X.map((c) => rows.reduce((s, i) => s + c[i], 0) / n);
    const sc = X.map((c, j) => Math.sqrt(rows.reduce((s, i) => s + (c[i] - mu[j]) ** 2, 0) / n) || 1);
    const Z = (i, j) => (j === 0 ? 1 : (X[j - 1][i] - mu[j - 1]) / sc[j - 1]);
    const XtX = zeros(k), Xty = new Array(k).fill(0);
    for (const i of rows) {
      for (let a = 0; a < k; a++) {
        const za = Z(i, a);
        Xty[a] += za * y[i];
        for (let b = 0; b <= a; b++) XtX[a][b] += za * Z(i, b);
      }
    }
    for (let a = 0; a < k; a++) for (let b = 0; b < a; b++) XtX[b][a] = XtX[a][b];
    const inv = invert(XtX);
    if (!inv) return null;
    const bz = inv.map((r) => r.reduce((s, v, j) => s + v * Xty[j], 0));
    let rss = 0, tss = 0;
    const ybar = rows.reduce((s, i) => s + y[i], 0) / n;
    const score = groups ? new Map() : null; // per group: the sum of its rows' z * residual
    for (const i of rows) {
      let fit = 0;
      for (let a = 0; a < k; a++) fit += bz[a] * Z(i, a);
      const e = y[i] - fit;
      rss += e * e; tss += (y[i] - ybar) ** 2;
      if (score) {
        let s = score.get(groups[i]);
        if (!s) score.set(groups[i], (s = new Float64Array(k)));
        for (let a = 0; a < k; a++) s[a] += Z(i, a) * e;
      }
    }
    const s2 = rss / (n - k);
    let varZ = inv.map((r, j) => s2 * r[j]), clusters = 0;
    if (score && score.size > k && score.size < n) { // the sandwich estimator needs more groups than coefficients
      clusters = score.size;
      const meat = zeros(k);
      for (const s of score.values()) for (let a = 0; a < k; a++) for (let b = 0; b < k; b++) meat[a][b] += s[a] * s[b];
      const adj = (clusters / (clusters - 1)) * ((n - 1) / (n - k)); // the usual small-sample factor
      varZ = inv.map((r) => {
        let v = 0;
        for (let a = 0; a < k; a++) for (let b = 0; b < k; b++) v += r[a] * meat[a][b] * r[b];
        return adj * v;
      });
    }
    const coef = bz.slice(1).map((b, j) => b / sc[j]);
    const se = bz.slice(1).map((_, j) => Math.sqrt(varZ[j + 1]) / sc[j]);
    return { n, coef, se, t: coef.map((b, j) => b / se[j]), r2: tss > 0 ? 1 - rss / tss : NaN, clusters };
  }

  Object.assign(M, {
    makeRng, normCdf, normInv, lgamma, betaI, betaInv,
    zeros, identity, copyM, eigSym, fromEig, minEig, cholesky, toUnitDiag, makePD, nearestCorr,
    describe, corrPair, corrMatrix, invert, ols,
  });
})(typeof window !== "undefined" ? window : globalThis);
