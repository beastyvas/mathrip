import type { MathJson } from "./sympyParse";

/**
 * Normalize parser output to plain MathJSON arrays: unwrap {num}/{sym}/{fn} objects,
 * drop grouping (Delimiter) and read juxtaposition (InvisibleOperator) as a product,
 * except a whole number next to a numeric fraction (2\frac{1}{2}), which is a mixed number.
 * Returns null when the input contains a parse error.
 */
export function normalize(raw: unknown): MathJson | null {
  if (typeof raw === "number") return raw;
  if (typeof raw === "string") return raw;
  if (Array.isArray(raw)) {
    const [head, ...rest] = raw as [unknown, ...unknown[]];
    if (typeof head !== "string" || head === "Error" || head === "Sequence") return null;
    const args = rest.map(normalize);
    if (args.some((a) => a === null)) return null;
    const a = args as MathJson[];
    if (head === "Delimiter") return a.length === 1 ? a[0]! : null;
    if (head === "InvisibleOperator") {
      if (a.length === 2 && isInt(a[0]!) && isNumericFraction(a[1]!)) return ["Add", a[0]!, a[1]!];
      return ["Multiply", ...a];
    }
    return [head, ...a];
  }
  if (raw && typeof raw === "object") {
    const o = raw as { num?: string; sym?: string; fn?: unknown; str?: string };
    if (o.num !== undefined) {
      const n = Number(o.num.replace(/\((\d+)\)$/, "$1$1$1$1$1$1$1$1$1$1$1$1")); // 0.(3): repeat the period
      return Number.isFinite(n) ? n : null;
    }
    if (o.sym !== undefined) return o.sym;
    if (o.fn !== undefined) return normalize(o.fn);
  }
  return null;
}

const isInt = (j: MathJson) => typeof j === "number" && Number.isInteger(j) && j >= 0;
const isNumericFraction = (j: MathJson) => Array.isArray(j) && j[0] === "Divide" && isInt(j[1]!) && isInt(j[2]!);

const CONSTANTS: Record<string, number> = { Pi: Math.PI, ExponentialE: Math.E, e: Math.E };

/** Variables in an expression (symbols that are not known constants). */
export function variables(j: MathJson, out = new Set<string>()): Set<string> {
  if (typeof j === "string") {
    if (!(j in CONSTANTS)) out.add(j);
  } else if (Array.isArray(j)) {
    for (const a of j.slice(1)) variables(a, out);
  }
  return out;
}

const UNARY: Record<string, (x: number) => number> = {
  Negate: (x) => -x,
  Sqrt: Math.sqrt,
  Square: (x) => x * x,
  Half: (x) => x / 2,
  Abs: Math.abs,
  Sin: Math.sin,
  Cos: Math.cos,
  Tan: Math.tan,
  Ln: Math.log,
  Log: Math.log10,
  Lb: Math.log2,
  Exp: Math.exp,
};

/** Numeric value at a point. NaN for anything undefined or unsupported. */
export function evaluate(j: MathJson, at: Record<string, number>): number {
  if (typeof j === "number") return j;
  if (typeof j === "string") return CONSTANTS[j] ?? at[j] ?? NaN;
  const [head, ...args] = j;
  const v = args.map((a) => evaluate(a, at));
  const un = UNARY[head];
  if (un && v.length === 1) return un(v[0]!);
  switch (head) {
    case "Add":
      return v.reduce((s, x) => s + x, 0);
    case "Multiply":
      return v.reduce((s, x) => s * x, 1);
    case "Subtract":
      return v.length === 2 ? v[0]! - v[1]! : NaN;
    case "Divide":
    case "Rational":
      return v.length === 2 ? v[0]! / v[1]! : NaN;
    case "Power":
      return v.length === 2 ? realPow(v[0]!, v[1]!) : NaN;
    case "Root":
      return v.length === 2 ? realPow(v[0]!, 1 / v[1]!, v[1]!) : NaN;
    case "Log":
      return v.length === 2 ? Math.log(v[0]!) / Math.log(v[1]!) : NaN;
    default:
      return NaN;
  }
}

/** x^y over the reals, including odd roots of negatives (cube root of -8 is -2). */
function realPow(x: number, y: number, rootIndex?: number): number {
  if (x >= 0 || Number.isInteger(y)) return Math.pow(x, y);
  const n = rootIndex ?? (Number.isInteger(1 / y) ? 1 / y : NaN);
  if (Number.isInteger(n) && Math.abs(n) % 2 === 1) return -Math.pow(-x, 1 / n);
  return NaN;
}

const isSum = (j: MathJson) => Array.isArray(j) && (j[0] === "Add" || j[0] === "Subtract");

/** True when some product, power or numerator still has a sum inside: (x+1)(x-1), 2(x+3), (x+1)^2. */
export function hasProductOfSum(j: MathJson): boolean {
  if (!Array.isArray(j)) return false;
  const [head, ...args] = j;
  if ((head === "Multiply" || head === "Negate" || head === "Power" || head === "Square") && args.some(isSum)) return true;
  if (head === "Divide" && isSum(args[0]!)) return true;
  return args.some(hasProductOfSum);
}

export function isTopLevelSum(j: MathJson): boolean {
  const top = Array.isArray(j) && j[0] === "Negate" ? j[1]! : j;
  return isSum(top);
}

export function leafCount(j: MathJson): number {
  if (!Array.isArray(j)) return 1;
  return j.slice(1).reduce<number>((n, a) => n + leafCount(a), 0);
}

/** How many times a variable is written: (x + 3)^2 - 4 has 1, x^2 + 6x has 2. */
export function variableCount(j: MathJson): number {
  if (Array.isArray(j)) return j.slice(1).reduce<number>((n, a) => n + variableCount(a as MathJson), 0);
  return variables(j).size;
}

/** Terms of a sum, however it is nested: x^2 + 3x + 2x has 3. */
export function termCount(j: MathJson): number {
  if (!Array.isArray(j)) return 1;
  if (j[0] === "Add" || j[0] === "Subtract") return j.slice(1).reduce<number>((n, a) => n + termCount(a), 0);
  return j[0] === "Negate" ? termCount(j[1]!) : 1;
}

/** Factors of a product: how many hold a variable (x^2 counts twice), and the size of the number in front. */
export function factorCount(j: MathJson): { withVariable: number; number: number } {
  if (Array.isArray(j)) {
    const [head, a, b] = j as [string, MathJson, MathJson];
    if (head === "Negate") return factorCount(a);
    if (head === "Multiply") {
      return j.slice(1).map((f) => factorCount(f as MathJson)).reduce((s, f) => ({ withVariable: s.withVariable + f.withVariable, number: s.number * f.number }));
    }
    const power = head === "Square" ? 2 : head === "Power" && typeof b === "number" && Number.isInteger(b) && b > 0 ? b : null;
    if (power !== null) {
      const base = factorCount(a);
      return { withVariable: base.withVariable * power, number: base.number ** power };
    }
  }
  if (variables(j).size === 0) {
    const v = Math.abs(evaluate(j, {}));
    return { withVariable: 0, number: Number.isFinite(v) ? v : 1 };
  }
  return { withVariable: 1, number: 1 };
}

export function hasNegativeExponent(j: MathJson): boolean {
  if (!Array.isArray(j)) return false;
  if (j[0] === "Power" && variables(j[2]!).size === 0 && evaluate(j[2]!, {}) < 0) return true;
  return j.slice(1).some((a) => hasNegativeExponent(a as MathJson));
}
