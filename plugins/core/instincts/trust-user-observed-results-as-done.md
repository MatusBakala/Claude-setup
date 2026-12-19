---
id: trust-user-observed-results-as-done
trigger: when the user says a feature already worked in their own check, and I am about to plan another round of testing for it
confidence: 0.8
domain: workflow
source: approved
scope: global
---

# Trust results the user saw working

## Action
Treat a feature the user says they saw working as done and move on to the next step; test it again only when the user reports that it fails.
