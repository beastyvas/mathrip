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

/** Split text into inline math and the rest. `\$` is a literal dollar sign. */
export function parseInline(src: string): Inline[] {
  const s = src.replace(/\\\$/g, ESC);
  const out: Inline[] = [];
  const re = /\$([^$]+?)\$/g;
  let last = 0;
  for (let m = re.exec(s); m; m = re.exec(s)) {
    if (m.index > last) out.push(...parseEmphasis(s.slice(last, m.index)));
    out.push({ t: "math", v: m[1]!.replaceAll(ESC, "\\$") });
    last = re.lastIndex;
  }
  if (last < s.length) out.push(...parseEmphasis(s.slice(last)));
  return out.map(restoreDollar);
}

function restoreDollar(n: Inline): Inline {
  if (n.t === "text") return { t: "text", v: n.v.replaceAll(ESC, "$") };
  if (n.t === "bold" || n.t === "italic") return { t: n.t, v: n.v.map(restoreDollar) };
  return n;
}

function parseEmphasis(s: string): Inline[] {
  const out: Inline[] = [];
  const re = /\*\*(.+?)\*\*|\*(.+?)\*/g;
  let last = 0;
  for (let m = re.exec(s); m; m = re.exec(s)) {
    if (m.index > last) out.push({ t: "text", v: s.slice(last, m.index) });
    if (m[1] !== undefined) out.push({ t: "bold", v: [{ t: "text", v: m[1] }] });
    else out.push({ t: "italic", v: [{ t: "text", v: m[2]! }] });
    last = re.lastIndex;
  }
  if (last < s.length) out.push({ t: "text", v: s.slice(last) });
  return out;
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
