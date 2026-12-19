import Dexie, { type EntityTable } from "dexie";

export interface LessonProgress {
  skillId: string;
  status: "done";
  bestAccuracy: number;
  completions: number;
  lastCompletedAt: number;
  lastDurationMs: number;
}

export interface Attempt {
  id?: number;
  skillId: string;
  stepId: string;
  source: "lesson" | "review" | "placement";
  correct: boolean;
  response: string;
  hintsUsed: number;
  attemptNumber: number;
  at: number;
  /** Problem difficulty (review and placement items); lesson steps have none. */
  difficulty?: number;
}

/** FSRS card state per skill, plus the adaptive problem level. */
export interface SkillState {
  skillId: string;
  due: number;
  /** ts-fsrs Card as JSON. */
  card: string;
  /** Problem level 1-5 used to pick review problems. */
  difficulty: number;
  /** Clean correct answers in a row at this level (2 steps up). */
  run?: number;
  masteryScore: number;
  lastReviewedAt?: number;
}

export interface ReviewLog {
  id?: number;
  skillId: string;
  rating: number;
  at: number;
  log: string;
}

/** A content problem the learner flagged on a step, exported for fixing in the pipeline. */
export interface Report {
  id?: number;
  stepId: string;
  skillId: string;
  /** lesson, review or placement */
  where: string;
  prompt: string;
  note: string;
  at: number;
}

export interface DailyActivity {
  day: string; // local YYYY-MM-DD
  problemsSolved: number;
  lessonsCompleted: number;
  /** Finished review sessions; each earns a streak charge. */
  reviewSessions?: number;
}

export interface Streak {
  id: "main";
  current: number;
  longest: number;
  lastDay: string | null;
  charges: number;
}

export interface HintCache {
  key: string; // stepId + normalized answer
  hint: string;
  at: number;
}

/** One placement test run. The latest one decides which skills count as already known. */
export interface Placement {
  id?: number;
  at: number;
  known: string[];
  unknown: string[];
  answers: { skillId: string; itemId: string; correct: boolean; skipped: boolean }[];
}

export interface UnitReview {
  id?: number;
  unitId: string;
  score: number;
  at: number;
}

export class AxiomDB extends Dexie {
  lessonProgress!: EntityTable<LessonProgress, "skillId">;
  attempts!: EntityTable<Attempt, "id">;
  skillStates!: EntityTable<SkillState, "skillId">;
  reviewLogs!: EntityTable<ReviewLog, "id">;
  dailyActivity!: EntityTable<DailyActivity, "day">;
  streak!: EntityTable<Streak, "id">;
  hintCache!: EntityTable<HintCache, "key">;
  placements!: EntityTable<Placement, "id">;
  unitReviews!: EntityTable<UnitReview, "id">;
  reports!: EntityTable<Report, "id">;

  constructor(name = "axiom") {
    super(name);
    this.version(1).stores({
      lessonProgress: "skillId, lastCompletedAt",
      attempts: "++id, skillId, stepId, at",
      skillStates: "skillId, due",
      reviewLogs: "++id, skillId, at",
      dailyActivity: "day",
      streak: "id",
      hintCache: "key",
    });
    this.version(2).stores({ placements: "++id, at" });
    this.version(3).stores({ unitReviews: "++id, unitId, at" });
    this.version(4).stores({ reports: "++id, stepId, at" });
  }
}

export const db = new AxiomDB();

/** Ask Safari not to evict our data. Safe to call every launch; only prompts where supported. */
export async function requestPersistentStorage(): Promise<boolean> {
  if (!navigator.storage?.persist) return false;
  if (await navigator.storage.persisted?.()) return true;
  return navigator.storage.persist();
}
