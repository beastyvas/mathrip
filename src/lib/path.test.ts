import { describe, expect, it } from "vitest";
import type { Skill } from "../content/types";
import { nextLesson, tileStatuses } from "./path";

const sk = (id: string): Skill => ({ id, name: id, prerequisites: [], hasLesson: true });
const ordered = ["a", "b", "c", "d"].map(sk);
const has = (id: string) => id !== "d";

describe("tileStatuses", () => {
  it("opens only the first unfinished lesson", () => {
    const s = tileStatuses(ordered, has, new Set());
    expect([...s.values()]).toEqual(["available", "locked", "locked", "soon"]);
  });
  it("keeps done lessons open and moves the frontier", () => {
    const s = tileStatuses(ordered, has, new Set(["a"]));
    expect([...s.values()]).toEqual(["done", "available", "locked", "soon"]);
    expect(nextLesson(ordered, s)?.id).toBe("b");
  });
  it("has no next lesson when everything shipped is done", () => {
    const s = tileStatuses(ordered, has, new Set(["a", "b", "c"]));
    expect(nextLesson(ordered, s)).toBeUndefined();
  });
});

describe("placement", () => {
  it("skips known skills without locking what follows", () => {
    const s = tileStatuses(ordered, has, new Set(), new Set(["a", "b"]));
    expect([...s.values()]).toEqual(["placed", "placed", "available", "soon"]);
    expect(nextLesson(ordered, s)?.id).toBe("c");
  });
  it("still starts at a gap before known skills", () => {
    const s = tileStatuses(ordered, has, new Set(), new Set(["b", "c"]));
    expect([...s.values()]).toEqual(["available", "placed", "placed", "soon"]);
  });
});

describe("unit gating", () => {
  it("keeps the frontier locked inside a closed unit", () => {
    const s = tileStatuses(ordered, has, new Set(["a", "b"]), new Set(), new Set(["c", "d"]));
    expect([...s.values()]).toEqual(["done", "done", "locked", "soon"]);
    expect(nextLesson(ordered, s)).toBeUndefined();
  });
});
