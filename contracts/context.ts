import type {ModelRef, TaskManifest} from "./interfaces";
export interface ContextRef {artifactHash:string;locator:string;mandatory:boolean}
export interface ContextReceipt {
  schemaVersion:1; projectId:string;projectRevision:string;assignmentRevision:string;taskId:string;attemptId:string;
  model:ModelRef;selectorVersion:string;promptHash:string;schemaHash:string;policyHash:string;inputHash:string;packHashes:string[];
  included:ContextRef[];omitted:{artifactHash:string;locator:string;reason:string}[];
  contextWindow:number;inputUpper:number|null;countSource:"provider-count"|"conservative-estimate"|"unavailable";
  reservedOutput:number;reservedOverhead:number;decision:"ready"|"blocked";
}
// Internal trusted planner; role/model/tool assignment and mandatoryRefs supplied by host, never model.
export interface ContextPlanner {
  plan(task:TaskManifest,mandatoryRefs:readonly ContextRef[],optionalRefs:readonly ContextRef[]):Promise<ContextReceipt>;
  verify(receiptHash:string,task:TaskManifest):Promise<"ready"|"blocked">;
}
