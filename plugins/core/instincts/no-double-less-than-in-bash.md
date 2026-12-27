---
id: no-double-less-than-in-bash
trigger: when a Bash command would contain two less-than signs in a row, even inside quotes or a grep pattern
short: Never put two less-than signs in a row in a Bash command, not even in quotes (a hook rejects it); match conflict markers with `<{7}` and write longer text with Write.
confidence: 0.8
domain: workflow
source: approved
scope: global
---

# No double less-than in Bash commands

## Action
Keep two consecutive less-than signs out of every Bash command, because the heredoc hook rejects them anywhere, quotes and grep patterns included; match merge conflict markers with a counted regex such as `grep -E "^(<{7}|={7}|>{7})"`, and write longer text or scripts to a file with Write.
