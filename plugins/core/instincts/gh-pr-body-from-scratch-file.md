---
id: gh-pr-body-from-scratch-file
trigger: when creating or editing a pull request with gh and the description is longer than one line or contains diacritics
short: Write a longer or accented PR description to a scratchpad file and pass it with `gh pr create -F` or `gh pr edit --body-file`, never inline or as a heredoc.
confidence: 0.8
domain: git
source: approved
scope: global
---

# Pass the pull request body to gh from a scratch file

## Action
Write the pull request description to a file in the session scratchpad with the Write tool, then pass it with `gh pr create -F <file>` (or `gh pr edit --body-file <file>`) instead of an inline body or heredoc, because heredocs are blocked and inline text with diacritics breaks easily.
