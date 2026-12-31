# WORKFLOW — production state, gates & versions

## 13 stages
| ID | Artifact to approve | Dependencies |
|---|---|---|
| 01 brief | brief/team/assignment/mode/budget | explicit user setup |
| 02 research | evidence register | 01 (fiction skip with reason) |
| 03 direction | creative concepts, plan | 01,02 |
| 04 script | script/narration/claims | 03 |
| 05 bible | production/character/motion bible | 04 |
| 06 storyboard | Scene IR/shot list/keyframes | 04,05 |
| 07 animatic | timed scratch video/VO or silence | 06 |
| 08 visuals | approved asset manifest/gallery | 05,06,07 |
| 09 animation | source+preview candidates | 07,08 |
| 10 audio | approved VO/SFX or silent | 04,07; timing may invalidate 07+ |
| 11 editing | timeline/captions/AV preview | 09,10 |
| 12 quality | preview QC report | 11 |
| 13 render | verified export/manifest | 12 |

Each stage prerequisite approved current revision or explicit optional skip. Multiple scene tasks within stage; don't schedule beyond required gates. Final render technical validation always. No public publish. Stage 07 scratch timing, actual VO length can invalidate affected visual/editor tasks.

## Policy
Mode initially unselected; confirm user choice. Manual = all applicable stages human approve, hybrid = explicit stage flags; Auto = policy auto-approves only hard checks pass, rubric threshold/confidence/evidence, assigned model/cap/budget. Missing hard evidence/rights/model/cap cannot be overridden by high score or human creative choice. User may accept lower eligible soft score with reason. Change mode persisted revision, applies future gates; waiting gate stays human until explicit current-gate auto consent or resolve. Don't silently auto approve on mode toggle. Initial setup mandatory regardless Auto.
 
## State machine
CONFIG_REQUIRED→READY→RUNNING→VALIDATING→WAITING_APPROVAL (human) / APPROVED (eligible confirmed Auto) / REVISION_REQUIRED (repair) / BLOCKED (hard fail/limits). Approved exact version enables NEXT_READY; reject/edit/merge creates new revision and returns READY after checks. RUNNING→PAUSING→PAUSED (safe checkpoint)→READY/resume; FAILED/CANCELLED terminal attempt; uncertain provider result → RECOVERY_REQUIRED. APPROVED→STALE on upstream change; history immutable. Optional SKIPPED only authorized with reason/dependencies intact.
 
## Atomic gate & commands
DB gateId, stage, projectRevision, artifactHash/set, policyRevision, state, mandatory checks, created/actor/time/candidate/comment. Command idempotency key, expected gate+rev+hash+policy. Transaction verifies actor/current version/hard checks/prerequisite and policy; stale/double-click → STALE_REVISION/refresh; append immutable decision, lock exact artifact, schedule dependencies+event outbox in same txn. AI cannot self-authorize stage or mutate locked artifact; provider tool approval separate. Reject/revise generates new gate; compare, edit, merge, choose, regenerate create scoped revisions. Approve may not modify model config.
 
## Queue/recovery
SQLite single authoritative owner, jobs queued/leased/running/waiting/terminal with attempt IDs, leases+heartbeat max time/count; task retries transient only, bounded; no blind permission/license/schema reattempt. Budget reservation before request, reconcile remote uncertainty. Pause stops new work; in-flight completes safe checkpoint or cancels; distinguish cancel requested vs confirmed and possible charges. Startup expire lease, validate temp/hash and checkpoint, render retry from source; provider unknown status ask/reconcile. Recover pending gate exact version, replay events; old output can stay historical, not attach to new active version.

## Invalidation
Artifact edges store input hash/ID, model/prompt/engine/bible/font/asset revision, time interval. Reverse DAG BFS marks descendants STALE incl gates and cached scopes; preserve unaffected clips. Editing scene line affects script/VO/captions/layout/transition/timeline as relevant; global style/ratio may invalidate all, duration shift may only change downstream offsets/EDL. UI diff + affected count/cost before editing locked version. Rollback old artifact as new active revision, revalidate rights/capability/approval, never delete old. In-flight tasks revision-bound.

Tests current gate hash/revision/actor mismatch, duplicate idempotency, manual/hybrid/auto including mode switch, no extra API before gate, unknown billing, dynamic role blocked, crash/reopen, affected-only render. See contracts/approval.schema.json, storage.sql and reference/core.py targeted.

R3: editorial adjuncts and substages 01–04; stage-bundle CAS lock (EDITORIAL_CONTRACTS#Schema & gate). Script gate requires claims/beat/promise/locked text and validated reviews. Local verified export ends workflow. R2 approved versions historical, migration/reapproval explicit.

R3.2: Facebook opt-in stage-bundle includes platformArtifactHashes + channelProfileHash per FACEBOOK_READINESS. User confirms separate channel revisions; project locks exact current selected rev. Script/quality/final checks at existing gates, no stage14; post only outside app. 
