import type { Step } from "../content/types";
import { widgetParams } from "../content/widgets";
import { db } from "../db/db";
import { getSettings } from "./settings";

export type SmartHint =
  | { ok: true; hint: string }
  | { ok: false; reason: "setup" | "offline" | "bad_passcode" | "rate_limited" | "monthly_cap" | "down" };

export const SMART_HINT_MESSAGES: Record<Extract<SmartHint, { ok: false }>["reason"], string> = {
  setup: "Add your hint passcode in Profile to turn this on.",
  offline: "Smarter hints need a connection. Everything else works offline.",
  bad_passcode: "That passcode didn't work. Check it in Profile.",
  rate_limited: "That's a lot of hints at once. Try again in a minute.",
  monthly_cap: "You've reached this month's limit for smarter hints.",
  down: "Couldn't get a smarter hint right now. Try again in a bit.",
};

/** The learner's answer in words the tutor can read ("" when there is none). */
export function describeAnswer(step: Step, value: unknown): string {
  if (value === null || value === undefined) return "";
  if (typeof value === "string") return value.trim();
  if (typeof value === "number") return step.choices?.[value]?.text ?? String(value);
  if (Array.isArray(value)) {
    const idx = value as (number | null)[];
    if (step.type === "orderSteps") return idx.map((i, n) => `${n + 1}. ${step.choices?.[i!]?.text ?? "?"}`).join("; ");
    if (step.type === "matchPairs") {
      const { left, right } = widgetParams(step, "matchPairs");
      return left.flatMap((l, i) => (right[idx[i]!] === undefined ? [] : [`${l} matched with ${right[idx[i]!]}`])).join("; ");
    }
    if (step.type === "fillBlanks") {
      const { template, tokens } = widgetParams(step, "fillBlanks");
      if (idx.every((i) => i === null || i === undefined || i < 0)) return "";
      let n = 0;
      return template.replace(/\[\]/g, () => tokens[idx[n++]!] ?? "[]");
    }
  }
  return JSON.stringify(value);
}

/** The answer key in the same words as describeAnswer. */
function describeKey(step: Step): string {
  const v = step.answer.value;
  if (step.answer.kind === "choiceIndex") return describeAnswer(step, Number(v));
  if (["orderSteps", "matchPairs", "fillBlanks"].includes(step.type)) return describeAnswer(step, v.split(",").map(Number));
  return v;
}

export function hintKey(stepId: string, answer: string): string {
  return `${stepId}|${answer.toLowerCase().replace(/\\left|\\right|\\[,;:! ]|\s/g, "")}`;
}

/* The phone's own monthly total: the server's counter forgets whenever it restarts. */
const SPEND_KEY = "axiom.hintSpend";
interface Spend { month: string; usd: number; cap: number | null }

function readSpend(now: Date): Spend {
  const month = now.toISOString().slice(0, 7);
  try {
    const s = JSON.parse(localStorage.getItem(SPEND_KEY) ?? "null") as Spend | null;
    if (s?.month === month) return s;
  } catch { /* start fresh */ }
  return { month, usd: 0, cap: null };
}

export async function askSmartHint(step: Step, value: unknown, hintLevel: number, now = new Date()): Promise<SmartHint> {
  const learnerAnswer = describeAnswer(step, value).slice(0, 1000);
  const key = hintKey(step.id, learnerAnswer);
  const cached = await db.hintCache.get(key).catch(() => undefined);
  if (cached) return { ok: true, hint: cached.hint };

  const passcode = getSettings().hintPasscode;
  if (!passcode) return { ok: false, reason: "setup" };
  if (navigator.onLine === false) return { ok: false, reason: "offline" };
  const spend = readSpend(now);
  if (spend.cap !== null && spend.usd >= spend.cap) return { ok: false, reason: "monthly_cap" };

  try {
    const res = await fetch("/api/hint", {
      method: "POST",
      headers: { "content-type": "application/json", "x-axiom-passcode": encodeURIComponent(passcode) },
      body: JSON.stringify({
        step: {
          id: step.id,
          type: step.type,
          prompt: step.prompt,
          choices: step.choices?.map((c) => c.text),
          answer: describeKey(step),
          hints: step.hints,
          widget: step.widget?.params,
        },
        learnerAnswer,
        hintLevel,
      }),
      signal: AbortSignal.timeout(27_000),
    });
    const data = (await res.json()) as { hint?: unknown; error?: string; costUsd?: number; capUsd?: number };
    if (typeof data.capUsd === "number") {
      localStorage.setItem(SPEND_KEY, JSON.stringify({ month: spend.month, usd: spend.usd + (data.costUsd ?? 0), cap: data.capUsd }));
    }
    if (res.ok && typeof data.hint === "string" && data.hint) {
      await db.hintCache.put({ key, hint: data.hint, at: now.getTime() }).catch(() => undefined);
      return { ok: true, hint: data.hint };
    }
    const e = data.error;
    return { ok: false, reason: e === "bad_passcode" || e === "rate_limited" || e === "monthly_cap" ? e : "down" };
  } catch {
    return { ok: false, reason: "down" };
  }
}
