---
id: branch-held-by-other-worktree
trigger: when git refuses to check out a branch because it is already used by another worktree (for example one owned by Codex or another agent)
short: If git says a branch is used by another worktree, leave that worktree alone and start a new branch from the wanted branch's tip.
confidence: 0.8
domain: git
source: approved
scope: global
---

# Branch held by another worktree

## Action
Leave the other worktree untouched and create a new branch from the wanted branch's tip (`git checkout -b <new-name> origin/<branch>`), because that worktree may belong to a running tool whose state would be broken by switching or removing it.
