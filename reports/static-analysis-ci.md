# Static analysis and test results

## Black

Command: `python -m black --check --diff src`

Exit code: **0**

~~~~text
All done! ✨ 🍰 ✨
11 files would be left unchanged.
~~~~

## Flake8

Command: `python -m flake8 src --extend-ignore=CCR001`

Exit code: **0**

~~~~text

~~~~

## Cognitive complexity

Command: `python -m flake8 src --max-cognitive-complexity=7 --select=CCR001`

Exit code: **0**

~~~~text

~~~~

## Pyrefly

Command: `pyrefly check`

Exit code: **0**

~~~~text
 INFO Checking project configured at `/home/runner/work/LishmanovaDD_HW6/LishmanovaDD_HW6/pyrefly.toml`
 WARN Cannot find type stubs for module `requests` [untyped-import]
 --> src/ru/hse/client/ApiClient.py:8:8
  |
8 | import requests
  |        ^^^^^^^^
  Hint: install the `types-requests` package
 INFO 0 errors (1 warning)
~~~~

## Vulture

Command: `python -m vulture src vulture_whitelist.py`

Exit code: **0**

~~~~text

~~~~

## Bandit

Command: `python -m bandit -r src`

Exit code: **0**

~~~~text
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.12.16
Run started:2026-12-09 10:27:42.552714

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 686
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 3

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
~~~~

## Pytest

Command: `python -m pytest -q`

Exit code: **0**

~~~~text
........................................................................ [100%]
72 passed in 6.70s
~~~~

**PASSED:** all checks returned 0.
