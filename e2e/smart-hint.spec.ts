import { expect, test, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";

test.use({ serviceWorkers: "block" });

type Step = { id: string; type: string; hints: string[]; choices: { isCorrect: boolean }[] | null };
const skill = "combine-like-terms";
const lesson = JSON.parse(readFileSync(`content/${skill}.json`, "utf8")) as { steps: Step[] };
const step = lesson.steps.find((s) => s.type === "multipleChoice")!;

async function open(page: Page) {
  await page.goto(`/?step=${step.id}`);
  await page.getByTestId("tab-learn").click();
  await page.getByTestId(`tile-${skill}`).click();
  const skip = page.getByTestId("skip-ahead-start");
  const view = page.locator(`[data-step-id="${step.id}"]`);
  await expect(skip.or(view)).toBeVisible();
  if (await skip.isVisible()) await skip.click();
  await expect(view).toBeVisible();
}

async function useBuiltInHints(page: Page) {
  await expect(page.getByTestId("smart-hint")).toHaveCount(0);
  for (let i = 0; i < step.hints.length; i++) await page.getByTestId("hint").click();
  await expect(page.getByTestId("hint")).toHaveCount(0);
}

test("smarter hint: set up in Profile, asked about the wrong answer, then saved on the phone", async ({ page, context }) => {
  const asked: { headers: Record<string, string>; body: { learnerAnswer: string } }[] = [];
  await page.route("**/api/hint", async (route) => {
    asked.push({ headers: route.request().headers(), body: route.request().postDataJSON() as { learnerAnswer: string } });
    await route.fulfill({ json: { hint: "Which terms share $x$?", costUsd: 0.0002, capUsd: 1 } });
  });

  await open(page);
  await useBuiltInHints(page);
  await page.getByTestId("smart-hint").click();
  await expect(page.getByTestId("smart-hint-status")).toContainText("Profile");
  expect(asked).toHaveLength(0);

  await page.goto("/");
  await page.getByTestId("tab-profile").click();
  await page.getByTestId("hint-passcode").fill("my code");

  await open(page);
  const wrong = step.choices!.findIndex((c) => !c.isCorrect);
  await page.getByTestId(`choice-${wrong}`).click();
  await page.getByTestId("primary").click();
  await page.getByTestId("primary").click(); // Try again clears the pick
  await useBuiltInHints(page);
  await page.getByTestId("smart-hint").click();
  await expect(page.getByTestId("smart-hint-text")).toContainText("Which terms share");
  await expect(page.getByTestId("smart-hint-text").locator(".katex")).toHaveCount(1);
  expect(asked).toHaveLength(1);
  expect(asked[0]!.headers["x-axiom-passcode"]).toBe("my%20code");
  expect(asked[0]!.body.learnerAnswer).not.toBe("");
  await expect(page.getByTestId("smart-hint")).toHaveCount(0); // same answer: nothing new to ask
  if (process.env.SHOT) await page.screenshot({ path: `${process.env.SHOT}/smart.png` });

  // Same wrong answer later, with no connection: the saved hint still shows.
  await open(page);
  await page.getByTestId(`choice-${wrong}`).click();
  await useBuiltInHints(page);
  await context.setOffline(true);
  await page.getByTestId("smart-hint").click();
  await expect(page.getByTestId("smart-hint-text")).toContainText("Which terms share");
  expect(asked).toHaveLength(1);
});

test("smarter hint: when the function is down the lesson carries on", async ({ page }) => {
  await page.route("**/api/hint", (route) => route.abort());
  await page.addInitScript(() => localStorage.setItem("axiom.settings", JSON.stringify({ hintPasscode: "x" })));
  await open(page);
  await useBuiltInHints(page);
  await page.getByTestId("smart-hint").click();
  await expect(page.getByTestId("smart-hint-status")).toContainText("Couldn't get");
  await page.getByTestId(`choice-${step.choices!.findIndex((c) => c.isCorrect)}`).click();
  await page.getByTestId("primary").click();
  await expect(page.getByTestId("feedback")).toHaveAttribute("data-correct", "true");
});
