import type { Skill } from "../content/types";

export type PlacementStatus = "known" | "unknown" | "open";

export interface PlacementAnswer {
  skillId: string;
  itemId: string;
  correct: boolean;
  skipped: boolean;
}

export interface PlacementState {
  status: Record<string, PlacementStatus>;
  answers: PlacementAnswer[];
}

/** Hard cap so the test stays around five minutes. */
export const MAX_QUESTIONS = 16;

export function initPlacement(skills: Skill[]): PlacementState {
  return { status: Object.fromEntries(skills.map((s) => [s.id, "open" as const])), answers: [] };
}

/** Every skill this one builds on, directly or indirectly. */
export function ancestors(id: string, byId: Map<string, Skill>, out = new Set<string>()): Set<string> {
  for (const p of byId.get(id)?.prerequisites ?? []) {
    if (!out.has(p)) {
      out.add(p);
      ancestors(p, byId, out);
    }
  }
  return out;
}

/** Every skill that builds on this one, directly or indirectly. */
export function descendants(id: string, skills: Skill[]): Set<string> {
  const out = new Set<string>();
  let frontier = [id];
  while (frontier.length) {
    const next: string[] = [];
    for (const s of skills) {
      if (!out.has(s.id) && s.prerequisites.some((p) => frontier.includes(p))) {
        out.add(s.id);
        next.push(s.id);
      }
    }
    frontier = next;
  }
  return out;
}

/**
 * Record one answer and spread what it tells us along the prerequisite graph:
 * solving a skill suggests its prerequisites are known; missing it suggests the skills
 * built on it are not. Inference only fills skills nobody asked about yet; a direct answer
 * always wins.
 */
export function applyAnswer(state: PlacementState, skills: Skill[], answer: PlacementAnswer): PlacementState {
  const byId = new Map(skills.map((s) => [s.id, s]));
  const status = { ...state.status, [answer.skillId]: answer.correct ? "known" : "unknown" } as PlacementState["status"];
  const spread = answer.correct ? ancestors(answer.skillId, byId) : descendants(answer.skillId, skills);
  for (const id of spread) if (status[id] === "open") status[id] = answer.correct ? "known" : "unknown";
  return { status, answers: [...state.answers, answer] };
}

/**
 * The next skill to ask about: the open skill that splits the remaining open skills most
 * evenly (a binary search over the prerequisite graph). Null when done.
 */
export function nextSkill(state: PlacementState, ordered: Skill[], hasItem: (id: string) => boolean): string | null {
  if (state.answers.length >= MAX_QUESTIONS) return null;
  const byId = new Map(ordered.map((s) => [s.id, s]));
  const open = ordered.filter((s) => state.status[s.id] === "open" && hasItem(s.id));
  if (!open.length) return null;
  let best: Skill | null = null;
  let bestScore = -1;
  for (const s of open) {
    const up = [...ancestors(s.id, byId)].filter((id) => state.status[id] === "open").length;
    const down = [...descendants(s.id, ordered)].filter((id) => state.status[id] === "open").length;
    const score = Math.min(up, down) * 1000 + up + down;
    if (score > bestScore) {
      best = s;
      bestScore = score;
    }
  }
  return best!.id;
}

/** Share of skills the test has settled, for the progress bar. */
export function settled(state: PlacementState): number {
  const all = Object.values(state.status);
  return all.length ? all.filter((s) => s !== "open").length / all.length : 1;
}

/** Final split. Anything still open after the cap counts as not yet known. */
export function placementResult(state: PlacementState, ordered: Skill[]) {
  const known = ordered.filter((s) => state.status[s.id] === "known").map((s) => s.id);
  const unknown = ordered.filter((s) => state.status[s.id] !== "known").map((s) => s.id);
  return { known, unknown, startAt: unknown[0] ?? null };
}
