# repo-health

**Score how ready your open-source repository is for contributors.**

`repo-health` scans a project folder and checks for the files a newcomer or
maintainer expects to find: a README, a license, contributing guidelines, a code
of conduct, a security policy, CODEOWNERS, issue and pull request templates, CI,
tests and more. It prints a score out of 100, a letter grade, and a hint for every
missing piece.

Built for MLH Global Hack Week: Open Source Week.

## Example

```text
$ python -m repo_health path/to/project
repo-health report for path/to/project

  [PASS] README (200+ characters)     (20 pts)
  [PASS] LICENSE                      (20 pts)
  [MISS] CONTRIBUTING guide           (10 pts)
         -> Tell newcomers how to set up and send a change.
  ...

Score: 62/100  Grade: C
```

## Install and run

Needs Python 3.9 or newer. No dependencies.

```bash
git clone <this repository's URL>
cd repo-health
python -m repo_health .            # score this project
python -m repo_health ../other     # score another folder
python -m repo_health . --json     # machine-readable report
python -m repo_health . --min-score 80   # exit code 1 below 80, for CI
```

Or install it as a command:

```bash
pip install .
repo-health .
```

## What it checks

| Check | Points |
| --- | --- |
| README (200+ characters) | 20 |
| LICENSE | 20 |
| CONTRIBUTING guide | 10 |
| Code of conduct | 10 |
| Security policy | 8 |
| Continuous integration (`.github/workflows/`) | 7 |
| CODEOWNERS | 5 |
| Issue templates | 5 |
| Pull request template | 5 |
| Tests folder | 5 |
| `.gitignore` | 3 |
| CHANGELOG | 2 |

Community files are found in the root, in `.github/` and in `docs/`, the same
places GitHub looks.

## Use it in CI

```yaml
- run: python -m repo_health . --min-score 80
```

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## Contributing

Ideas and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and
the [code of conduct](CODE_OF_CONDUCT.md).

## License

[MIT](LICENSE)
