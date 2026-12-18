import type { Course } from "../content/types";
import { PASS_MARK } from "./review";

export const MASTERY_TO_UNLOCK = 0.85;

export interface GateInput {
  course: Course;
  mastery: Map<string, number>;
  /** Skills the placement test marked known: they count as mastered. */
  placed: Set<string>;
  /** Best unit-review score by unit id, 0..1. */
  unitReviewBest: Map<string, number>;
  /** Skills that have review problems; ones without can't be measured and don't block. */
  hasPool: (skillId: string) => boolean;
}

export interface UnitGate {
  unitId: string;
  open: boolean;
  /** Outside-the-unit skills this unit builds on. */
  prerequisites: string[];
  /** Prerequisites still under the mastery bar. */
  missing: string[];
  /** The unit whose review also opens this one. */
  previousUnitId: string | null;
}

/**
 * The first unit is always open. Any later unit opens when every skill it builds on from
 * outside the unit is mastered (score at least 0.85, or known from placement), or when the
 * previous unit's review was passed at 85% or better.
 */
export function unitGates({ course, mastery, placed, unitReviewBest, hasPool }: GateInput): Map<string, UnitGate> {
  const prereqsOf = new Map(course.skills.map((s) => [s.id, s.prerequisites]));
  const out = new Map<string, UnitGate>();
  course.units.forEach((unit, i) => {
    const inUnit = new Set(unit.skills);
    const prerequisites = [...new Set(unit.skills.flatMap((id) => prereqsOf.get(id) ?? []))].filter((id) => !inUnit.has(id));
    const missing = prerequisites.filter((id) => hasPool(id) && !placed.has(id) && (mastery.get(id) ?? 0) < MASTERY_TO_UNLOCK);
    const previousUnitId = i > 0 ? course.units[i - 1]!.id : null;
    const reviewPassed = previousUnitId !== null && (unitReviewBest.get(previousUnitId) ?? 0) >= PASS_MARK;
    out.set(unit.id, { unitId: unit.id, open: i === 0 || missing.length === 0 || reviewPassed, prerequisites, missing, previousUnitId });
  });
  return out;
}

/** Skills that sit in a closed unit. */
export function skillsInClosedUnits(course: Course, gates: Map<string, UnitGate>): Set<string> {
  return new Set(course.units.filter((u) => !gates.get(u.id)?.open).flatMap((u) => u.skills));
}
