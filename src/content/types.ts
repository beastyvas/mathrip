import { z } from "zod";

/** Mirrors schema/lesson.schema.json. Keep the two in step. */
export const SourceSchema = z.object({
  title: z.string(),
  url: z.string(),
  license: z.string(),
  adapted: z.boolean(),
});

export const StepTypeSchema = z.enum([
  "explainer",
  "multipleChoice",
  "numericInput",
  "expressionInput",
  "trueFalse",
  "orderSteps",
  "fillBlanks",
  "sliderExplore",
  "graphPlot",
  "numberLine",
  "matchPairs",
]);

export const ChoiceSchema = z.object({
  text: z.string(),
  isCorrect: z.boolean(),
  feedback: z.string(),
});

export const AnswerKeySchema = z.object({
  kind: z.enum(["none", "choiceIndex", "number", "expression", "sequence", "point", "set"]),
  value: z.string(),
  tolerance: z.number().nullable(),
  sympy: z.string().nullable(),
});

export const StepSchema = z.object({
  id: z.string(),
  type: StepTypeSchema,
  prompt: z.string(),
  choices: z.array(ChoiceSchema).nullable(),
  answer: AnswerKeySchema,
  commonWrongAnswers: z.array(z.object({ value: z.string(), feedback: z.string() })).nullable(),
  feedback: z.object({ correct: z.string(), incorrect: z.string() }),
  hints: z.array(z.string()),
  explanation: z.string(),
  widget: z.object({ kind: z.string(), params: z.string() }).nullable(),
});

export const LessonSchema = z.object({
  skillId: z.string(),
  title: z.string(),
  objective: z.string(),
  source: SourceSchema,
  steps: z.array(StepSchema),
  verified: z.boolean().optional(),
});

export const SkillSchema = z.object({
  id: z.string(),
  name: z.string(),
  prerequisites: z.array(z.string()),
  ccss: z.string().nullable().optional(),
  hasLesson: z.boolean(),
  /** Has verified review problems (content/problems/review.json). */
  hasReview: z.boolean().optional(),
});

export const UnitSchema = z.object({ id: z.string(), title: z.string(), skills: z.array(z.string()) });

export const CourseSchema = z.object({
  id: z.string(),
  title: z.string(),
  units: z.array(UnitSchema),
  skills: z.array(SkillSchema),
});

export const ProblemSchema = z.object({
  id: z.string(),
  skillId: z.string(),
  difficulty: z.number().int(),
  step: StepSchema,
  verified: z.boolean().optional(),
});

export const ProblemPoolSchema = z.object({
  pool: z.string(),
  problems: z.array(ProblemSchema),
});

export type Source = z.infer<typeof SourceSchema>;
export type StepType = z.infer<typeof StepTypeSchema>;
export type Choice = z.infer<typeof ChoiceSchema>;
export type AnswerKey = z.infer<typeof AnswerKeySchema>;
export type Step = z.infer<typeof StepSchema>;
export type Lesson = z.infer<typeof LessonSchema>;
export type Skill = z.infer<typeof SkillSchema>;
export type Unit = z.infer<typeof UnitSchema>;
export type Course = z.infer<typeof CourseSchema>;
export type Problem = z.infer<typeof ProblemSchema>;
export type ProblemPool = z.infer<typeof ProblemPoolSchema>;
