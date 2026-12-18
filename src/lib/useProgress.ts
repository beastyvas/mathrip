import { db } from "../db/db";
import { ContentStore } from "../content/store";
import { nextLesson, tileStatuses } from "./path";
import { latestPlacement } from "./progress";
import { useLive } from "./useLive";

export function useCourseProgress() {
  const done = useLive(async () => new Set((await db.lessonProgress.toArray()).map((p) => p.skillId)), [], new Set<string>());
  const placement = useLive(latestPlacement, [], null);
  const placed = new Set(placement?.known ?? []);
  const ordered = ContentStore.orderedSkills();
  const statuses = tileStatuses(ordered, (id) => ContentStore.hasLesson(id), done, placed);
  return { ordered, statuses, done, placed, placement, next: nextLesson(ordered, statuses) };
}
