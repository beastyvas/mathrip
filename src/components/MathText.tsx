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

function renderInline(nodes: Inline[]): ReactNode {
  return nodes.map((n, i) => {
    switch (n.t) {
      case "text":
        return <Fragment key={i}>{n.v}</Fragment>;
      case "bold":
        return <strong key={i} className="font-semibold">{renderInline(n.v)}</strong>;
      case "italic":
        return <em key={i}>{renderInline(n.v)}</em>;
      case "math":
        return <Fragment key={i}>{renderTex(n.v, false)}</Fragment>;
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
