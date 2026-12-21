import { expect, test, type Locator, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";

type Step = { id: string; type: string; answer: { value: string }; widget: { params: string } | null };

function stepOf(skill: string, type: string): Step & { params: Record<string, unknown> } {
  const lesson = JSON.parse(readFileSync(`content/${skill}.json`, "utf8")) as { steps: Step[] };
  const s = lesson.steps.find((x) => x.type === type)!;
  return { ...s, params: JSON.parse(s.widget!.params) as Record<string, unknown> };
}

/** Open a lesson straight at one step (the ?step= deep link). */
async function openAt(page: Page, skill: string, stepId: string) {
  await page.goto(`/?step=${stepId}`);
  await page.getByTestId("tab-learn").click();
  await page.getByTestId(`tile-${skill}`).click();
  const skip = page.getByTestId("skip-ahead-start");
  const view = page.locator(`[data-step-id="${stepId}"]`);
  await expect(skip.or(view)).toBeVisible();
  if (await skip.isVisible()) await skip.click();
  await expect(view).toBeVisible();
  // Wait for the step's slide-in to finish so positions are final.
  let last = "";
  await expect
    .poll(async () => {
      const b = await view.boundingBox();
      const now = JSON.stringify(b);
      const settled = now === last;
      last = now;
      return settled;
    })
    .toBe(true);
}

async function check(page: Page, correct: boolean) {
  await page.getByTestId("primary").click();
  await expect(page.getByTestId("feedback")).toHaveAttribute("data-correct", String(correct));
}

/** Page position of graph coordinates (x, y) on a Mafs grid with padding 0. */
async function graphPoint(svg: Locator, view: { x: number[]; y: number[] }, x: number, y: number) {
  const b = (await svg.boundingBox())!;
  return {
    x: b.x + ((x - view.x[0]!) / (view.x[1]! - view.x[0]!)) * b.width,
    y: b.y + ((view.y[1]! - y) / (view.y[1]! - view.y[0]!)) * b.height,
  };
}

test("graphPlot: tap the grid to place the crossing point of two lines", async ({ page }) => {
  const s = stepOf("systems-by-graphing", "graphPlot");
  await openAt(page, "systems-by-graphing", s.id);
  const svg = page.getByTestId("interactive-graph").locator("svg").first();
  const view = s.params.view as { x: number[]; y: number[] };
  await expect(page.getByTestId("primary")).toBeDisabled();

  // A wrong spot first, then move it with a second tap.
  let at = await graphPoint(svg, view, 3, 1);
  await page.mouse.click(at.x, at.y);
  await check(page, false);
  await page.getByTestId("primary").click(); // Try again keeps the point
  at = await graphPoint(svg, view, 1, 3);
  await page.mouse.click(at.x, at.y);
  await check(page, true);
});

test("graphPlot: drag two dots to draw a line", async ({ page }) => {
  const s = stepOf("graph-by-points", "graphPlot");
  await openAt(page, "graph-by-points", s.id);
  const svg = page.getByTestId("interactive-graph").locator("svg").first();
  const view = s.params.view as { x: number[]; y: number[] };
  // The dots start on a horizontal line at y = 0: (-2, 0) and (2, 0).
  for (const [from, to] of [
    [[-2, 0], [0, 1]],
    [[2, 0], [1, 3]],
  ] as const) {
    const a = await graphPoint(svg, view, from[0], from[1]);
    const b = await graphPoint(svg, view, to[0], to[1]);
    await page.mouse.move(a.x, a.y);
    await page.mouse.down();
    for (let i = 1; i <= 8; i++) await page.mouse.move(a.x + ((b.x - a.x) * i) / 8, a.y + ((b.y - a.y) * i) / 8);
    await page.mouse.up();
  }
  await check(page, true);
});

test("sliderExplore: the rings fill when the line passes through them", async ({ page }) => {
  const s = stepOf("slope-intercept-form", "sliderExplore");
  await openAt(page, "slope-intercept-form", s.id);
  await expect(page.getByTestId("slider-target-0")).toHaveAttribute("data-hit", "false");
  await page.getByTestId("slider-b").fill("-1");
  await expect(page.getByTestId("slider-target-0")).toHaveAttribute("data-hit", "true");
  await expect(page.getByTestId("slider-readout")).toContainText("x");
  await check(page, false); // slope still 1
  await expect(page.getByTestId("feedback")).toContainText("m");
  await page.getByTestId("primary").click();
  await page.getByTestId("slider-m").fill("2");
  await expect(page.getByTestId("slider-target-1")).toHaveAttribute("data-hit", "true");
  await check(page, true);
});

test("numberLine: drag both dots, fill one, and the interval is right", async ({ page }) => {
  const s = stepOf("compound-inequalities", "numberLine");
  await openAt(page, "compound-inequalities", s.id);
  const line = page.getByTestId("number-line-input");
  const p = s.params as { min: number; max: number };
  const box = (await line.boundingBox())!;
  const px = (n: number) => box.x + ((22 + ((n - p.min) / (p.max - p.min)) * (340 - 44)) / 340) * box.width;
  const y = box.y + (46 / 80) * box.height;
  const from = [Number(await page.getByTestId("nl-marker-0").getAttribute("data-at")), Number(await page.getByTestId("nl-marker-1").getAttribute("data-at"))];
  for (const [a, b] of [
    [from[0]!, 1],
    [from[1]!, 5],
  ]) {
    await page.mouse.move(px(a), y);
    await page.mouse.down();
    for (let i = 1; i <= 6; i++) await page.mouse.move(px(a) + ((px(b) - px(a)) * i) / 6, y);
    await page.mouse.up();
  }
  await expect(page.getByTestId("nl-marker-0")).toHaveAttribute("data-at", "1");
  await expect(page.getByTestId("nl-marker-1")).toHaveAttribute("data-at", "5");
  await check(page, false); // both dots still open
  await expect(page.getByTestId("feedback")).toContainText("closed");
  await page.getByTestId("primary").click();
  await page.getByTestId("nl-fill-0-closed").click();
  await check(page, true);
});

test("matchPairs: tap a left item, then its partner", async ({ page }) => {
  const s = stepOf("combine-like-terms", "matchPairs");
  await openAt(page, "combine-like-terms", s.id);
  const key = s.answer.value.split(",").map(Number);
  for (const [i, r] of key.entries()) {
    await page.getByTestId(`match-left-${i}`).click();
    await page.getByTestId(`match-right-${r}`).click();
  }
  await check(page, true);
});

test("fillBlanks: tiles drop into the slots in order", async ({ page }) => {
  const s = stepOf("distributive-property", "fillBlanks");
  await openAt(page, "distributive-property", s.id);
  const key = s.answer.value.split(",").map(Number);
  await page.getByTestId(`token-${key[1]}`).click(); // wrong order first
  await page.getByTestId(`token-${key[0]}`).click();
  await check(page, false);
  await page.getByTestId("primary").click();
  await page.getByTestId("blank-0").click(); // empty both slots
  await page.getByTestId("blank-1").click();
  await page.getByTestId("blank-0").click();
  for (const t of key) await page.getByTestId(`token-${t}`).click();
  await check(page, true);
});
