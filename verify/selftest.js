/* Self-test: click every screen, control and analysis in both languages; collect JS errors. */
const puppeteer = require("puppeteer-core");

(async () => {
  const browser = await puppeteer.launch({
    executablePath: "/usr/bin/google-chrome", headless: "new",
    args: ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage", "--allow-file-access-from-files"]
  });
  const page = await browser.newPage();
  const errs = [];
  page.on("pageerror", e => errs.push("pageerror: " + e.message));
  page.on("console", m => { if (m.type() === "error") errs.push("console: " + m.text()); });
  await page.setViewport({ width: 1440, height: 1100 });
  await page.goto("file://.", { waitUntil: "load", timeout: 90000 });
  await page.waitForFunction("window.__ready === true", { timeout: 30000 });
  const report = { clicks: 0, screens: {}, analysesClicked: 0, langs: [] };

  async function cycle(lang) {
    await page.click(lang === "ar" ? "#lang-ar" : "#lang-en");
    await new Promise(r => setTimeout(r, 300));
    report.langs.push(await page.evaluate(() => ({ lang: STATE.lang, dir: document.body.dir })));
    for (const s of ["overview", "series", "comparison", "sim", "analyses", "sources"]) {
      await page.click("#nav-" + s);
      await new Promise(r => setTimeout(r, 250));
      report.clicks++;
      // click every select and choose its last option, every checkbox, every range, every details
      const nsel = await page.$$eval("#screen-" + s + " select", els => els.map(e => e.id));
      for (const id of nsel) {
        const opts = await page.$$eval(`#${id} option`, o => o.map(x => x.value));
        for (const v of opts) {
          await page.select(`#${id}`, v);
          await new Promise(r => setTimeout(r, 40));
          report.clicks++;
        }
      }
      const checks = await page.$$eval("#screen-" + s + " input[type=checkbox]", els => els.map(e => e.id).filter(Boolean));
      for (const id of checks) {
        await page.click(`#${id}`); await new Promise(r => setTimeout(r, 40)); report.clicks++;
        await page.click(`#${id}`); await new Promise(r => setTimeout(r, 40)); report.clicks++;
      }
      const ranges = await page.$$eval("#screen-" + s + " input[type=range]", els => els.map(e => e.id).filter(Boolean));
      for (const id of ranges) {
        for (const v of [0, 40, 100, 143]) {
          await page.$eval(`#${id}`, (e, val) => { e.value = val; e.dispatchEvent(new Event("input")); }, v);
          await new Promise(r => setTimeout(r, 40)); report.clicks++;
        }
      }
      const nums = await page.$$eval("#screen-" + s + " input[type=number]", els => els.map(e => e.id).filter(Boolean));
      for (const id of nums) {
        await page.$eval(`#${id}`, e => { e.value = String(Number(e.value) + 1); e.dispatchEvent(new Event("change")); });
        await new Promise(r => setTimeout(r, 60)); report.clicks++;
      }
      if (s === "analyses") {
        await page.select("#an-section", "all");
        await new Promise(r => setTimeout(r, 200));
        const ids = await page.$$eval("details.an", els => els.map(e => e.id));
        for (const id of ids) {
          await page.$eval("#" + id, e => { e.open = true; });
          report.analysesClicked++; report.clicks++;
        }
        report.screens.analyses_cards = ids.length;
      }
      report.screens[s] = await page.evaluate(s => ({
        svgs: document.querySelectorAll("#screen-" + s + " svg").length,
        details: document.querySelectorAll("#screen-" + s + " details").length,
        textLen: document.querySelector("#screen-" + s).textContent.length
      }), s);
    }
    await page.click("#set-default");
    report.clicks++;
  }
  await cycle("ar");
  await cycle("en");
  // reload and confirm the saved default language survives
  await page.reload({ waitUntil: "load" });
  await page.waitForFunction("window.__ready === true", { timeout: 30000 });
  report.savedDefault = await page.evaluate(() => ({ lang: STATE.lang, stored: localStorage.getItem("esa-ghg-lang") }));
  report.errors = errs;
  report.errorCount = errs.length;
  console.log(JSON.stringify(report, null, 1));
  await browser.close();
  process.exit(errs.length ? 1 : 0);
})();
