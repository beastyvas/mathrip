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
}

/** FSRS card state per skill (filled in Phase 4). */
export interface SkillState {
  skillId: string;
  due: number;
  card: string;
  difficulty: number;
  masteryScore: number;
}

export interface ReviewLog {
  id?: number;
  skillId: string;
  rating: number;
  at: number;
  log: string;
}

export interface DailyActivity {
  day: string; // local YYYY-MM-DD
  problemsSolved: number;
  lessonsCompleted: number;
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

export class AxiomDB extends Dexie {
  lessonProgress!: EntityTable<LessonProgress, "skillId">;
  attempts!: EntityTable<Attempt, "id">;
  skillStates!: EntityTable<SkillState, "skillId">;
  reviewLogs!: EntityTable<ReviewLog, "id">;
  dailyActivity!: EntityTable<DailyActivity, "day">;
  streak!: EntityTable<Streak, "id">;
  hintCache!: EntityTable<HintCache, "key">;
  placements!: EntityTable<Placement, "id">;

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
  }
}

export const db = new AxiomDB();

/** Ask Safari not to evict our data. Safe to call every launch; only prompts where supported. */
export async function requestPersistentStorage(): Promise<boolean> {
  if (!navigator.storage?.persist) return false;
  if (await navigator.storage.persisted?.()) return true;
  return navigator.storage.persist();
}
