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
