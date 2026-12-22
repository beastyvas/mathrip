import { expect, test, type Page } from "@playwright/test";
import { openAt } from "./open";

async function typeMath(page: Page, latex: string) {
  await page.locator("math-field").evaluate((el, v) => {
    (el as HTMLElement & { value: string }).value = v;
    el.dispatchEvent(new Event("input", { bubbles: true }));
  }, latex);
}

test("a moved parabola is drawn without giving its equation away", async ({ page }) => {
  await openAt(page, "vertex-form", "vertex-form-s05", "algebra-2");
  const visual = page.getByTestId("visual");
  await expect(visual.locator("svg").first()).toBeVisible();
  await expect(visual.getByTestId("graph-legend")).toHaveText(/y=x2/); // only the dashed curve is named
  await expect(visual.getByTestId("graph-legend")).not.toContainText("+");
  await typeMath(page, "x^2+6x+8"); // equal, but not vertex form
  await page.getByTestId("primary").click();
  await expect(page.getByTestId("feedback")).toContainText("write it in vertex form");
  await page.getByRole("button", { name: "Why?" }).click();
  const next = page.getByTestId("walkthrough-next");
  while (await next.isEnabled()) await next.click();
  await expect(page.getByTestId("walkthrough-caption")).toContainText("Left");
});

test("a square root answer can be typed on the keypad", async ({ page }) => {
  await openAt(page, "solve-by-square-roots", "solve-by-square-roots-s10", "algebra-2");
  await page.locator("math-field").click();
  const keys = page.getByTestId("keypad");
  await keys.getByRole("button", { name: "More keys" }).click();
  await keys.getByRole("button", { name: "Square root" }).click();
  await keys.getByRole("button", { name: "Number keys" }).click();
  await keys.getByRole("button", { name: "1", exact: true }).click();
  await keys.getByRole("button", { name: "1", exact: true }).click();
  await page.getByTestId("primary").click();
  await expect(page.getByTestId("feedback")).toHaveAttribute("data-correct", "true");
});

test("completing the square fills in the missing corner", async ({ page }) => {
  await openAt(page, "completing-the-square", "completing-the-square-s03", "algebra-2");
  await typeMath(page, "100");
  await page.getByTestId("primary").click();
  await expect(page.getByTestId("feedback")).toContainText("Halve it before you square");
  await page.getByRole("button", { name: "Why?" }).click();
  const box = page.getByTestId("walkthrough").getByTestId("poly-area");
  await expect(box).not.toContainText("25");
  for (let i = 0; i < 2; i++) await page.getByTestId("walkthrough-next").click();
  await expect(box).toContainText("25");
});

test("a question about a graph shows the graph", async ({ page }) => {
  await openAt(page, "domain-range", "domain-range-s03", "algebra-2");
  await expect(page.getByTestId("visual").locator("svg").first()).toBeVisible();
  await expect(page.getByTestId("choice-0")).toBeVisible();
});
