/* Screens: simulation, analyses, sources; language and init. */
function yr(x) { return (Math.round(x * 10) / 10).toFixed(1); }
function tag(kind) { return `<span class="tag ${kind === "m" ? "m" : "p"}">${t(kind === "m" ? "measured" : "projected")}</span>`; }

function buildSim(root) {
  root.innerHTML = "";
  root.appendChild(h("h2", null, t("nav_sim")));
  root.appendChild(h("p", "small", t("sim_lead")));
  root.appendChild(expl("sim_expl"));
  root.appendChild(sim1()); root.appendChild(sim2()); root.appendChild(sim3()); root.appendChild(sim4());
}
function simPanel(id, titleKey) {
  const c = h("div", "card"); c.id = id;
  c.appendChild(h("h3", null, t(titleKey)));
  const ctr = h("div", "simrow"); c.appendChild(ctr);
  const out = h("div", "out"); c.appendChild(out);
  c.appendChild(expl("sim_expl"));
  return { card: c, ctr, out };
}
function numInput(id, val, step, onchange) {
  const i = h("input"); i.type = "number"; i.id = id; i.value = val; i.step = step || 1;
  i.addEventListener("change", () => onchange(parseFloat(i.value)));
  return i;
}
function sim1() {
  const p = simPanel("sim1", "sim1");
  const g = "xco2";
  const s = regionSeries(g, "EGY"), tr = trend(s);
  const lastIdx = NMON - 1, lastVal = s[lastIdx], lastYear = 2014 + 11.5 / 12;
  let ty = 2030, target = 420;
  const render = () => {
    p.ctr.innerHTML = "";
    p.ctr.appendChild(ctl("region", sel("sim1-region", regionOpts(), STATE.regionA, v => { STATE.regionA = v; render(); })));
    p.ctr.appendChild(ctl("target_year", numInput("sim1-year", ty, 1, v => { ty = v; render(); })));
    p.ctr.appendChild(ctl("target_value", numInput("sim1-target", target, 0.1, v => { target = v; render(); })));
    const ss = regionSeries(g, STATE.regionA), tt = trend(ss);
    if (!tt) { p.out.innerHTML = `<div>${t("err_no_data")}</div>`; return; }
    const lv = ss[NMON - 1];
    const proj = lv + tt.slope * (ty - lastYear);
    const rev = lastYear + (target - lv) / tt.slope;
    const nm = REGIONS.find(r => r.id === STATE.regionA);
    p.out.innerHTML = `
      <div><span class="k">${t("formula")}:</span> <span class="mono">x(${ty}) = x(2014-12) + β·(t − t₀) = ${fmt(lv)} + ${fmt(tt.slope, 3)}·(${ty} − ${yr(lastYear)}) = ${fmt(proj)} ${unitOf(g)}</span></div>
      <div>${tag("m")} ${place(nm)} 2014-12 = ${fmt(lv)} ${unitOf(g)} · β = ${fmt(tt.slope, 3)} ${unitOf(g)}/yr (R²=${fmt(tt.r2, 3)}, n=${tt.n})</div>
      <div>${tag("p")} ${ty} = ${fmt(proj)} ${unitOf(g)}</div>
      <div><span class="k">${t("reverse")}:</span> <span class="mono">t = t₀ + (${target} − ${fmt(lv)}) / ${fmt(tt.slope, 3)} = ${yr(rev)}</span> → ${t("sim_need")}: ${target} ${unitOf(g)}</div>`;
  };
  render();
  return p.card;
}
function sim2() {
  const p = simPanel("sim2", "sim2");
  const g = "xco2";
  let ampTarget = 6;
  const render = () => {
    p.ctr.innerHTML = "";
    p.ctr.appendChild(ctl("region", sel("sim2-region", regionOpts(), STATE.regionA, v => { STATE.regionA = v; render(); })));
    p.ctr.appendChild(ctl("target_value", numInput("sim2-amp", ampTarget, 0.1, v => { ampTarget = v; render(); })));
    const s = regionSeries(g, STATE.regionA), cl = climatology(s);
    const mx = Math.max(...cl.filter(v => !isNaN(v))), mn = Math.min(...cl.filter(v => !isNaN(v)));
    const A = (mx - mn) / 2, mean = (mx + mn) / 2, peak = cl.indexOf(mx) + 1;
    const projMonth = (m) => mean + A * Math.cos(2 * Math.PI * (m - peak) / 12);
    const nm = REGIONS.find(r => r.id === STATE.regionA);
    p.out.innerHTML = `
      <div><span class="k">${t("formula")}:</span> <span class="mono">x(m) = x̄ + A·cos(2π(m − m_peak)/12) = ${fmt(mean)} + ${fmt(A)}·cos(2π(m − ${peak})/12)</span></div>
      <div>${tag("m")} ${place(nm)}: A = (${fmt(mx)} − ${fmt(mn)})/2 = ${fmt(A)} ${unitOf(g)}, peak month ${MN_EN[peak - 1]}</div>
      <div>${tag("p")} m=1 → ${fmt(projMonth(1))} · m=7 → ${fmt(projMonth(7))} ${unitOf(g)}</div>
      <div><span class="k">${t("reverse")}:</span> <span class="mono">A_required = (peak − trough)/2 = ${fmt(ampTarget)}/2 = ${fmt(ampTarget / 2)}</span> ${unitOf(g)} ${t("sim_need")}: ${fmt(ampTarget)} ${unitOf(g)}</div>`;
  };
  render();
  return p.card;
}
function sim3() {
  const p = simPanel("sim3", "sim3");
  const g = "xco2";
  let growth = 0.5, ty = 2050, target = 450;
  const render = () => {
    p.ctr.innerHTML = "";
    p.ctr.appendChild(ctl("growth_pct", numInput("sim3-growth", growth, 0.1, v => { growth = v; render(); })));
    p.ctr.appendChild(ctl("target_year", numInput("sim3-year", ty, 1, v => { ty = v; render(); })));
    p.ctr.appendChild(ctl("target_value", numInput("sim3-target", target, 1, v => { target = v; render(); })));
    const gm = globalMonthly(g);
    const base = gm[NMON - 1], years = ty - 2014.96;
    const proj = base * Math.pow(1 + growth / 100, years);
    const need = (Math.pow(target / base, 1 / years) - 1) * 100;
    p.out.innerHTML = `
      <div><span class="k">${t("formula")}:</span> <span class="mono">x(${ty}) = x(2014) · (1 + g)^Δt = ${fmt(base)} · (1 + ${fmt(growth, 2)}%)^${fmt(years, 2)} = ${fmt(proj)} ${unitOf(g)}</span></div>
      <div>${tag("m")} ${t("nav_overview")}: 2014-12 = ${fmt(base)} ${unitOf(g)}</div>
      <div>${tag("p")} ${ty} = ${fmt(proj)} ${unitOf(g)}</div>
      <div><span class="k">${t("reverse")}:</span> <span class="mono">g = ((${target}/${fmt(base)})^(1/${fmt(years, 2)}) − 1)·100 = ${fmt(need, 3)}%</span> ${t("sim_need")}: ${target} ${unitOf(g)} ${STATE.lang === "ar" ? "بحلول" : "by"} ${ty}</div>`;
  };
  render();
  return p.card;
}
function sim4() {
  const p = simPanel("sim4", "sim4");
  const g = "xco2";
  let ty = 2030;
  const render = () => {
    p.ctr.innerHTML = "";
    p.ctr.appendChild(ctl("region_a", sel("sim4-region", regionOpts(), STATE.regionA, v => { STATE.regionA = v; render(); })));
    p.ctr.appendChild(ctl("target_year", numInput("sim4-year", ty, 1, v => { ty = v; render(); })));
    const a = regionSeries(g, STATE.regionA), gl = globalMonthly(g);
    const ta = trend(a), tg = trend(gl);
    if (!ta || !tg) { p.out.innerHTML = `<div>${t("err_no_data")}</div>`; return; }
    const anA = annual(a), anG = annual(gl);
    const gapNow = anA["2014"] - anG["2014"];
    const rate = ta.slope - tg.slope;
    const gapThen = gapNow + rate * (ty - 2014.5);
    const closeYear = rate !== 0 ? 2014.5 - gapNow / rate : NaN;
    const nm = REGIONS.find(r => r.id === STATE.regionA);
    p.out.innerHTML = `
      <div><span class="k">${t("formula")}:</span> <span class="mono">G(${ty}) = G(2014) + (β_region − β_global)·(${ty} − 2014.5) = ${fmt(gapNow)} + (${fmt(ta.slope, 3)} − ${fmt(tg.slope, 3)})·${yr(ty - 2014.5)} = ${fmt(gapThen)} ${unitOf(g)}</span></div>
      <div>${tag("m")} ${place(nm)} − ${STATE.lang === "ar" ? "العالم" : "globe"} 2014 = ${fmt(gapNow)} ${unitOf(g)}</div>
      <div>${tag("p")} ${ty} = ${fmt(gapThen)} ${unitOf(g)}</div>
      <div><span class="k">${t("reverse")}:</span> <span class="mono">t_close = 2014.5 − G/(β_r − β_g) = ${yr(closeYear)}</span> ${STATE.lang === "ar" ? "سنة تلاشي الفجوة" : "year the gap closes"}</div>`;
  };
  render();
  return p.card;
}

