import { expect, test, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";
import { typeOnKeypad } from "./keypad";

interface Item {
  skillId: string;
  step: { type: string; answer: { value: string } };
}
const pool = JSON.parse(readFileSync("content/problems/placement.json", "utf8")) as { problems: Item[] };
const bySkill = new Map(pool.problems.map((p) => [p.skillId, p]));

async function answerCorrectly(page: Page, item: Item) {
  const { type, answer } = item.step;
  if (type === "numericInput") return typeOnKeypad(page, answer.value);
  if (type === "expressionInput") {
    const latex = answer.value.replace(/\*\*(\d+)/g, "^{$1}").replace(/\*\*/g, "^").replace(/\*/g, "\\cdot ");
    await page.locator("math-field").evaluate((el, v) => {
      (el as HTMLElement & { value: string }).value = v;
      el.dispatchEvent(new Event("input", { bubbles: true }));
    }, latex);
    return;
  }
  await page.getByTestId(`choice-${answer.value}`).click();
}

test("someone who knows it all places past every lesson", async ({ page }) => {
  await page.goto("/");
  await page.getByTestId("open-placement").click();
  await page.getByTestId("placement-start").click();
  let asked = 0;
  while (await page.getByTestId("placement-results").count() === 0) {
    const view = page.getByTestId("placement-item");
    await expect(view).toBeVisible();
    const skill = (await view.getAttribute("data-skill"))!;
    await answerCorrectly(page, bySkill.get(skill)!);
    await page.getByTestId("placement-submit").click();
    await expect(page.locator(`[data-testid="placement-item"][data-skill="${skill}"]`)).toHaveCount(0);
    asked++;
    expect(asked).toBeLessThanOrEqual(24);
  }
  await expect(page.getByTestId("placement-results")).toContainText("You know 50 of 50 skills");
  await page.screenshot({ path: "test-results/placement-results.png" });
  await page.getByTestId("placement-done").click();
  await page.getByTestId("course-algebra-foundations").click(); // Learn opens on the course you're up to
  await expect(page.getByTestId("tile-integers-add-subtract")).toHaveAttribute("data-status", "placed");
  await page.getByTestId("tab-home").click();
  await expect(page.getByTestId("open-placement")).toHaveCount(0);
  await expect(page.getByText("You're past the lessons so far")).toBeVisible();
});

test("skipping everything starts at the beginning", async ({ page }) => {
  await page.goto("/");
  await page.getByTestId("open-placement").click();
  await page.getByTestId("placement-start").click();
  while (await page.getByTestId("placement-results").count() === 0) {
    await expect(page.getByTestId("placement-item")).toBeVisible();
    const skill = await page.getByTestId("placement-item").getAttribute("data-skill");
    await page.getByTestId("placement-skip").click();
    await expect(page.locator(`[data-testid="placement-item"][data-skill="${skill}"]`)).toHaveCount(0);
  }
  await expect(page.getByTestId("placement-results")).toContainText("You know 0 of 50 skills");
  await expect(page.getByTestId("placement-start-at")).toContainText("Adding and subtracting integers");
  await page.getByTestId("placement-done").click();
  await expect(page.getByTestId("tile-integers-add-subtract")).toHaveAttribute("data-status", "available");
});
