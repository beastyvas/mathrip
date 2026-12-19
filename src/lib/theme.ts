import { getSettings, subscribeSettings, type Theme } from "./settings";

const dark = typeof matchMedia === "function" ? matchMedia("(prefers-color-scheme: dark)") : null;

/** The scheme a theme setting shows right now. */
export function resolveTheme(theme: Theme, systemDark: boolean): "light" | "dark" {
  return theme === "system" ? (systemDark ? "dark" : "light") : theme;
}

function apply() {
  const scheme = resolveTheme(getSettings().theme, dark?.matches ?? false);
  const root = document.documentElement;
  root.dataset.theme = scheme;
  root.style.colorScheme = scheme;
  // The status bar follows the app, not the phone, when the theme is forced.
  for (const meta of document.querySelectorAll<HTMLMetaElement>('meta[name="theme-color"]')) {
    meta.content = scheme === "dark" ? "#0F1424" : "#F3F6FA";
  }
}

/** Keep <html data-theme> in step with the setting and, in System mode, with the phone. */
export function startTheme(): void {
  apply();
  dark?.addEventListener("change", apply);
  subscribeSettings(apply);
}
