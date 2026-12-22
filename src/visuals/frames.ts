import type { Visual } from "../content/types";

/** A number as text: at most 4 decimals, trailing zeros dropped. */
export function fmt(x: number): string {
  const s = (Math.round(x * 1e4) / 1e4).toString();
  return s === "-0" ? "0" : s;
}

/** Wrap negatives in parentheses, as they would be written after an operator. */
export function paren(x: number): string {
  return x < 0 ? `(${fmt(x)})` : fmt(x);
}

function gcd(a: number, b: number): number {
  a = Math.abs(a);
  b = Math.abs(b);
  while (b) [a, b] = [b, a % b];
  return a || 1;
}

export function lcm(a: number, b: number): number {
  return Math.abs(a * b) / gcd(a, b);
}

export function fracTex(n: number, d: number): string {
  if (d < 0) [n, d] = [-n, -d];
  const g = gcd(n, d);
  [n, d] = [n / g, d / g];
  if (d === 1) return fmt(n);
  return `${n < 0 ? "-" : ""}\\frac{${Math.abs(n)}}{${d}}`;
}

/** Positions on the number line: the start, then where each move lands. */
export function positions(start: number, moves: { delta: number }[]): number[] {
  const out = [start];
  for (const m of moves) out.push((out.at(-1) ?? 0) + m.delta);
  return out;
}

/** Running results of a product/quotient chain, one per term. */
export function running(terms: { op: "*" | "/" | null; value: number }[]): number[] {
  const out: number[] = [];
  for (const t of terms) {
    const prev = out[out.length - 1];
    out.push(prev === undefined ? t.value : t.op === "/" ? prev / t.value : prev * t.value);
  }
  return out;
}

/** The two fractions cut into a common number of pieces. */
export function common(a: [number, number], b: [number, number]) {
  const L = lcm(a[1], b[1]);
  return { L, an: (a[0] * L) / a[1], bn: (b[0] * L) / b[1] };
}

function percentAnswer(p: Extract<Visual, { kind: "percentBar" }>["params"]): number {
  if (p.mode === "toPercent") return (p.n / p.d) * 100;
  const part = (p.pct / 100) * p.base;
  return p.mode === "of" ? part : p.mode === "off" ? p.base - part : p.base + part;
}

/**
 * One caption per frame of the step-through solution. Frame 0 is the setup, which is also
 * what the question shows (without its caption); the last frame lands on the answer.
 */
