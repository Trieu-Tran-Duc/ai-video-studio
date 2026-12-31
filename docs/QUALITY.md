# QUALITY — Best-of-N, QC, tests, benchmarks

## Arena & selection
Freeze brief/script/data/style/bible/asset/duration/assignment constraints. N user selected + budget; suggested Fast 1, Balanced ≤3, Studio ≤5; actual selected pool/candidate cap, same-model variations explicitly labeled. Diversity purposeful (hook/layout/camera/motion), not factual changes. Preflight/budget each, validate and render real previews. Judges explicitly assigned; independent and blinded to engine/model when feasible; cross-provider if user chose, otherwise label same-provider/manual.
Synthesize typed components (hook/layout/motion plan) with parent provenance, coherent new artifact; no arbitrary code merge; render & evaluate anew. Recommend eligible score winner, human can select eligible lower score, auto policy if permitted. Stable tie by confidence then known cost/time/ID. Keep top K per scene, pairwise transition penalty from continuity evidence; select sequence dp[i,j]=score(i,j)+max_k(dp[i-1,k]−penalty(k,j)); hard edge disallowed; not independently choose incompatible clips. Bounded retry and cap.

## Hard gate (non-waivable)
- Rights/consent/license for asset/engine/fonts/voice, user-approved model/inputs.
- Source-backed dated facts, exact data/unit/formula and required text; unresolved claim block or user revision.
- Exact frame count/fps/dims/SAR/duration/coverage/decode; no unintended black/freeze/flash/missing frames/audio. Intentional holds/fades/silence tagged.
- Layout safe zone, no overflow/overlap, Vietnamese glyphs/readability/logo, character/style continuity. No local AI OCR; layout checks, approved remote vision or manual.
- Motion and audio: sample first/last/beats/cuts+periodic + actual clip playback; no inferred motion/audio from single frame. Subtitle order/sync/text, AV cue marks and gain/peak. Missing required subjective evidence -> human review, no fake score.
 
Rubric 0 wrong/broken →50 usable→100 excellent: story/message 20, visual hierarchy 15, motion 15, identity/style 15, pacing 10, audio/sync 10, accuracy 10, technical/efficiency 5. Evidence/frame/time/issue/confidence/rubric version per score; N/A only genuine dimension (e.g. intentional silent), renormalize and disclose. Initial Auto threshold ≥90, critical dimension≥80, confidence≥0.75; disagreement >15 or low confidence/missing modality -> human or blocked per hard gate. Thresholds proposed, calibrate. Cost/latency real measured separate; no invented score/benchmark.
Repair: issue code/severity/scene/frame/evidence/expected/observed. Minimal scope responsible assigned Agent, e.g. overflow layout, data fact reapproval, missing frames deterministic rerender, continuity neighbors, AV drift EDL. New version, revalidate/preview/gate, cap attempts. Never mutate locked ancestor; if no eligible candidate block.

## Acceptance matrix (all critical)
| ID | Test |
|---|---|
| M-01..04 | blank all roles incl Judge/Synth/Repair; no preflight calls; exact selected IDs across users/providers; explicit pool only and no stealth fallback when 403/429/retired; dynamic role block; changed model revision snapshot |
| H-01..04 | manual gate then next, stale/double/reject blocked; Hybrid per stage; mode switch consent; Auto hard/cap/missing model fails; restart at gate, unknown remote no duplicate billing |
| T-01..03 | Claude cache + OpenAI subset, cumulative/final dedupe, unknown vs zero, provider cost vs estimated/billed; reservation concurrent cap; true units/elapsed/ETA and task/tool/model/step |
| R-01..03 | actual CPU-only approved renderer 9:16+16:9 exact frames/FPS/decode; preview + visual/motion/font/AV tests; scene 2 edit rerenders only affected scopes, final verified |
| S-01 | IPC/credential/remote URL/path/zip/exec/renderer sandbox hostile tests, no telemetry upload |
| UX-01..02 | installed native Windows EXE no web browser, responsive during render; dark/light, 1366×768/1920×1080 @100/125/150%; model picker and gate/usage controls keyboard/focus/clipping |
| X-01 | Windows actual packaging standard user, Unicode paths, crash/recovery, notice/hash, uninstall preserves project |

Unit/contract tests fixture first (reference tests (see actual results)), actual provider integration with explicit authorization/budget, actual render on CPU/Windows separate; mock no substitute. E2E full pipeline + recovery + screenshot/preview visual review. Security (SECURITY); versioned schema contracts. Report pass/fail/skip and evidence.

## Benchmark
benchmark/cases.json cases education Pitago, synthetic finance values (label), news fictional fixture, original 2D continuity, fictional product, Vietnamese social text/safe zone. Freeze brief/bible/model assignments, source for engine tests, rights, resolution/fps/frames/hardware/concurrency/budget. 3 cold+3 warm where allowed, report failures/sample count, median/p95 wall, peak RAM, CPU/frames/s, latency and usage/cost source, output size, quality evidence/hard pass, deps footprint/determinism; human blind preference; no universal model winner. Promote only improved coverage/Pareto measured with no critical regression + license/security/CPU release evidence. Use report.template.json, null for unknown. No measured upstream data now.

R3: [EDITORIAL_QA](EDITORIAL_QA.md) additional CE-01..10 and content benchmark; [INNOVATION](INNOVATION.md) rubrics. Content profiles use Fast/Professional/Deep Research (distinct from render comparison labels above); exact user caps, never score-as-truth. 

R3.2 Facebook target: [FACEBOOK_READINESS](FACEBOOK_READINESS.md) + [FACEBOOK_QA](FACEBOOK_QA.md) specify local actual-media gates + soft rubric. Local pass ≠ external eligibility; no fake algorithm score; final package exact export hash.
