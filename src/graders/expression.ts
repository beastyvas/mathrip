// Only the LaTeX parser of the compute engine: the full engine is several MB, too much
// for a phone app. Parsed MathJSON is evaluated by our own small evaluator (mathjson.ts).
import { parse } from "@cortex-js/compute-engine/latex-syntax";
import type { Step } from "../content/types";
import { evaluate, factorCount, hasNegativeExponent, hasProductOfSum, isTopLevelSum, leafCount, normalize, termCount, variableCount, variables } from "./mathjson";
import { parseSympy, type MathJson } from "./sympyParse";
import type { GradeResult, StepGrader } from "./types";

export type RequiredForm = "factored" | "expanded" | "simplified" | "positive" | "vertex";

/** Deterministic PRNG so grading is reproducible. */
function mulberry32(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** The learner's LaTeX as MathJSON, as written. Null when empty or not valid math. */
export function parseLatex(latex: string): MathJson | null {
  const src = latex.trim();
  if (!src) return null;
  try {
    const j = normalize(parse(src));
    if (j === null || j === "Nothing" || containsNothing(j)) return null;
    return j;
  } catch {
    return null;
  }
}

function containsNothing(j: MathJson): boolean {
  return j === "Nothing" || (Array.isArray(j) && j.slice(1).some(containsNothing));
}

/**
 * Numeric equivalence: agree at 10 random points with every variable in [-5, 5],
 * skipping points where either side is not a finite real number (relative tolerance 1e-6).
 */
export function equivalent(a: MathJson, b: MathJson, seed = 7): boolean {
  const vars = [...new Set([...variables(a), ...variables(b)])];
  const rand = mulberry32(seed);
  let agreed = 0;
  for (let tries = 0; tries < 80 && agreed < 10; tries++) {
    const point: Record<string, number> = {};
    for (const v of vars) point[v] = rand() * 10 - 5;
    const x = evaluate(a, point);
    const y = evaluate(b, point);
    if (!Number.isFinite(x) || !Number.isFinite(y)) continue;
    if (Math.abs(x - y) > 1e-6 * Math.max(1, Math.abs(x), Math.abs(y))) return false;
    agreed++;
    if (vars.length === 0) return true;
  }
  return agreed >= 3;
}

/**
 * Why an answer of the right value isn't in the form the question asks for, or null if it is.
 * The key is written in that form, so it sets the bar: as many factors, no more terms.
 */
export function formIssue(latex: string, form: RequiredForm, keySympy: string): string | null {
  const raw = parseLatex(latex);
  if (!raw) return "That doesn't read as math yet.";
  const key = parseSympy(keySympy);
  if (form === "factored") {
    if (isTopLevelSum(raw)) return "That's equal to the answer, but write it in factored form.";
    const got = factorCount(raw);
    const want = factorCount(key);
    if (got.withVariable < want.withVariable || got.number < want.number - 1e-9) return "So far so good, but there's still something left to factor.";
    return null;
  }
  if (form === "expanded") {
    if (hasProductOfSum(raw)) return "That's equal to the answer, but write it in expanded form.";
    return termCount(raw) > termCount(key) ? "That's equal, but some like terms can still be combined." : null;
  }
  if (form === "vertex") return variableCount(raw) > 1 ? "That's equal, but write it in vertex form, with $x$ showing up only once." : null;
  if (form === "positive" && hasNegativeExponent(raw)) return "That's equal, but write it with positive exponents only.";
  return leafCount(raw) <= leafCount(key) ? null : "That's equal to the answer, but write it in simplified form.";
}

export function hasForm(latex: string, form: RequiredForm, keySympy: string): boolean {
  return formIssue(latex, form, keySympy) === null;
}

export function requiredForm(step: Step): RequiredForm | null {
  if (!step.widget?.params) return null;
  try {
    const f = (JSON.parse(step.widget.params) as { form?: string }).form;
    return f === "factored" || f === "expanded" || f === "simplified" || f === "positive" || f === "vertex" ? f : null;
  } catch {
    return null;
  }
}

export const expressionGrader: StepGrader<string> = {
  canCheck(_step, response) {
    return !!response && parseLatex(response) !== null;
  },
  grade(step: Step, response: string): GradeResult {
    const got = parseLatex(response);
    if (!got) return { correct: false, feedback: "That doesn't read as math yet. Check for a missing number or bracket.", specific: true };
    if (equivalent(got, parseSympy(step.answer.value))) {
      const form = requiredForm(step);
      const issue = form && formIssue(response, form, step.answer.value);
      if (issue) return { correct: false, feedback: issue, specific: true };
      return { correct: true, feedback: step.feedback.correct, specific: false };
    }
    for (const w of step.commonWrongAnswers ?? []) {
      try {
        if (equivalent(got, parseSympy(w.value))) return { correct: false, feedback: w.feedback, specific: true };
      } catch {
        /* a malformed distractor never blocks grading */
      }
    }
    return { correct: false, feedback: step.feedback.incorrect, specific: false };
  },
};
