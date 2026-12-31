-- SQLite starter DDL, not production migration. Single local writer + transactions.
PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;
CREATE TABLE projects(id TEXT PRIMARY KEY, revision TEXT NOT NULL, config_json TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE assignment_revisions(id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id), config_json TEXT NOT NULL, confirmed_at TEXT);
CREATE TABLE artifacts(hash TEXT PRIMARY KEY, mime TEXT NOT NULL, bytes INTEGER NOT NULL CHECK(bytes >= 0), rights_json TEXT NOT NULL);
CREATE TABLE artifact_revisions(id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id), kind TEXT NOT NULL, hash TEXT NOT NULL REFERENCES artifacts(hash), source_json TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE edges(input_id TEXT REFERENCES artifact_revisions(id), output_id TEXT REFERENCES artifact_revisions(id), PRIMARY KEY(input_id,output_id), CHECK(input_id<>output_id));
CREATE TABLE stages(project_id TEXT NOT NULL REFERENCES projects(id), project_revision TEXT NOT NULL, stage_id TEXT NOT NULL, state TEXT NOT NULL, active_artifact_revision TEXT REFERENCES artifact_revisions(id), PRIMARY KEY(project_id,project_revision,stage_id));
CREATE TABLE gates(id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id), stage_id TEXT NOT NULL, project_revision TEXT NOT NULL, policy_revision TEXT NOT NULL, artifact_hash TEXT NOT NULL, state TEXT NOT NULL, hard_checks TEXT NOT NULL);
CREATE TABLE approvals(command_id TEXT PRIMARY KEY, gate_id TEXT NOT NULL UNIQUE REFERENCES gates(id), actor TEXT NOT NULL, decision TEXT NOT NULL, at TEXT NOT NULL, details_json TEXT NOT NULL);
CREATE TABLE attempts(id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id), project_revision TEXT NOT NULL, stage_id TEXT NOT NULL, task_id TEXT NOT NULL, attempt_no INTEGER NOT NULL CHECK(attempt_no>0), assignment_revision TEXT REFERENCES assignment_revisions(id), role_id TEXT, model_ref_json TEXT, status TEXT NOT NULL, lease_until TEXT, provider_request_id TEXT, artifact_hash TEXT, UNIQUE(task_id,attempt_no));
CREATE TABLE usage_entries(id TEXT PRIMARY KEY, attempt_id TEXT NOT NULL REFERENCES attempts(id), scope TEXT NOT NULL, provider_request_key TEXT NOT NULL UNIQUE, status TEXT NOT NULL, metrics_json TEXT NOT NULL, cost_micro_usd INTEGER CHECK(cost_micro_usd>=0), cost_source TEXT NOT NULL, pricing_revision TEXT, updated_at TEXT NOT NULL);
CREATE TABLE reservations(id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id), attempt_id TEXT NOT NULL UNIQUE REFERENCES attempts(id), max_micro_usd INTEGER CHECK(max_micro_usd>=0), max_tokens INTEGER CHECK(max_tokens>=0), status TEXT NOT NULL);
CREATE TABLE events(project_id TEXT NOT NULL REFERENCES projects(id), seq INTEGER NOT NULL CHECK(seq>0), event_id TEXT NOT NULL UNIQUE, event_type TEXT NOT NULL, event_json TEXT NOT NULL, PRIMARY KEY(project_id,seq));
CREATE TABLE engine_registry(id TEXT PRIMARY KEY, version TEXT NOT NULL, upstream_commit TEXT, license_status TEXT NOT NULL, proved_cpu INTEGER NOT NULL DEFAULT 0 CHECK(proved_cpu IN(0,1)), enabled INTEGER NOT NULL DEFAULT 0 CHECK(enabled IN(0,1)), evidence_json TEXT NOT NULL, gpu_required INTEGER CHECK(gpu_required IN(0,1)), windows_pass INTEGER NOT NULL DEFAULT 0 CHECK(windows_pass IN(0,1)), security_pass INTEGER NOT NULL DEFAULT 0 CHECK(security_pass IN(0,1)), CHECK(enabled=0 OR (proved_cpu=1 AND license_status='approved' AND upstream_commit IS NOT NULL AND length(upstream_commit) IN (40,64) AND upstream_commit NOT GLOB '*[^0-9a-f]*' AND gpu_required IS NOT NULL AND gpu_required=0 AND windows_pass=1 AND security_pass=1)));
CREATE INDEX attempts_by_project ON attempts(project_id,status);
CREATE INDEX edge_reverse ON edges(input_id);
CREATE INDEX gate_status ON gates(project_id,state);
-- In production split gates per artifact/revision; reject/repair generates fresh gate ID.
-- Reservation sum and state transitions are application transactions (BEGIN IMMEDIATE),
-- no LLM or UI direct SQL; add FK/migrations and invariants via tested queries.

