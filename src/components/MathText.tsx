import katex from "katex";
import "katex/dist/katex.min.css";
import { Fragment, memo, type ReactNode } from "react";
import { parseBlocks, parseInline, type Inline } from "../lib/markdown";

function renderTex(tex: string, display: boolean): ReactNode {
  try {
    const html = katex.renderToString(tex, { throwOnError: true, displayMode: display });
    return <span dangerouslySetInnerHTML={{ __html: html }} />;
  } catch {
    // Readable fallback: show the source rather than a red error.
    return <code className="rounded bg-grid/60 px-1 font-mono text-[0.9em]">{tex}</code>;
  }
}

/**
 * KaTeX lets a line break fall after any + or =, even inside brackets: "(x -" / "3)".
 * Grouping a formula in braces keeps it on one line, for ones short enough to fit.
 */
function keepTogether(tex: string): string {
  return tex.replace(/\\[a-zA-Z]+/g, "x").replace(/[\\s{}^_]/g, "").length <= 18 ? `{${tex}}` : tex;
}

/** A full stop right after a formula is drawn as part of it, so it can't wrap onto a line of its own. */
const CLOSING = /^[.,;:?!]/;
function closing(next: Inline | undefined): string {
  const mark = next?.t === "text" ? CLOSING.exec(next.v)?.[0] : undefined;
  return mark ? `\\text{${mark}}` : "";
}

function renderInline(nodes: Inline[]): ReactNode {
  return nodes.map((n, i) => {
    switch (n.t) {
      case "text":
        return <Fragment key={i}>{nodes[i - 1]?.t === "math" ? n.v.replace(CLOSING, "") : n.v}</Fragment>;
      case "bold":
        return <strong key={i} className="font-semibold">{renderInline(n.v)}</strong>;
      case "italic":
        return <em key={i}>{renderInline(n.v)}</em>;
      case "math":
        return <Fragment key={i}>{renderTex(keepTogether(n.v) + closing(nodes[i + 1]), false)}</Fragment>;
    }
  });
}

/** Lesson text: markdown subset with $..$ and $$..$$ rendered by KaTeX. */
export const MathText = memo(function MathText({ text, className = "", inline = false }: { text: string; className?: string; inline?: boolean }) {
  if (inline) return <span className={className}>{renderInline(parseInline(text))}</span>;
  return (
    <div className={`space-y-3 ${className}`}>
      {parseBlocks(text).map((b, i) => {
        switch (b.t) {
          case "p":
            return <p key={i}>{renderInline(b.v)}</p>;
          case "math":
            return <div key={i}>{renderTex(b.v, true)}</div>;
          case "ul":
            return (
              <ul key={i} className="list-disc space-y-1 pl-5">
                {b.items.map((it, j) => <li key={j}>{renderInline(it)}</li>)}
              </ul>
            );
          case "ol":
            return (
              <ol key={i} className="list-decimal space-y-1 pl-5">
                {b.items.map((it, j) => <li key={j}>{renderInline(it)}</li>)}
              </ol>
            );
        }
      })}
    </div>
  );
});
