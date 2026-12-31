# CONTRACTS — boundary giữa các Agent
## Contract boundary
TaskManifest (interfaces.ts) là quyền/định danh từ orchestrator, không phải do model chọn. Model trả payload đúng schema được cấp, hoặc task-plan; trusted main/worker bind project/rev/stage/role/task/input hashes + CAS ID/hash, source/timestamp. JSON Schema 2020-12 kiểm tra hình; TS strict + semantic validation kiểm nghiệp vụ; unknown extra fields reject. Không nhận model tự tuyên bố approval, billing, render status, license hay QC kỹ thuật. Media plan không phải media thực: worker tạo, đọc/verify rồi ghi artifact refs. 
- scene.schema.json = shot/intent/IR; visual-scene.schema.json = DSL render tối thiểu do studio kiểm soát; artifact.schema.json = envelope đầu ra stage/candidate/repair. task-plan.schema.json = yêu cầu công việc không thực thi tùy ý. role map: [roles.tsv](roles.tsv); model assignment/preset độc lập.
- Đối chiếu tất cả refs với CAS immutable blob + loại/hash, version, rights, scope. Không nhận path/URL của model, không thực thi text, escape text/font, local approved IDs only. Reject payload quá giới hạn; không fetch URI trong tài liệu. 
- DSL: unique layer ID/z, 0 ≤ start < end ≤ durationFrames; keys tăng nghiêm ngặt và trong [start,end), unique property, opacity [0,1], scale >0 ≤100, quay ≤3600 độ, tọa độ hữu hạn, bounds và layout QA. Bất biến khung/fps/duration/sceneIR/bibleHash phải match manifest. Text fontAssetId approved; image assetId authorized; shape/line/ease semantics do compiler, no remote content. Mở rộng DSL qua schema version/ADR+test, không thêm raw HTML/JS escape hatch.
- Timeline cắt [start,end), video baseline không overlap/gap, tổng = totalFrames, mỗi sourceIn+duration ≤ actual source frame count; transitions explicit next schema/version, không giấu overlaps. Audio sample domain dùng actual sample rate/duration, bound track start/trim; captions sorted, inside timeline, duplicate IDs reject. Chuyển time bằng rational/integer, không rounding từng frame. Verify all hashes/probe at final.
- Bible/candidate/repair: evidence/claim refs phải tồn tại và đúng scope; candidate component provenance + lock check; synthesis = candidate mới; repair only target IDs, new revision/hard metrics; no patch to approved ancestor. Hard checks from worker and authorized evidence, not model score; unknown blocks hard gate.
## Stage output map
| Stage | artifact kind sau worker/schema-validate | Mandatory gate evidence |
|---|---|---|
| brief | brief-plan + project, assignments | user confirms exact config/team/model/mode/budget |
| research | research | citations/rights/as-of or authorized fiction skip |
| direction | creative | constraints/plan matches brief |
| script | script | locked text, claims |
| bible | bible | stable IDs/rights/style |
| storyboard | storyboard + scene IR | reference/frame/shot validation |
| animatic | animatic | real preview/probe or explicit silence |
| visuals | assets | actual CAS/rights/font manifest |
| animation | animation + visual-scene | actual frame preview verified |
| audio | audio | actual tracks or authorized silence; re-time impacts |
| editing | timeline | semantic EDL, caption/AV preview |
| quality | quality | independent rubric + actual QC, no fabricated evidence |
| render | export | actual probe/decode, exact frame count, output hash |
Across stages candidate and repair records bind current target; judge report quality attaches to current stage (not a new stage). Optional skip uses gate event/reason, not dummy artifact. Role output in roles.tsv may be draft; final approved artifact requires applicable worker verification first. 
## Budget and event identity
All money in integer microUSD ≥0 (other currency only display), token counts integer ≥0 or null. Negative, bool, NaN reject. SQLite BEGIN IMMEDIATE verify sum(settled,reserved,next upper) cap before network; unknown upper under finite cap blocks; no-price mode requires explicit user acceptance + bounded calls/time/tokens, not bypass monetary cap. Budget limits dispatch, cannot guarantee vendor invoice (late/unknown usage); stop further calls and reconcile. Event id unique, monotonic per attempt seq, snapshot cumulative replaces never adds, exact final duplicate idempotent; stale/out-of-order ignored; conflicting final quarantined/manual reconciliation, only explicit audited correction. Cache/reasoning subset not double-add. Validated hash/revision and task/attempt identity before update; outbox in same transaction. 

R3 adds [EDITORIAL_CONTRACTS](EDITORIAL_CONTRACTS.md), editorial.schema.json and stage-bundle.schema.json. Base artifact schema remains authority for 13 stages; R3 gate locks bundle hash, both base and adjunct refs. Do not silently interpret old artifact hashes as bundle.
