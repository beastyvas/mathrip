import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { LessonSchema, ProblemPoolSchema, type Step, type Visual } from "../content/types";
import { fmt, fracTex, frames, finalValue, num, positions, running, showsInQuestion } from "./frames";

const dir = join(__dirname, "../../content");

function allSteps(): Step[] {
  const lessons = readdirSync(dir)
    .filter((f) => f.endsWith(".json") && f !== "course.json")
    .flatMap((f) => LessonSchema.parse(JSON.parse(readFileSync(join(dir, f), "utf8"))).steps);
  const pools = readdirSync(join(dir, "problems")).flatMap(
    (f) => ProblemPoolSchema.parse(JSON.parse(readFileSync(join(dir, "problems", f), "utf8"))).problems.map((p) => p.step),
  );
  return [...lessons, ...pools];
}

function toNumber(value: string): number {
  const [n, d] = value.trim().split("/");
  return Number(n) / (d === undefined ? 1 : Number(d));
}

describe("visual frames", () => {
  const withVisual = allSteps().filter((s): s is Step & { visual: Visual } => !!s.visual);

  it("every picture kind ships", () => {
    expect(new Set(withVisual.map((s) => s.visual.kind))).toEqual(
      new Set(["numberLine", "signs", "exprSteps", "fractionBars", "percentBar", "algebraSteps", "polyArea", "graph"]),
    );
  });

  it("every shipped picture lands on its step's answer", () => {
    for (const s of withVisual) {
      const got = finalValue(s.visual);
      if (got === null) continue;
      expect(got, s.id).toBeCloseTo(toNumber(s.answer.value), 6);
    }
  });

  it("every algebra step-through ends with x alone, on the answer", () => {
    for (const s of withVisual) {
      if (s.visual.kind !== "algebraSteps" || s.type !== "numericInput") continue;
      const last = s.visual.params.lines.at(-1)!.tex;
      const m = /^x (=|<|>|\\le|\\ge) (-?\d+)$/.exec(last);
      if (!m) continue; // fractional answers print as \frac; the pipeline checks those
      expect(Number(m[2]), s.id).toBe(toNumber(s.answer.value));
    }
  });

  it("every graph frame draws only what the scene has, inside the view", () => {
    for (const s of withVisual) {
      if (s.visual.kind !== "graph") continue;
      const p = s.visual.params;
      const ids = new Set([...p.lines.map((_, i) => `l${i}`), ...p.points.map((_, i) => `p${i}`), ...p.marks.map((_, i) => `m${i}`), ...(p.curves ?? []).map((_, i) => `c${i}`)]);
      for (const f of p.frames) {
        expect(f.show.every((id) => ids.has(id)), s.id).toBe(true);
        if (f.focus) expect(f.show, s.id).toContain(f.focus);
      }
      for (const pt of p.points) {
        expect(num(pt.x), s.id).toBeGreaterThanOrEqual(p.view.x[0]);
        expect(num(pt.x), s.id).toBeLessThanOrEqual(p.view.x[1]);
        expect(num(pt.y), s.id).toBeGreaterThanOrEqual(p.view.y[0]);
        expect(num(pt.y), s.id).toBeLessThanOrEqual(p.view.y[1]);
      }
      // A graph only shows with the question when its setup is just the prompt's own points or curve.
      const first = p.frames[0]!.show;
      if (showsInQuestion(s.visual)) expect(first.length > 0 && (first.every((id) => id.startsWith("p")) || !!p.curves), s.id).toBe(true);
    }
  });

  it("graph crossing and intercept points sit on their answer", () => {
    for (const s of withVisual) {
      if (s.visual.kind !== "graph" || s.answer.kind !== "number") continue;
      const { what, of } = s.visual.params.ask;
      if ((what !== "x" && what !== "y") || !of) continue;
      const pt = s.visual.params.points[Number(of.slice(1))]!;
      expect(num(what === "x" ? pt.x : pt.y), s.id).toBeCloseTo(toNumber(s.answer.value), 6);
    }
  });

  it("every shipped picture has a setup frame and at least one step after it", () => {
    for (const s of withVisual) {
      const caps = frames(s.visual);
      expect(caps.length, s.id).toBeGreaterThanOrEqual(2);
      expect(caps.every((c) => c.length > 0), s.id).toBe(true);
    }
  });

  it("number line: one frame per move", () => {
    const v: Visual = { kind: "numberLine", params: { start: 3, moves: [{ op: "-", value: -4, delta: 4 }] } };
    const caps = frames(v);
    expect(caps).toHaveLength(2);
    expect(caps[1]).toContain("move $4$ right to $7$");
    expect(caps[1]).toContain("Subtracting a negative moves right");
    expect(positions(3, [{ delta: 4 }, { delta: -10 }])).toEqual([3, 7, -3]);
  });

  it("signs: running products and the odd/even rule", () => {
    const v: Visual = { kind: "signs", params: { terms: [{ op: null, value: -6 }, { op: "*", value: -4 }, { op: "/", value: 3 }] } };
    expect(running(v.params.terms)).toEqual([-6, 24, 8]);
    const caps = frames(v);
    expect(caps[1]).toBe("$(-6) \\times (-4) = 24$");
    expect(caps.at(-1)).toBe("$24 \\div 3 = 8$. 2 negatives: even, so they cancel and the answer is positive.");
  });

  it("fractions: common pieces and simplified results", () => {
    const v: Visual = { kind: "fractionBars", params: { a: [2, 3], b: [1, 6], op: "+" } };
    const caps = frames(v);
    expect(caps[1]).toContain("Cut both into $6$ equal pieces");
    expect(caps[2]).toContain("\\frac{5}{6}");
    expect(fracTex(4, 6)).toBe("\\frac{2}{3}");
    expect(fracTex(-3, 1)).toBe("-3");
  });

  it("percent: 1% first, then scale up", () => {
    const v: Visual = { kind: "percentBar", params: { mode: "off", pct: 20, base: 45 } };
    expect(finalValue(v)).toBe(36);
    expect(frames(v)[2]).toBe("Take that off: $45 - 9 = 36$.");
  });

  it("order of operations is only shown after answering", () => {
    expect(showsInQuestion({ kind: "exprSteps", params: { steps: ["\\boxed{1+1}", "2"] } })).toBe(false);
    expect(fmt(0.1 + 0.2)).toBe("0.3");
  });
});