-- R3 adjunct index/projection: canonical immutable JSON remains CAS, not duplicate state authority.
CREATE TABLE editorial_index(id TEXT PRIMARY KEY REFERENCES artifact_revisions(id), project_id TEXT NOT NULL REFERENCES projects(id), project_revision TEXT NOT NULL, kind TEXT NOT NULL CHECK(kind IN('content-plan','evidence','trend-snapshot','insight','concepts','script-map','editorial-review','creative-memory')), scope_id TEXT NOT NULL, cache_key TEXT, expires_at TEXT, source_policy_revision TEXT NOT NULL);
CREATE INDEX editorial_scope ON editorial_index(project_id,project_revision,kind,scope_id);
CREATE TABLE stage_bundle_members(bundle_hash TEXT NOT NULL REFERENCES artifacts(hash), artifact_revision_id TEXT NOT NULL REFERENCES artifact_revisions(id), member_kind TEXT NOT NULL, PRIMARY KEY(bundle_hash,artifact_revision_id));
-- Stage gate artifact_hash = CAS bundle hash; insert only after validated refs/hash.
-- FTS5/claim projections migration-dependent; detect availability, deterministic fallback.

-- R3.2 local creative channel-scoped projections; immutable CAS records, not duplicate workflow authority.
CREATE TABLE channels(id TEXT PRIMARY KEY, revision TEXT NOT NULL, profile_hash TEXT REFERENCES artifacts(hash), updated_at TEXT NOT NULL);
CREATE TABLE facebook_index(record_id TEXT PRIMARY KEY, channel_id TEXT NOT NULL REFERENCES channels(id), channel_revision TEXT NOT NULL,
 project_id TEXT REFERENCES projects(id), project_revision TEXT, stage_id TEXT, kind TEXT NOT NULL CHECK(kind IN('channel-profile','series-plan','policy-snapshot','media-origin','publication-kit','readiness-report')),
 artifact_hash TEXT NOT NULL REFERENCES artifacts(hash), source_receipt_hash TEXT REFERENCES artifacts(hash), created_at TEXT NOT NULL,
 CHECK((project_id IS NULL AND project_revision IS NULL AND stage_id IS NULL) OR (project_id IS NOT NULL AND project_revision IS NOT NULL)));
CREATE INDEX facebook_scope ON facebook_index(channel_id,channel_revision,kind,project_id,project_revision);
-- trusted transaction validates channel/project mapping and permissions; no viewer-level PII/contact data.
CREATE TABLE channel_decisions(command_id TEXT PRIMARY KEY, channel_id TEXT NOT NULL REFERENCES channels(id), expected_revision TEXT NOT NULL, record_id TEXT NOT NULL REFERENCES facebook_index(record_id), expected_hash TEXT NOT NULL REFERENCES artifacts(hash), decision TEXT NOT NULL CHECK(decision IN('approve','reject')), actor TEXT NOT NULL CHECK(actor='user'), created_at TEXT NOT NULL, reason TEXT);
-- Same transaction compare record channel, hash and current revision; duplicate command id returns original, never approve model proposal directly.

-- Context receipt CAS projection. Same attempt/revision/assignment verified before reservation/dispatch.
CREATE TABLE context_receipts(attempt_id TEXT PRIMARY KEY REFERENCES attempts(id), receipt_hash TEXT NOT NULL REFERENCES artifacts(hash), input_hash TEXT NOT NULL, decision TEXT NOT NULL CHECK(decision IN('ready','blocked')));
