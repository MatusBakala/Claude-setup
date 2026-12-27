---
id: verify-pr-merge-with-git
trigger: when checking whether a pull request is merged, or when the user says they merged one and asks to continue
short: Confirm a merge with `git fetch` and `git merge-base --is-ancestor <PR head> origin/<base>`, not the connector's `merged` field; then branch from the updated base.
confidence: 0.7
domain: git
source: approved
scope: global
---

# Verify a PR merge with git and continue from the updated base

## Action
Do not rely on the `merged` field of the GitHub connector; confirm with `git fetch origin <base>` and `git merge-base --is-ancestor <PR head sha> origin/<base>`, then update the local base branch and start the next branch from it.
