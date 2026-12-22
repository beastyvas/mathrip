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

const Frac = z.tuple([z.number().int(), z.number().int()]);

/** Exact numbers from the pipeline, as "3" or "-1/2". */
const Num = z.string().regex(/^-?\d+(\/\d+)?$/);
const Pt = z.tuple([Num, Num]);
const Range = z.tuple([z.number(), z.number()]);

/** A picture derived by pipeline/visuals.py from the verified answer; never written by hand. */
export const VisualSchema = z.discriminatedUnion("kind", [
  z.object({
    kind: z.literal("numberLine"),
    params: z.object({
      start: z.number(),
      moves: z.array(z.object({ op: z.enum(["+", "-"]), value: z.number(), delta: z.number() })),
    }),
  }),
  z.object({
    kind: z.literal("signs"),
    params: z.object({ terms: z.array(z.object({ op: z.enum(["*", "/"]).nullable(), value: z.number() })) }),
  }),
  z.object({ kind: z.literal("exprSteps"), params: z.object({ steps: z.array(z.string()) }) }),
  z.object({
    kind: z.literal("algebraSteps"),
    params: z.object({ lines: z.array(z.object({ tex: z.string(), note: z.string() })) }),
  }),
  z.object({
    kind: z.literal("fractionBars"),
    params: z.object({ a: Frac, b: Frac, op: z.enum(["+", "-", "*", "/"]) }),
  }),
  z.object({
    kind: z.literal("percentBar"),
    params: z.union([
      z.object({ mode: z.enum(["of", "off", "up"]), pct: z.number(), base: z.number() }),
      z.object({ mode: z.literal("toPercent"), n: z.number().int(), d: z.number().int() }),
    ]),
  }),
  z.object({
    kind: z.literal("polyArea"),
    params: z.object({
      mode: z.enum(["multiply", "factor", "complete"]),
      rows: z.array(z.string()),
      cols: z.array(z.string()),
      cells: z.array(z.array(z.string())),
      notes: z.array(z.string()),
    }),
  }),
  z.object({
    kind: z.literal("graph"),
    params: z.object({
      axes: z.tuple([z.string(), z.string()]),
      view: z.object({ x: Range, y: Range, step: Range }),
      lines: z.array(z.object({ m: Num, b: Num, tex: z.string(), dashed: z.boolean() })),
      points: z.array(z.object({ x: Num, y: Num, label: z.string() })),
      /** Curves, as SymPy-syntax rules in x. from/to bound the drawn piece; null runs off the graph. reveal: named only in the last frame. */
      curves: z.array(z.object({ expr: z.string(), tex: z.string(), dashed: z.boolean(), from: Num.nullable(), to: Num.nullable(), reveal: z.boolean().optional() })).optional(),
      marks: z.array(
        z.discriminatedUnion("type", [
          z.object({ type: z.literal("riseRun"), from: Pt, to: Pt }),
          z.object({ type: z.literal("segment"), from: Pt, to: Pt }),
          z.object({ type: z.literal("walk"), to: Pt }),
          z.object({ type: z.literal("polygon"), pts: z.array(Pt) }),
        ]),
      ),
      frames: z.array(z.object({ note: z.string(), show: z.array(z.string()), focus: z.string().nullable() })),
      ask: z.object({ what: z.string(), of: z.string().nullable() }),
      question: z.boolean(),
    }),
  }),
]);
export type Visual = z.infer<typeof VisualSchema>;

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
  visual: VisualSchema.nullable().optional(),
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

export const UnitSchema = z.object({ id: z.string(), course: z.string(), title: z.string(), skills: z.array(z.string()) });

/** The whole map: every course, with units in one learning order across courses. */
export const CourseSchema = z.object({
  courses: z.array(z.object({ id: z.string(), title: z.string() })),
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
