import { expect, test, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";
import { typeOnKeypad } from "./keypad";

interface Item {
  id: string;
  skillId: string;
  step: { answer: { value: string } };
}
const pool = JSON.parse(readFileSync("content/problems/review.json", "utf8")) as { problems: Item[] };
const byId = new Map(pool.problems.map((p) => [p.id, p]));

/** Put skills straight into the database as due now (as if their lessons were done days ago). */
async function seedDue(page: Page, skillIds: string[]) {
  await page.goto("/");
  await expect(page.getByTestId("streak")).toBeVisible();
  await page.evaluate(async (ids) => {
    const db = await new Promise<IDBDatabase>((ok, fail) => {
      const req = indexedDB.open("axiom");
      req.onsuccess = () => ok(req.result);
      req.onerror = () => fail(req.error);
    });
    await new Promise<void>((ok, fail) => {
      const tx = db.transaction("skillStates", "readwrite");
      for (const skillId of ids) tx.objectStore("skillStates").put({ skillId, due: 0, card: "", difficulty: 2, run: 0, masteryScore: 0 });
      tx.oncomplete = () => ok();
      tx.onerror = () => fail(tx.error);
    });
    db.close();
  }, skillIds);
  await page.reload();
}

/** Continue past the feedback and wait until the next item (or the summary) is on screen. */
async function advance(page: Page, from: string) {
  await page.getByTestId("primary").click();
  await expect(page.locator(`[data-testid="review-item"][data-problem="${from}"]`)).toHaveCount(0);
  await expect(page.locator('[data-testid="review-item"], [data-testid="review-complete"]').first()).toBeVisible();
}

async function current(page: Page): Promise<Item> {
  const id = await page.getByTestId("review-item").getAttribute("data-problem");
  return byId.get(id!)!;
}

test("a review session reschedules due skills and banks a streak charge", async ({ page }) => {
  await seedDue(page, ["integers-add-subtract", "order-of-operations"]);
  await expect(page.getByTestId("home-review")).toContainText("Review (2 due)");
  await page.getByTestId("home-review").click();

  let last = "";
  for (let i = 0; i < 6; i++) {
    const item = await current(page);
    expect(item.skillId).not.toBe(last); // interleaved
    last = item.skillId;
    await typeOnKeypad(page, item.step.answer.value);
    await page.getByTestId("primary").click();
    await expect(page.getByTestId("feedback")).toHaveAttribute("data-correct", "true");
    await advance(page, item.id);
  }

  await expect(page.getByTestId("review-complete")).toBeVisible();
  await expect(page.getByTestId("review-score")).toContainText("6 of 6 right");
  await expect(page.getByTestId("review-skill")).toHaveCount(2);
  await page.screenshot({ path: "test-results/review-complete.png" });
  await page.getByTestId("review-finish").click();

  await expect(page.getByTestId("home-review")).toHaveCount(0);
  await expect(page.getByTestId("charges")).toHaveAttribute("aria-label", "1 streak charge");
  await expect(page.getByTestId("heatmap")).toBeVisible();
  await page.getByTestId("tab-review").click();
  await expect(page.getByTestId("due-count")).toContainText("Nothing due");
  await expect(page.getByTestId("skill-order-of-operations")).toContainText("Level 3");
});

test("two misses on a skill add warm-up problems on its prerequisite", async ({ page }) => {
  await seedDue(page, ["order-of-operations"]);
  await page.getByTestId("home-review").click();

  for (let miss = 0; miss < 2; miss++) {
    const item = await current(page);
    await typeOnKeypad(page, "999");
    await page.getByTestId("primary").click();
    await expect(page.getByTestId("feedback")).toHaveAttribute("data-correct", "false");
    await expect(page.getByTestId("explanation")).toBeVisible();
    if (miss === 1) await expect(page.getByTestId("feedback-note")).toContainText("Multiplying and dividing integers");
    await advance(page, item.id);
  }

  const seen: string[] = [];
  while (await page.getByTestId("review-complete").count() === 0) {
    const item = await current(page);
    seen.push(item.skillId);
    await typeOnKeypad(page, item.step.answer.value);
    await page.getByTestId("primary").click();
    await advance(page, item.id);
  }
  expect(seen.filter((s) => s === "integers-multiply-divide")).toHaveLength(3);
  await expect(page.getByTestId("review-score")).toContainText("4 of 6 right");
});

test("passing a unit review records the score", async ({ page }) => {
  await seedDue(page, []);
  await page.evaluate(async () => {
    const db = await new Promise<IDBDatabase>((ok) => {
      const req = indexedDB.open("axiom");
      req.onsuccess = () => ok(req.result);
    });
    await new Promise<void>((ok) => {
      const tx = db.transaction("lessonProgress", "readwrite");
      tx.objectStore("lessonProgress").put({ skillId: "integers-add-subtract", status: "done", bestAccuracy: 1, completions: 1, lastCompletedAt: 0, lastDurationMs: 0 });
      tx.oncomplete = () => ok();
    });
    db.close();
  });
  await page.reload();
  await page.getByTestId("tab-review").click();
  const unitButton = page.locator('[data-testid^="unit-review-"]').first();
  await expect(unitButton).toContainText("Not taken");
  await unitButton.click();

  for (let i = 0; i < 12; i++) {
    const item = await current(page);
    await typeOnKeypad(page, item.step.answer.value);
    await page.getByTestId("primary").click();
    await advance(page, item.id);
  }
  await expect(page.getByTestId("review-complete")).toContainText("Unit review passed");
  await expect(page.getByTestId("review-score")).toContainText("12 of 12 right");
  await page.getByTestId("review-finish").click();
  await expect(unitButton).toContainText("Best 100%");
});
