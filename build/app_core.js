/* Core: decoding, state, language, computation and SVG chart builders. */
const META = PAYLOAD.meta;
const NLAT = META.nlat, NLON = META.nlon, NMON = META.nmon;
const MONTHS = META.months, LAT = META.lat, LON = META.lon;
const GASMETA = META.gases;

function b64ToU16(s) {
  const bin = atob(s), u = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
  const dv = new DataView(u.buffer), out = new Float64Array(u.length / 2);
  for (let i = 0; i < out.length; i++) { const v = dv.getUint16(i * 2, true); out[i] = (v === 65535) ? NaN : v; }
  return out;
}
function b64ToU8(s) {
  const bin = atob(s), u = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
  return u;
}
const DATA = { xco2: b64ToU16(PAYLOAD.xco2), xch4: b64ToU16(PAYLOAD.xch4), nco2: b64ToU8(PAYLOAD.nco2), nch4: b64ToU8(PAYLOAD.nch4) };
const NOBS = { xco2: DATA.nco2, xch4: DATA.nch4 };
for (const g of ["xco2", "xch4"]) {
  const off = GASMETA[g].offset, sc = GASMETA[g].scale, a = DATA[g];
  for (let k = 0; k < a.length; k++) if (!isNaN(a[k])) a[k] = (a[k] + off) / sc;
}
const NOBS_CAP = 255;

const idx = (t, i, j) => (t * NLAT + i) * NLON + j;
const COSLAT = LAT.map(v => Math.cos(v * Math.PI / 180));

const STATE = {
  lang: "ar", screen: "overview", gas: "xco2", month: NMON - 1, region: "EGY",
  regionA: "EGY", regionB: "GLOBE", year: 2014, smooth: true, trendline: true, sampling: false,
  section: "all", search: ""
};

function t(key) { const s = STR[key]; return s ? (s[STATE.lang] || s.en) : key; }
function place(r) { return STATE.lang === "ar" ? r.ar : r.en; }
function gasName(g) { return STATE.lang === "ar" ? GASMETA[g].name_ar : GASMETA[g].name_en; }
function unitOf(g) { return GASMETA[g].unit; }
const fmt = (x, d = 2) => (x === null || x === undefined || isNaN(x)) ? "—" : Number(x).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
const sfmt = (x, d = 2) => (x === null || x === undefined || isNaN(x)) ? "—" : (x >= 0 ? "+" : "") + fmt(x, d);

/* ---------- region masks and series ---------- */
const REG = {};
REGIONS.forEach(r => {
  const cells = [];
  for (let i = 0; i < NLAT; i++) for (let j = 0; j < NLON; j++) {
    for (const b of r.boxes) {
      if (LAT[i] >= b[0] && LAT[i] < b[1] && LON[j] >= b[2] && LON[j] < b[3]) { cells.push([i, j]); break; }
    }
  }
  REG[r.id] = { def: r, cells };
});

