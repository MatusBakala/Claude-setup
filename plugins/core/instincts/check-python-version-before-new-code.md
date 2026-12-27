---
id: check-python-version-before-new-code
trigger: when writing or running new Python code or scripts on this Mac
short: Before new Python code run `python3 --version`; use `python3.12` when the default is too old for the features needed.
confidence: 0.7
domain: workflow
source: approved
scope: global
---

# Check the Python version before writing new code

## Action
Run `python3 --version` first; the default `python3` on this Mac is 3.9, so use `python3.12` (or a venv made from it) for code that needs newer features such as `tomllib` or `str.removeprefix`.
