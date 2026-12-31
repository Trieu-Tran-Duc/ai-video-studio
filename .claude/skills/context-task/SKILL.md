---
name: context-task
description: Implement one approved context intelligence task
disable-model-invocation: true
---
Task $ARGUMENTS (CT##). Verify STATE/approval; parent runs `python scripts/context_compiler.py ID` for exact ID, use --full-schema for schema/validator change. Follow receipt owner, tiny changes inline; read-only owner gives review/ADR, parent implements. No fanout, no unauthorized call/install. Parent verifies full-schema tests and updates STATE. If compiler fails, fix/block, no full scan.
