import courseJson from "../../content/course.json";
import { CourseSchema, LessonSchema, ProblemPoolSchema, type Course, type Lesson, type Problem, type Skill } from "./types";

/** Bundled course map, validated once at startup. */
export const course: Course = CourseSchema.parse(courseJson);

const skillById = new Map(course.skills.map((s) => [s.id, s]));

/** Lessons are separate lazy chunks; the service worker precaches all of them for offline use. */
const lessonLoaders = import.meta.glob<{ default: unknown }>(["../../content/*.json", "!../../content/course.json"]);

function loaderFor(skillId: string) {
  return lessonLoaders[`../../content/${skillId}.json`];
}

const cache = new Map<string, Lesson>();
let placementItems: Problem[] | null = null;
let reviewItems: Problem[] | null = null;

export const ContentStore = {
  course,
  skill(id: string): Skill | undefined {
    return skillById.get(id);
  },
  /** Course order across units. */
  orderedSkills(): Skill[] {
    return course.units.flatMap((u) => u.skills.map((id) => skillById.get(id)).filter((s): s is Skill => !!s));
  },
  /** The course a skill belongs to. */
  courseOf(skillId: string): string | undefined {
    return course.units.find((u) => u.skills.includes(skillId))?.course;
  },
  hasLesson(skillId: string): boolean {
    return !!skillById.get(skillId)?.hasLesson && !!loaderFor(skillId);
  },
  async lesson(skillId: string): Promise<Lesson> {
    const hit = cache.get(skillId);
    if (hit) return hit;
    const load = loaderFor(skillId);
    if (!load) throw new Error(`No lesson bundled for ${skillId}`);
    const lesson = LessonSchema.parse((await load()).default);
    if (lesson.verified !== true) throw new Error(`Lesson ${skillId} is not verified`);
    cache.set(skillId, lesson);
    return lesson;
  },
  hasReview(skillId: string): boolean {
    return !!skillById.get(skillId)?.hasReview;
  },
  /** Review problems for every skill that has them. Only verified items are used. */
  async reviewPool(): Promise<Problem[]> {
    if (reviewItems) return reviewItems;
    const pool = ProblemPoolSchema.parse((await import("../../content/problems/review.json")).default);
    reviewItems = pool.problems.filter((p) => p.verified === true);
    return reviewItems;
  },
  /** Placement items, one per skill. Only verified items are used. */
  async placement(): Promise<Problem[]> {
    if (placementItems) return placementItems;
    const pool = ProblemPoolSchema.parse((await import("../../content/problems/placement.json")).default);
    placementItems = pool.problems.filter((p) => p.verified === true);
    return placementItems;
  },
};
