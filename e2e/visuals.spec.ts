import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";
import { typeOnKeypad } from "./keypad";

const lesson = JSON.parse(readFileSync("content/integers-add-subtract.json", "utf8")) as {
  steps: { id: string; answer: { value: string }; commonWrongAnswers: { value: string }[] | null }[];
};
const first = lesson.steps[0]!;

test("scratch pad keeps ink per problem", async ({ page }) => {
  await page.goto("/");
  await page.getByTestId("continue-lesson").click();
  await expect(page.locator(`[data-step-id="${first.id}"]`)).toBeVisible();

  await page.getByTestId("open-scratch").click();
  const pad = page.getByTestId("scratch");
  await expect(pad).toBeVisible();
  await expect(page.getByTestId("scratch-undo")).toBeDisabled();

  // Wait for the sheet to finish sliding up before drawing on it.
  const canvas = page.getByTestId("scratch-canvas");
  let last = -1;
  await expect.poll(async () => {
    const y = (await canvas.boundingBox())?.y ?? -1;
    const settled = y === last;
    last = y;
    return settled;
  }).toBe(true);
  const box = (await canvas.boundingBox())!;
  await page.mouse.move(box.x + 60, box.y + 80);
  await page.mouse.down();
  for (let i = 1; i <= 10; i++) await page.mouse.move(box.x + 60 + i * 12, box.y + 80 + i * 6);
  await page.mouse.up();
  await expect(page.getByTestId("scratch-undo")).toBeEnabled();

  await page.getByTestId("close-scratch").click();
  await expect(pad).toHaveCount(0);
  await page.getByTestId("open-scratch").click();
  await expect(page.getByTestId("scratch-undo")).toBeEnabled(); // the ink is still there
  await page.getByTestId("scratch-undo").click();
  await expect(page.getByTestId("scratch-undo")).toBeDisabled();
  await page.getByTestId("close-scratch").click();
});

test("number line shows with the question and steps through in Why?", async ({ page }) => {
  await page.goto("/");
  await page.getByTestId("continue-lesson").click();
  const view = page.locator(`[data-step-id="${first.id}"]`);
  await expect(view.getByTestId("visual")).toHaveAttribute("data-kind", "numberLine");

  const wrong = first.commonWrongAnswers?.[0]?.value ?? "100";
  await typeOnKeypad(page, wrong);
  await page.getByTestId("primary").click();
  await expect(page.getByTestId("feedback")).toHaveAttribute("data-correct", "false");
  await page.getByRole("button", { name: "Why?" }).click();

  const walk = page.getByTestId("walkthrough");
  await expect(walk).toHaveAttribute("data-frame", "0");
  await expect(page.getByTestId("walkthrough-caption")).toContainText("Start at");
  await expect(page.getByTestId("walkthrough-back")).toBeDisabled();
  await page.getByTestId("walkthrough-next").click();
  await expect(walk).toHaveAttribute("data-frame", "1");
  await expect(page.getByTestId("walkthrough-caption")).toContainText(first.answer.value.replace("-", "−").replace("−", "-"));
  await expect(page.getByTestId("walkthrough-next")).toBeDisabled();
  await expect(page.getByTestId("explanation")).toBeVisible();
});

test("theme setting overrides the phone and sources are listed", async ({ page }) => {
  await page.emulateMedia({ colorScheme: "light" });
  await page.goto("/");
  await page.getByTestId("tab-profile").click();
  await page.getByTestId("theme-dark").click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.getByTestId("tab-profile").click();
  await page.getByTestId("theme-system").click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await page.emulateMedia({ colorScheme: "dark" });
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  const course = JSON.parse(readFileSync("content/course.json", "utf8")) as { skills: { hasLesson: boolean }[] };
  await expect(page.getByTestId("sources").locator("li")).toHaveCount(course.skills.filter((s) => s.hasLesson).length);
});
