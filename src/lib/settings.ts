import { useSyncExternalStore } from "react";

export type Theme = "system" | "light" | "dark";

export interface Settings {
  muted: boolean;
  theme: Theme;
  /** Problems to solve each day. */
  dailyGoal: number;
  /** Unlocks /api/hint. Stays on this device: backups don't include settings. */
  hintPasscode: string;
}

export const GOALS = [5, 10, 20, 40] as const;

const KEY = "axiom.settings";
const DEFAULTS: Settings = { muted: false, theme: "system", dailyGoal: 10, hintPasscode: "" };
const listeners = new Set<() => void>();
let current: Settings = load();

function load(): Settings {
  try {
    return { ...DEFAULTS, ...JSON.parse(localStorage.getItem(KEY) ?? "{}") };
  } catch {
    return DEFAULTS;
  }
}

export function getSettings(): Settings {
  return current;
}

export function updateSettings(patch: Partial<Settings>): void {
  current = { ...current, ...patch };
  localStorage.setItem(KEY, JSON.stringify(current));
  listeners.forEach((l) => l());
}

export function subscribeSettings(cb: () => void): () => void {
  listeners.add(cb);
  return () => listeners.delete(cb);
}

export function useSettings(): Settings {
  return useSyncExternalStore(
    (cb) => {
      listeners.add(cb);
      return () => listeners.delete(cb);
    },
    () => current,
  );
}
