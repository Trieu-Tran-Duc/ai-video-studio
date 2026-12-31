# MODELS — explicit per-Agent assignment

## User authorization
Initial assignments=[] (examples/assignments.draft.json). No selected/default first item or global inheritance, no hidden provider/model fallback. Built-in genre preset roles/capabilities only. User manually selects model(s) per active AI role incl Director/Judge/Synth/Repair/media/dynamic roles. A user-saved preset may include selections but requires explicit apply+revalidate account. Batch assign only selected rows+confirm. Deterministic FFmpeg/validator no AI model needed.
UI: exact provider, account label, transport, modelId/display, capabilities, status (discovered/verified/unavailable/deprecated/stale), last checked, price source if known. Search compatible catalog only; "Chọn model…" blank; unknown/deprecated/unavailable disabled or draft only; test access with user-approved minimal request. Row mode single/tournament/adaptive-pool (within user pool only), candidate cap, max output/effort where supported, explicit fallback empty unless selected, cap/timeout. Recommendations never select. Missing role/permission → CONFIG_REQUIRED/BLOCKED & focus row. Dynamic roles added midrun also block. Switching Auto does NOT select model. Changes create revision and affect next attempts; in-flight snapshot finishes or user cancels; approved version preserved.
 
## Official transports (see SOURCES A1–A6)
| Family | Transport | Usage |
|---|---|---|
| anthropic | Messages + Models /v1/models | structured/text/vision as supported |
| anthropic | authorized Claude Agent SDK | bounded code/tool job, result usage/cost; exact version/auth |
| openai | Responses + Models /models | user-selected compatible text/JSON/vision |
| openai | official Codex SDK / app-server | code/task lifecycle, tool approvals, usage events; pin schema |
| openai | approved media API | actual image/TTS/ASR/video only if capability/entitlement |
Catalog ≠ entitlement; Codex model/list may be cached/bundled. Actual authorized test verifies access. Discover by account+transport; no hardcoded IDs/prices or assumptions about model family capability; refresh on switch. API and subscription/plan auth+billing distinct; no implicit reuse Claude Code/ChatGPT subscription, cookies/token extraction, quota bypass. Use official OAuth/SDK with eligibility/scope; if unsupported block. Claude Code development independent. Keep key/credential in OS vault + provider worker, no raw key in DB/UI/log. User consents sending needed data.

## Runtime contract
ModelRef = provider + transport + accountId + exact modelId. Catalog adds capabilities/status/checkedAt/source. Assignment revision = user-confirmed active roles + selected array/mode/fallback/attempt/candidate bounds. Task snapshot = project/assignment revision, task/attempt/role, exact ModelRef, inputs, schema/version, allowed tools, token/time bound, reservation. Read contracts/assignments.schema.json + interfaces.ts targeted; actual SDK APIs verify at pin, not our signatures. Adapter discover/probe/run(emit,abort)/cancel/reconcile.

1. Preflight active roles (duplicates, capability, account/transport, known model, verified/select explicit). Single exactly 1; tournament 2–5; adaptive pool explicitly user-enabled; candidate count ≤ pool; nếu user muốn thêm biến thể cùng model, lập attempt/task riêng có chủ đích, không sửa ngầm single (maxCandidates=1). Actual request exact ID; no SDK default omission.
2. Reserve budget in SQLite; schedule only pool. Adaptive ranks measured evidence inside user set; show rationale. Prompt context minimal/relevant, no model-generated tool permission.
3. Stream observable action/usage; validate typed output, store artifact provenance and requested+actual ID when returned. Document alias resolution; if unapproved different ID reject artifact and alert. No hidden judge or repair outside assignments.
4. 401/403/retired/unavailable → blocked; rate-limit/transient retry cap/backoff. Only explicit compatible fallback on allowed error and budget; never stealth provider switch. Uncertain terminal/billing reconcile or ask before retry.
5. Compare candidates/QA; next role separately preflight. If model unavailable midrun seek user reassignment without losing results.

Tool approval != stage approval. SDK worker may only use scoped workspace/read-write safe sources; no arbitrary shell/auto install/network. If OS isolation insufficient use typed source/declarative output only. 
M2 checks: both providers using user's authorized credential (or BLOCKED not fake), catalog+exact ID evidence, missing model no API, wrong capability, retired/403/429, account switching, adaptive pool confinement, explicit fallback, dynamic role, revision snapshot, streaming usg/cancel/reconcile. Use reference tests first, real requests with approved budget; no production mock.

R3: 37 catalog roles (31+6 optional); skill aliases and domain packs only context, not new provider/model/default. User confirms exact assignment per active slot; deterministic research source tools not AI. No task dispatch until plan/assignment/budget/source scope confirmed. 

R3.2 Facebook Strategy/Readiness/Channel skills are aliases of existing 37 runtime slots. User picks exact model for active role, scope and budgets; deterministic local profile CRUD/hash no AI.
