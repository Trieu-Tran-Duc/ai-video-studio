# PLAN — lộ trình triển khai (đọc milestone đang làm)
Quy ước: P0=MVP (M0–M5, gồm editorial core + FB target readiness). Mỗi milestone submit evidence, actual test pass/fail/skip, blocker, user sign-off; không ước tính thời gian/chi phí giả. Không triển khai sau phase trước khi gate pass.

## M0 — Foundation / kiểm chứng
- F01: inspect repo, ADR Electron/TS + pnpm strict, SQLite driver/ABI, worker isolation, runtime validation (Zod/JSON Schema đồng bộ), pin lockfile; Windows tooling.
- CT01: context compiler/routing static verification plus F02: contracts + validate semantic, stage-bundle/editorial/FB migration, test fixtures.
- F03: registry R01–R21 license/commit/CPU/POC, review actual upstream code/actions; không tự enable. Đọc AUDIT.
- Exit: ADR được duyệt, folder scaffold, doctor + lint/typecheck/test commands có thật, test reference chạy. Chưa cần API hoặc render. Nếu cần dependencies, trình danh sách để user duyệt.

## M1 — Desktop/local state
D01 typed IPC/secure preload; D02 SQLite WAL + CAS + migrations + backup; D03 event outbox replay, gap/dedupe; D04 UI shell dark/light/docking, local app, 100/125/150% DPI. Exit: app native chạy fixture ghi nhãn DEMO, no secrets, UI state restore, negative IPC tests. Runbooks DESKTOP/SECURITY/WORKFLOW.

## M2 — Model assignment + usage
A01 credential/account connect; A02 Claude official adapter; A03 Codex/OpenAI official adapter; A04 blank per-agent picker, explicit user selections; A05 registry/revision/fallback; T01 usage normalize, T02 budget reserve, T03 telemetry UI; CT02 minimal ContextReceipt/cap before authorized calls (extend scoped evidence in M3). Exit: cả hai official provider path test nếu access được phép; multiple models, actual request ID, no missing role call, no silent fallback, usage source/cancel, unknown cost. Mock không thay integration; giới hạn chi phí, user duyệt call. MODELS/USAGE.

## M3 — Workflow gates
O01 local queue/lease/idempotent retries; O02 13 stage DAG; O03 approval CAS revision/lock/rollback/invalidate; O04 pause/resume/cancel/recovery uncertain billing. Exit: manual/hybrid/auto test, không request trước gate; restart tại gate; stale/double approvals fail. WORKFLOW.
 
E01 plan/roles/packs & cap; E02 manual source/evidence and optional approved parser POC; E03 insight/cache; E04 concept gap & memory; E05 Script Arena/synthesis; E06 editorial bundle gates/repair; E07 content UX MVP. Exit R3 core: synthetic/user-authorized topic→scoped research or explicit fiction→distinct concept→validated script; hard checks and approval before Bible. No live source/model unless consent, otherwise blocked and fixture test labeled. FB01 channel profile & target, FB02 plan/series, FB04 draft publication kit, FB07 public aggregate trend/policy, extend CT02 scoped evidence/cache; exit exact user consent and no publish.

## M4 — Scene + render
V01 CAS rights/Scene IR; V02 approved HyperFrames hoặc safe SVG POC; V03 FFmpeg argv/probe/full decode CPU; V04 isolated preview worker; V05 timeline exact frames & captions/user VO/silent. FB03 origin/rights/watermark manifest. Exit: actual output MP4 10–30s, 9:16 + 16:9, preview/render frame checks & sandbox. AUDIT/RENDER/SECURITY.

## M5 — MVP closed loop
Q01 hard QC; Q02 Best-of-N & explicit judge, Arena; Q03 repair/incremental cache; U01 step/agent/approval UI; U02 export/installer/doctor. E11 editorial benchmark (blind reviewer/human, no fake engagement). FB05 readiness gate, FB06 verified local kit, FB08 rubric, FB09 channel/readiness UX, FB10 full FB acceptance, CT03 context benchmark. Generic export remains independent of Facebook target. Exit: topic/script→selected models→13 stages/optional skip→approved scene→verified MP4; 2 variant test nếu authorized; budget, crash/recovery, real Windows smoke. QUALITY/DESKTOP/SECURITY.

## M6 — Genres
C01 bible & genre; C02 storyboard/animatic; C03 finance D3, math; C04 media APIs OpenAI hoặc nhập VO (user selected, rights). E12 prove priority content repo adapters, optional others only benefit; expand domain packs. Exit: 3 genres và original character continuity, no factual fabrication, approval. PRODUCTION/RENDER.

## M7 — Studio UX
U03 multi-track timeline/scrub/keyframe/trim/undo; U04 synchronized Arena, asset library, usage report/CSV, dock/floating & accessibility. Recheck Creative Memory & prepublication FB UI, no post-publish modules. Exit: actual screenshots, KPI real, frame impacts accurate, review UI với user. DESKTOP/USAGE.

## M8 — Release/expansion
X01 optional adapters sau POC benchmark CPU+license+security; X02 packaging/signed release nếu có certificate, tested update/recovery. Exit: Windows install/uninstall, artifact hash/notice, no GPU/web, full evidence. AUDIT/SECURITY/QUALITY.

## Milestone report
Task IDs, scope, actual changed files/commit, tests executed & result incl skip, evidence paths/hash, model/engine/OS/CPU actual, metrics source, unresolved blockers, next approval. Cập nhật STATE.md ≤25 dòng.

R2 cross-cutting: F02/Baseline phải validate all schemas, roles/stages, semantic checks, run scripts/verify_bundle.py; F03 tất cả registry off; M2 actual authorized provider test hoặc blocked; M4 validate DSL/probe actual frames; M8 Windows evidence+license before release. Dùng TASK_MAP.tsv từng task; /repo-audit và /review-slice chỉ khi cần context riêng.

R3: [CONTENT](CONTENT.md) core precedes Bible; preserve 13 stages. Benchmark editorial cases and evidence gate integral to MVP; public aggregate trend and prepublication QA in M3–M5. Do not skip actual provider/Windows tests to meet target.

R3.2: stage order unchanged; opt-in Facebook target, stage-bundle includes exact platform refs, no stage14/autopublish. FB01–FB10 task rows. Read FACEBOOK_QA for acceptance; No platform account/data access. Context Compiler required for approved task slices; test full canonical schema.
