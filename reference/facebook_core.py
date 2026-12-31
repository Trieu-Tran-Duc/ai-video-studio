"""Offline reference semantics after schema validation. Not a Meta/rights/fact authority."""
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

def dt(x):return datetime.fromisoformat(x.replace("Z","+00:00"))
def uniq(rows,key="id"):
    vals=[x[key] for x in rows];return len(set(vals))==len(vals)
def timezone_ok(name):
    try:ZoneInfo(name);return True
    except (ZoneInfoNotFoundError,ValueError,TypeError):return False
def paired_time(t,z):return (t is None and z is None) or (t is not None and z is not None and timezone_ok(z))
def scope_errors(r):
    p,rev,st=r["projectId"],r["projectRevision"],r["stageId"]
    errors=[]
    if (p is None)!=(rev is None) or st is not None and p is None:errors.append("INVALID_PROJECT_SCOPE")
    if r["kind"] in {"media-origin","publication-kit","readiness-report"} and (p is None or st is None):errors.append("PROJECT_REQUIRED")
    if r["kind"] in {"channel-profile","series-plan","policy-snapshot"} and p is not None:errors.append("CHANNEL_SCOPE_REQUIRED")
    return errors
def channel_errors(p):
    e=[];segs=p["audienceSegments"];topics=p["topicClusters"]
    if not uniq(segs) or not uniq(topics):e.append("DUPLICATE_IDS")
    for s in segs:
        if s["evidenceStatus"]!="hypothesis" and (not s["evidenceHashes"] or not s["asOf"]):e.append("AUDIENCE_EVIDENCE_MISSING")
    if any(not set(t["audienceIds"])<={s["id"] for s in segs} for t in topics):e.append("UNKNOWN_AUDIENCE")
    return e
def series_errors(p,cluster_ids):
    e=[]
    if p["topicClusterId"] not in cluster_ids:e.append("UNKNOWN_CLUSTER")
    if not uniq(p["episodes"]):e.append("DUPLICATE_EPISODE")
    for x in p["episodes"]:
        if not paired_time(x["plannedAt"],x["timezone"]):e.append("BAD_SCHEDULE")
        if x["status"]=="produced" and not x["projectRef"]:e.append("MISSING_PROJECT")
        if x["status"] not in {"draft","planned","produced"} or "postRef" in x:e.append("OUT_OF_SCOPE_STATUS")
    return e
def policy_errors(p,at,max_age_seconds):
    e=[];now=dt(at);checked=dt(p["checkedAt"])
    if checked>now or (now-checked).total_seconds()>max_age_seconds or p["expiresAt"] and dt(p["expiresAt"])<=now:e.append("POLICY_STALE")
    if p["state"]!="confirmed" or not p["confirmedByUser"] or not any(s["verification"]!="unavailable" and s["documentHash"] for s in p["sources"]):e.append("POLICY_UNVERIFIED")
    if not uniq(p["sources"]):e.append("DUPLICATE_SOURCE")
    if any(dt(s["checkedAt"])>checked or (now-dt(s["checkedAt"])).total_seconds()>max_age_seconds for s in p["sources"] if s["verification"]!="unavailable"):e.append("SOURCE_DATE")
    return e
def origin_errors(p,expected_hash,expected_assets,at):
    e=[]
    if p["targetMediaHash"]!=expected_hash:e.append("WRONG_MEDIA")
    assets=p["assets"]
    if not uniq(assets,"assetId") or {a["assetHash"] for a in assets}!=set(expected_assets):e.append("ASSET_COVERAGE")
    for a in assets:
        if a["rightsState"]!="approved" or not a["rightsEvidenceHashes"] or a["origin"]=="unknown" or not a["creatorOrSourceRef"] or (a["rightsExpiresAt"] and dt(a["rightsExpiresAt"])<=dt(at)):e.append("RIGHTS_UNVERIFIED")
        w=a["watermark"]
        if w["state"] in {"unknown","third-party"}:e.append("WATERMARK_REVIEW")
        if w["state"] in {"none-observed","user-brand","authorized"} and (w["method"]=="none" or not w["evidenceHashes"]):e.append("WATERMARK_EVIDENCE")
        if w["state"]=="not-applicable" and (a["mediaType"] in {"video","image","graphic"} or not w["note"]):e.append("BAD_WATERMARK_NA")
        if a["synthetic"]=="unknown" or a["disclosureNeed"]=="unknown":e.append("DISCLOSURE_UNVERIFIED")
    for c in p["contributions"]:
        if not set(c["sourceAssetIds"])<={a["assetId"] for a in assets}:e.append("UNKNOWN_CONTRIB_REF")
    if not any(c["category"]!="minor-edit" and c["evidenceHashes"] for c in p["contributions"]):e.append("VALUE_REVIEW")
    return e
def kit_errors(p,expected_hash,actual_rendition=None):
    e=[];thumb=p["thumbnailCandidates"]
    if not paired_time(p["suggestedPostAt"],p["timezone"]):e.append("BAD_SCHEDULE")
    if not uniq(thumb):e.append("DUPLICATE_THUMB")
    if p["phase"]=="final":
        if not p["exportHash"] or p["exportHash"]!=expected_hash or p["rendition"] is None or actual_rendition is None or p["rendition"]!=actual_rendition:e.append("EXPORT_UNVERIFIED")
        chosen=next((x for x in thumb if x["id"]==p["selectedThumbnailId"]),None)
        if not chosen or not chosen["rightsEvidenceHashes"]:e.append("THUMB_UNVERIFIED")
        if chosen and chosen["source"]=="rendered-frame" and (chosen["frameIndex"] is None or not p["rendition"] or chosen["frameIndex"]>=p["rendition"]["frameCount"]):e.append("THUMB_FRAME")
        if not p["originManifestHash"] or p["disclosureStatus"] not in {"required-confirmed","not-required-confirmed"} or p["visibility"]=="unknown":e.append("KIT_INCOMPLETE")
    return e
