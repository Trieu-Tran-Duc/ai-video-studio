"""Reference only: deterministic policy logic; neither production runtime nor vendor SDK."""
from __future__ import annotations
from dataclasses import dataclass
from collections import deque
from typing import Optional
from math import isfinite

@dataclass(frozen=True)
class Model:
    provider: str
    transport: str
    account: str
    model_id: str
    capabilities: frozenset[str]
    status: str = "verified"

    @property
    def key(self) -> tuple[str, str, str, str]:
        return self.provider, self.transport, self.account, self.model_id

TRANSPORTS = {
    "anthropic": {"anthropic-messages", "claude-agent-sdk"},
    "openai": {"openai-responses", "codex-sdk", "codex-app-server", "openai-media"}
}

@dataclass(frozen=True)
class Assignment:
    role: str
    selected: tuple[tuple[str, str, str, str], ...]
    fallback: tuple[tuple[str, str, str, str], ...] = ()
    mode: str = "single"
    max_candidates: int = 1

def preflight(
    roles: dict[str, set[str]], bindings: dict[str, Assignment],
    registry: dict[tuple[str, str, str, str], Model], confirmed: bool
) -> list[str]:
    issues = []
    if not confirmed:
        issues.append("CONFIG_NOT_CONFIRMED")
    for role, caps in roles.items():
        item = bindings.get(role)
        if not item or not item.selected:
            issues.append(f"{role}:MODEL_REQUIRED")
            continue
        if item.role != role:
            issues.append(f"{role}:ROLE_MISMATCH")
        sel, fb = item.selected, item.fallback
        if len(set(sel)) != len(sel) or len(set(fb)) != len(fb) or set(sel)&set(fb):
            issues.append(f"{role}:DUPLICATE_MODEL")
        if item.mode == "single":
            valid = len(sel) == 1 and item.max_candidates == 1
        elif item.mode == "tournament":
            valid = 2 <= item.max_candidates <= len(sel) <= 5
        elif item.mode == "adaptive-pool":
            valid = 1 <= item.max_candidates <= len(sel) <= 5
        else:
            valid = False
        if not valid:
            issues.append(f"{role}:INVALID_SELECTION_MODE")
        for key in sel + fb:
            m = registry.get(key)
            if (
                not m or m.key != key or m.status != "verified"
                or m.transport not in TRANSPORTS.get(m.provider, set())
                or not caps <= m.capabilities
            ):
                issues.append(f"{role}:MODEL_UNAVAILABLE_OR_INCOMPATIBLE")
    return issues

def resolve_model(binding: Assignment, planned_key, *, allow_fallback=False):
    """Never chooses an unspecified model. Caller must preflight + reserve budget."""
    if planned_key in binding.selected or (allow_fallback and planned_key in binding.fallback):
        return planned_key
    raise ValueError("MODEL_NOT_USER_SELECTED")

def gate_decision(
    *, mode: str, manual_stage: bool, policy_confirmed: bool,
    hard_checks: str, soft_ok: bool, gate_state: str,
    expected_hash: str, current_hash: str, expected_revision: str,
    current_revision: str, expected_policy: str, current_policy: str,
    user_approval: bool, current_gate_auto_consent: bool = False,
    already_waiting: bool = False
) -> str:
    if gate_state != "waiting" or (expected_hash, expected_revision, expected_policy) != (
        current_hash, current_revision, current_policy
    ):
        return "STALE"
    if mode not in {"manual","hybrid","autopilot"} or not policy_confirmed:
        return "CONFIG_REQUIRED"
    if hard_checks != "pass":
        return "BLOCKED"
    if user_approval:
        return "USER_APPROVED"
    if mode == "manual" or (mode == "hybrid" and manual_stage):
        return "WAITING_APPROVAL"
    if already_waiting and not current_gate_auto_consent:
        return "WAITING_APPROVAL"
    return "AUTO_APPROVED" if soft_ok else "WAITING_APPROVAL"

def nonnegative(value):
    if type(value) is int and value >= 0:
        return value
    if value is None:
        return None
    raise ValueError("INVALID_USAGE")

def sum_known(*values):
    return sum(values) if all(v is not None for v in values) else None

def normalize_openai(usage: dict) -> dict:
    """Explicit Responses usage fixture. Subsets are not added to totals."""
    i = nonnegative(usage.get("input_tokens"))
    o = nonnegative(usage.get("output_tokens"))
    c = nonnegative((usage.get("input_tokens_details") or {}).get("cached_tokens"))
    r = nonnegative((usage.get("output_tokens_details") or {}).get("reasoning_tokens"))
    if i is not None and c is not None and c > i or o is not None and r is not None and r > o:
        raise ValueError("INVALID_USAGE_SUBSET")
    total = sum_known(i, o)
    reported_total = nonnegative(usage.get("total_tokens"))
    if reported_total is not None and total is not None and reported_total != total:
        raise ValueError("INCONSISTENT_TOTAL")
    return dict(inputTotal=i, uncachedInput=i-c if i is not None and c is not None else None,
                cacheRead=c, cacheWrite=None, outputTotal=o, reasoningSubset=r,
                total=total if total is not None else reported_total)

