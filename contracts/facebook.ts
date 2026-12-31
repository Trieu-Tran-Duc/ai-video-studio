/** Internal interfaces, not upstream Meta signatures. Schemas/semantics authoritative. */
import type { StageId } from "./interfaces";
export type FacebookRecordKind =
  "channel-profile"|"series-plan"|"policy-snapshot"|"media-origin"|"publication-kit"|"readiness-report";
export interface FacebookRecord {
  schemaVersion:2; kind:FacebookRecordKind; recordId:string; channelId:string; channelRevision:string;
  projectId:string|null; projectRevision:string|null; stageId:StageId|null; inputHashes:string[]; payload:unknown;
}
export interface ChannelSelection {
  target:"generic"|"facebook"; channelProfileHash:string|null; policyHash:string|null;
  seriesId:string|null; episodeId:string|null;
}
export interface ChannelDecision { commandId:string; channelId:string; expectedRevision:string; recordId:string; expectedHash:string; decision:"approve"|"reject"; reason?:string; }
export interface FacebookBridge {
  createChannelDraft(commandId:string,displayName:string):Promise<{channelId:string;revision:string}>;
  saveChannelDraft(channelId:string,expectedRevision:string,kind: "channel-profile"|"series-plan"|"policy-snapshot",payload:unknown):Promise<{recordId:string;hash:string;revision:string}>;
  confirmChannelDecision(command:ChannelDecision):Promise<{revision:string}>;
  getRecord(channelId:string,expectedRevision:string,recordId:string):Promise<FacebookRecord>;
  // Channel decisions use scoped CAS transaction; existing project approval handles stage gates. No publish/endpoint.
}