function buildAnalyses(root) {
  root.innerHTML = "";
  root.appendChild(h("h2", null, t("nav_analyses")));
  root.appendChild(h("p", "small", t("an_lead")));
  root.appendChild(expl("an_expl"));
  const ctr = h("div", "controls"); ctr.id = "an-controls"; root.appendChild(ctr);
  const count = h("p", "small"); count.id = "an-count"; root.appendChild(count);
  const list = h("div"); list.id = "an-list"; root.appendChild(list);
  renderAnalyses();
}
function renderAnalyses() {
  const ctr = document.getElementById("an-controls");
  ctr.innerHTML = "";
  const secs = [];
  const seen = new Set();
  ANALYSES.forEach(a => { if (!seen.has(a.sec)) { seen.add(a.sec); secs.push({ value: a.sec, label: STATE.lang === "ar" ? a.sec_ar : a.sec_en }); } });
  ctr.appendChild(ctl("section", sel("an-section", [{ value: "all", label: t("all_sections") }].concat(secs), STATE.section, v => { STATE.section = v; renderAnalyses(); })));
  const inp = h("input"); inp.type = "search"; inp.id = "an-search"; inp.value = STATE.search;
  inp.addEventListener("input", () => { STATE.search = inp.value; renderAnalyses(); });
  ctr.appendChild(ctl("search", inp));
  const list = document.getElementById("an-list");
  list.innerHTML = "";
  const q = STATE.search.trim().toLowerCase();
  const items = ANALYSES.filter(a => (STATE.section === "all" || a.sec === STATE.section) &&
    (!q || (a.title_en + " " + a.title_ar).toLowerCase().includes(q)));
  document.getElementById("an-count").textContent = `${t("an_count")}: ${items.length} / ${ANALYSES.length}`;
  if (!items.length) { list.appendChild(h("p", "small", t("no_match"))); return; }
  let curSec = null;
  items.forEach(a => {
    if (a.sec !== curSec) {
      curSec = a.sec;
      const sh = h("div", "sec-h"); sh.appendChild(h("h2", null, STATE.lang === "ar" ? a.sec_ar : a.sec_en)); list.appendChild(sh);
    }
    const d = h("details", "an"); d.id = "an-" + a.n;
    const title = STATE.lang === "ar" ? a.title_ar : a.title_en;
    d.appendChild(h("summary", null, `<span class="num">${a.n}.</span> ${title}`));
    const dl = h("dl");
    const add = (k, v) => { dl.appendChild(h("dt", null, k)); const dd = h("dd", null, v); dd.dir = "auto"; dl.appendChild(dd); };
    const fix = x => STATE.lang === "ar" ? x.replace(/([+\-\u2212])(\d)/g, "\u200E$1\u200E$2") : x;
    add(t("an_fig"), fix(STATE.lang === "ar" ? a.fig_ar : a.fig_en));
    add(t("an_formula"), fix(STATE.lang === "ar" ? a.f_ar : a.f_en));
    add(t("an_assume"), fix(STATE.lang === "ar" ? a.a_ar : a.a_en));
    add(t("an_concl"), fix(STATE.lang === "ar" ? a.c_ar : a.c_en));
    d.appendChild(dl);
    const e = expl("expl");
    e.querySelector(".ex-body").innerHTML = STATE.lang === "ar" ? a.e_ar : a.e_en;
    d.appendChild(e);
    list.appendChild(d);
  });
}

