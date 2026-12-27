/* Screens: overview, series, comparison. */
function h(tag, cls, html) { const e = document.createElement(tag); if (cls) e.className = cls; if (html !== undefined) e.innerHTML = html; return e; }
function expl(key, open) {
  const d = h("details", "expl");
  d.innerHTML = `<summary>${t("expl")}</summary><div class="ex-body">${t(key)}</div>`;
  if (open) d.open = true;
  return d;
}
function ctl(labelKey, node) {
  const w = h("div", "ctl");
  const l = h("div", null, `<span>${t(labelKey)}</span> `);
  const q = h("details", "q");
  q.innerHTML = `<summary>?</summary><div class="ex-body">${t("ctl_expl")}</div>`;
  l.appendChild(q);
  w.appendChild(l); w.appendChild(node);
  return w;
}
function sel(id, opts, val, onchange) {
  const s = h("select"); s.id = id;
  opts.forEach(o => { const op = h("option", null, o.label); op.value = o.value; if (String(o.value) === String(val)) op.selected = true; s.appendChild(op); });
  s.addEventListener("change", () => onchange(s.value));
  return s;
}
function regionOpts() { return REGIONS.map(r => ({ value: r.id, label: place(r) })); }
function figure(capKey, explKey) {
  const f = h("figure");
  const box = h("div");
  f.appendChild(box);
  f.appendChild(h("figcaption", null, t(capKey)));
  f.appendChild(expl(explKey));
  return { fig: f, box };
}

function buildOverview(root) {
  root.innerHTML = "";
  root.appendChild(h("h2", null, t("nav_overview")));
  root.appendChild(h("p", "small", t("ov_lead")));
  root.appendChild(expl("ov_expl"));
  const ctr = h("div", "controls"); ctr.id = "ov-controls";
  root.appendChild(ctr);
  const kp = h("div", "kpis"); kp.id = "ov-kpis"; root.appendChild(kp);
  const m = figure("map_cap", "map_expl"); m.fig.id = "ov-map-fig"; root.appendChild(m.fig);
  const c = figure("cov_cap", "cov_expl"); c.fig.id = "ov-cov-fig"; root.appendChild(c.fig);
  const s = figure("series_cap", "series_expl"); s.fig.id = "ov-ser-fig"; root.appendChild(s.fig);
  renderOverview();
}
function renderOverview() {
  const g = STATE.gas;
  const ctr = document.getElementById("ov-controls");
  ctr.innerHTML = "";
  ctr.appendChild(ctl("gas", sel("ov-gas", [{ value: "xco2", label: gasName("xco2") }, { value: "xch4", label: gasName("xch4") }], g, v => { STATE.gas = v; renderOverview(); })));
  const rg = h("input"); rg.type = "range"; rg.min = 0; rg.max = NMON - 1; rg.value = STATE.month; rg.id = "ov-month";
  rg.addEventListener("input", () => { STATE.month = parseInt(rg.value, 10); renderOverview(); });
  ctr.appendChild(ctl("month", rg));
  const cb = h("input"); cb.type = "checkbox"; cb.checked = STATE.sampling; cb.id = "ov-sampling";
  cb.addEventListener("change", () => { STATE.sampling = cb.checked; renderOverview(); });
  const lw = h("div", "ctl"); lw.appendChild(h("div", null, t("sampling"))); lw.appendChild(cb); ctr.appendChild(lw);

  const series = globalMonthly(g);
  const m = STATE.month;
  const first = series.findIndex(v => !isNaN(v));
  const grid = STATE.sampling ? monthNobs(g, m) : monthGrid(g, m);
  let nvalid = 0; for (const v of grid) if (!isNaN(v) && v !== 0) nvalid++;
  const kp = document.getElementById("ov-kpis");
  kp.innerHTML = "";
  const addK = (lab, val) => kp.appendChild(h("div", "kpi", `<div class="v">${val}</div><div class="l">${lab}</div>`));
  addK(t("kpi_mean"), fmt(series[m]) + " " + unitOf(g));
  addK(t("kpi_change"), sfmt(series[m] - series[first]) + " " + unitOf(g));
  const tr = trend(series);
  addK(t("kpi_trend"), (tr ? sfmt(tr.slope) : "—") + " " + unitOf(g) + "/" + (STATE.lang === "ar" ? "سنة" : "yr"));
  addK(t("kpi_cov"), fmt(100 * nvalid / (NLAT * NLON), 1) + "%");
  addK(t("kpi_peak"), monthLabel(series.indexOf(Math.max(...series.filter(v => !isNaN(v))))));

  const mapBox = document.querySelector("#ov-map-fig div");
  gridMap(mapBox, grid, { unit: STATE.sampling ? "" : unitOf(g) });
  document.querySelector("#ov-map-fig figcaption").textContent = t(STATE.sampling ? "cov_cap" : "map_cap") + " · " + monthLabel(m);
  const covBox = document.querySelector("#ov-cov-fig div");
  gridMap(covBox, monthNobs(g, m), { unit: "n" });
  document.querySelector("#ov-cov-fig figcaption").textContent = t("cov_cap") + " · " + monthLabel(m);
  const serBox = document.querySelector("#ov-ser-fig div");
  lineChart(serBox, [{ y: series, color: "#4fb3d9", label: gasName(g) }], { marker: m });
}

