---
id: multi-place-edit-script-with-match-check
trigger: when a prepared set of text replacements has to be applied to several places or several files at once
short: Apply many text replacements with a script that fails unless each target occurs exactly once, then check `git diff`.
confidence: 0.7
domain: workflow
source: approved
scope: global
---

# Apply multi-place edits with a script that checks every match

## Action
Write the replacement pairs into a script file in the scratchpad that stops with an error unless each target text occurs exactly once, run it, and check the result with `git diff`; a replacement that silently matches nothing or too much is otherwise easy to miss.
