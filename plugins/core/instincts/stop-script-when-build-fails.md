---
id: stop-script-when-build-fails
trigger: when writing a script or command chain that builds a program and then runs it
short: In build-and-run commands make the run depend on the build (`&&`, or `set -e` with `pipefail`) and don't let a filter hide the build's exit code.
confidence: 0.8
domain: debugging
source: approved
scope: global
---

# Stop the script when the build fails

## Action
Make the run step depend on the build (`build || exit 1`, `&&` or `set -e` with `pipefail`), and do not let a filter such as `| grep` hide the build's exit code; otherwise the previous binary runs silently and its result is mistaken for the new code.
