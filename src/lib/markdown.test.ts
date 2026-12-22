import { describe, expect, it } from "vitest";
import { parseBlocks, parseInline } from "./markdown";

describe("parseInline", () => {
  it("splits math and text", () => {
    expect(parseInline("Compute $2 + 3$ now.")).toEqual([
      { t: "text", v: "Compute " },
      { t: "math", v: "2 + 3" },
      { t: "text", v: " now." },
    ]);
  });
  it("handles bold and italic", () => {
    expect(parseInline("**down** and *up*")).toEqual([
      { t: "bold", v: [{ t: "text", v: "down" }] },
      { t: "text", v: " and " },
      { t: "italic", v: [{ t: "text", v: "up" }] },
    ]);
  });
  it("keeps escaped dollars literal", () => {
    expect(parseInline("costs \\$5 and $x$")).toEqual([
      { t: "text", v: "costs $5 and " },
      { t: "math", v: "x" },
    ]);
  });
});

describe("parseBlocks", () => {
  it("separates display math, paragraphs and lists", () => {
    const b = parseBlocks("Rule:\n\n$$a - b = a + (-b)$$\n\n- one\n- two\n\n1. first\n2. second");
    expect(b.map((x) => x.t)).toEqual(["p", "math", "ul", "ol"]);
    expect(b[1]).toEqual({ t: "math", v: "a - b = a + (-b)" });
  });
  it("joins wrapped lines into one paragraph", () => {
    expect(parseBlocks("one\ntwo")).toEqual([{ t: "p", v: [{ t: "text", v: "one two" }] }]);
  });
});

describe("emphasis around math", () => {
  it("bold can hold math", () => {
    expect(parseInline("The **$y$-intercept** is $b$.")).toEqual([
      { t: "text", v: "The " },
      { t: "bold", v: [{ t: "math", v: "y" }, { t: "text", v: "-intercept" }] },
      { t: "text", v: " is " },
      { t: "math", v: "b" },
      { t: "text", v: "." },
    ]);
  });
});
