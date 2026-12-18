import { db } from "../db/db";
import { ContentStore } from "../content/store";
import { skillsInClosedUnits, unitGates } from "./gating";
import { nextLesson, tileStatuses } from "./path";
import { latestPlacement, unitReviewBest } from "./progress";
import { useLive } from "./useLive";

export function useCourseProgress() {
  const done = useLive(async () => new Set((await db.lessonProgress.toArray()).map((p) => p.skillId)), [], new Set<string>());
  const placement = useLive(latestPlacement, [], null);
  const mastery = useLive(async () => new Map((await db.skillStates.toArray()).map((s) => [s.skillId, s.masteryScore])), [], new Map<string, number>());
  const reviewBest = useLive(unitReviewBest, [], new Map<string, number>());
  const placed = new Set(placement?.known ?? []);
  const gates = unitGates({
    course: ContentStore.course,
    mastery,
    placed,
    unitReviewBest: reviewBest,
    hasPool: (id) => ContentStore.hasReview(id),
  });
  const ordered = ContentStore.orderedSkills();
  const statuses = tileStatuses(ordered, (id) => ContentStore.hasLesson(id), done, placed, skillsInClosedUnits(ContentStore.course, gates));
  return { ordered, statuses, done, placed, placement, gates, mastery, reviewBest, next: nextLesson(ordered, statuses) };
}
