import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from repo_health.checks import CHECKS
from repo_health.cli import evaluate, grade, main

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class RepoHealthTests(unittest.TestCase):
    def test_weights_add_up_to_100(self):
        self.assertEqual(sum(c.weight for c in CHECKS), 100)

    def test_empty_folder_scores_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = evaluate(Path(tmp))
        self.assertEqual(report["score"], 0)
        self.assertEqual(report["grade"], "F")

    def test_readme_and_license_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("x" * 250, encoding="utf-8")
            (root / "LICENSE").write_text("MIT License", encoding="utf-8")
            report = evaluate(root)
        passed = {c["key"] for c in report["checks"] if c["passed"]}
        self.assertEqual(passed, {"readme", "license"})
        self.assertEqual(report["score"], 40)

    def test_short_readme_does_not_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# hi", encoding="utf-8")
            self.assertEqual(evaluate(root)["score"], 0)

    def test_community_files_in_github_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".github").mkdir()
            (root / ".github" / "CONTRIBUTING.md").write_text("How to help", encoding="utf-8")
            passed = {c["key"] for c in evaluate(root)["checks"] if c["passed"]}
        self.assertIn("contributing", passed)

    def test_grades(self):
        self.assertEqual(grade(100), "A")
        self.assertEqual(grade(80), "B")
        self.assertEqual(grade(60), "C")
        self.assertEqual(grade(45), "D")
        self.assertEqual(grade(10), "F")

    def test_this_project_scores_full_marks(self):
        self.assertEqual(evaluate(PROJECT_ROOT)["score"], 100)

    def test_json_output_and_min_score_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = StringIO()
            with redirect_stdout(out):
                code = main([tmp, "--json", "--min-score", "50"])
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out.getvalue())["score"], 0)


if __name__ == "__main__":
    unittest.main()
