import { expect, test, type Page } from "@playwright/test";
import { openAt } from "./open";

async function typeMath(page: Page, latex: string) {
  await page.locator("math-field").evaluate((el, v) => {
    (el as HTMLElement & { value: string }).value = v;
    el.dispatchEvent(new Event("input", { bubbles: true }));
  }, latex);
}

test("Learn switches between courses and Algebra 2 lessons open", async ({ page }) => {
  await page.goto("/");
  await page.getByTestId("tab-learn").click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Algebra Foundations");
  await expect(page.getByTestId("tile-multiply-divide-powers")).toHaveCount(0);
  await page.getByTestId("course-algebra-2").click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Algebra 2");
  await expect(page.getByTestId("tile-integers-add-subtract")).toHaveCount(0);
  await expect(page.getByTestId("tile-quadratic-formula")).toHaveAttribute("data-status", "soon");
  await page.getByTestId("tile-multiply-divide-powers").click();
  await page.getByTestId("skip-ahead-start").click();
  await expect(page.getByText("A video gets shared.")).toBeVisible();
});

test("factoring shows the box, wants it fully factored, and walks through it", async ({ page }) => {
  await openAt(page, "factor-trinomials", "factor-trinomials-s03", "algebra-2");
  const box = page.getByTestId("visual").getByTestId("poly-area");
  await expect(box).toContainText("?"); // the sides stay hidden until it's answered
  await expect(page.getByTestId("walkthrough")).toHaveCount(0);

  // The question typed back in is equal, but it isn't factored.
  await typeMath(page, "x^{2}+5x+6");
  await page.getByTestId("primary").click();
  await expect(page.getByTestId("feedback")).toHaveAttribute("data-correct", "false");
  await expect(page.getByTestId("feedback")).toContainText("write it in factored form");

  await page.getByRole("button", { name: "Why?" }).click();
  await expect(page.getByTestId("walkthrough")).toHaveAttribute("data-frames", "3");
  await page.getByTestId("walkthrough-next").click();
  await expect(page.getByTestId("walkthrough-caption")).toContainText("must add to");
  await page.getByTestId("walkthrough-next").click();
  await expect(page.getByTestId("walkthrough").getByTestId("poly-area")).not.toContainText("?");
});

test("brackets can go in either order", async ({ page }) => {
  await openAt(page, "factor-trinomials", "factor-trinomials-s03", "algebra-2");
  await typeMath(page, "(x+3)(x+2)");
  await page.getByTestId("primary").click();
  await expect(page.getByTestId("feedback")).toHaveAttribute("data-correct", "true");
});

test("a parabola's two crossings are both solutions", async ({ page }) => {
  await openAt(page, "solve-by-factoring", "solve-by-factoring-s04", "algebra-2");
  const svg = page.getByTestId("interactive-graph").locator("svg").first();
  const b = (await svg.boundingBox())!;
  // View is x -4..6, y -5..6.
  for (const x of [-1, 3]) await page.mouse.click(b.x + ((x + 4) / 10) * b.width, b.y + (6 / 11) * b.height);
  await page.getByTestId("primary").click();
  await expect(page.getByTestId("feedback")).toHaveAttribute("data-correct", "true");
});
