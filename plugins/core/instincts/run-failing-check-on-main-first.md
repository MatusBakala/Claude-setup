---
id: run-failing-check-on-main-first
trigger: when a test, script or build check fails on a working branch and the cause is not obvious from the change
short: When a check fails for an unclear reason, run it on main in a temporary detached worktree before saying whether the change caused it.
confidence: 0.8
domain: debugging
source: approved
scope: global
---

# Run a failing check on the main branch before blaming the change

## Action
Run the same check on the main branch in a temporary detached worktree (`git worktree add --detach <scratch path> main`), remove the worktree afterwards, and only then say whether the new change caused the failure or it was there before.
