import type { Skill } from "../content/types";

export type TileStatus = "done" | "placed" | "available" | "locked" | "soon";

/**
 * Lessons unlock in course order. Done lessons stay open, skills the placement test
 * showed you already know ("placed") stay open and don't block what follows, the first
 * remaining lesson is available, later ones are locked, and skills without a shipped
 * lesson show as "soon". Lessons in a unit that hasn't unlocked yet (see gating.ts) stay
 * locked even at the frontier.
 */
export function tileStatuses(
  ordered: Skill[],
  hasLesson: (id: string) => boolean,
  done: Set<string>,
  placed: Set<string> = new Set(),
  closed: Set<string> = new Set(),
): Map<string, TileStatus> {
  const out = new Map<string, TileStatus>();
  let openGiven = false;
  for (const s of ordered) {
    if (!hasLesson(s.id)) out.set(s.id, "soon");
    else if (done.has(s.id)) out.set(s.id, "done");
    else if (placed.has(s.id)) out.set(s.id, "placed");
    else if (closed.has(s.id)) out.set(s.id, "locked");
    else if (!openGiven) {
      out.set(s.id, "available");
      openGiven = true;
    } else out.set(s.id, "locked");
  }
  return out;
}

export function nextLesson(ordered: Skill[], statuses: Map<string, TileStatus>): Skill | undefined {
  return ordered.find((s) => statuses.get(s.id) === "available");
}
