/** Studio-owned contracts. NOT upstream SDK signatures. Exact adapters tested at pin. */
export type Provider = "anthropic" | "openai";
export type Transport = "anthropic-messages" | "claude-agent-sdk" | "openai-responses" | "codex-sdk" | "codex-app-server" | "openai-media";
export type Capability = "text"|"structured-output"|"code"|"vision"|"video-understanding"|"audio-understanding"|"image-generation"|"tts"|"asr"|"video-generation";
export type ModelRef = Readonly<{provider:Provider; transport:Transport; accountId:string; modelId:string}>;
export interface ModelCatalogEntry extends ModelRef {
  label:string; capabilities:Capability[];
  status:"discovered"|"verified"|"unavailable"|"deprecated"|"stale";
  checkedAt?:string; source:string; pricingRevision?:string;
}
export interface RoleRequirement {roleId:string; capabilities:Capability[]; active:boolean}
export interface Assignment {
  roleId:string; mode:"single"|"tournament"|"adaptive-pool";
  selected:ModelRef[]; fallback:ModelRef[]; maxAttempts:number;
  maxCandidates:number; maxOutputTokens?:number; effort?:string;
}
export interface AssignmentRevision {
  schemaVersion:1; projectId:string; revision:string; confirmedByUser:boolean;
  activeRoles:RoleRequirement[]; assignments:Assignment[];
}
export interface TaskManifest {
  taskId:string; attemptId:string; projectId:string; projectRevision:string;
  stageId:StageId; roleId:string; sceneId?:string; candidateId?:string;
  assignmentRevision:string; model:ModelRef; inputArtifactHashes:string[];
  permittedTools:string[]; promptVersion:string; outputSchemaId:string;
  timeoutMs:number; maxOutputTokens?:number; reservationId:string; contextReceiptHash?:string; // required by R3.2 runtime dispatch
}
export type Source = "reported"|"estimated"|"unavailable";
export type Metric = {value:number|null; source:Source};
export interface Usage {
  requestId:string; scope:"request"|"run"|"thread";
  status:"provisional"|"final"|"unknown";
  inputTotal:Metric; uncachedInput:Metric; cacheRead:Metric; cacheWrite:Metric;
  outputTotal:Metric; reasoningSubset:Metric; total:Metric;
  costMicroUSD:number|null;
  costSource:"billed"|"provider_reported"|"estimated"|"unavailable";
  pricingRevision?:string; sourceRef?:string;
}
export interface ModelResult {
  artifactId:string; requestedModel:ModelRef; actualModelId?:string;
  requestId?:string; usage?:Usage; finishReason:string;
}
export interface ProviderAdapter {
  discover(accountId:string):Promise<ModelCatalogEntry[]>;
  probe(selection:ModelRef, signal:AbortSignal):Promise<ModelCatalogEntry>;
  run(task:TaskManifest, emit:(event:ProductionEvent)=>void, signal:AbortSignal):Promise<ModelResult>;
  cancel(attemptId:string):Promise<"confirmed"|"requested"|"unsupported"|"unknown">;
  reconcile(requestId:string):Promise<"succeeded"|"failed"|"running"|"unknown">;
}
export type StageId = "brief"|"research"|"direction"|"script"|"bible"|"storyboard"|"animatic"|"visuals"|"animation"|"audio"|"editing"|"quality"|"render";
export type StageState = "CONFIG_REQUIRED"|"READY"|"RUNNING"|"VALIDATING"|"WAITING_APPROVAL"|"APPROVED"|"REVISION_REQUIRED"|"BLOCKED"|"PAUSING"|"PAUSED"|"FAILED"|"CANCELLED"|"STALE"|"SKIPPED"|"RECOVERY_REQUIRED";
export interface Gate {
  gateId:string; stageId:StageId; projectRevision:string; artifactHash:string; policyRevision:string;
  status:"waiting"|"approved"|"rejected"|"stale";
  hardChecks:"pass"|"fail"|"unknown";
}
export interface ApprovalCommand {
  commandId:string; gateId:string; expectedProjectRevision:string; expectedArtifactHash:string;
  expectedPolicyRevision:string; decision:"approve"|"reject"|"revise"; feedback?:string;
}
export interface BudgetPolicy {
  maxCostMicroUSD:number|null; maxRequests:number; maxTokensEstimated:number;
  maxWallTimeMs:number; maxAttemptsPerTask:number; maxCandidates:number;
  maxConcurrentCalls:number; maxCpuWorkers:number; warningFraction:number;
  onLimit:"pause"|"stop"|"reduce-approved-n"; allowUnknownCost:boolean; confirmedByUser:boolean;
}
export type ProductionEventType =
  "workflow.started"|"workflow.paused"|"workflow.resumed"|"workflow.cancelled"|
  "stage.ready"|"stage.changed"|"task.started"|"task.progress"|"task.heartbeat"|"task.completed"|"task.failed"|
  "model.request"|"model.response"|"usage.updated"|"tool.started"|"tool.completed"|
  "render.progress"|"approval.required"|"approval.resolved"|"budget.warning"|"budget.blocked"|
  "worker.metrics"|"revision.changed"|"assignment.required"|"artifact.created";
export interface ProductionEvent {
  schemaVersion:1; eventId:string; seq:number; projectId:string; projectRevision:string;
  stageId?:StageId; taskId?:string; attemptId?:string; roleId?:string; model?:ModelRef;
  substageId?:string; packIds?:string[]; strategyId?:string;
  channelId?:string; channelRevision?:string; platformTaskId?:string; contextReceiptHash?:string;
  timestamp:string; elapsedMs?:number; actor:"user"|"system"|"worker";
  type:ProductionEventType;
  payload:Record<string,unknown>; // validate by event type; see schema.
}
export interface EngineInfo {
  id:string; version:string; upstreamCommit:string; licenseStatus:"approved"|"pending"|"rejected";
  enabled:boolean; provedCPU:boolean; gpuRequired:boolean; supportedKinds:string[]; diagnostics:string[];
}
export interface RenderSpec {
  jobId:string; sceneId:string; sourceArtifactHash:string; assetHashes:string[];
  startFrame:number; frameCount:number; fps:number; width:number; height:number;
  phase:"preview"|"full"; cpuOnly:true; cacheKey:string;
}
export interface RenderResult {
  artifactHash:string; frameCount:number; fps:number; width:number; height:number;
  codec:string; elapsedMs:number; engineVersion:string; evidenceArtifactIds:string[];
}
export interface EngineAdapter {
  probe():Promise<EngineInfo>;
  author(scene:unknown, typedSource:unknown):Promise<{sourceArtifactHash:string}>;
  render(spec:RenderSpec, emit:(event:ProductionEvent)=>void, signal:AbortSignal):Promise<RenderResult>;
  inspect(artifactHash:string):Promise<{hardPass:boolean; evidenceArtifactIds:string[]; issues:string[]}>;
  dispose(jobId:string):Promise<void>;
}
export interface TypedDesktopBridge {
  getSnapshot(projectId:string):Promise<{revision:string; lastSeq:number; state:unknown}>;
  saveAssignments(projectId:string, expectedRevision:string, data:AssignmentRevision):Promise<{revision:string}>;
  resolveApproval(command:ApprovalCommand):Promise<{revision:string}>;
  subscribe(projectId:string, fromSeq:number, onEvent:(event:ProductionEvent)=>void):()=>void;
  // No generic invoke or arbitrary shell / path APIs.
}
