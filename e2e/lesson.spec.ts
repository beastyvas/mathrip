import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";

interface Step {
  id: string;
  type: string;
  choices: { isCorrect: boolean }[] | null;
  answer: { value: string };
  commonWrongAnswers: { value: string; feedback: string }[] | null;
}

const lesson = JSON.parse(readFileSync("content/integers-add-subtract.json", "utf8")) as { steps: Step[] };

test("plays the first lesson end to end at iPhone size", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByTestId("streak")).toContainText("0");

  await page.getByTestId("continue-lesson").click();

  for (const [i, step] of lesson.steps.entries()) {
    const view = page.locator(`[data-step-id="${step.id}"]`);
    await expect(view).toBeVisible();
    const primary = page.getByTestId("primary");

    if (step.type === "explainer") {
      await primary.click();
      continue;
    }

    if (step.type === "numericInput") {
      // On the first numeric step, take a wrong path first and check its specific feedback.
      if (i === 0 && step.commonWrongAnswers?.length) {
        const wrong = step.commonWrongAnswers[0]!;
        await page.getByTestId("numeric-input").fill(wrong.value);
        await primary.click();
        await expect(page.getByTestId("feedback")).toHaveAttribute("data-correct", "false");
        await expect(primary).toHaveText("Try again");
        await page.getByTestId("hint").click();
        await primary.click();
      }
      await page.getByTestId("numeric-input").fill(step.answer.value);
    } else {
      const idx = step.choices!.findIndex((c) => c.isCorrect);
      await page.getByTestId(`choice-${idx}`).click();
    }

    await expect(primary).toHaveText("Check");
    await primary.click();
    await expect(page.getByTestId("feedback")).toHaveAttribute("data-correct", "true");
    await primary.click();
  }

  await expect(page.getByTestId("lesson-complete")).toBeVisible();
  // One step was missed on the first try.
  const gradable = lesson.steps.filter((s) => s.type !== "explainer").length;
  await expect(page.getByTestId("lesson-complete")).toContainText(`${gradable - 1}/${gradable}`);
  await page.screenshot({ path: "test-results/lesson-complete.png" });
  await page.getByTestId("finish").click();

  await expect(page.getByTestId("streak")).toContainText("1");
  await page.getByTestId("tab-learn").click();
  await expect(page.getByTestId("tile-integers-add-subtract")).toHaveAttribute("data-status", "done");
  await expect(page.getByTestId("tile-integers-multiply-divide")).toHaveAttribute("data-status", "available");
});

test("fails out after two misses and shows the explanation", async ({ page }) => {
  await page.goto("/");
  await page.getByTestId("continue-lesson").click();
  const first = lesson.steps[0]!;
  const primary = page.getByTestId("primary");
  await page.getByTestId("numeric-input").fill("999");
  await primary.click();
  await primary.click(); // Try again
  await page.getByTestId("numeric-input").fill("998");
  await primary.click();
  await expect(page.getByTestId("explanation")).toBeVisible();
  await expect(primary).toHaveText("Continue");
  await primary.click();
  await expect(page.locator(`[data-step-id="${first.id}"]`)).toHaveCount(0);
});

test("works offline after the first visit", async ({ page, context }) => {
  await page.goto("/");
  await page.evaluate(() => navigator.serviceWorker.ready);
  await page.reload();
  await context.setOffline(true);
  await page.reload();
  await page.getByTestId("continue-lesson").click();
  await expect(page.getByTestId("step")).toBeVisible();
});
