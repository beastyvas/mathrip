/** Parse learner number input: integers, decimals, fractions (3/4, -3/4), mixed numbers (1 1/2). */
export function parseNumber(raw: string): number | null {
  const s = raw
    .trim()
    .replace(/[\u2212\u2013]/g, "-") // unicode minus / en dash
    .replace(/,/g, "")
    .replace(/\s+/g, " ");
  if (s === "") return null;
  const mixed = /^(-?)(\d+) (\d+)\/(\d+)$/.exec(s);
  if (mixed) {
    const [, sign, whole, num, den] = mixed;
    if (Number(den) === 0) return null;
    const v = Number(whole) + Number(num) / Number(den);
    return sign ? -v : v;
  }
  const frac = /^(-?\d+(?:\.\d+)?)\s*\/\s*(-?\d+(?:\.\d+)?)$/.exec(s);
  if (frac) {
    const den = Number(frac[2]);
    if (den === 0) return null;
    return Number(frac[1]) / den;
  }
  if (/^[-+]?(\d+\.?\d*|\.\d+)$/.test(s)) return Number(s);
  return null;
}

export function numbersMatch(a: number, b: number, tolerance: number | null): boolean {
  const tol = tolerance ?? 1e-9 * Math.max(1, Math.abs(a), Math.abs(b));
  return Math.abs(a - b) <= tol;
}

/**
 * Turn a number typed in the math field (LaTeX) into the plain form parseNumber reads:
 * "-\frac{3}{4}" -> "-3/4", "2\frac{1}{2}" -> "2 1/2". Anything that is not a plain
 * number (2+6, 3\times4) is left in a form parseNumber rejects, so a numeric step only
 * accepts a final value, not an unevaluated expression.
 */
export function latexToNumberText(latex: string): string {
  return latex
    .replace(/\\left|\\right|\\[,;!]|\\placeholder\{\}/g, "")
    .replace(/\\frac(\d)(\d)/g, "\\frac{$1}{$2}")
    .replace(/(\d)\s*\\frac\{(\d+)\}\{(\d+)\}/g, "$1 $2/$3")
    .replace(/\\frac\{([^{}]+)\}\{([^{}]+)\}/g, "$1/$2")
    .replace(/\{,\}/g, ".")
    .replace(/[{}]/g, "")
    .trim();
}