const SERIES_CACHE = {};
function regionSeries(g, rid) {
  const key = g + "|" + rid;
  if (SERIES_CACHE[key]) return SERIES_CACHE[key];
  const cells = REG[rid].cells, out = new Float64Array(NMON).fill(NaN);
  const arr = DATA[g];
  for (let m = 0; m < NMON; m++) {
    let sw = 0, sv = 0;
    for (const [i, j] of cells) {
      const v = arr[idx(m, i, j)];
      if (!isNaN(v)) { const w = COSLAT[i]; sw += w; sv += w * v; }
    }
    out[m] = sw > 0 ? sv / sw : NaN;
  }
  SERIES_CACHE[key] = out;
  return out;
}
function regionCellsValid(g, rid) {
  const arr = DATA[g], cells = REG[rid].cells; let n = 0;
  for (let m = 0; m < NMON; m++) for (const [i, j] of cells) if (!isNaN(arr[idx(m, i, j)])) n++;
  return n;
}
function annual(series) {
  const out = {};
  for (let m = 0; m < NMON; m++) {
    if (isNaN(series[m])) continue;
    const y = MONTHS[m].slice(0, 4);
    (out[y] = out[y] || []).push(series[m]);
  }
  const res = {};
  for (const y in out) res[y] = out[y].reduce((a, b) => a + b, 0) / out[y].length;
  return res;
}
function climatology(series) {
  const sum = new Array(12).fill(0), cnt = new Array(12).fill(0);
  for (let m = 0; m < NMON; m++) {
    if (isNaN(series[m])) continue;
    const mo = parseInt(MONTHS[m].slice(5), 10) - 1;
    sum[mo] += series[m]; cnt[mo]++;
  }
  return sum.map((s, i) => cnt[i] ? s / cnt[i] : NaN);
}
function trend(series) {
  const clim = climatology(series);
  const xs = [], ys = [];
  for (let m = 0; m < NMON; m++) {
    if (isNaN(series[m])) continue;
    const mo = parseInt(MONTHS[m].slice(5), 10) - 1;
    const y = parseInt(MONTHS[m].slice(0, 4), 10) + (mo + 0.5) / 12;
    xs.push(y); ys.push(series[m] - clim[mo]);
  }
  const n = xs.length;
  if (n < 24) return null;
  const mx = xs.reduce((a, b) => a + b, 0) / n, my = ys.reduce((a, b) => a + b, 0) / n;
  let sxx = 0, sxy = 0;
  for (let i = 0; i < n; i++) { sxx += (xs[i] - mx) ** 2; sxy += (xs[i] - mx) * (ys[i] - my); }
  const slope = sxy / sxx, inter = my - slope * mx;
  let ssr = 0, sst = 0;
  for (let i = 0; i < n; i++) { const e = ys[i] - (inter + slope * xs[i]); ssr += e * e; sst += (ys[i] - my) ** 2; }
  return { slope, inter, r2: 1 - ssr / sst, se: Math.sqrt(ssr / (n - 2) / sxx), n };
}
function smooth12(series) {
  const out = new Float64Array(NMON).fill(NaN);
  for (let m = 0; m < NMON; m++) {
    let s = 0, c = 0;
    for (let k = m - 5; k <= m + 6; k++) {
      if (k < 0 || k >= NMON) continue;
      if (isNaN(series[k])) continue;
      s += series[k]; c++;
    }
    if (c >= 6) out[m] = s / c;
  }
  return out;
}
function monthLabel(m) {
  const y = MONTHS[m].slice(0, 4), mo = parseInt(MONTHS[m].slice(5), 10);
  return STATE.lang === "ar" ? `${MN_AR[mo - 1]} ${y}` : `${MN_EN[mo - 1]} ${y}`;
}
const MN_AR = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"];
const MN_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

