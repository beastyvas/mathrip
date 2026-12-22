/** Tiny markdown subset for lesson text: paragraphs, "- " and "1. " lists, **bold**, *italic*, $..$, $$..$$. */

export type Inline =
  | { t: "text"; v: string }
  | { t: "bold"; v: Inline[] }
  | { t: "italic"; v: Inline[] }
  | { t: "math"; v: string };

export type Block =
  | { t: "p"; v: Inline[] }
  | { t: "math"; v: string }
  | { t: "ul"; items: Inline[][] }
  | { t: "ol"; items: Inline[][] };

const ESC = "\u0000";
const MARK = "\u0001";

/** Split text into inline math and the rest. `\$` is a literal dollar sign. */
export function parseInline(src: string): Inline[] {
  // Math is swapped for a marker first, so **bold** and *italic* can wrap around it.
  const math: string[] = [];
  const s = src.replace(/\\\$/g, ESC).replace(/\$([^$]+?)\$/g, (_, tex: string) => {
    math.push(tex.replaceAll(ESC, "\\$"));
    return `${MARK}${math.length - 1}${MARK}`;
  });
  const out: Inline[] = [];
  const re = /\*\*(.+?)\*\*|\*(.+?)\*/g;
  let last = 0;
  for (let m = re.exec(s); m; m = re.exec(s)) {
    out.push(...splitMath(s.slice(last, m.index), math));
    out.push(m[1] !== undefined ? { t: "bold", v: splitMath(m[1], math) } : { t: "italic", v: splitMath(m[2]!, math) });
    last = re.lastIndex;
  }
  out.push(...splitMath(s.slice(last), math));
  return out;
}

/** Plain text with math markers -> text and math nodes. */
function splitMath(s: string, math: string[]): Inline[] {
  return s
    .split(MARK)
    .map((part, i): Inline => (i % 2 ? { t: "math", v: math[Number(part)]! } : { t: "text", v: part.replaceAll(ESC, "$") }))
    .filter((n) => n.t !== "text" || n.v !== "");
}

export function parseBlocks(src: string): Block[] {
  const blocks: Block[] = [];
  // Pull out display math first so its contents are never treated as paragraphs or lists.
  const parts = src.split(/\$\$([\s\S]+?)\$\$/g);
  parts.forEach((part, i) => {
    if (i % 2 === 1) {
      blocks.push({ t: "math", v: part.trim() });
      return;
    }
    for (const para of part.split(/\n\s*\n/)) {
      const lines = para.split("\n").map((l) => l.trim()).filter(Boolean);
      if (!lines.length) continue;
      if (lines.every((l) => /^[-•] /.test(l))) {
        blocks.push({ t: "ul", items: lines.map((l) => parseInline(l.slice(2))) });
      } else if (lines.every((l) => /^\d+\. /.test(l))) {
        blocks.push({ t: "ol", items: lines.map((l) => parseInline(l.replace(/^\d+\. /, ""))) });
      } else {
        blocks.push({ t: "p", v: parseInline(lines.join(" ")) });
      }
    }
  });
  return blocks;
}
