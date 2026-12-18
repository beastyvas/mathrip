import { describe, expect, it } from "vitest";
import { dayDiff, localDay, shiftDay } from "./dates";

describe("dates", () => {
  it("formats local days", () => {
    expect(localDay(new Date(2026, 0, 5, 23, 59))).toBe("2026-01-05");
  });
  it("shifts across month, year and leap boundaries", () => {
    expect(shiftDay("2026-03-01", -1)).toBe("2026-02-28");
    expect(shiftDay("2028-03-01", -1)).toBe("2028-02-29");
    expect(shiftDay("2026-12-31", 1)).toBe("2027-01-01");
  });
  it("counts day differences", () => {
    expect(dayDiff("2026-12-30", "2027-01-02")).toBe(3);
  });
});
