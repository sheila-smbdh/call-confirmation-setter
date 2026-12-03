// Render the weekly management view: node weekly/render.js OUT.png [DATA.json]
// With no DATA.json it renders the mockup data inside card.html.
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

(async () => {
  const out = path.resolve(process.argv[2]);
  const data = process.argv[3] ? JSON.parse(fs.readFileSync(process.argv[3], "utf8")) : null;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 680, height: 200 }, deviceScaleFactor: 2 });
  if (data) await page.addInitScript(x => { window.DATA = x; }, data);
  await page.goto("file://" + path.join(__dirname, "card.html"));
  await page.waitForTimeout(300);
  await page.screenshot({ path: out, fullPage: true });
  await browser.close();
  console.log(out);
})();
