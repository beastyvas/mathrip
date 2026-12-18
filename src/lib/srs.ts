import { createEmptyCard, fsrs, Rating, TypeConvert, type Card, type Grade } from "ts-fsrs";

/**
 * Spaced review is scheduled per skill, not per problem: one FSRS card per skill.
 * Learning steps are off, so every interval is whole days; review is a daily habit,
 * not a same-session drill.
 */
const scheduler = fsrs({ enable_short_term: false, enable_fuzz: false });

export { Rating };
export type { Grade };

export interface Performance {
  /** First-try correct over gradable items, 0..1. */
  accuracy: number;
  /** Hints opened across the whole lesson or review block. */
  hintsUsed: number;
  /** Number of gradable items. */
  items: number;
  durationMs: number;
}

/** Seconds per item that count as quick or slow. */
export const FAST_SECONDS = 20;
export const SLOW_SECONDS = 60;

/**
 * Again if under 60% right; Hard if right but leaning on hints (2+) or slow;
 * Easy if all right, no hints and quick; otherwise Good.
 */
export function ratingFor(p: Performance): Grade {
  const perItem = p.items > 0 ? p.durationMs / 1000 / p.items : 0;
  if (p.accuracy < 0.6) return Rating.Again;
  if (p.hintsUsed >= 2 || perItem > SLOW_SECONDS) return Rating.Hard;
  if (p.accuracy >= 1 && p.hintsUsed === 0 && perItem <= FAST_SECONDS) return Rating.Easy;
  return Rating.Good;
}

export const RATING_NAMES: Record<number, string> = {
  [Rating.Again]: "Again",
  [Rating.Hard]: "Hard",
  [Rating.Good]: "Good",
  [Rating.Easy]: "Easy",
};

export function serializeCard(card: Card): string {
  return JSON.stringify(card);
}

export function parseCard(json: string | undefined): Card | null {
  if (!json) return null;
  try {
    return TypeConvert.card(JSON.parse(json) as Card);
  } catch {
    return null;
  }
}

/** Apply a rating to a skill's card (a fresh card if it has none yet). */
export function schedule(cardJson: string | undefined, rating: Grade, now: Date) {
  const card: Card = parseCard(cardJson) ?? createEmptyCard<Card>(now);
  const { card: next, log } = scheduler.next(card, now, rating);
  return { card: next, cardJson: serializeCard(next), due: next.due.getTime(), log };
}

/** Chance (0..1) the skill is still remembered now. Unscheduled skills count as 0. */
export function retrievability(cardJson: string | undefined, now: Date): number {
  const card = parseCard(cardJson);
  if (!card || !card.last_review) return 0;
  return scheduler.get_retrievability(card, now, false);
}

/* ---------- Adaptive difficulty ---------- */

export const MIN_DIFFICULTY = 1;
export const MAX_DIFFICULTY = 5;

/** Step up after 2 clean (no-hint) correct answers in a row; step down after a miss. */
export function adjustDifficulty(level: number, run: number, correct: boolean, hintsUsed: number): { level: number; run: number } {
  if (!correct) return { level: Math.max(MIN_DIFFICULTY, level - 1), run: 0 };
  if (hintsUsed > 0) return { level, run: 0 };
  if (run + 1 >= 2) return { level: Math.min(MAX_DIFFICULTY, level + 1), run: 0 };
  return { level, run: run + 1 };
}

export interface MasteryAttempt {
  correct: boolean;
  difficulty?: number;
  attemptNumber: number;
  at: number;
}

/** Accuracy over the last 10 first-try attempts at difficulty 3 or higher (0 with none). */
export function masteryScore(attempts: MasteryAttempt[]): number {
  const hard = attempts
    .filter((a) => a.attemptNumber === 1 && (a.difficulty ?? 0) >= 3)
    .sort((a, b) => b.at - a.at)
    .slice(0, 10);
  if (hard.length === 0) return 0;
  return hard.filter((a) => a.correct).length / hard.length;
}