function buildSources(root) {
  root.innerHTML = "";
  root.appendChild(h("h2", null, t("nav_sources")));
  root.appendChild(h("p", "small", t("src_lead")));
  root.appendChild(expl("src_expl"));
  const card = h("div", "card");
  card.appendChild(h("h3", null, t("citation")));
  SRC.citations.forEach(c => card.appendChild(h("p", "small", c)));
  card.appendChild(h("h3", null, t("licence")));
  const lic = h("div", "lic"); lic.textContent = SRC.licence; card.appendChild(lic);
  card.appendChild(h("p", "small", SRC.licence_source));
  root.appendChild(card);
  const fc = h("div", "card");
  fc.appendChild(h("h3", null, t("src_files")));
  const table = h("table");
  table.innerHTML = `<thead><tr><th>${t("th_file")}</th><th>${t("th_size")}</th><th>${t("th_md5")}</th><th>${t("th_url")}</th></tr></thead>`;
  const tb = h("tbody");
  SRC.files.forEach(f => {
    const tr = h("tr");
    tr.innerHTML = `<td class="mono">${f.name}</td><td>${f.size.toLocaleString("en-US")}</td><td class="mono">${f.md5}</td><td class="mono"><a href="${f.url}" style="color:#4fb3d9">${f.url}</a></td>`;
    tb.appendChild(tr);
  });
  table.appendChild(tb); fc.appendChild(table); fc.appendChild(expl("tbl_expl"));
  root.appendChild(fc);
  const mc = h("div", "card");
  mc.appendChild(h("h3", null, t("method")));
  (STATE.lang === "ar" ? SRC.method_ar : SRC.method_en).forEach(p => mc.appendChild(h("p", null, p)));
  root.appendChild(mc);
  const pc = h("div", "card");
  pc.appendChild(h("h3", null, t("problems")));
  SRC.problems.forEach(p => pc.appendChild(h("p", null, "• " + (STATE.lang === "ar" ? p.ar : p.en))));
  root.appendChild(pc);
  root.appendChild(h("p", "foot", t("footer")));
}

