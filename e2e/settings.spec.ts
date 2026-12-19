import { expect, test } from "@playwright/test";

test("report a problem from a step, then export and reset from Profile", async ({ page }) => {
  await page.goto("/");
  await page.getByTestId("continue-lesson").click();
  await page.getByTestId("open-report").click();
  const sheet = page.getByTestId("report-sheet");
  await expect(sheet).toBeVisible();
  await expect(page.getByTestId("report-save")).toBeDisabled();
  await sheet.getByRole("button", { name: "Typo" }).click();
  await page.getByTestId("report-note").fill("Typo in the second sentence");
  await page.getByTestId("report-save").click();
  await expect(sheet).toHaveCount(0);

  await page.getByTestId("close-lesson").click();
  await page.getByTestId("tab-profile").click();
  await expect(page.getByTestId("report-count")).toContainText("1 report saved");
  await expect(page.getByTestId("export-reports")).toBeVisible();

  // Daily goal shows on Home.
  await page.getByTestId("goal-20").click();
  await expect(page.getByTestId("goal-20")).toHaveAttribute("aria-checked", "true");
  await page.getByTestId("tab-home").click();
  await expect(page.getByTestId("solved-today")).toContainText("/20");

  // Reset needs a second tap, and keeps the reports.
  await page.getByTestId("tab-profile").click();
  const reset = page.getByTestId("reset-progress");
  await reset.click();
  await expect(reset).toHaveText("Tap again to erase all progress");
  await reset.click();
  await expect(reset).toHaveText("Reset progress");
  await expect(page.getByTestId("report-count")).toContainText("1 report saved");
});
