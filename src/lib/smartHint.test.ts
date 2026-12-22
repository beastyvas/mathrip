import "fake-indexeddb/auto";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { db } from "../db/db";
import { makeStep } from "../graders/testing";

const store = new Map<string, string>();
vi.stubGlobal("localStorage", { getItem: (k: string) => store.get(k) ?? null, setItem: (k: string, v: string) => void store.set(k, v) });
const { askSmartHint, describeAnswer, hintKey } = await import("./smartHint");
const { updateSettings } = await import("./settings");

const step = makeStep({ prompt: "Solve $2x = 8$.", answer: { kind: "number", value: "4", tolerance: null, sympy: null } });
const api = vi.fn<(url: string, init: RequestInit) => Promise<Response>>();
vi.stubGlobal("fetch", api);

beforeEach(async () => {
  await db.hintCache.clear();
  store.clear();
  api.mockReset();
  updateSettings({ hintPasscode: "pass" });
  vi.stubGlobal("navigator", { onLine: true });
});

describe("askSmartHint", () => {
  it("asks once per answer, then uses the saved hint, even offline", async () => {
    api.mockImplementation(() => Promise.resolve(Response.json({ hint: "Divide.", costUsd: 0.001, capUsd: 1 })));
    expect(await askSmartHint(step, "6", 1)).toEqual({ ok: true, hint: "Divide." });
    vi.stubGlobal("navigator", { onLine: false });
    expect(await askSmartHint(step, " 6 ", 2)).toEqual({ ok: true, hint: "Divide." });
    expect(await askSmartHint(step, "5", 2)).toEqual({ ok: false, reason: "offline" });
    expect(api).toHaveBeenCalledTimes(1);
  });

  it("stops asking once this month's total reaches the cap", async () => {
    api.mockImplementation(() => Promise.resolve(Response.json({ hint: "Divide.", costUsd: 0.6, capUsd: 1 })));
    const dec = new Date("2026-12-22T12:00:00Z");
    await askSmartHint(step, "1", 1, dec);
    await askSmartHint(step, "2", 1, dec);
    expect(await askSmartHint(step, "3", 1, dec)).toEqual({ ok: false, reason: "monthly_cap" });
    expect(api).toHaveBeenCalledTimes(2);
    expect((await askSmartHint(step, "3", 1, new Date("2027-01-02T12:00:00Z"))).ok).toBe(true);
  });

  it("explains each failure instead of throwing", async () => {
    updateSettings({ hintPasscode: "" });
    expect(await askSmartHint(step, "6", 1)).toEqual({ ok: false, reason: "setup" });
    updateSettings({ hintPasscode: "pass" });
    api.mockResolvedValueOnce(Response.json({ error: "bad_passcode" }, { status: 401 }));
    expect(await askSmartHint(step, "6", 1)).toEqual({ ok: false, reason: "bad_passcode" });
    api.mockResolvedValueOnce(new Response("<html>", { status: 200 }));
    expect(await askSmartHint(step, "6", 1)).toEqual({ ok: false, reason: "down" });
    api.mockRejectedValueOnce(new TypeError("network"));
    expect(await askSmartHint(step, "6", 1)).toEqual({ ok: false, reason: "down" });
  });
});

describe("describeAnswer", () => {
  it("puts picks and interactive answers in words", () => {
    const choices = ["add", "divide"].map((text) => ({ text, isCorrect: false, feedback: "" }));
    expect(describeAnswer(makeStep({ type: "multipleChoice", choices }), 1)).toBe("divide");
    expect(describeAnswer(makeStep({ type: "orderSteps", choices }), [1, 0])).toBe("1. divide; 2. add");
    const match = makeStep({ type: "matchPairs", widget: { kind: "matchPairs", params: JSON.stringify({ left: ["a", "b"], right: ["1", "2"] }) } });
    expect(describeAnswer(match, [1, 0])).toBe("a matched with 2; b matched with 1");
    const blanks = makeStep({ type: "fillBlanks", widget: { kind: "fillBlanks", params: JSON.stringify({ template: "[] + []", tokens: ["x", "y"] }) } });
    expect(describeAnswer(blanks, [1, 0])).toBe("y + x");
    expect(describeAnswer(blanks, null)).toBe("");
  });
  it("ignores spacing in cache keys", () => {
    expect(hintKey("s", "2x + 1")).toBe(hintKey("s", "2x+1"));
  });
});
