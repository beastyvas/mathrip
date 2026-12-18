// Reads [{i, j, tex, display}] on stdin, renders each with KaTeX (throwOnError),
// prints the failures as JSON [{i, j, error}]. Called by verify.py.
import katex from "katex";

let input = "";
process.stdin.setEncoding("utf8");
for await (const chunk of process.stdin) input += chunk;

const failures = [];
for (const item of JSON.parse(input || "[]")) {
  try {
    katex.renderToString(item.tex, { throwOnError: true, displayMode: item.display, strict: "error" });
  } catch (err) {
    failures.push({ i: item.i, j: item.j, error: String(err.message ?? err) });
  }
}
process.stdout.write(JSON.stringify(failures));
