"""Checks for pipeline/widgets.py: every verified widget answer passes, and planted mistakes are caught.

Run: cd pipeline && .venv/bin/python test_widgets.py
"""
from __future__ import annotations

import copy
import json

import verify
import widgets
from common import CONTENT

MUTATIONS = {
    "graphPlot": lambda s: "(9, 9)" if s["answer"]["kind"] == "point" else "x + 100",
    "sliderExplore": lambda s: ", ".join(f"{k}={v + 1}" for k, v in widgets.parse_assign(s["answer"]["value"]).items()),
    "numberLine": lambda s: s["answer"]["value"].replace("<=", "<").replace(">=", ">") if "=" in s["answer"]["value"] else s["answer"]["value"].replace("<", "<=").replace(">", ">="),
    "matchPairs": lambda s: ",".join(reversed(s["answer"]["value"].split(","))),
    "fillBlanks": lambda s: ",".join(reversed(s["answer"]["value"].split(","))),
}


def main() -> None:
    seen = 0
    for f in sorted(CONTENT.glob("*.json")):
        if f.name == "course.json":
            continue
        for step in json.loads(f.read_text())["steps"]:
            if step["type"] not in widgets.KINDS:
                continue
            seen += 1
            errs, _ = widgets.check(step, verify.parse, verify.equivalent)
            assert not errs, errs
            bad = copy.deepcopy(step)
            bad["answer"]["value"] = MUTATIONS[step["type"]](step)
            errs, _ = widgets.check(bad, verify.parse, verify.equivalent)
            assert errs, f"{step['id']}: mutation {bad['answer']['value']!r} not caught"
    assert seen >= 5, seen
    print(f"widgets: ok ({seen} steps)")


if __name__ == "__main__":
    main()
