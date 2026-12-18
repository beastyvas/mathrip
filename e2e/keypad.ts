import type { Page } from "@playwright/test";

const KEY: Record<string, string> = { "-": "Minus", ".": "Decimal point", "/": "Fraction" };

/** Clear the answer field and type a plain answer ("-3/4", "2.5") on the on-screen keypad. */
export async function typeOnKeypad(page: Page, value: string) {
  const keypad = page.getByTestId("keypad");
  const del = keypad.locator('[data-key="Delete"]');
  for (let i = 0; i < 8; i++) await del.click();
  for (const ch of value) {
    await keypad.locator(`[data-key="${KEY[ch] ?? ch}"]`).click();
  }
}