SCRIPT={"CLAIMS","LOCKED_CONTENT","METADATA","NO_SPAM","POLICY"}
FINAL=SCRIPT|{"RIGHTS","ORIGIN","DISCLOSURE","TECHNICAL","ACCESSIBILITY"}
RUBRIC={"originality":20,"hook":20,"retention-potential":20,"content-value":15,"trend-audience-fit":10,"av-quality":10,"shareability":5}
def readiness_errors(p,actual_hard_evidence,expected_hash):
    """Caller supplies trusted verified evidence hashes; cannot certify the real checks here."""
    e=[];required=SCRIPT if p["phase"]=="script" else FINAL
    checks={x["code"]:x for x in p["checks"]}
    if len(checks)!=len(p["checks"]) or not required<=set(checks):e.append("MISSING_OR_DUPLICATE_CHECK")
    if p["targetHash"]!=expected_hash:e.append("STALE_TARGET")
    if p["localStatus"]=="pass":
        if any(checks.get(c,{}).get("status")!="pass" or not checks.get(c,{}).get("evidenceHashes") or not set(checks[c]["evidenceHashes"])<=set(actual_hard_evidence) for c in required):e.append("UNVERIFIED_HARD_GATE")
        if any(c["status"]!="pass" for c in p["checks"]):e.append("FAILED_EXTRA_CHECK")
        if p["phase"]!="script" and (p["videoHash"]!=expected_hash or not p["originManifestHash"] or not p["publicationKitHash"]):e.append("MISSING_ACTUAL_MEDIA")
    dims=p["dimensions"]
    if dims and (not uniq(dims) or sum(d["weight"] for d in dims)!=100 or p["rubricVersion"]=="fb-r32-v1" and {d["id"]:d["weight"] for d in dims}!=RUBRIC):e.append("BAD_RUBRIC")
    if any(d["score"] is not None and (not d["evidenceHashes"] or d["confidence"]=="unknown") for d in dims):e.append("UNSUPPORTED_SCORE")
    if p.get("platformEligibility")!="not-assessed":e.append("OUT_OF_SCOPE_ELIGIBILITY")
    return e

def trend_qa_errors(p,valid_trend_hashes,verified_evidence_hashes):
    e=[]
    coverage=p["trendCoverage"]; refs=set(p["trendSnapshotHashes"])
    if coverage=="unavailable" and refs or coverage!="unavailable" and not refs:e.append("TREND_COVERAGE_MISMATCH")
    if not refs<=set(valid_trend_hashes):e.append("UNVERIFIED_TREND_REFS")
    for d in p["dimensions"]:
        if d["basis"]=="public-aggregate" and (not refs or not d["evidenceHashes"] or not set(d["evidenceHashes"])<=set(verified_evidence_hashes)):e.append("UNSUPPORTED_TREND_SCORE")
        if d["basis"]=="hypothesis" and d["confidence"]=="high":e.append("HYPOTHESIS_HIGH_CONFIDENCE")
        if d["id"]=="trend-audience-fit" and coverage=="unavailable" and d["score"] is not None and d["basis"]!="hypothesis":e.append("TREND_FIT_WITHOUT_DATA")
    return e

def soft_pass_eligible(p,verified_hashes,threshold,valid_trend_hashes=()):
    dims=p["dimensions"]
    # Reference proposed profile; production host binds user-approved exact rubric and threshold.
    if p["rubricVersion"]!="fb-r32-v1" or {d["id"]:d["weight"] for d in dims}!=RUBRIC or len(dims)!=len(RUBRIC):return False
    if trend_qa_errors(p,valid_trend_hashes,verified_hashes) or next(d for d in dims if d["id"]=="trend-audience-fit")["basis"]!="public-aggregate":return False
    if any(d["score"] is None or d["basis"]=="hypothesis" or d["confidence"] in {"low","unknown"} or not d["evidenceHashes"] or not set(d["evidenceHashes"])<=set(verified_hashes) for d in dims):return False
    return sum(d["score"]*d["weight"] for d in dims)/100>=threshold

def target_bundle_errors(selection,bundle,actual_platform_hashes):
    """Validate expected refs, not actual evidence authority."""
    if selection["target"]=="generic":
        return ["GENERIC_HAS_FB_REFS"] if "channelProfileHash" in bundle or "platformArtifactHashes" in bundle else []
    errors=[]
    if not selection.get("channelProfileHash") or not selection.get("policyHash") or bundle.get("channelProfileHash")!=selection["channelProfileHash"]:errors.append("CHANNEL_PIN")
    if (selection.get("seriesId") is None)!=(selection.get("episodeId") is None):errors.append("EPISODE_PAIR")
    if "platformArtifactHashes" not in bundle or set(bundle["platformArtifactHashes"])!=set(actual_platform_hashes) or selection.get("policyHash") not in bundle["platformArtifactHashes"]:errors.append("PLATFORM_REFS")
    return errors
