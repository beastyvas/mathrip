import type { StepType } from "../content/types";
import { choiceGrader } from "./choice";
import { expressionGrader } from "./expression";
import { numericGrader } from "./numeric";
import { graphPlotGrader } from "./graphPlot";
import { blanksGrader, matchGrader } from "./match";
import { numberLineGrader } from "./numberLine";
import { orderGrader } from "./order";
import { sliderGrader } from "./slider";
import type { StepGrader } from "./types";

/** Explainers have nothing to grade; the player shows Continue directly. */
export const graders: Partial<Record<StepType, StepGrader<never>>> = {
  multipleChoice: choiceGrader as StepGrader<never>,
  trueFalse: choiceGrader as StepGrader<never>,
  numericInput: numericGrader as StepGrader<never>,
  expressionInput: expressionGrader as StepGrader<never>,
  orderSteps: orderGrader as StepGrader<never>,
  graphPlot: graphPlotGrader as StepGrader<never>,
  sliderExplore: sliderGrader as StepGrader<never>,
  numberLine: numberLineGrader as StepGrader<never>,
  matchPairs: matchGrader as StepGrader<never>,
  fillBlanks: blanksGrader as StepGrader<never>,
};

export function isGradable(type: StepType): boolean {
  return type in graders;
}

export const SUPPORTED_TYPES: StepType[] = [
  "explainer",
  "multipleChoice",
  "trueFalse",
  "numericInput",
  "expressionInput",
  "orderSteps",
  "graphPlot",
  "sliderExplore",
  "numberLine",
  "matchPairs",
  "fillBlanks",
];

export type { GradeResult, StepGrader } from "./types";
