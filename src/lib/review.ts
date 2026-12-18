import type { Problem, Skill } from "../content/types";

export const MAX_DUE_SKILLS = 15;

/** A small seeded RNG so sessions are reproducible in tests. */
export function rng(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function shuffle<T>(items: T[], rand: () => number): T[] {
  const out = [...items];
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [out[i], out[j]] = [out[j]!, out[i]!];
  }
  return out;
}

/** 3 problems per skill for a short session, 2 once there are 5 or more skills. */
export function perSkill(skillCount: number): number {
  return skillCount >= 5 ? 2 : 3;
}

/**
 * Pick problems for a skill at the learner's level: exact level first, then the
 * nearest levels (easier before harder at equal distance). Recently seen ids go last.
 */
export function pickProblems(pool: Problem[], skillId: string, level: number, count: number, rand: () => number, recent: Set<string> = new Set()): Problem[] {
  const mine = pool.filter((p) => p.skillId === skillId);
  const ranked = shuffle(mine, rand).sort((a, b) => {
    const da = Math.abs(a.difficulty - level) * 2 + (a.difficulty > level ? 1 : 0);
    const db = Math.abs(b.difficulty - level) * 2 + (b.difficulty > level ? 1 : 0);
    const ra = recent.has(a.id) ? 100 : 0;
    const rb = recent.has(b.id) ? 100 : 0;
    return da + ra - (db + rb);
  });
  return ranked.slice(0, count);
}

/**
 * Order items so no two in a row share a skill: always take from the skill with the
 * most items left that differs from the last one. Only impossible inputs (one skill
 * holding more than half) end with repeats, pushed to the end.
 */
export function interleave<T extends { skillId: string }>(groups: T[][], after: string | null = null): T[] {
  const queues = groups.filter((g) => g.length).map((g) => [...g]);
  const out: T[] = [];
  let last: string | null = after;
  while (queues.some((q) => q.length)) {
    const live = queues.filter((q) => q.length).sort((a, b) => b.length - a.length);
    const pick = live.find((q) => q[0]!.skillId !== last) ?? live[0]!;
    const item = pick.shift()!;
    out.push(item);
    last = item.skillId;
  }
  return out;
}

/** True when no two neighbours share a skill. */
export function isInterleaved(items: { skillId: string }[]): boolean {
  return items.every((it, i) => i === 0 || items[i - 1]!.skillId !== it.skillId);
}

export interface DueSkill {
  skillId: string;
  due: number;
  difficulty: number;
}

/** Skills due now that have review problems, most overdue first, capped. */
export function dueSkills<T extends DueSkill>(states: T[], hasPool: (id: string) => boolean, now: number): T[] {
  return states
    .filter((s) => s.due <= now && hasPool(s.skillId))
    .sort((a, b) => a.due - b.due)
    .slice(0, MAX_DUE_SKILLS);
}

export function buildSession(
  due: DueSkill[],
  pool: Problem[],
  rand: () => number,
  recent: Set<string> = new Set(),
): Problem[] {
  const n = perSkill(due.length);
  const groups = due.map((s) => pickProblems(pool, s.skillId, s.difficulty, n, rand, recent));
  return interleave(groups);
}

/** A failing skill's prerequisite to shore up: the one least likely remembered. */
export function remediationTarget(
  skill: Skill,
  hasPool: (id: string) => boolean,
  retrievabilityOf: (id: string) => number,
): string | null {
  const options = skill.prerequisites.filter(hasPool);
  if (options.length === 0) return null;
  return options.reduce((best, id) => (retrievabilityOf(id) < retrievabilityOf(best) ? id : best));
}

/** Insert remediation problems right after the current position, spaced among what's left. */
export function insertRemediation<T extends { skillId: string }>(queue: T[], position: number, extra: T[]): T[] {
  const done = queue.slice(0, position + 1);
  const bySkill = new Map<string, T[]>();
  for (const item of [...queue.slice(position + 1), ...extra]) {
    bySkill.set(item.skillId, [...(bySkill.get(item.skillId) ?? []), item]);
  }
  return [...done, ...interleave([...bySkill.values()], done.at(-1)?.skillId ?? null)];
}

/** A unit review: 12 mixed problems across the unit's skills that have problems. */
export const UNIT_REVIEW_SIZE = 12;
export const PASS_MARK = 0.85;

export function buildUnitReview(skillIds: string[], pool: Problem[], levelOf: (id: string) => number, rand: () => number): Problem[] {
  const withPool = skillIds.filter((id) => pool.some((p) => p.skillId === id));
  if (withPool.length === 0) return [];
  const base = Math.floor(UNIT_REVIEW_SIZE / withPool.length);
  let extra = UNIT_REVIEW_SIZE - base * withPool.length;
  const groups = withPool.map((id) => {
    const n = base + (extra-- > 0 ? 1 : 0);
    // Unit reviews test at level 3 and up when the pool allows it.
    const hard = pool.filter((p) => p.skillId === id && p.difficulty >= 3);
    return pickProblems(hard.length >= n ? hard : pool, id, Math.max(3, levelOf(id)), n, rand);
  });
  return interleave(groups);
}