const RANK = ["EGY", "ARAB", "GULF", "MASHREQ", "MAGHREB", "AFRICA", "EUROPE", "ASIA", "NAM", "SAM", "OCEANIA", "GLOBE"];

function buildSeries(root) {
  root.innerHTML = "";
  root.appendChild(h("h2", null, t("nav_series")));
  root.appendChild(h("p", "small", t("se_lead")));
  root.appendChild(expl("se_expl"));
  const ctr = h("div", "controls"); ctr.id = "se-controls"; root.appendChild(ctr);
  const f1 = figure("series_cap", "series_expl"); f1.fig.id = "se-line"; root.appendChild(f1.fig);
  const f2 = figure("annual_cap", "annual_expl"); f2.fig.id = "se-annual"; root.appendChild(f2.fig);
  const f3 = figure("seas_cap", "seas_expl"); f3.fig.id = "se-seas"; root.appendChild(f3.fig);
  const f4 = figure("heat_cap", "heat_expl"); f4.fig.id = "se-heat"; root.appendChild(f4.fig);
  renderSeries();
}
function renderSeries() {
  const g = STATE.gas;
  const ctr = document.getElementById("se-controls");
  ctr.innerHTML = "";
  ctr.appendChild(ctl("gas", sel("se-gas", [{ value: "xco2", label: gasName("xco2") }, { value: "xch4", label: gasName("xch4") }], g, v => { STATE.gas = v; renderSeries(); })));
  ctr.appendChild(ctl("region", sel("se-region", regionOpts(), STATE.region, v => { STATE.region = v; renderSeries(); })));
  const c1 = h("input"); c1.type = "checkbox"; c1.checked = STATE.smooth; c1.id = "se-smooth";
  c1.addEventListener("change", () => { STATE.smooth = c1.checked; renderSeries(); });
  const w1 = h("div", "ctl"); w1.appendChild(h("div", null, t("smooth"))); w1.appendChild(c1); ctr.appendChild(w1);
  const c2 = h("input"); c2.type = "checkbox"; c2.checked = STATE.trendline; c2.id = "se-trend";
  c2.addEventListener("change", () => { STATE.trendline = c2.checked; renderSeries(); });
  const w2 = h("div", "ctl"); w2.appendChild(h("div", null, t("trendline"))); w2.appendChild(c2); ctr.appendChild(w2);

  const raw = regionSeries(g, STATE.region);
  const lines = [{ y: STATE.smooth ? smooth12(raw) : raw, color: "#4fb3d9", label: place(REGIONS.find(r => r.id === STATE.region)) }];
  const tr = trend(raw);
  if (STATE.trendline && tr) {
    const fit = new Float64Array(NMON);
    for (let m = 0; m < NMON; m++) {
      const mo = parseInt(MONTHS[m].slice(5), 10) - 1;
      const y = parseInt(MONTHS[m].slice(0, 4), 10) + (mo + 0.5) / 12;
      fit[m] = tr.inter + tr.slope * y + climatology(raw)[mo];
    }
    lines.push({ y: fit, color: "#f2b544", label: t("trendline") + " " + sfmt(tr.slope) });
  }
  document.querySelector("#se-line figcaption").textContent = t("series_cap") + " · " + place(REGIONS.find(r => r.id === STATE.region)) + " · " + gasName(g);
  lineChart(document.querySelector("#se-line div"), lines, {});
  const ann = annual(raw);
  const years = Object.keys(ann).sort();
  barChart(document.querySelector("#se-annual div"), years, years.map(y => ann[y]), {});
  const clim = climatology(raw);
  barChart(document.querySelector("#se-seas div"), MN_EN, clim, { color: "#59c08a" });
  const rows = years.map(y => ({ label: y, values: MN_EN.map((_, mi) => { const v = raw[MONTHS.indexOf(y + "-" + String(mi + 1).padStart(2, "0"))]; return isNaN(v) ? NaN : v - clim[mi]; }) }));
  heatmap(document.querySelector("#se-heat div"), rows, {});
}

