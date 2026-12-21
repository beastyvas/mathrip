import { z } from "zod";
import type { Step } from "./types";

/**
 * Params for the interactive step types, stored as JSON in step.widget.params.
 * Mirrors the specs in pipeline/widgets.py (which verifies every answer with SymPy).
 */
const Range = z.tuple([z.number(), z.number()]);
const View = z.object({ x: Range, y: Range });

export const GraphPlotParams = z.object({
  /** "points": place `count` points. "line": drag two points to set a line. */
  mode: z.enum(["points", "line"]),
  view: View,
  count: z.number().int().min(1).max(4).default(1),
  /** Points snap to multiples of this. */
  snap: z.number().positive().default(1),
  /** Lines already drawn for reference, as SymPy in x, with a TeX label. */
  lines: z.array(z.object({ sympy: z.string(), tex: z.string() })).default([]),
});

export const SliderExploreParams = z.object({
  /** f(x; params) in SymPy syntax, e.g. "a*x + b". */
  f: z.string(),
  /** How the function is written for the learner, e.g. "y = ax + b". */
  tex: z.string(),
  sliders: z
    .array(z.object({ name: z.string(), min: z.number(), max: z.number(), step: z.number().positive(), start: z.number() }))
    .min(1)
    .max(3),
  view: View,
  /** Points the curve should pass through (drawn as rings). */
  targets: z.array(Range).default([]),
});

export const NumberLineParams = z.object({
  min: z.number(),
  max: z.number(),
  step: z.number().positive().default(1),
  /** 1 marker for x < a style answers, 2 for a < x < b. */
  markers: z.union([z.literal(1), z.literal(2)]),
  variable: z.string().default("x"),
});

export const MatchPairsParams = z.object({
  left: z.array(z.string()).min(2).max(6),
  /** In the order shown. answer.value lists, for each left item, the index of its partner here. */
  right: z.array(z.string()).min(2).max(6),
});

export const FillBlanksParams = z.object({
  /** Text with [] for each blank; blanks sit outside $...$ math. */
  template: z.string(),
  tokens: z.array(z.string()).min(2).max(8),
});

export type GraphPlotParams = z.infer<typeof GraphPlotParams>;
export type SliderExploreParams = z.infer<typeof SliderExploreParams>;
export type NumberLineParams = z.infer<typeof NumberLineParams>;
export type MatchPairsParams = z.infer<typeof MatchPairsParams>;
export type FillBlanksParams = z.infer<typeof FillBlanksParams>;

const SCHEMAS = {
  graphPlot: GraphPlotParams,
  sliderExplore: SliderExploreParams,
  numberLine: NumberLineParams,
  matchPairs: MatchPairsParams,
  fillBlanks: FillBlanksParams,
} as const;

type Kind = keyof typeof SCHEMAS;

/** The parsed widget params for an interactive step (throws on bad content; tests catch that). */
export function widgetParams<K extends Kind>(step: Step, kind: K): z.infer<(typeof SCHEMAS)[K]> {
  const raw = step.widget?.params ? (JSON.parse(step.widget.params) as unknown) : {};
  return SCHEMAS[kind].parse(raw) as z.infer<(typeof SCHEMAS)[K]>;
}

export const INTERACTIVE_KINDS = Object.keys(SCHEMAS) as Kind[];
