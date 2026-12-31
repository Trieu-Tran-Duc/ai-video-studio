"""Illustrative host validation; actual provider counts, CAS scope and budget transaction external."""
def context_errors(r,required_refs,allowed_refs,expected_scope,expected_model):
    e=[]
    if any(r.get(k)!=v for k,v in expected_scope.items()) or r["model"]!=expected_model:e.append("STALE_CONTEXT")
    key=lambda x:(x["artifactHash"],x["locator"])
    inc=[key(x) for x in r["included"]];om=[key(x) for x in r["omitted"]]
    if len(inc)!=len(set(inc)) or len(om)!=len(set(om)) or set(inc)&set(om):e.append("DUPLICATE_CONTEXT")
    if not set(required_refs)<={key(x) for x in r["included"] if x["mandatory"]}:e.append("MANDATORY_MISSING")
    if not (set(inc)|set(om))<=set(allowed_refs):e.append("UNAUTHORIZED_CONTEXT")
    n=r["inputUpper"];nums=[r["contextWindow"],r["reservedOutput"],r["reservedOverhead"]]
    if n is None or r["countSource"]=="unavailable":e.append("UNKNOWN_UPPER")
    elif any(type(x)!=int or x<0 for x in [n]+nums) or r["contextWindow"]<=0 or n+r["reservedOutput"]+r["reservedOverhead"]>r["contextWindow"]:e.append("CONTEXT_LIMIT")
    if r["decision"]=="ready" and e:e.append("INVALID_READY")
    return e
