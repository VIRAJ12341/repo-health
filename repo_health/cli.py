"""Command-line interface: `repo-health [PATH] [--json] [--min-score N]`."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .checks import CHECKS


def evaluate(root: Path) -> dict:
    results = []
    score = 0
    for check in CHECKS:
        passed = bool(check.run(root))
        if passed:
            score += check.weight
        results.append(
            {"key": check.key, "title": check.title, "weight": check.weight, "passed": passed, "hint": check.hint}
        )
    total = sum(c.weight for c in CHECKS)
    percent = round(100 * score / total) if total else 0
    return {"path": str(root), "score": percent, "grade": grade(percent), "checks": results}


def grade(percent: int) -> str:
    for threshold, letter in ((90, "A"), (75, "B"), (60, "C"), (40, "D")):
        if percent >= threshold:
            return letter
    return "F"


def render(report: dict, color: bool) -> str:
    def paint(text: str, code: str) -> str:
        return f"\033[{code}m{text}\033[0m" if color else text

    lines = [f"repo-health report for {report['path']}", ""]
    for item in report["checks"]:
        mark = paint("PASS", "32") if item["passed"] else paint("MISS", "31")
        lines.append(f"  [{mark}] {item['title']:<28} ({item['weight']} pts)")
        if not item["passed"]:
            lines.append(f"         -> {item['hint']}")
    lines += ["", f"Score: {report['score']}/100  Grade: {report['grade']}"]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="repo-health", description="Score how contributor-ready a repository is.")
    parser.add_argument("path", nargs="?", default=".", help="repository folder (default: current folder)")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    parser.add_argument("--min-score", type=int, default=0, help="exit with code 1 if the score is below this")
    parser.add_argument("--no-color", action="store_true", help="disable colored output")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    root = Path(args.path).resolve()
    if not root.is_dir():
        parser.error(f"not a folder: {root}")

    report = evaluate(root)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(render(report, color=not args.no_color and sys.stdout.isatty()))
    return 1 if report["score"] < args.min_score else 0


if __name__ == "__main__":
    raise SystemExit(main())