/* ---------- SVG helpers ---------- */
const SVGNS = "http://www.w3.org/2000/svg";
function sv(tag, attrs) {
  const e = document.createElementNS(SVGNS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  return e;
}
function svgBox(host, w, h) {
  host.innerHTML = "";
  const s = sv("svg", { viewBox: `0 0 ${w} ${h}`, width: "100%", height: h, role: "img" });
  host.appendChild(s);
  return s;
}
function colorScale(v, lo, hi) {
  if (isNaN(v)) return "#3a4652";
  const t = Math.max(0, Math.min(1, (v - lo) / (hi - lo)));
  const stops = [[27, 42, 65], [42, 96, 143], [79, 179, 217], [242, 181, 68], [224, 96, 93]];
  const p = t * (stops.length - 1), i = Math.min(stops.length - 2, Math.floor(p)), f = p - i;
  const c = stops[i].map((v0, k) => Math.round(v0 + (stops[i + 1][k] - v0) * f));
  return `rgb(${c[0]},${c[1]},${c[2]})`;
}
function lineChart(host, lines, opt) {
  const w = opt.w || 720, h = opt.h || 300, pad = { l: 54, r: 14, t: 22, b: 34 };
  const s = svgBox(host, w, h);
  let lo = Infinity, hi = -Infinity;
  lines.forEach(l => { for (const v of l.y) { if (!isNaN(v)) { lo = Math.min(lo, v); hi = Math.max(hi, v); } } });
  if (!isFinite(lo)) { s.appendChild(sv("text", { x: 10, y: 30 })); s.lastChild.textContent = t("err_no_data"); return; }
  const padY = (hi - lo) * 0.08 || 1; lo -= padY; hi += padY;
  const X = i => pad.l + (w - pad.l - pad.r) * i / (NMON - 1);
  const Y = v => pad.t + (h - pad.t - pad.b) * (1 - (v - lo) / (hi - lo));
  for (let k = 0; k <= 4; k++) {
    const v = lo + (hi - lo) * k / 4, y = Y(v);
    s.appendChild(sv("line", { x1: pad.l, x2: w - pad.r, y1: y, y2: y, class: "ax" }));
    const tx = sv("text", { x: pad.l - 6, y: y + 3, "text-anchor": "end" }); tx.textContent = fmt(v, 1); s.appendChild(tx);
  }
  for (let yr = 2003; yr <= 2014; yr += 2) {
    const i = MONTHS.indexOf(yr + "-01");
    if (i < 0) continue;
    const tx = sv("text", { x: X(i), y: h - 12, "text-anchor": "middle" }); tx.textContent = yr; s.appendChild(tx);
  }
  lines.forEach(l => {
    let d = "", pen = false;
    for (let i = 0; i < NMON; i++) {
      const v = l.y[i];
      if (isNaN(v)) { pen = false; continue; }
      d += (pen ? "L" : "M") + X(i).toFixed(1) + " " + Y(v).toFixed(1) + " ";
      pen = true;
    }
    s.appendChild(sv("path", { d, fill: "none", stroke: l.color, "stroke-width": l.width || 1.6, "stroke-linejoin": "round" }));
  });
  if (opt.marker !== undefined && opt.marker !== null) {
    const x = X(opt.marker);
    s.appendChild(sv("line", { x1: x, x2: x, y1: pad.t, y2: h - pad.b, stroke: "#f2b544", "stroke-width": 1, "stroke-dasharray": "3 3" }));
  }
  if (lines.length > 1) {
    let lx = w - pad.r - 120 * lines.length;
    lines.forEach(l => {
      s.appendChild(sv("rect", { x: lx, y: 4, width: 10, height: 10, fill: l.color }));
      const tx = sv("text", { x: lx + 14, y: 13 }); tx.textContent = l.label || ""; s.appendChild(tx);
      lx += 120;
    });
  }
}
function barChart(host, labels, values, opt) {
  const w = opt.w || 720, h = opt.h || 260, pad = { l: 54, r: 12, t: 18, b: 34 };
  const s = svgBox(host, w, h);
  let lo = Math.min(...values.filter(v => !isNaN(v))), hi = Math.max(...values.filter(v => !isNaN(v)));
  if (!isFinite(lo)) { const tx = sv("text", { x: 10, y: 30 }); tx.textContent = t("err_no_data"); s.appendChild(tx); return; }
  const span = hi - lo || 1; lo -= span * 0.15; hi += span * 0.1;
  const bw = (w - pad.l - pad.r) / values.length;
  const Y = v => pad.t + (h - pad.t - pad.b) * (1 - (v - lo) / (hi - lo));
  for (let k = 0; k <= 4; k++) {
    const v = lo + (hi - lo) * k / 4, y = Y(v);
    s.appendChild(sv("line", { x1: pad.l, x2: w - pad.r, y1: y, y2: y, class: "ax" }));
    const tx = sv("text", { x: pad.l - 6, y: y + 3, "text-anchor": "end" }); tx.textContent = fmt(v, 1); s.appendChild(tx);
  }
  values.forEach((v, i) => {
    if (isNaN(v)) return;
    const y = Y(v), y0 = Y(Math.max(lo, Math.min(v, lo)));
    s.appendChild(sv("rect", { x: pad.l + i * bw + bw * 0.12, y, width: bw * 0.76, height: Math.max(1, h - pad.b - y), fill: opt.color || "#4fb3d9" }));
    const tx = sv("text", { x: pad.l + i * bw + bw / 2, y: h - 12, "text-anchor": "middle" });
    tx.textContent = labels[i]; s.appendChild(tx);
  });
}
function heatmap(host, rows, opt) {
  const w = opt.w || 720, h = opt.h || 260, pad = { l: 54, r: 12, t: 18, b: 30 };
  const s = svgBox(host, w, h);
  const cw = (w - pad.l - pad.r) / 12, ch = (h - pad.t - pad.b) / rows.length;
  let lo = Infinity, hi = -Infinity;
  rows.forEach(r => r.values.forEach(v => { if (!isNaN(v)) { lo = Math.min(lo, v); hi = Math.max(hi, v); } }));
  if (!isFinite(lo)) { const tx = sv("text", { x: 10, y: 30 }); tx.textContent = t("err_no_data"); s.appendChild(tx); return; }
  const m = Math.max(Math.abs(lo), Math.abs(hi)); lo = -m; hi = m;
  rows.forEach((r, iy) => {
    r.values.forEach((v, ix) => {
      s.appendChild(sv("rect", { x: pad.l + ix * cw, y: pad.t + iy * ch, width: cw - 1, height: ch - 1, fill: colorScale(v, lo, hi) }));
    });
    const tx = sv("text", { x: pad.l - 6, y: pad.t + iy * ch + ch * 0.7, "text-anchor": "end" }); tx.textContent = r.label; s.appendChild(tx);
  });
  for (let k = 0; k < 12; k += 2) {
    const tx = sv("text", { x: pad.l + k * cw + cw / 2, y: h - 10, "text-anchor": "middle" }); tx.textContent = MN_EN[k]; s.appendChild(tx);
  }
}
function gridMap(host, values, opt) {
  const pad = { l: 34, r: 10, t: 8, b: 26 };
  const w = opt.w || 760;
  const rows = [];
  for (let i = 0; i < NLAT; i++) if (Math.abs(LAT[i]) <= 62.5) rows.push(i);
  const cw = (w - pad.l - pad.r) / NLON;
  const h = pad.t + pad.b + rows.length * cw;
  const s = svgBox(host, w, h);
  let lo = Infinity, hi = -Infinity;
  for (const v of values) if (!isNaN(v)) { lo = Math.min(lo, v); hi = Math.max(hi, v); }
  if (!isFinite(lo)) { const tx = sv("text", { x: 10, y: 30 }); tx.textContent = t("err_no_data"); s.appendChild(tx); return; }
  rows.forEach((i, ri) => {
    for (let j = 0; j < NLON; j++) {
      const v = values[i * NLON + j];
      s.appendChild(sv("rect", {
        x: pad.l + j * cw, y: pad.t + (rows.length - 1 - ri) * cw,
        width: cw + 0.5, height: cw + 0.5, fill: colorScale(v, lo, hi), stroke: "#16212c", "stroke-width": 0.3
      }));
    }
  });
  if (opt.egypt !== false) {
    const b = REGIONS.find(r => r.id === "EGY").boxes[0];
    const j0 = LON.findIndex(v => v >= b[2]), j1 = LON.findIndex(v => v >= b[3]);
    const i0 = rows.findIndex(i => LAT[i] >= b[0]), i1 = rows.findIndex(i => LAT[i] >= b[1]);
    if (i0 >= 0 && i1 > 0 && j0 >= 0 && j1 > 0) {
      s.appendChild(sv("rect", {
        x: pad.l + j0 * cw, y: pad.t + (rows.length - i1) * cw,
        width: (j1 - j0) * cw, height: (i1 - i0) * cw, fill: "none", stroke: "#f2b544", "stroke-width": 1.8
      }));
    }
  }
  [-60, -30, 0, 30, 60].forEach(lab => {
    const ri = rows.findIndex(i => LAT[i] === lab);
    if (ri < 0) return;
    const tx = sv("text", { x: pad.l - 4, y: pad.t + (rows.length - 1 - ri) * cw + cw * 0.7, "text-anchor": "end" });
    tx.textContent = lab; s.appendChild(tx);
  });
  [-180, -120, -60, 0, 60, 120, 180].forEach(deg => {
    const j = LON.findIndex(v => v >= deg - 2.5);
    if (j < 0) return;
    const tx = sv("text", { x: pad.l + j * cw, y: h - 8, "text-anchor": "middle" });
    tx.textContent = deg + "\u00b0"; s.appendChild(tx);
  });
  const leg = sv("text", { x: w - pad.r, y: 10, "text-anchor": "end" });
  leg.textContent = (opt.unit || "") + "  " + fmt(lo, 1) + " \u2192 " + fmt(hi, 1);
  s.appendChild(leg);
}
function monthGrid(g, m) {
  const out = new Float64Array(NLAT * NLON);
  for (let i = 0; i < NLAT; i++) for (let j = 0; j < NLON; j++) out[i * NLON + j] = DATA[g][idx(m, i, j)];
  return out;
}
function monthNobs(g, m) {
  const out = new Float64Array(NLAT * NLON);
  for (let i = 0; i < NLAT; i++) for (let j = 0; j < NLON; j++) out[i * NLON + j] = NOBS[g][idx(m, i, j)];
  return out;
}
function globalMonthly(g) { return regionSeries(g, "GLOBE"); }
