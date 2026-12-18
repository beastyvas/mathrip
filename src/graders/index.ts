import type { StepType } from "../content/types";
import { choiceGrader } from "./choice";
import { expressionGrader } from "./expression";
import { numericGrader } from "./numeric";
import { orderGrader } from "./order";
import type { StepGrader } from "./types";

/** Explainers have nothing to grade; the player shows Continue directly. */
export const graders: Partial<Record<StepType, StepGrader<never>>> = {
  multipleChoice: choiceGrader as StepGrader<never>,
  trueFalse: choiceGrader as StepGrader<never>,
  numericInput: numericGrader as StepGrader<never>,
  expressionInput: expressionGrader as StepGrader<never>,
  orderSteps: orderGrader as StepGrader<never>,
};

export function isGradable(type: StepType): boolean {
  return type in graders;
}

export const SUPPORTED_TYPES: StepType[] = ["explainer", "multipleChoice", "trueFalse", "numericInput", "expressionInput", "orderSteps"];

export type { GradeResult, StepGrader } from "./types";
