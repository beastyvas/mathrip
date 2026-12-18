// Renders the Axiom mark to PNG icons with Playwright's Chromium. Run: npm run icons
// (If Chromium isn't installed for this Playwright version, set PW_CHROMIUM_PATH.)
import { chromium } from "@playwright/test";
import { writeFileSync } from "node:fs";

const ACCENT = "#3654D9";
const INK = "#FFFFFF";

// Full-bleed square; iOS and Android apply their own corner masks.
function mark(size, inset) {
  const s = 64;
  const k = (64 - inset * 2) / 64;
  const t = (v) => (inset + v * k).toFixed(2);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}" viewBox="0 0 ${s} ${s}">
  <rect width="64" height="64" fill="${ACCENT}"/>
  <path d="M${t(14)} ${t(46)} L${t(32)} ${t(30)} L${t(50)} ${t(18)}" stroke="${INK}" stroke-width="${(5 * k).toFixed(2)}" stroke-linecap="round" fill="none"/>
  <circle cx="${t(14)}" cy="${t(46)}" r="${(5 * k).toFixed(2)}" fill="${INK}"/>
  <circle cx="${t(32)}" cy="${t(30)}" r="${(5 * k).toFixed(2)}" fill="${INK}"/>
  <circle cx="${t(50)}" cy="${t(18)}" r="${(5 * k).toFixed(2)}" fill="${INK}"/>
</svg>`;
}

const favicon = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect x="2" y="2" width="60" height="60" rx="14" fill="${ACCENT}"/>
  <path d="M14 46 L32 30 L50 18" stroke="${INK}" stroke-width="5" stroke-linecap="round" fill="none"/>
  <circle cx="14" cy="46" r="5" fill="${INK}"/><circle cx="32" cy="30" r="5" fill="${INK}"/><circle cx="50" cy="18" r="5" fill="${INK}"/>
</svg>
`;
writeFileSync("public/favicon.svg", favicon);

const targets = [
  ["public/icon-192.png", 192, 0],
  ["public/icon-512.png", 512, 0],
  ["public/icon-maskable-512.png", 512, 8], // keep the mark inside the 80% safe zone
  ["public/apple-touch-icon.png", 180, 0],
];

const browser = await chromium.launch(process.env.PW_CHROMIUM_PATH ? { executablePath: process.env.PW_CHROMIUM_PATH } : {});
const page = await browser.newPage({ deviceScaleFactor: 1 });
for (const [file, size, inset] of targets) {
  await page.setViewportSize({ width: size, height: size });
  await page.setContent(`<html><body style="margin:0">${mark(size, inset)}</body></html>`);
  await page.locator("svg").screenshot({ path: file, omitBackground: false });
  console.log("wrote", file);
}
await browser.close();
