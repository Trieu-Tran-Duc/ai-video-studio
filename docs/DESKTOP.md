# DESKTOP — scope, runtime & UI

## Product
Studio đa phòng ban, user là tổng đạo diễn. Nhập topic hoặc script (Preserve giữ nguyên nếu chọn), genre, style, locale, ratio 9:16/16:9/1:1, FPS/duration, brand, assets/quyền; chọn team (preset chỉ role/capability), **model từng role**, mode phê duyệt và budget → 13 bước → preview/approve/compare/edit → MP4/SRT/VTT + source/manifest/usage. Config chưa đủ: Start disabled. Không terminal cho end user; không public publish. Phim CPU ưu tiên 2D/2.5D, không hứa photorealistic/voice nếu thiếu API media.
MVP Windows x64, 1366×768+, 10–30s, 2–3 scenes 1080p/30fps, title/vector; cuts/read-only timeline/trim; 2 model candidates nếu authorized. M6–M8 mở rộng genre/multi-track; không build hết editor cinema ngay.

## Architecture / ADR
- Electron main/preload/React TS Vite renderer local protocol; Node/TS orchestrator + SQLite WAL/local queue. Không Next.js, public/local web app, Redis/Postgres/Docker required. Worker loopback ephemeral được giới hạn nếu engine cần. LangGraph JS optional sau POC, **không 2 state authorities**.
- SQLite single writer worker; schema runtime Zod/JSON Schema đồng bộ; TS strict, pnpm lock, SQLite native ABI pin. React state Zustand chỉ UI, authoritative state DB.
- HyperFrames baseline ứng viên + Bang-inspired design policy/FFmpeg; nếu fail CPU/license → safe SVG POC, không GPU; Remotion optional licensed. Python sidecar Manim optional. Headless isolated preview; generated content không chạy privileged Electron.
- CAS artifact + revision DAG; versioned events/outbox; AI provider worker giữ credential scoped, render worker không secrets/network; safe templates trước arbitrary code.
- No HW encoding/AI local; disable hardware acceleration nếu strict CPU và test actual runtime. Backend/network chỉ approved providers/research, không gửi telemetry ngoài máy.

```mermaid
flowchart LR
  UI[Desktop renderer] <-->|typed IPC| M[Main/preload]
  M <--> O[Orchestrator]
  O <--> DB[(SQLite + outbox)]
  O --> P[AI worker]
  P --> C[Claude/OpenAI remote]
  O --> R[CPU render worker]
  R --> F[Engine + FFmpeg]
  F --> CAS[(Local assets)]
  CAS --> O
  DB --> UI
```

Tree mục tiêu: apps/desktop/{main,preload,renderer,packaging}; packages/{contracts,workflow,agents,providers,model-registry,approval,usage,budget,job-queue,event-bus,asset-store,project-store,design-system,quality,media}; engines/{hyperframes,svg-safe,ffmpeg,manim,motion-canvas,remotion}; workers/{provider,render,preview,validation}; presets/; tests/{unit,contract,integration,e2e,security,visual}. Không scaffold thừa trước phase.

## IPC
Bridge typed allowlist: project.create/list/snapshot/updateConfig; provider.listAccounts/discoverModels/testConnection/connect/disconnect; assignment.save/validate; workflow.start/pause/resume/cancel/retryTask/rollback; approval.resolve; candidate.compare/choose/createRevision/mergeRequest; assets.import/native picker/previewUrl(assetId); export.selectFolder/start/openFolder; telemetry.snapshot/events.subscribe(fromSeq)/unsubscribe; settings/budget/diagnostics. Validate payload/sender/origin/scope/revision/idempotency; return localized {code,messageVi,retriable,suggestedAction,correlationId}, no stack/key; IDs instead of raw paths/media. No generic invoke. Snapshot+lastSeq/catch-up; coalesce display 100–250ms, durable terminal/outbox. See contracts/interfaces.ts and SECURITY.
Resource goals (not measured): launch usable ≤5s, click p95<150ms during one render, event p95<1s on target Windows i5-class/16GB/SSD; benchmark actual. Resource semaphores, disk check, process-tree cancel.

## UI design system
Original "Nexus Studio" working title, production control room + editing desk; no copy Resolve/AE UI. Dark graphite/mint/iris, light theme, minimal chrome; preview focal. Dark: canvas #10131A, panel #171C26, elevated #202735, border #303849, text #F0F3F8, muted #A4B1C4, accent #B5A4FF, fill #6D50D9, success #3DDBB1, warning #F4B65C, error #FF858F. Light: canvas #F4F6FA, panel #FFF, border #D5DCE8, text #142033, muted #4C5B70, accent #5937B7, success #126347, warning #80520A, error #AC273E. Test WCAG AA, adjust failures.
Segoe UI Vietnamese fallback; Cascadia Mono/Consolas for log; font license before bundle. 12px caption, 13–14 body, 16 heading, 20 title; tabular nums. Grid 4px, spacing 4/8/12/16/24/32, radius 6/10, focus ring 2px, targets ≥32px/main 40px. Lucide labels/tooltips; reduced motion 120–180ms, no fake progress animation. shadcn/Radix + Tailwind candidate; choose pinned dependencies in M0.

Layout top bar 48–56px, context 80, margins 16, left rail 240–300, flexible center, right inspector 300–390, bottom timeline 180–280, status 28. Resizable docks persisted per workspace/screen, reset/keyboard resize; collapse panels to tabs at 1366×768, virtualize logs, multi-monitor/floating M7. Native window and DPI 100/125/150. Dark/light, keyboard and high contrast.