export function frames(v: Visual): string[] {
  switch (v.kind) {
    case "numberLine": {
      const { start, moves } = v.params;
      const pos = positions(start, moves);
      return [
        `Start at $${fmt(start)}$.`,
        ...moves.map((m, i) => {
          const verb = m.op === "+" ? "Add" : "Subtract";
          const dir = m.delta < 0 ? "left" : "right";
          const flip = m.op === "-" && m.value < 0 ? " Subtracting a negative moves right." : "";
          return `${verb} $${fmt(m.value)}$: move $${fmt(Math.abs(m.delta))}$ ${dir} to $${fmt(pos[i + 1] ?? 0)}$.${flip}`;
        }),
      ];
    }
    case "signs": {
      const { terms } = v.params;
      const run = running(terms);
      const negs = terms.filter((t) => t.value < 0).length;
      const rule =
        negs === 0
          ? "No negatives, so the answer is positive."
          : `${negs} negative${negs > 1 ? "s" : ""}: ${negs % 2 ? "odd, so the answer is negative" : "even, so they cancel and the answer is positive"}.`;
      const steps = terms.slice(1).map((t, i) => {
        const sym = t.op === "/" ? "\\div" : "\\times";
        return `$${paren(run[i] ?? 0)} ${sym} ${paren(t.value)} = ${fmt(run[i + 1] ?? 0)}$`;
      });
      steps[steps.length - 1] += `. ${rule}`;
      return [`Count the negative signs first.`, ...steps];
    }
    case "exprSteps": {
      const n = v.params.steps.length;
      return v.params.steps.map((_, i) =>
        i === 0 ? "Find what to do first: it's boxed." : i === n - 1 ? `That's the answer: $${v.params.steps[i]}$.` : "Write the result, then box the next part.",
      );
    }
    case "algebraSteps":
      return v.params.lines.map((l) => l.note);
    case "polyArea":
      return v.params.notes;
    case "graph":
      return v.params.frames.map((f) => f.note);
    case "fractionBars": {
      const { a, b, op } = v.params;
      const A = fracTex(...a);
      const B = fracTex(...b);
      const start = `Here are $${A}$ and $${B}$ as bars.`;
      if (op === "*") {
        return [
          `Shade $${A}$ of the square.`,
          `Now take $${B}$ of that shaded part.`,
          `The overlap is $${fracTex(a[0] * b[0], a[1] * b[1])}$ of the whole square.`,
        ];
      }
      const { L, an, bn } = common(a, b);
      const cut =
        a[1] === b[1]
          ? `They're already cut into $${L}$ pieces.`
          : `Cut both into $${L}$ equal pieces: $\\frac{${an}}{${L}}$ and $\\frac{${bn}}{${L}}$.`;
      if (op === "/") {
        return [start, cut, `How many groups of $${bn}$ pieces fit in $${an}$ pieces? $${an} \\div ${bn} = ${fracTex(an, bn)}$.`];
      }
      const total = op === "+" ? an + bn : an - bn;
      const verb = op === "+" ? "Put them together" : `Take away $${bn}$ pieces`;
      return [start, cut, `${verb}: $\\frac{${total}}{${L}}${fracTex(total, L) === `\\frac{${total}}{${L}}` ? "" : ` = ${fracTex(total, L)}`}$.`];
    }
    case "percentBar": {
      const p = v.params;
      const ans = fmt(percentAnswer(p));
      if (p.mode === "toPercent") {
        const u = fmt(100 / p.d);
        return [
          `Cut the whole into $${p.d}$ pieces and shade $${p.n}$.`,
          `The whole is $100\\%$, so each piece is $100\\% \\div ${p.d} = ${u}\\%$.`,
          `$${p.n}$ pieces: $${p.n} \\times ${u}\\% = ${ans}\\%$.`,
        ];
      }
      const one = fmt(p.base / 100);
      const part = fmt((p.pct / 100) * p.base);
      const whole = `The whole bar is $100\\%$, which is $${fmt(p.base)}$.`;
      if (p.mode === "of") {
        return [whole, `So $1\\%$ is $${fmt(p.base)} \\div 100 = ${one}$.`, `$${p.pct}\\%$ is $${p.pct} \\times ${one} = ${ans}$.`];
      }
      return [
        whole,
        `$${p.pct}\\%$ of it is $${p.pct} \\times ${one} = ${part}$.`,
        p.mode === "off" ? `Take that off: $${fmt(p.base)} - ${part} = ${ans}$.` : `Add that on: $${fmt(p.base)} + ${part} = ${ans}$.`,
      ];
    }
  }
}

/** The number the last frame lands on (mirrors pipeline/visuals.py's check). */
export function finalValue(v: Visual): number | null {
  switch (v.kind) {
    case "numberLine": {
      return positions(v.params.start, v.params.moves).at(-1) ?? null;
    }
    case "signs": {
      return running(v.params.terms).at(-1) ?? null;
    }
    case "fractionBars": {
      const [an, ad] = v.params.a;
      const [bn, bd] = v.params.b;
      const a = an / ad;
      const b = bn / bd;
      return { "+": a + b, "-": a - b, "*": a * b, "/": a / b }[v.params.op];
    }
    case "percentBar":
      return percentAnswer(v.params);
    case "exprSteps":
    case "algebraSteps":
    case "polyArea":
    case "graph":
      return null;
  }
}

/** Whether the question may show this picture before it's answered. */
export function showsInQuestion(v: Visual): boolean {
  if (v.kind === "graph") return v.params.question;
  return v.kind !== "exprSteps" && v.kind !== "algebraSteps";
}

/** A pipeline number ("3", "-1/2") as a float for drawing. */
export function num(s: string): number {
  const [n, d] = s.split("/");
  return Number(n) / (d === undefined ? 1 : Number(d));
}
