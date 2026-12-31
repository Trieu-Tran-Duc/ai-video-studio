"""Offline illustrative semantic checks after schema validation; never fact/provenance/rights authority."""
import hashlib, json, unicodedata
from math import isfinite
from datetime import datetime

def load_time(v):
    return datetime.fromisoformat(v.replace("Z","+00:00"))

def unique(rows, key="id"):
    ids=[r[key] for r in rows]
    return len(ids)==len(set(ids))

def evidence_errors(p):
    issues=[]
    if not all(unique(p[k]) for k in ("sources","spans","claims")): issues.append("DUPLICATE_EVIDENCE_ID")
    sources={x["id"]:x for x in p["sources"]}
    spans={x["id"]:x for x in p["spans"]}
    if any(x["sourceId"] not in sources for x in p["spans"]): issues.append("DANGLING_SOURCE")
    for c in p["claims"]:
        if c["classification"]=="fact" and c["status"]!="supported":
            issues.append("UNRESOLVED_FACT")
        if c["status"]=="supported":
            if not c["evidenceIds"] or not c["asOf"]: issues.append("NO_SUPPORT")
            for sid in c["evidenceIds"]:
                source=sources.get(spans.get(sid,{}).get("sourceId"))
                if not source or source["rights"]!="approved" or source["freshness"]!="current":
                    issues.append("BAD_EVIDENCE")
        if any(s not in spans for s in c["evidenceIds"]): issues.append("DANGLING_SPAN")
    return issues

def trend_errors(p):
    errors=[]
    if p.get("sourceScope")!="public-aggregate": errors.append("NON_AGGREGATE_TREND")
    if not unique(p["sourceRefs"]): errors.append("DUPLICATE_TREND_SOURCE")
    if any(x.get("sourceType") not in {"official-public-report","research-public-report","public-aggregate-dataset"} for x in p["sourceRefs"]): errors.append("UNAPPROVED_TREND_SOURCE")
    if load_time(p["windowStart"])>=load_time(p["windowEnd"]): errors.append("BAD_WINDOW")
    if p["coverage"]=="unavailable" and (p["sampleSize"] or p["sourceRefs"] or p["observations"]): errors.append("FABRICATED_TREND")
    if p["coverage"]!="unavailable" and (not p["sampleSize"] or not p["sourceRefs"]): errors.append("MISSING_TREND_EVIDENCE")
    for x in p["observations"]:
        n,d=x["frequency"],x["denominator"]
        if (n is None)!=(d is None) or n is not None and (not 0<=n<=d<=p["sampleSize"] or not d): errors.append("BAD_FREQUENCY")
        if not x["evidenceIds"] or not set(x["evidenceIds"])<={r["id"] for r in p["sourceRefs"]}: errors.append("MISSING_OBSERVATION_EVIDENCE")
    return errors

def concept_errors(p):
    vs=p["variants"]; errors=[]
    if not unique(vs) or not unique(vs,"strategy"): errors.append("DUPLICATE_VARIANT_OR_STRATEGY")
    if (p["corpusHash"] is None or p["sampleCoverage"]=="unavailable") and any(v["similarity"] is not None or v["nearestMemoryIds"] for v in vs): errors.append("UNMEASURED_SIMILARITY")
    cs=[c for v in vs for c in v["components"]]
    if not unique(cs): errors.append("DUPLICATE_COMPONENT")
    return errors

def script_errors(p, supported_claim_ids, eligible_component_ids=(), eligible_candidate_ids=()):
    errors=[]; beats=p["beats"]; cursor=0
    if not unique(beats) or not unique(beats,"sceneId") or not unique(p["components"]) or not unique(p["promises"]): errors.append("DUPLICATE_ID")
    comp={c["id"] for c in p["components"]}
    if not set(p["sourceCandidateIds"])<=set(eligible_candidate_ids):errors.append("UNAPPROVED_CANDIDATE")
    for c in p["components"]:
        if not set(c["sourceComponentIds"])<=set(eligible_component_ids) or c["id"] in c["sourceComponentIds"]: errors.append("UNAPPROVED_COMPONENT")
        if not set(c["claimIds"])<=set(supported_claim_ids): errors.append("UNAPPROVED_CLAIM")
    for b in beats:
        if cursor!=b["startFrame"]: errors.append("BEAT_GAP_OR_OVERLAP")
        cursor=b["startFrame"]+b["durationFrames"]
        if not set(b["claimIds"])<=set(supported_claim_ids):errors.append("UNAPPROVED_CLAIM")
        if not set(b["componentIds"])<=comp:errors.append("MISSING_COMPONENT")
    if cursor!=p["totalFrames"]: errors.append("BEAT_TOTAL")
    order={b["id"]:i for i,b in enumerate(beats)}
    for pr in p["promises"]:
        a,b=pr["openedBeatId"],pr["closedBeatId"]
        if pr["resolution"]=="open" or a not in order or b not in order or order[b]<order[a]: errors.append("UNCLOSED_PROMISE")
        if pr["resolution"]=="explicit-uncertainty" and not pr["note"]:errors.append("NEEDS_UNCERTAINTY_EXPLANATION")
    return errors

def review_errors(p):
    errors=[]; dims=p["dimensions"]
    if not unique(dims) or sum(d["weight"] for d in dims)!=100:errors.append("RUBRIC_WEIGHTS")
    if not unique(p["hardFindings"],"code"):errors.append("DUPLICATE_FINDINGS")
    if any(d["score"] is not None and (not d["evidenceIds"] or d["confidence"]=="unknown") for d in dims):errors.append("UNSUPPORTED_SCORE")
    if any(x["status"]!="pass" or not x["evidenceIds"] for x in p["hardFindings"]):errors.append("HARD_GATE_UNVERIFIED")
    return errors

def plan_errors(p):
    e=[]
    if p["depth"]=="fast" and p["caps"]["maxCandidates"]!=1:e.append("FAST_CANDIDATES")
    packs=[p["primaryPack"]["id"]]+[x["id"] for x in p["secondaryPacks"]]
    if len(packs)!=len(set(packs)):e.append("DUPLICATE_PACK")
    return e

def lexical_similarity(a,b):
    """Character-trigram signal only; None if insufficient corpus. Not semantic AI."""
    norm=lambda x:" ".join(unicodedata.normalize("NFC",x).casefold().split())
    a,b=norm(a),norm(b)
    if min(len(a),len(b))<3:return None
    x,y={a[i:i+3] for i in range(len(a)-2)},{b[i:i+3] for i in range(len(b)-2)}
    return len(x&y)/len(x|y)

def bundle_hash(bundle):
    """Starter hash for schema-valid ASCII IDs/hashes; full canonicalization ADR required."""
    p=dict(bundle);p["editorialArtifactHashes"]=sorted(p["editorialArtifactHashes"])
    if "platformArtifactHashes" in p:p["platformArtifactHashes"]=sorted(p["platformArtifactHashes"])
    return hashlib.sha256(json.dumps(p,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
