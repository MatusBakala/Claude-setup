---
id: research-subagents-max-sonnet
trigger: when spawning subagents for research, web reading, searching or writing a report (the deep-research skill included), or other delegated work that the pipeline table does not assign to Opus
short: Pass `model: "sonnet"` (or `"haiku"` for lookups and page fetches) to every research, search, reading or report-writing subagent; never let them inherit Opus.
confidence: 0.9
domain: workflow
source: approved
scope: global
---

# Research subagents run on Sonnet at most

## Action
Pass `model: "sonnet"` (or `"haiku"` for plain lookups and page fetches) to every research, search, reading or report-writing subagent and never let them inherit Opus, because that work does not need the strongest model and Opus multiplies its cost.
