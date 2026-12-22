import { createHintHandler } from "../server/hint.js";

/** POST /api/hint (Vercel function). All the logic lives in server/hint.ts, where it is unit-tested. */
const handle = createHintHandler({
  env: () => process.env,
  fetch: (url, init) => fetch(url, init),
  now: () => Date.now(),
});

export function POST(request: Request): Promise<Response> {
  return handle(request);
}
