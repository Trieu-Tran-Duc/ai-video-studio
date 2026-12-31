---
name: facebook-task
description: Implement one approved prepublication Facebook task
disable-model-invocation: true
---
Task $ARGUMENTS (FB##). Verify STATE/approval; parent runs `python scripts/context_compiler.py ID` for exact ID, use --full-schema for schema/validator change. Follow receipt owner, tiny changes inline; read-only owner gives review/ADR, parent implements. No fanout, no unauthorized call/install. Parent verifies full-schema tests and updates STATE. If compiler fails, fix/block, no full scan.
