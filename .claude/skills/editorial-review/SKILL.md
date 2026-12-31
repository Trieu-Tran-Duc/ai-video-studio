---
name: editorial-review
description: Review one editorial task and its evidence in separate context
disable-model-invocation: true
context: fork
agent: editorial-reviewer
background: false
---
Review $ARGUMENTS. Read STATE task and paths in TASK_MAP. Only report hard failures/unknown, provenance and originality issues, actual tests, minimal fixes. No code changes, API, shell or gate approval.
