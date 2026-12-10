"""Health checks for an open-source repository.

Each check looks for one thing a newcomer or maintainer would expect to find
in a well-run project. A check returns True or False; its weight says how much
it counts toward the overall score.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

# GitHub looks for community files in the root, in .github/ and in docs/.
COMMUNITY_DIRS = ("", ".github", "docs")


def find_file(root: Path, names: Iterable[str], dirs: Iterable[str] = COMMUNITY_DIRS) -> Path | None:
    """Return the first existing file whose name matches (case-insensitive)."""
    wanted = {n.lower() for n in names}
    for d in dirs:
        folder = root / d if d else root
        if not folder.is_dir():
            continue
        for entry in folder.iterdir():
            if entry.is_file() and entry.name.lower() in wanted:
                return entry
    return None


def _non_empty(path: Path | None, min_chars: int = 1) -> bool:
    if path is None:
        return False
    try:
        return len(path.read_text(encoding="utf-8", errors="ignore").strip()) >= min_chars
    except OSError:
        return False


@dataclass(frozen=True)
class Check:
    key: str
    title: str
    weight: int
    hint: str
    run: Callable[[Path], bool]


def has_readme(root: Path) -> bool:
    return _non_empty(find_file(root, ["README.md", "README.rst", "README.txt", "README"]), 200)


def has_license(root: Path) -> bool:
    return _non_empty(find_file(root, ["LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING"], ("",)))


def has_contributing(root: Path) -> bool:
    return _non_empty(find_file(root, ["CONTRIBUTING.md", "CONTRIBUTING.rst", "CONTRIBUTING"]))


def has_code_of_conduct(root: Path) -> bool:
    return _non_empty(find_file(root, ["CODE_OF_CONDUCT.md", "CODE_OF_CONDUCT"]))


def has_security_policy(root: Path) -> bool:
    return _non_empty(find_file(root, ["SECURITY.md", "SECURITY"]))


def has_codeowners(root: Path) -> bool:
    return _non_empty(find_file(root, ["CODEOWNERS"]))


def has_issue_templates(root: Path) -> bool:
    folder = root / ".github" / "ISSUE_TEMPLATE"
    return folder.is_dir() and any(p.suffix.lower() in {".md", ".yml", ".yaml"} for p in folder.iterdir())


def has_pr_template(root: Path) -> bool:
    return _non_empty(find_file(root, ["pull_request_template.md", "PULL_REQUEST_TEMPLATE.md"]))


def has_ci(root: Path) -> bool:
    folder = root / ".github" / "workflows"
    return folder.is_dir() and any(p.suffix.lower() in {".yml", ".yaml"} for p in folder.iterdir())


def has_gitignore(root: Path) -> bool:
    return _non_empty(root / ".gitignore" if (root / ".gitignore").is_file() else None)


def has_tests(root: Path) -> bool:
    for name in ("tests", "test", "__tests__", "spec"):
        if (root / name).is_dir():
            return True
    return any(root.glob("test_*.py")) or any(root.glob("*_test.go"))


def has_changelog(root: Path) -> bool:
    return _non_empty(find_file(root, ["CHANGELOG.md", "CHANGELOG", "HISTORY.md", "CHANGES.md"], ("",)))


CHECKS: list[Check] = [
    Check("readme", "README (200+ characters)", 20, "Explain what the project does and how to start.", has_readme),
    Check("license", "LICENSE", 20, "Without a license, nobody may legally reuse the code.", has_license),
    Check("contributing", "CONTRIBUTING guide", 10, "Tell newcomers how to set up and send a change.", has_contributing),
    Check("conduct", "Code of conduct", 10, "Set ground rules for a friendly community.", has_code_of_conduct),
    Check("security", "Security policy", 8, "Say how to report a vulnerability privately.", has_security_policy),
    Check("codeowners", "CODEOWNERS", 5, "Name who reviews which part of the code.", has_codeowners),
    Check("issues", "Issue templates", 5, "Add .github/ISSUE_TEMPLATE/ for bug reports and ideas.", has_issue_templates),
    Check("pr", "Pull request template", 5, "Add .github/pull_request_template.md.", has_pr_template),
    Check("ci", "Continuous integration", 7, "Add a workflow in .github/workflows/ to run tests.", has_ci),
    Check("tests", "Tests folder", 5, "Add a tests/ folder so changes can be verified.", has_tests),
    Check("gitignore", ".gitignore", 3, "Keep build output and secrets out of commits.", has_gitignore),
    Check("changelog", "CHANGELOG", 2, "Record what changed in each release.", has_changelog),
]
