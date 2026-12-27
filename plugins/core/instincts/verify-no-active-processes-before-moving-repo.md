---
id: verify-no-active-processes-before-moving-repo
trigger: when moving, renaming or retiring a project or repository directory
short: Before moving, renaming or retiring a project folder, check that nothing runs in it and that a dry-run sync shows no differences; otherwise stop and ask.
confidence: 0.6
domain: workflow
source: approved
scope: global
---

# Check for active use before moving a repo directory

## Action
Before renaming or moving a working directory, check that no running process or session uses it as its working directory and that a dry-run sync to the new location shows no differences; if something still uses it, stop and ask the user.
