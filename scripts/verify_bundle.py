"""Development-only offline validation; pip dependencies provision only with approval."""
from pathlib import Path
import csv, json, re
import jsonschema, yaml
root=Path(__file__).resolve().parents[1]
schema_files=sorted((root/"contracts").glob("*.schema.json"))
schemas={}
for p in schema_files:
    s=json.loads(p.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(s); schemas[p.name.split(".")[0]]=s
fixture_map={"assignments.draft":"assignments","event.fixture":"events","project.draft":"project","scene.fixture":"scene","repo-audit.draft":"repo-audit","task-plan.fixture":"task-plan","timeline.fixture":"artifact","visual-scene.fixture":"visual-scene"}
fixture_map["stage-bundle.fixture"]="stage-bundle"
fixture_map["stage-bundle-facebook.fixture"]="stage-bundle"
fixture_map["project-facebook.draft"]="project"
fixture_map["context.fixture"]="context"
for p in (root/"examples").glob("facebook-*.fixture.json"): fixture_map[p.stem]="facebook"
for p in (root/"examples").glob("editorial-*.fixture.json"): fixture_map[p.stem]="editorial"
for name, schema in fixture_map.items():
    data=json.loads((root/"examples"/(name+".json")).read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator(schemas[schema],format_checker=jsonschema.FormatChecker()).validate(data)
print(f"PASS {len(schemas)} schemas, {len(fixture_map)} fixtures")
def rows(p):
    return list(csv.DictReader(p.open(encoding="utf-8"),delimiter="\t"))
roles=rows(root/"docs/roles.tsv")
role_ids={r["role"] for r in roles}
original=set(re.findall(r"^\| ([a-z][a-z-]+) \|", (root/"docs/PRODUCTION.md").read_text(encoding="utf-8"), re.M))
assert len(roles)==len(role_ids)==37 and role_ids<=original
kinds=set(schemas["artifact"]["properties"]["kind"]["enum"])|set(schemas["editorial"]["properties"]["kind"]["enum"])|set(schemas["facebook"]["properties"]["kind"]["enum"])|{"task-plan","visual-scene"}
for row in roles: assert set(row["output_kind"].split("/"))<=kinds, row
assert len(schemas["artifact"]["properties"]["stageId"]["enum"])==13
print("PASS 37 roles, 13 stages")
def header(p):
    s=p.read_text(encoding="utf-8")
    assert s.startswith("---\n")
    return yaml.safe_load(s.split("---\n",2)[1])
agents={header(p)["name"]:header(p) for p in (root/".claude/agents").glob("*.md")}
skills=[header(p) for p in (root/".claude/skills").glob("*/SKILL.md")]
assert len(agents)==11 and len(skills)==9
for agent in agents.values():
    assert "model" not in agent and "maxTurns" in agent and "tools" in agent and "skills" not in agent
for skill in skills:
    assert skill["disable-model-invocation"] is True
    if skill.get("context")=="fork": assert skill["agent"] in agents
print("PASS 11 agent + 9 manual skill frontmatter (static only)")
tasks=rows(root/"docs/TASK_MAP.tsv")
assert len(tasks)==len({r["task"] for r in tasks})
for row in tasks:
    assert row["owner"] in agents, row
    from context_compiler import compile_context
    compiled, receipt=compile_context(row["task"],root)
    assert receipt["owner"]==row["owner"], row
assert all((root/"docs/repos"/f"R{i:02}.md").is_file() for i in range(1,22))
print(f"PASS {len(tasks)} task routes and 21 repository cards")
for row in tasks:
    for item in row["contracts_or_evidence"].split(";"):
        if not re.fullmatch(r"[\w./-]+\.(md|json|ts|sql|tsv)",item):continue
        assert any((base/item).is_file() for base in (root,root/"contracts",root/"docs")), (row["task"],item)
print("PASS named task contract/evidence paths")

packs=set(schemas["editorial"]["allOf"][0]["then"]["properties"]["payload"]["properties"]["primaryPack"]["properties"]["id"]["enum"])
assert len(packs)==12 and all((root/"docs/packs"/(x+".md")).is_file() for x in packs if x!="facebook")
assert (root/"docs/FACEBOOK_QA.md").is_file()
print("PASS 11 domain/format cards + Facebook platform pack")
assert set(x["kind"] for x in [json.loads(p.read_text()) for p in (root/"examples").glob("editorial-*.fixture.json")])==set(schemas["editorial"]["properties"]["kind"]["enum"])
assert set(x["kind"] for x in [json.loads(p.read_text()) for p in (root/"examples").glob("facebook-*.fixture.json")])==set(schemas["facebook"]["properties"]["kind"]["enum"])
print("PASS all 6 Facebook record kinds have fixture")
# Markdown relative links (external URLs intentionally not requested).
missing=[]
for p in root.rglob("*.md"):
    for link in re.findall(r"\]\(([^)]+)\)",p.read_text(encoding="utf-8")):
        if link.startswith(("https:","http:","#","mailto:")):continue
        target=link.split("#")[0]
        if target and not (p.parent/target).exists():missing.append((p,link))
assert not missing, missing
print("PASS relative Markdown links")

# Full-schema validation remains authoritative. Projections checked for selected fixture shapes
# and shared constraints; they MUST NOT be used as production validators.
from context_compiler import schema_view
fixture_objects=[(schema,json.loads((root/"examples"/(name+".json")).read_text())) for name,schema in fixture_map.items()]
for row in tasks:
    for sel in filter(None,row["schema_slices"].split(";")):
        name,_,values=sel.partition("=")
        if values=="*":continue
        keys=values.split(",")
        full=schemas[name]; view,mode=schema_view(full,keys)
        assert mode in ("reading-only","full-fallback")
        validator=jsonschema.Draft202012Validator(view,format_checker=jsonschema.FormatChecker())
        jsonschema.Draft202012Validator.check_schema(view)
        d="kind" if "kind" in full.get("properties",{}) else "type"
        for s,f in fixture_objects:
            if s==name and f.get(d) in keys:validator.validate(f)
assert set(schemas["facebook"]["properties"]["kind"]["enum"])=={"channel-profile","series-plan","policy-snapshot","media-origin","publication-kit","readiness-report"}
assert "feedback" not in schemas["editorial"]["properties"]["kind"]["enum"]
assert schemas["facebook"]["properties"]["schemaVersion"]["const"]==2
assert schemas["editorial"]["properties"]["schemaVersion"]["const"]==2
for name in ("facebook","editorial"):
    for forbidden in ("postId","postRef","ownAccountRef","retentionBins","metric-snapshot","experiment-plan","feedbackEnabled","feedbackIds"):
        assert f'"{forbidden}"' not in json.dumps(schemas[name]), (name,forbidden)
assert len(tasks)==59
assert not any(r["task"] in {"E08","E09","E10"} for r in tasks)
assert not any((root/"docs"/f"{f}.md").exists() for f in ("FACEBOOK","FACEBOOK_CONTRACTS","FACEBOOK_UX"))
# Explicitly reject out-of-scope legacy/post fields at full schema.
import copy
for name,field,value in [("facebook-series-plan.fixture","postRef","x"),("facebook-channel-profile.fixture","ownAccountRef","x")]:
    obj=json.loads((root/"examples"/(name+".json")).read_text())
    payload=obj["payload"]["episodes"][0] if field=="postRef" else obj["payload"]
    payload[field]=value
    assert not jsonschema.Draft202012Validator(schemas["facebook"]).is_valid(obj)
for name in ("facebook","editorial"):
    obj=next(copy.deepcopy(f) for s,f in fixture_objects if s==name)
    obj["schemaVersion"]=1
    assert not jsonschema.Draft202012Validator(schemas[name]).is_valid(obj)
print("PASS reading-view fixture compatibility, canonical v2 and prepublication scope")
