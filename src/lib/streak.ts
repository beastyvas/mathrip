import { dayDiff, shiftDay } from "./dates";

export interface DayActivity {
  day: string; // local YYYY-MM-DD
  problemsSolved: number;
  lessonsCompleted: number;
  reviewSessions?: number;
}

export const MAX_CHARGES = 2;

/** A day counts if 3 problems were solved or a lesson was finished. */
export function isActive(d: DayActivity | undefined): boolean {
  return !!d && (d.problemsSolved >= 3 || d.lessonsCompleted > 0);
}

export interface StreakState {
  current: number;
  longest: number;
  charges: number;
  /** Missed days a charge covered, oldest first. */
  covered: string[];
}

/**
 * Replays history day by day in the learner's local calendar. Each finished review
 * session earns a charge (max 2). A missed day spends a charge if one is banked and the
 * streak is running; otherwise the streak resets. Today never breaks the streak:
 * there is still time to practise.
 */
export function computeStreak(history: DayActivity[], today: string): StreakState {
  const byDay = new Map(history.map((d) => [d.day, d]));
  const first = history.map((d) => d.day).filter((d) => d <= today).sort()[0];
  const state: StreakState = { current: 0, longest: 0, charges: 0, covered: [] };
  if (!first) return state;
  const span = dayDiff(first, today);
  for (let i = 0; i <= span; i++) {
    const day = shiftDay(first, i);
    const act = byDay.get(day);
    if (isActive(act)) {
      state.current += 1;
    } else if (day !== today) {
      if (state.current > 0 && state.charges > 0) {
        state.charges -= 1;
        state.covered.push(day);
      } else {
        state.current = 0;
      }
    }
    state.longest = Math.max(state.longest, state.current);
    state.charges = Math.min(MAX_CHARGES, state.charges + (act?.reviewSessions ?? 0));
  }
  return state;
}

export interface HeatCell {
  day: string;
  level: 0 | 1 | 2 | 3 | 4;
  count: number;
}

/**
 * 12 weeks of activity as columns of 7 (Sunday first), ending with the week holding today.
 * Days after today are left out of the last column.
 */
export function heatmap(history: DayActivity[], today: string, weeks = 12): HeatCell[][] {
  const byDay = new Map(history.map((d) => [d.day, d]));
  const [y, m, d] = today.split("-").map(Number) as [number, number, number];
  const weekday = new Date(Date.UTC(y, m - 1, d)).getUTCDay();
  const start = shiftDay(today, -(weekday + 7 * (weeks - 1)));
  const cols: HeatCell[][] = [];
  for (let w = 0; w < weeks; w++) {
    const col: HeatCell[] = [];
    for (let i = 0; i < 7; i++) {
      const day = shiftDay(start, w * 7 + i);
      if (day > today) break;
      const a = byDay.get(day);
      const count = (a?.problemsSolved ?? 0) + (a?.lessonsCompleted ?? 0) * 5;
      const level = count === 0 ? 0 : count < 5 ? 1 : count < 12 ? 2 : count < 25 ? 3 : 4;
      col.push({ day, level, count });
    }
    cols.push(col);
  }
  return cols;
}
