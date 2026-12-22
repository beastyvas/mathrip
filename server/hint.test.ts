import { describe, expect, it, vi } from "vitest";
import { createHintHandler, givesAway, type HintRequest } from "./hint";

const ENV = { ANTHROPIC_API_KEY: "k", HINT_PASSCODE: "open sesame é" };
const BODY: HintRequest = {
  step: { id: "s1", type: "numericInput", prompt: "Solve $2x + 3 = 11$.", answer: "4", hints: ["Undo the $+3$ first."] },
  learnerAnswer: "7",
  hintLevel: 2,
};

function claude(text: string, over: object = {}) {
  return Response.json({ stop_reason: "end_turn", content: [{ type: "thinking", thinking: "" }, { type: "text", text }], usage: { input_tokens: 1000, output_tokens: 200 }, ...over });
}

function setup(replies: (() => Response)[], env: Record<string, string | undefined> = ENV) {
  const clock = { now: Date.UTC(2026, 11, 22) };
  const api = vi.fn((url: string, init: RequestInit) => {
    void url; void init;
    const next = replies.length > 1 ? replies.shift()! : replies[0]!;
    return Promise.resolve(next());
  });
  const handle = createHintHandler({ env: () => env, fetch: api, now: () => clock.now });
  const post = (body: unknown = BODY, passcode = ENV.HINT_PASSCODE) =>
    handle(new Request("http://x/api/hint", { method: "POST", headers: { "x-axiom-passcode": encodeURIComponent(passcode) }, body: JSON.stringify(body) }));
  return { post, api, clock };
}

describe("/api/hint", () => {
  it("returns a hint and what it cost", async () => {
    const { post, api } = setup([() => claude("Did you subtract $3$ from both sides?")]);
    const res = await post();
    expect(res.status).toBe(200);
    const data = (await res.json()) as { hint: string; costUsd: number; capUsd: number };
    expect(data.hint).toBe("Did you subtract $3$ from both sides?");
    expect(data.costUsd).toBeCloseTo(0.0002, 8);
    expect(data.capUsd).toBe(1);
    const sent = JSON.parse(api.mock.calls[0]![1].body as string) as { model: string; messages: { content: string }[] };
    expect(sent.model).toBe("claude-haiku-5-5");
    expect(sent.messages[0]!.content).toContain("<learner_answer>7</learner_answer>");
  });

  it("refuses without setup, a passcode or a valid body, and never calls Claude", async () => {
    const off = setup([() => claude("x")], {});
    expect((await off.post()).status).toBe(503);
    const { post, api } = setup([() => claude("x")]);
    expect((await post(BODY, "nope")).status).toBe(401);
    expect((await post({ step: {} })).status).toBe(400);
    expect((await post({ ...BODY, learnerAnswer: "9".repeat(30_000) })).status).toBe(400);
    expect(api).not.toHaveBeenCalled();
  });

  it("limits bursts, wrong passcodes included", async () => {
    const { post, clock } = setup([() => claude("Look again.")]);
    for (let i = 0; i < 8; i++) await post(BODY, i % 2 ? "nope" : undefined);
    expect((await post()).status).toBe(429);
    clock.now += 61_000;
    expect((await post()).status).toBe(200);
  });

  it("stops at the monthly cap and starts again next month", async () => {
    const { post, api, clock } = setup([() => claude("Look again.")], { ...ENV, HINT_MONTHLY_CAP_USD: "0.0003" });
    await post();
    await post();
    const res = await post();
    expect(res.status).toBe(402);
    expect(await res.json()).toMatchObject({ error: "monthly_cap", capUsd: 0.0003 });
    expect(api).toHaveBeenCalledTimes(2);
    clock.now = Date.UTC(2027, 0, 2);
    expect((await post()).status).toBe(200);
  });

  it("retries once when the hint gives the answer away, then gives up", async () => {
    const ok = setup([() => claude("So $x = 4$."), () => claude("What undoes adding 3?")]);
    expect(await (await ok.post()).json()).toMatchObject({ hint: "What undoes adding 3?", costUsd: expect.closeTo(0.0004, 8) as number });
    const bad = setup([() => claude("The answer is 4.")]);
    expect((await bad.post()).status).toBe(502);
    expect(bad.api).toHaveBeenCalledTimes(2);
  });

  it("reports refusals, cut-off replies and outages as failures", async () => {
    expect((await setup([() => claude("", { stop_reason: "refusal", content: [] })]).post()).status).toBe(502);
    expect((await setup([() => claude("Half a", { stop_reason: "max_tokens" })]).post()).status).toBe(502);
    expect((await setup([() => new Response("busy", { status: 529 })]).post()).status).toBe(502);
  });
});

describe("givesAway", () => {
  const step = (answer: string, prompt = "") => ({ answer, prompt });
  it("catches stated answers", () => {
    expect(givesAway("You get $2x + 6$ here.", step("2x+6"))).toBe(true);
    expect(givesAway("the answer is $\\frac{3}{4}$", step("3/4"))).toBe(true);
    expect(givesAway("so x is 4.", step("4"))).toBe(true);
  });
  it("lets fair hints through", () => {
    expect(givesAway("There are 4 terms. What is 40 - 3?", step("4"))).toBe(false);
    expect(givesAway("Start from $12x + 6$.", step("2x+6"))).toBe(false);
    expect(givesAway("You have $2x + 6$ on the left.", step("2x+6", "Factor $2x + 6$"))).toBe(false);
  });
});
