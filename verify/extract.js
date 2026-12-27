/* Reads what the rendered page actually prints (no app code is imported). */
const puppeteer = require("puppeteer-core");
const fs = require("fs");

(async () => {
  const browser = await puppeteer.launch({
    executablePath: "/usr/bin/google-chrome", headless: "new",
    args: ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage", "--allow-file-access-from-files"]
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1400, height: 1000 });
  await page.goto("file://.", { waitUntil: "load", timeout: 90000 });
  await page.waitForFunction("window.__ready === true", { timeout: 30000 });
  await page.click("#lang-en");
  await page.click("#nav-analyses");
  await new Promise(r => setTimeout(r, 500));
  const out = await page.evaluate(() => {
    const cards = Array.from(document.querySelectorAll("details.an"));
    const analyses = cards.map(c => {
      const dds = Array.from(c.querySelectorAll("dd")).map(d => d.textContent.trim());
      return { id: c.id, title: c.querySelector("summary").textContent.trim(), fig: dds[0] || "", formula: dds[1] || "", concl: dds[3] || "" };
    });
    const kpis = Array.from(document.querySelectorAll("#ov-kpis .kpi")).map(k => k.textContent.trim());
    return { analyses, kpis, count: analyses.length };
  });
  // overview KPIs are rendered before switching screens; re-read them in place
  await page.click("#nav-overview");
  await new Promise(r => setTimeout(r, 400));
  out.overviewKpis = await page.evaluate(() => Array.from(document.querySelectorAll("#ov-kpis .kpi")).map(k => k.textContent.trim()));
  out.overviewCaption = await page.evaluate(() => document.querySelector("#ov-map-fig figcaption").textContent);
  fs.writeFileSync(".", JSON.stringify(out, null, 1));
  console.log("printed analyses:", out.count, "kpis:", out.overviewKpis.length);
  await browser.close();
})();
