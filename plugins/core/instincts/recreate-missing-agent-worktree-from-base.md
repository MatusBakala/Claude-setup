---
id: recreate-missing-agent-worktree-from-base
trigger: when a resumed implementer agent reports that its isolated git worktree no longer exists after an interruption
short: If a resumed agent's worktree is gone, check `git worktree list`, recreate it on a new branch from the brief's base commit and resume the agent with the new path.
confidence: 0.8
domain: workflow
source: approved
scope: global
---

# Recreate a missing agent worktree from its base

## Action
Check `git worktree list` in the main checkout, create a replacement worktree on a new branch from the same base commit the agent's brief names, and resume the agent with its exact new path, instead of letting it stop or asking the user to recreate it.