def normalize_anthropic(usage: dict, *, cache_absence_means_zero=False) -> dict:
    """Only interpret absent cache fields as zero if pinned transport semantics prove it."""
    i=nonnegative(usage.get("input_tokens"))
    o=nonnegative(usage.get("output_tokens"))
    default = 0 if cache_absence_means_zero else None
    c=nonnegative(usage.get("cache_read_input_tokens", default))
    w=nonnegative(usage.get("cache_creation_input_tokens", default))
    total_i=sum_known(i,c,w)
    return dict(inputTotal=total_i,uncachedInput=i,cacheRead=c,cacheWrite=w,outputTotal=o,
                reasoningSubset=None,total=sum_known(total_i,o))

def upsert_usage(ledger: dict, request_key: str, snapshot: dict, *, final: bool, seq: int | None = None):
    """Replace cumulative snapshots; conflicting final requires audited reconciliation."""
    if seq is not None and (type(seq) is not int or seq < 0):
        raise ValueError("INVALID_SEQUENCE")
    old=ledger.get(request_key)
    if old:
        if old["final"]:
            if final and old["snapshot"] != snapshot:
                raise ValueError("CONFLICTING_FINAL_USAGE")
            return
        if seq is not None and old.get("seq") is not None:
            if seq < old["seq"]:
                return
            if seq == old["seq"]:
                if old["snapshot"] != snapshot or old["final"] != final:
                    raise ValueError("CONFLICTING_SEQUENCE")
                return
    ledger[request_key]={"snapshot":dict(snapshot),"final":final,"seq":seq}

def can_reserve(cap: Optional[int], settled: int, reserved: int, next_upper: Optional[int],
                *, user_allows_unknown: bool, nonprice_caps_confirmed: bool) -> bool:
    if any(type(v) is not int or v < 0 for v in (settled,reserved)):
        return False
    if any(type(v) is not int or v < 0 for v in (cap,next_upper) if v is not None):
        return False
    if cap is None:
        return user_allows_unknown and nonprice_caps_confirmed
    return next_upper is not None and settled+reserved+next_upper <= cap

def affected_descendants(changed: set[str], edges: list[tuple[str,str]]) -> set[str]:
    graph: dict[str,list[str]]={}
    for src,dst in edges:
        graph.setdefault(src,[]).append(dst)
    out=set(changed)
    work=deque(changed)
    while work:
        for dst in graph.get(work.popleft(),[]):
            if dst not in out:
                out.add(dst);work.append(dst)
    return out

def valid_progress(done: int, total: int) -> bool:
    return type(done) is int and type(total) is int and 0 <= done <= total and total>0

def choose_candidate(candidates: list[dict]):
    """Eligibility before soft score; unknown evidence excluded. Stable tie ordering."""
    def number(v, lo, hi):
        return type(v) in {int,float} and isfinite(v) and lo <= v <= hi
    eligible=[c for c in candidates if c.get("hardChecks")=="pass"
              and number(c.get("score"),0,100) and c.get("evidence")
              and number(c.get("confidence"),0.75,1)
              and (c.get("costMicroUSD") is None or type(c["costMicroUSD"]) is int and c["costMicroUSD"]>=0)
              and isinstance(c.get("id"),str) and c["id"]]
    if not eligible:
        return None
    return sorted(eligible,key=lambda c:(-c["score"],-c["confidence"],c.get("costMicroUSD") if c.get("costMicroUSD") is not None else float("inf"),c["id"]))[0]

def validate_visual_semantics(scene, approved_assets, approved_fonts):
    """Illustrative after JSON Schema pass; manifest identity/hash verified separately."""
    errors=[]; ids=set(); zs=set()
    for layer in scene["layers"]:
        name=layer["id"]; z=layer["z"]; start=layer["startFrame"]; end=layer["endFrame"]
        if name in ids or z in zs: errors.append("DUPLICATE_LAYER")
        ids.add(name); zs.add(z)
        if not 0<=start<end<=scene["durationFrames"]: errors.append("LAYER_RANGE")
        if layer["kind"]=="image" and layer["assetId"] not in approved_assets: errors.append("ASSET_NOT_APPROVED")
        if layer["kind"]=="text" and layer["fontAssetId"] not in approved_fonts: errors.append("FONT_NOT_APPROVED")
        props=set()
        for t in layer["tracks"]:
            prop=t["property"]
            if prop in props: errors.append("DUPLICATE_TRACK")
            props.add(prop); last=-1
            for k in t["keys"]:
                frame=k["frame"]; value=k["value"]
                if not start<=frame<end or frame<=last: errors.append("KEY_RANGE_OR_ORDER")
                if not isfinite(value) or (prop=="opacity" and not 0<=value<=1) or (prop in {"scaleX","scaleY"} and not 0<value<=100) or (prop=="rotation" and abs(value)>3600):
                    errors.append("KEY_VALUE")
                last=frame
    return errors

def validate_timeline_video(payload, approved_source_frames):
    """Baseline contiguous video track only; audio/captions and CAS verified separately."""
    errors=[]; cursor=0; ids=set()
    for clip in payload["video"]:
        if clip["id"] in ids: errors.append("DUPLICATE_CLIP")
        ids.add(clip["id"])
        if clip["startFrame"]!=cursor: errors.append("GAP_OR_OVERLAP")
        cursor=clip["startFrame"]+clip["durationFrames"]
        key=(clip["asset"]["id"],clip["asset"]["sha256"])
        available=approved_source_frames.get(key)
        if available is None or clip["sourceInFrame"]+clip["durationFrames"]>available:
            errors.append("INVALID_SOURCE_RANGE_OR_HASH")
    if cursor!=payload["totalFrames"]: errors.append("TOTAL_FRAME_MISMATCH")
    return errors
