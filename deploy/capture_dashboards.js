// Opens every Windsor dashboard, clicks through every tab, saves a screenshot of each tab and
// records the data each chart receives (an md5 of its rows), for deploy/compare_installs.py.
//
//   node capture_dashboards.js <.env or .env.apss> <output folder>
//
// Needs Node with playwright-core (npm install playwright-core) and Chrome. The Superset address is
// SUPERSET_URL in the env file (default http://localhost:8088); the login is SUPERSET_LOGIN_USER /
// SUPERSET_LOGIN_PASSWORD (apss) or SUPERSET_ADMIN_USER / SUPERSET_ADMIN_PASSWORD (local).
// Read-only: it changes nothing on the server. Writes charts.json and shots/<slug>_<tab>.png.
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const { chromium } = require("playwright-core");

const env = Object.fromEntries(fs.readFileSync(process.argv[2], "utf8").split(/\r?\n/)
  .filter((l) => l.includes("=") && !l.startsWith("#"))
  .map((l) => { const i = l.indexOf("="); return [l.slice(0, i).trim(), l.slice(i + 1).trim().replace(/^['"](.*)['"]$/, "$1")]; }));
const URL = (env.SUPERSET_URL || "http://localhost:8088").replace(/\/$/, "");
const OUT = process.argv[3];
const CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe";
const SLUGS = ["windsor-overview", "windsor-story-1", "windsor-story-2", "windsor-story-3", "windsor-story-4", "windsor-story-5"];
const TAB = ".dashboard-component-tabs [role=tab]";

(async () => {
  fs.mkdirSync(path.join(OUT, "shots"), { recursive: true });
  const browser = await chromium.launch({ executablePath: CHROME });
  const p = await browser.newPage({ viewport: { width: 1720, height: 1000 } });
  await p.goto(`${URL}/login/`, { waitUntil: "load" });
  await p.locator("input:not([type=hidden]):not([type=password])").first()
    .fill(env.SUPERSET_LOGIN_USER || env.SUPERSET_ADMIN_USER || "admin");
  await p.locator("input[type=password]").first().fill(env.SUPERSET_LOGIN_PASSWORD || env.SUPERSET_ADMIN_PASSWORD);
  await p.keyboard.press("Enter");
  await p.waitForTimeout(6000);

  const result = {};
  const errors = [];
  let current = null;
  p.on("response", async (r) => {
    if (!r.url().includes("/api/v1/chart/data") || r.request().method() !== "POST" || !current) return;
    let sliceId = null;
    try { sliceId = JSON.parse(r.request().postData() || "{}").form_data?.slice_id; } catch (e) { /* not JSON */ }
    if (sliceId == null) return;
    try {
      const data = ((await r.json()).result || []).map((q) => q.data);
      current[sliceId] = {
        status: r.status(),
        rows: data.reduce((n, d) => n + (d ? d.length : 0), 0),
        md5: crypto.createHash("md5").update(JSON.stringify(data)).digest("hex"),
      };
    } catch (e) {
      current[sliceId] = { status: r.status(), rows: null, md5: null };
    }
  });

  for (const slug of SLUGS) {
    const charts = await (await p.request.get(`${URL}/api/v1/dashboard/${slug}/charts`)).json();
    const names = Object.fromEntries((charts.result || []).map((c) => [c.id, c.slice_name]));
    current = {};
    await p.goto(`${URL}/superset/dashboard/${slug}/?standalone=1`, { waitUntil: "domcontentloaded" });
    await p.waitForTimeout(12000);
    const tabs = await p.evaluate((sel) => [...document.querySelectorAll(sel)].map((x) => x.innerText.trim()), TAB);
    for (let i = 0; i < tabs.length; i++) {
      await p.evaluate(([sel, n]) => document.querySelectorAll(sel)[n].click(), [TAB, i]);
      await p.waitForTimeout(7000);
      const errs = await p.evaluate(() => [...document.querySelectorAll("[data-test=chart-error], .ant-alert-error")]
        .map((e) => e.innerText.slice(0, 120)));
      if (errs.length) errors.push({ slug, tab: tabs[i], errs });
      const shot = path.join(OUT, "shots", `${slug}_${String(i + 1).padStart(2, "0")}.png`);
      for (let attempt = 1; attempt <= 2; attempt++) {
        try { await p.screenshot({ path: shot, timeout: 60000 }); break; } catch (e) {
          if (attempt === 2) console.log(`  no screenshot of ${slug} "${tabs[i]}": ${e.name}`);
        }
      }
    }
    const data = {};
    for (const [id, v] of Object.entries(current)) data[names[id] || `id ${id}`] = v;
    result[slug] = { tabs, chartCount: Object.keys(names).length, data };
    console.log(`${slug}: ${tabs.length} tabs, ${Object.keys(names).length} charts, ${Object.keys(data).length} returned data`);
  }
  current = null;
  fs.writeFileSync(path.join(OUT, "charts.json"), JSON.stringify({ superset: URL, result, errors }, null, 1));
  console.log(`chart errors on screen: ${errors.length}`);
  await browser.close();
})();
