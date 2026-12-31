# USAGE — realtime telemetry & budget

## Events / UI
contracts/events.schema.json: schemaVersion/eventId/project seq/revision/stage/task/attempt/role/exact model+account/actor/timestamp UTC/elapsedMs/type/payload. Append durable transaction/outbox before publish; snapshot+lastSeq, replay dedup, gap catch-up; coalesce UI only, not critical terminal/approval/budget. Redact logs, no private reasoning, raw secret/prompt/signed URL. Event is observed fact, cannot authorize gate. Task/action/tool/engine pinned version/retry/artifact/model/usage/elapsed/error; dashboard drill step→agent→request/candidate/scene.
 
Progress: stage number/approved applicable stages labelled count, within step done/total measurable units (tasks/scenes/frames); change total if new tasks, validate 0≤done≤total. Unknown AI progress=indeterminate+elapsed, not fake %. Elapsed wall vs active/queue/approval wait/pause separate; sum parallel tasks ≠ project wall. Monotonic clocks per process, persisted UTC intervals/restart reconciliation. ETA only measured: render >=30 frames and >=3 windows (proposal), rate EWMA/median + remaining frames/confidence; AI ETA only sufficient comparable history, labelled estimate; else unknown. CPU/RAM/RSS/disk per worker OS sample ~1–2s, normalized CPU core count, timestamp/peak/stale; null if unavailable. UI local only.
 
## Token accounting
Use unique provider/account/request key or local attempt ID mapping; preserve sanitized provider raw fields + scope (request/run/thread)/source/status, replace cumulative snapshots with final; don't sum stream snapshot and final/aggregate; all candidate/judge/retry calls counted incl failed when reported. No tokens for local deterministic tools.
| Transport | Normalize |
|---|---|
| OpenAI Responses | inputTotal=input_tokens (cached subset), outputTotal=output_tokens (reasoning subset), total=input+output; don't add subsets; actual schema at pin |
| Claude Messages | inputTotal=input_tokens (uncached)+cache_read_input_tokens+cache_creation_input_tokens; output separate; absent cache field zero only if proven semantics |
| SDK/CLI | thread/run total may aggregate; capture documented per-request deltas/final once; if no attribution, scope only; don't add run total + request children |
Missing counter=null, not zero, source per field reported/estimated/unavailable; provisional/final/unknown. Cost source billed (invoice/actual), provider_reported (SDK estimate, not invoice), estimated, unavailable. Example fixture both totals 4,900: OpenAI 4,500 input incl 3,000 cached + 400 output incl 100 reasoning; Claude 1,000+3,000+500 input + 400 output. Never derive dollar exact from unknown or subscription.
 
## Pricing/budget
Versioned actual provider/transport/model/pricing source URL/date/tier/context/units/currency. Estimate (uncached input×rate + cache read×rate + cache write×rate + output×rate)/1M + known media/unit charges; TTL cache rate if available, reasoning included if subset. Price missing→unknown/partial, don't mislabel estimate as billed. Store integer microUSD / decimal; round display only. Plan quota distinct from API rates, no scrape; hypothetical API equivalent label only.
User-confirmed project budget maxCost nullable only with explicit non-price caps (requests/tokens/time/attempts/candidates/concurrency/CPU workers), warning fraction configurable, on limit pause/stop/reduce approved N. Reserve upper-bound estimate atomically before every call; settled+reserved+next≤cap, lock contention safe. Strict dollar bound & unknown cost -> BLOCKED. Release on settlement not guessed cancel; uncertain billing reservation held/reconcile, remote may continue charge after cancel. Cap max tokens/tool turns/retry/backoff; no new calls after limit. User explicit budget revision only; Auto not unlimited.
 
## Usage analytics
Summary total reported/provisional coverage, cost breakdown by source, elapsed/wait/queue, warning/reserved. Detail waterfall per stage/request, stacked non-overlap token categories, model/provider/transport/account/role/candidate/scene/retry, time and cost, source+last update, missing coverage ("ít nhất N, M request thiếu usage"), sort/filter/export CSV/JSON redacted. Budget warning notifications. No fake $0/ETA/progress. Test usage normalization/missing fields/subset/duplicate/final aggregate, cap atomic race/unknown, actual event replay. See contracts/usage.schema.json, events.schema.json, reference tests.

R2: [budget/event identity](CONTRACTS.md#budget-and-event-identity) bổ sung reject negative/boolean, reject conflicting final snapshot, budget dispatch cap ≠ guarantee invoice. Unknown reconciliation không gán 0.

R3: substageId/packIds/strategyId optional telemetry, data-source tools log real retrieval/validation counts/latency and unknown costs; no LLM billing for deterministic CPU parser. Creative profiles/caps add to global reservation, all parent/model calls counted. Hypothesis vs observed FB data separate from usage.

R3.2 event optional channelId/channelRevision/platformTaskId. No fake events for channel CRUD, actual AI channel proposals in selected project consume normal model assignment/ledger/budget. Public aggregate evidence is not token/cost or channel performance; no fake progress.

R3.2 contextReceiptHash per request (CONTEXT#Budget, cache & telemetry); reported usage remains only authoritative meter, no inferred bytes→tokens.
