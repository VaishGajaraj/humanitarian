// Opens every page of the built site in Chromium, at phone and desktop width, in light and
// dark mode. Fails on: serious or critical accessibility findings (axe, WCAG 2 A and AA),
// script errors, a page wider than a phone screen, a sort button that does not sort, or a
// map slider that does not redraw. Writes screenshots and report.md for the CI artifact.
//
// Usage: node check.mjs <built site folder> <output folder>

import { createServer } from "node:http";
import { readFile, readdir, mkdir, writeFile } from "node:fs/promises";
import { existsSync } from "node:fs";
import { extname, join, normalize } from "node:path";
import { chromium } from "playwright";
import AxeBuilder from "@axe-core/playwright";

const [root, out] = process.argv.slice(2);
if (!root || !out) { console.error("usage: node check.mjs <site> <out>"); process.exit(2); }

const TYPES = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".csv": "text/csv", ".json": "application/json", ".svg": "image/svg+xml" };
const server = createServer(async (req, res) => {
  const path = normalize(decodeURIComponent(new URL(req.url, "http://x").pathname)).replace(/^([.][.][/\\])+/, "");
  try {
    const body = await readFile(join(root, path.endsWith("/") ? path + "index.html" : path));
    res.writeHead(200, { "content-type": TYPES[extname(path)] || "application/octet-stream" });
    res.end(body);
  } catch { res.writeHead(404); res.end(); }
});
await new Promise((ok) => server.listen(0, "127.0.0.1", ok));
const base = `http://127.0.0.1:${server.address().port}/`;

const pages = ["index.html", "how-to-read.html", ...(existsSync(join(root, "data.html")) ? ["data.html"] : []), ...(await readdir(join(root, "views"))).filter((f) => f.endsWith(".html")).sort().map((f) => "views/" + f)];
const modes = [
  { name: "phone-light", width: 390, height: 844, scheme: "light" },
  { name: "desktop-light", width: 1280, height: 900, scheme: "light" },
  { name: "phone-dark", width: 390, height: 844, scheme: "dark" },
  { name: "desktop-dark", width: 1280, height: 900, scheme: "dark" },
];

await mkdir(join(out, "shots"), { recursive: true });
const browser = await chromium.launch();
const problems = [];
const lines = ["# Browser check", "", "| Page | Mode | Axe (serious or critical) | Other |", "|---|---|---|---|"];

for (const mode of modes) {
  const context = await browser.newContext({ viewport: { width: mode.width, height: mode.height }, colorScheme: mode.scheme });
  for (const rel of pages) {
    const page = await context.newPage();
    const errors = [];
    page.on("pageerror", (e) => errors.push("script error: " + e.message));
    page.on("console", (m) => { if (m.type() === "error") errors.push("console: " + m.text()); });
    await page.goto(base + rel, { waitUntil: "load" });

    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    if (overflow > 1) errors.push(`page is ${overflow}px wider than the screen`);

    if (mode.name === "desktop-light") {
      // a sort button must reorder its column
      const sorted = await page.evaluate(() => {
        const button = document.querySelector("table.data thead th button.sort");
        if (!button) return null;
        const th = button.closest("th");
        button.click();
        return th.getAttribute("aria-sort");
      });
      if (sorted !== null && !["ascending", "descending"].includes(sorted)) errors.push("sort button did not set aria-sort");
      // the map slider must redraw the countries
      const redrawn = await page.evaluate(() => {
        const range = document.querySelector(".map-wrap input[type=range]");
        if (!range) return null;
        const output = range.closest(".map-wrap").querySelector("output");
        const before = output ? output.textContent : "";
        range.value = range.min;
        range.dispatchEvent(new Event("input", { bubbles: true }));
        return output ? output.textContent !== before || Number(range.min) === Number(range.max) : true;
      });
      if (redrawn === false) errors.push("map slider did not redraw");

      // the lookup must answer the page's question the right way round, from the
      // address, and keep a new choice in the address (Sudan's quarters from the ledger)
      if (rel === "data.html" && (await page.$('#lk-country option[value="SDN"]'))) {
        await page.goto(base + "data.html#SDN/2024-Q1", { waitUntil: "load" });
        await page.waitForFunction(() => !/^(Reading|Pick)/.test(document.getElementById("lk-answer").textContent));
        const dark = await page.textContent("#lk-answer");
        if (!/^Not well\. .*Sudan in 2024 Q1/.test(dark)) errors.push("lookup answer for a dark quarter reads: " + dark.slice(0, 80));
        await page.selectOption("#lk-period", "2019 Q1");
        await page.waitForFunction(() => /2019 Q1/.test(document.getElementById("lk-answer").textContent));
        const seen = await page.textContent("#lk-answer");
        if (!/^Yes\. /.test(seen)) errors.push("lookup answer for a covered quarter reads: " + seen.slice(0, 80));
        if (!page.url().endsWith("#SDN/2019-Q1")) errors.push("lookup did not keep the choice in the address: " + page.url());
      }
    }

    const axe = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
    const bad = axe.violations.filter((v) => v.impact === "serious" || v.impact === "critical");
    const axeText = bad.map((v) => `${v.id} (${v.nodes.length})`).join(", ") || "none";
    for (const v of bad) problems.push(`${rel} ${mode.name}: ${v.id}: ${v.help} - e.g. ${v.nodes[0].target.join(" ")}`);
    for (const e of errors) problems.push(`${rel} ${mode.name}: ${e}`);
    lines.push(`| ${rel} | ${mode.name} | ${axeText} | ${errors.join("; ") || "none"} |`);

    await page.screenshot({ path: join(out, "shots", `${rel.replace(/[/.]/g, "_")}-${mode.name}.png`), fullPage: true });
    await page.close();
  }
  await context.close();
}

await browser.close();
server.close();
lines.push("", problems.length ? `## ${problems.length} problems` : "## No problems", "", ...problems.map((p) => "- " + p));
await writeFile(join(out, "report.md"), lines.join("\n") + "\n");
console.log(lines.join("\n"));
process.exit(problems.length ? 1 : 0);
