# Contributing to repo-health

Thanks for helping out!

## Set up

1. Fork the repository and clone your fork.
2. Make sure you have Python 3.9 or newer. There are no dependencies.
3. Run the tests: `python -m unittest discover -s tests -v`

## Adding a new check

1. Write a function in `repo_health/checks.py` that takes the project folder
   and returns `True` or `False`.
2. Add a `Check(...)` entry to `CHECKS` with a short title, a hint, and a weight.
   The weights must still add up to 100, so take points from another check.
3. Add a test in `tests/test_repo_health.py`.
4. Note the change in `CHANGELOG.md` under "Unreleased".

## Sending a change

- Create a branch, keep the change focused, and open a pull request.
- Fill in the pull request template.
- Make sure the tests pass and `python -m repo_health . --min-score 100` still passes.

Everyone taking part is expected to follow the [code of conduct](CODE_OF_CONDUCT.md).
