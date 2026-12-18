import { db } from "../db/db";
import { ContentStore } from "../content/store";
import { nextLesson, tileStatuses } from "./path";
import { useLive } from "./useLive";

export function useCourseProgress() {
  const done = useLive(async () => new Set((await db.lessonProgress.toArray()).map((p) => p.skillId)), [], new Set<string>());
  const ordered = ContentStore.orderedSkills();
  const statuses = tileStatuses(ordered, (id) => ContentStore.hasLesson(id), done);
  return { ordered, statuses, done, next: nextLesson(ordered, statuses) };
}
