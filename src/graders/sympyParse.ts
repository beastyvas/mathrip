/**
 * A small parser for the SymPy-syntax answer keys the pipeline writes ("2*x + 6",
 * "(x+1)**2", "sqrt(2)/2"). It produces MathJSON so the compute engine can
 * evaluate keys and learner answers the same way. Only the subset the content
 * uses is supported; anything else throws.
 */
export type MathJson = number | string | [string, ...MathJson[]];

const FUNCTIONS: Record<string, string> = {
  sqrt: "Sqrt",
  sin: "Sin",
  cos: "Cos",
  tan: "Tan",
  log: "Ln",
  ln: "Ln",
  exp: "Exp",
  abs: "Abs",
  Abs: "Abs",
};

const CONSTANTS: Record<string, string> = { pi: "Pi", E: "ExponentialE" };

type Token = { t: "num"; v: number } | { t: "id"; v: string } | { t: "op"; v: string };

function tokenize(src: string): Token[] {
  const out: Token[] = [];
  let i = 0;
  while (i < src.length) {
    const c = src[i]!;
    if (/\s/.test(c)) {
      i++;
      continue;
    }
    const num = /^\d+(?:\.\d+)?|^\.\d+/.exec(src.slice(i));
    if (num) {
      out.push({ t: "num", v: Number(num[0]) });
      i += num[0].length;
      continue;
    }
    const id = /^[A-Za-z_][A-Za-z_0-9]*/.exec(src.slice(i));
    if (id) {
      out.push({ t: "id", v: id[0] });
      i += id[0].length;
      continue;
    }
    if (src.startsWith("**", i)) {
      out.push({ t: "op", v: "^" });
      i += 2;
      continue;
    }
    if ("+-*/^(),".includes(c)) {
      out.push({ t: "op", v: c });
      i++;
      continue;
    }
    throw new Error(`Unexpected "${c}" in ${src}`);
  }
  return out;
}

export function parseSympy(src: string): MathJson {
  const toks = tokenize(src);
  let pos = 0;
  const peek = () => toks[pos];
  const isOp = (v: string) => {
    const t = peek();
    return t?.t === "op" && t.v === v;
  };
  const expect = (v: string) => {
    if (!isOp(v)) throw new Error(`Expected "${v}" in ${src}`);
    pos++;
  };

  function expr(): MathJson {
    let left = term();
    while (isOp("+") || isOp("-")) {
      const op = (toks[pos++] as { v: string }).v;
      const right = term();
      left = [op === "+" ? "Add" : "Subtract", left, right];
    }
    return left;
  }

  function startsAtom(): boolean {
    const t = peek();
    return !!t && (t.t === "num" || t.t === "id" || (t.t === "op" && t.v === "("));
  }

  function term(): MathJson {
    let left = unary();
    for (;;) {
      if (isOp("*")) {
        pos++;
        left = ["Multiply", left, unary()];
      } else if (isOp("/")) {
        pos++;
        left = ["Divide", left, unary()];
      } else if (startsAtom()) {
        left = ["Multiply", left, power()]; // implicit multiplication: 2x, 2(x+1)
      } else return left;
    }
  }

  function unary(): MathJson {
    if (isOp("-")) {
      pos++;
      return ["Negate", unary()];
    }
    if (isOp("+")) {
      pos++;
      return unary();
    }
    return power();
  }

  function power(): MathJson {
    const base = atom();
    if (isOp("^")) {
      pos++;
      return ["Power", base, unary()];
    }
    return base;
  }

  function atom(): MathJson {
    const t = toks[pos++];
    if (!t) throw new Error(`Unexpected end of ${src}`);
    if (t.t === "num") return t.v;
    if (t.t === "id") {
      if (isOp("(")) {
        pos++;
        const args: MathJson[] = [expr()];
        while (isOp(",")) {
          pos++;
          args.push(expr());
        }
        expect(")");
        if (t.v === "Rational" && args.length === 2) return ["Divide", args[0]!, args[1]!];
        const fn = FUNCTIONS[t.v];
        if (!fn || args.length !== 1) throw new Error(`Unsupported function ${t.v} in ${src}`);
        return [fn, args[0]!];
      }
      return CONSTANTS[t.v] ?? t.v;
    }
    if (t.v === "(") {
      const inner = expr();
      expect(")");
      return inner;
    }
    throw new Error(`Unexpected "${t.v}" in ${src}`);
  }

  const result = expr();
  if (pos !== toks.length) throw new Error(`Trailing input in ${src}`);
  return result;
}
