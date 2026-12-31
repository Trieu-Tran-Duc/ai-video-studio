# Unified AI Video Studio V3 — Lean R3.2 Context Intelligence Edition
Bộ đặc tả và tool offline dành cho Claude Code. Windows desktop Electron/React/TS; CPU render; only authorized Claude + Codex/OpenAI, model user-selected per role. **Chưa build app.** 
## Start
[START_HERE](START_HERE.md) → CLAUDE.md + STATE.md → [PLAN](docs/PLAN.md) current milestone → user approve. `python scripts/context_compiler.py E05` đọc one task slice; `--stats`, `--max-bytes N`, `--full-schema` cho schema/validator changes. /studio-task, /content-task, /facebook-task, /context-task, /review-slice, /editorial-review, /facebook-audit, /repo-audit, /checkpoint. [TASK_MAP.tsv](docs/TASK_MAP.tsv) owner authoritative. 
## Read on demand
- [CONTEXT](docs/CONTEXT.md): compiler/slicer, routing, runtime evidence/cache/receipt and limits.
- Facebook chỉ 3 mô-đun: [CHANNEL_INTELLIGENCE](docs/CHANNEL_INTELLIGENCE.md) · [FACEBOOK_READINESS](docs/FACEBOOK_READINESS.md) · [FACEBOOK_QA](docs/FACEBOOK_QA.md). Không theo dõi từng video/kênh, không account/Insights/Graph API, no publish.
- Editorial: [CONTENT](docs/CONTENT.md) · [INNOVATION](docs/INNOVATION.md) · [CAPABILITIES](docs/CAPABILITIES.md) · [Packs](docs/packs/INDEX.md) · [EDITORIAL_CONTRACTS](docs/EDITORIAL_CONTRACTS.md) · [EDITORIAL_RECIPES](docs/EDITORIAL_RECIPES.md) · [EDITORIAL_QA](docs/EDITORIAL_QA.md) · [CONTENT_UX](docs/CONTENT_UX.md).
- Studio: [DESKTOP](docs/DESKTOP.md) · [MODELS](docs/MODELS.md) · [WORKFLOW](docs/WORKFLOW.md) · [PRODUCTION](docs/PRODUCTION.md) · [CONTRACTS](docs/CONTRACTS.md) · [RENDER](docs/RENDER.md) · [USAGE](docs/USAGE.md) · [QUALITY](docs/QUALITY.md) · [SECURITY](docs/SECURITY.md).
- Audit: [REVIEW_R32](docs/REVIEW_R32.md), [COVERAGE](docs/COVERAGE.md), [AUDIT](docs/AUDIT.md), [21 repo cards](docs/repos/INDEX.md), [SOURCES](docs/SOURCES.md), [SOURCES_EDITORIAL](docs/SOURCES_EDITORIAL.md). Prior packs stored separately.
## Offline checks
`python -m unittest discover -s reference -v`; `python scripts/verify_bundle.py` (jsonschema, PyYAML previously available; install only approved); `python scripts/benchmark_context.py`. Actual Windows/CPU/pinned repos/licenses/API/CLI token benchmark still pending. No fake usage or platform success.