const BUILDERS = { overview: buildOverview, series: buildSeries, comparison: buildComparison, sim: buildSim, analyses: buildAnalyses, sources: buildSources };

function applyLang() {
  document.documentElement.lang = STATE.lang;
  document.body.dir = STATE.lang === "ar" ? "rtl" : "ltr";
  document.title = t("app_title");
  document.getElementById("app-title").textContent = t("app_title");
  document.getElementById("app-sub").textContent = t("app_sub");
  document.getElementById("lang-ar").classList.toggle("on", STATE.lang === "ar");
  document.getElementById("lang-en").classList.toggle("on", STATE.lang === "en");
  document.getElementById("set-default").textContent = t("set_default");
  document.getElementById("default-label").textContent = t("default_is") + ": " + (localStorage.getItem("esa-ghg-lang") === "en" ? "English" : "العربية");
  ["overview", "series", "comparison", "sim", "analyses", "sources"].forEach(s => {
    const b = document.getElementById("nav-" + s);
    b.textContent = t("nav_" + s);
    b.classList.toggle("on", STATE.screen === s);
  });
  BUILDERS[STATE.screen](document.getElementById("screen-" + STATE.screen));
}
function showScreen(s) {
  STATE.screen = s;
  ["overview", "series", "comparison", "sim", "analyses", "sources"].forEach(x => {
    document.getElementById("screen-" + x).classList.toggle("on", x === s);
    document.getElementById("nav-" + x).classList.toggle("on", x === s);
  });
  BUILDERS[s](document.getElementById("screen-" + s));
}
function setLang(l) { STATE.lang = l; applyLang(); }

function init() {
  window.__errors = [];
  window.addEventListener("error", e => window.__errors.push(String(e.message)));
  const saved = localStorage.getItem("esa-ghg-lang");
  STATE.lang = saved === "en" ? "en" : "ar";
  document.getElementById("lang-ar").addEventListener("click", () => setLang("ar"));
  document.getElementById("lang-en").addEventListener("click", () => setLang("en"));
  document.getElementById("set-default").addEventListener("click", () => {
    localStorage.setItem("esa-ghg-lang", STATE.lang);
    applyLang();
  });
  ["overview", "series", "comparison", "sim", "analyses", "sources"].forEach(s => {
    document.getElementById("nav-" + s).addEventListener("click", () => showScreen(s));
  });
  applyLang();
  showScreen("overview");
  window.__ready = true;
}
document.addEventListener("DOMContentLoaded", init);