function buildComparison(root) {
  root.innerHTML = "";
  root.appendChild(h("h2", null, t("nav_comparison")));
  root.appendChild(h("p", "small", t("cm_lead")));
  root.appendChild(expl("cm_expl"));
  const ctr = h("div", "controls"); ctr.id = "cm-controls"; root.appendChild(ctr);
  const f1 = figure("cm_lines_cap", "cm_expl"); f1.fig.id = "cm-lines"; root.appendChild(f1.fig);
  const f2 = figure("cm_diff_cap", "cm_expl"); f2.fig.id = "cm-diff"; root.appendChild(f2.fig);
  const f3 = figure("cm_rank_cap", "annual_expl"); f3.fig.id = "cm-rank"; root.appendChild(f3.fig);
  const f4 = figure("cm_table_cap", "tbl_expl"); f4.fig.id = "cm-table"; root.appendChild(f4.fig);
  renderComparison();
}
function renderComparison() {
  const g = STATE.gas;
  const ctr = document.getElementById("cm-controls");
  ctr.innerHTML = "";
  ctr.appendChild(ctl("gas", sel("cm-gas", [{ value: "xco2", label: gasName("xco2") }, { value: "xch4", label: gasName("xch4") }], g, v => { STATE.gas = v; renderComparison(); })));
  ctr.appendChild(ctl("region_a", sel("cm-a", regionOpts(), STATE.regionA, v => { STATE.regionA = v; renderComparison(); })));
  ctr.appendChild(ctl("region_b", sel("cm-b", regionOpts(), STATE.regionB, v => { STATE.regionB = v; renderComparison(); })));
  const years = []; for (let y = 2003; y <= 2014; y++) years.push({ value: y, label: y });
  ctr.appendChild(ctl("year", sel("cm-year", years, STATE.year, v => { STATE.year = parseInt(v, 10); renderComparison(); })));

  const a = regionSeries(g, STATE.regionA), b = regionSeries(g, STATE.regionB);
  const na = REGIONS.find(r => r.id === STATE.regionA), nb = REGIONS.find(r => r.id === STATE.regionB);
  document.querySelector("#cm-lines figcaption").textContent = `${place(na)} · ${place(nb)} · ${gasName(g)}`;
  lineChart(document.querySelector("#cm-lines div"), [{ y: a, color: "#4fb3d9", label: place(na) }, { y: b, color: "#f2b544", label: place(nb) }], {});
  const diff = new Float64Array(NMON); for (let m = 0; m < NMON; m++) diff[m] = a[m] - b[m];
  document.querySelector("#cm-diff figcaption").textContent = `${place(na)} − ${place(nb)}`;
  lineChart(document.querySelector("#cm-diff div"), [{ y: diff, color: "#e0605d", label: place(na) + " − " + place(nb) }], {});
  const vals = RANK.map(id => { const an = annual(regionSeries(g, id)); return an[String(STATE.year)] !== undefined ? an[String(STATE.year)] : NaN; });
  document.querySelector("#cm-rank figcaption").textContent = t("cm_rank_cap") + " · " + STATE.year + " · " + gasName(g);
  barChart(document.querySelector("#cm-rank div"), RANK.map(id => place(REGIONS.find(r => r.id === id))), vals, {});
  const tb = document.querySelector("#cm-table div");
  tb.innerHTML = "";
  const table = h("table");
  table.innerHTML = `<thead><tr><th>${t("th_region")}</th><th>${t("th_year")} ${STATE.year}</th><th>${t("th_trend")}</th><th>${t("th_amp")}</th><th>${t("th_months")}</th><th>${t("th_cells")}</th></tr></thead>`;
  const tbody = h("tbody");
  RANK.forEach(id => {
    const r = REGIONS.find(x => x.id === id), s = regionSeries(g, id), an = annual(s), tr = trend(s), cl = climatology(s);
    const amp = Math.max(...cl.filter(v => !isNaN(v))) - Math.min(...cl.filter(v => !isNaN(v)));
    const months = s.filter(v => !isNaN(v)).length;
    const row = h("tr", null, `<td>${place(r)}</td><td>${fmt(an[String(STATE.year)])}</td><td>${tr ? sfmt(tr.slope) : "—"}</td><td>${fmt(amp)}</td><td>${months}</td><td>${REG[id].cells.length}</td>`);
    tbody.appendChild(row);
  });
  table.appendChild(tbody);
  tb.appendChild(table);
  tb.appendChild(expl("tbl_expl"));
}
