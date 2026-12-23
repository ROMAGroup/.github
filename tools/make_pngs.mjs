// Writes a still PNG next to each SVG in profile/assets, for phones: the
// GitHub app may not draw animated SVGs. Run after make_assets.py, from the
// repo root, wherever playwright-core and a Chromium are installed:
//   CHROME=/path/to/chromium node tools/make_pngs.mjs
import { readdirSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
// Resolved from the current folder or NODE_PATH: this repo has no packages.
const { chromium } = createRequire(import.meta.url)("playwright-core");

const DIR = "profile/assets/";
// The moment of each animation to keep: everything drawn, nothing mid-entry.
const STILL_MS = { hero: 4000, card: 2400 };

const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ["--no-sandbox"] });
for (const name of readdirSync(DIR).filter((f) => f.endsWith(".svg")).sort()) {
  const svg = readFileSync(DIR + name, "utf8");
  const [, width, height] = svg.match(/width="(\d+)" height="(\d+)"/).map(Number);
  // Twice a card's size, once the hero's: 1200 pixels wide either way.
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1200 / width });
  await page.setContent(`<style>body{margin:0}svg{display:block}</style>${svg}`);
  await page.evaluate((ms) => {
    for (const a of document.getAnimations()) { a.pause(); a.currentTime = ms; }
  }, STILL_MS[name.split("-")[0]]);
  await page.screenshot({ path: DIR + name.replace(".svg", ".png"), omitBackground: true });
  await page.close();
}
await browser.close();
