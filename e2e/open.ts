import { expect, type Page } from "@playwright/test";

/** Open a lesson straight at one step (the ?step= deep link). */
export async function openAt(page: Page, skill: string, stepId: string, course?: string) {
  await page.goto(`/?step=${stepId}`);
  await page.getByTestId("tab-learn").click();
  if (course) await page.getByTestId(`course-${course}`).click();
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
