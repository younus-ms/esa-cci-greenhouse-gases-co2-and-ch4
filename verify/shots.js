/* Screenshots of every screen in both languages. */
const puppeteer = require("puppeteer-core");
const fs = require("fs");

(async () => {
  const dir = ".";
  fs.mkdirSync(dir, { recursive: true });
  const browser = await puppeteer.launch({
    executablePath: "/usr/bin/google-chrome", headless: "new",
    args: ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage", "--allow-file-access-from-files"]
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1440, height: 1000, deviceScaleFactor: 1 });
  await page.goto("file://.", { waitUntil: "load", timeout: 90000 });
  await page.waitForFunction("window.__ready === true", { timeout: 30000 });
  const shots = [];
  for (const lang of ["ar", "en"]) {
    await page.click(lang === "ar" ? "#lang-ar" : "#lang-en");
    await new Promise(r => setTimeout(r, 300));
    for (const s of ["overview", "series", "comparison", "sim", "analyses", "sources"]) {
      await page.click("#nav-" + s);
      await new Promise(r => setTimeout(r, 500));
      const p = `${dir}/${s}-${lang}.png`;
      await page.screenshot({ path: p, fullPage: false });
      shots.push(p);
      if (s === "analyses") {
        // one opened analysis card as well
        const id = await page.$eval("details.an", e => e.id);
        await page.$eval("#" + id, e => { e.open = true; });
        await new Promise(r => setTimeout(r, 250));
        const p2 = `${dir}/analyses-open-${lang}.png`;
        await page.screenshot({ path: p2, fullPage: false });
        shots.push(p2);
      }
    }
  }
  console.log(JSON.stringify(shots));
  await browser.close();
})();