## Wireframes (fixtures, not runtime data)
```text
┌ Nexus Studio   File/Edit/View       Project             Settings  _ □ × ┐
│ 06/13 STORYBOARD  RUNNING | 8/12 shot | elapsed 04:32 | wait 00:11       │
│ Tokens 48.6k [partial] | cost $0.82 [est] | reserved | Pause | Cancel   │
├ Production ────────┬────────── Workspace ────────┬── Agent Inspector ──┤
│ ✓ Brief, research   │ Scene 08/12   [Board/Preview]│ Art Director       │
│ ✓ Direction, script │ [shot07] [shot08] [shot09]   │ exact model ID     │
│ ✓ Bible             │ ┌──── Preview canvas ────┐ │ task/action/tool   │
│ ◉ Storyboard        │ │                        │ │ tokens in/out/cache│
│ ○ Animatic/Visuals  │ └────────────────────────┘ │ time / retry / logs│
│ ○ Animation/Audio   │ ▶ 00:18/00:30  [Compare]   │ Arena / Gate       │
│ ○ Editing/QC/Render │ [Feedback] [Review version]│ [Review] [Approve] │
├─────────────────────┴─ Timeline tracks ──────────┴────────────────────┤
│ Videos | graphics | motion | voice | SFX | captions   scrub / zoom    │
└ CPU · RAM · disk · connection · DB saved ─────────────────────────────┘

MODEL STUDIO     refresh catalog     Missing N required models → Run disabled
Director         text/JSON           [Chọn model… ▼]   single
Scriptwriter     text/JSON           [Chọn model… ▼]   arena
Scene Developer  code                [Chọn model… ▼]   arena
Judge / Synth / Repair               [Chọn model… ▼]   single
row: account/transport, exact IDs, status, capabilities, token/cap, fallback none
[Apply to checked rows only] [Save preset] [Validate] [Save]

APPROVAL INBOX              Manual / Hybrid / Auto
pending list | artifact v4/hash | preview/diff | evidence + impact
             | [Reject] [Revise] [Approve v4] disabled on hard error/stale

ARENA / TIMELINE     scene browser | synced preview A / B | selected model/score
                     ruler / snap / zoom / frame 00:00:08:23 @30fps
Video      [s1────────][s2─────][s3─────]
Graphics   [title]  [chart]          [end]
Motion       keyframes / easing
Voice      [waveform + cues]
SFX/Music  [authorized only]
Captions   [cue1] [cue2]
```

## Screen acceptance
| Screen | Action / state |
|---|---|
| Home/New | recent, create/import/open, draft, clean empty/corrupt recovery; genre/style cards original visuals; local assets/rights |
| Accounts/Model Studio | auth/status/discover/refresh, actual model/account/transport, rows blank, compatible selector, explicit pool/fallback, missing count and blocked focus; see MODELS |
| Dashboard/Agent workspace | current stage, task, action, role, exact model, engine/tool/version, candidate, retry, elapsed, actual usage, logs; inspect input/output/artifact/code read-only/diff, review/history; state restored |
| Research/Script | sources/claim/date, exact diff, locked lines not overwritten, unresolved fact blocked |
| Art/Assets | palette/font/character/scene refs + rights, compare/version, search/hash/reuse, missing rights blocked |
| Storyboard/Animatic | thumbnail grid, shot inspector, reorder/time, actual preview; placeholder labeled |
| Animation | safe source/diff, keyframes/easing, render/error/repair scoped |
| Audio | VO import/authorized model, waveform/cues, silent opt-in |
| Arena | synced side-by-side full previews, blind review, evidence, eligible selection/merge new revision |
| Approval | inbox, gate revision/hash, preview/diff, reject/revise/approve, no stale/hard fail; local notifications |
| Timeline | multi-track/frame accurate trim/scrub/undo, dirty scene border & impact, keyboard/list equivalent, selected clip inspector |
| Render | queue/phase/frame count/ETA if measured/cancel/retry/output path; open verified file |
| Usage/System | model/request/step/scene totals & sources, cost/reserved/caps, wait/elapsed/resources, logs, CSV/JSON redacted |
| Engine Manager | pinned version/license/CPU/evidence; no auto-install |
| Settings | language/theme/docking/OS vault/retention/budget, diagnostics, reset layout |

Status vocabulary CONFIG_REQUIRED, READY, QUEUED, RUNNING (actual action), VALIDATING, WAITING_APPROVAL, APPROVED/LOCKED, PAUSING/PAUSED, BLOCKED (reason+fix), FAILED, CANCELLED, STALE, SKIPPED, RECOVERY_REQUIRED. Use icon+label/color. No aria-only timeline: list/keyboard, Space play, arrows frame, Ctrl+Z undo/redo and no accidental approve shortcut. Test screenshot actual Win at two resolutions and DPI; no clipping; UI responsive under CPU workload, known unknown metric "—". Demo marked.

R3: [CONTENT_UX](CONTENT_UX.md) Research Desk, Innovation Lab, Script Arena, Audience Map and Creative Memory; use existing design system/dock/approval/monitor and actual state.

R3.2 target-specific Channel Desk, series/calendar, media provenance and local publication package: CHANNEL_INTELLIGENCE & FACEBOOK_READINESS. Same Electron app, secure IPC, no external web UI.
