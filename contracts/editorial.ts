/** Studio-owned interfaces, not upstream SDK signatures. Schemas + semantics are authority. */
import type { TaskManifest, StageId, ProductionEvent } from "./interfaces";
export type EditorialKind = "content-plan"|"evidence"|"trend-snapshot"|"insight"|"concepts"|"script-map"|"editorial-review"|"creative-memory";
export interface EditorialArtifact {
  schemaVersion:2; kind:EditorialKind; artifactId:string; projectId:string; projectRevision:string;
  stageId:StageId; roleId:string; taskId:string; inputHashes:string[]; payload:unknown;
}
export interface StageBundle {
  schemaVersion:1; projectId:string; projectRevision:string; stageId:StageId;
  baseArtifactHash:string; editorialArtifactHashes:string[]; configurationHash:string;
  assignmentRevision:string; policyRevision:string; rubricRevision:string;
  platformArtifactHashes?:string[]; channelProfileHash?:string;
}
export interface SourceRequest {
  sourceId:string; policyRevision:string; queryKind:"feed"|"article"|"data"|"metadata";
  query:Readonly<Record<string,string|number>>; // validated per adapter, no arbitrary URL/argv
  maxBytes:number; timeoutMs:number;
}
export interface SourceReceipt {
  sourceRefId:string; contentHash:string; locator:string; retrievedAt:string; publishedAt:string|null;
  rights:"approved"|"pending"|"rejected"; extractionVersion:string;
}
export interface EditorialTask extends TaskManifest {
  substageId:string; packIds:string[]; strategyId?:string; editorialInputHashes:string[];
}
export interface ContentSourceAdapter {
  probe(sourceId:string, signal:AbortSignal):Promise<"available"|"unavailable"|"permission-required">;
  fetch(request:SourceRequest, signal:AbortSignal, emit:(event:ProductionEvent)=>void):Promise<SourceReceipt>;
}
export interface EditorialBridge {
  getArtifact(projectId:string, expectedRevision:string, artifactId:string):Promise<EditorialArtifact>;
  // Stage approval goes through existing typed approval CAS, never here.
}
