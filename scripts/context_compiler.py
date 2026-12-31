"""Offline developer context compiler. Projections are reading aids, never validators."""
from __future__ import annotations
import argparse,csv,hashlib,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def digest(data:bytes)->str:return hashlib.sha256(data).hexdigest()
def compact(value)->str:return json.dumps(value,ensure_ascii=False,separators=(",",":"),allow_nan=False)
def safe_file(root:Path,name:str)->Path:
    p=Path(name)
    if not name or p.is_absolute() or ".." in p.parts or "\\" in name or ":" in name: raise ValueError("unsafe path")
    q=root/p
    if any((root.joinpath(*p.parts[:i])).is_symlink() for i in range(1,len(p.parts)+1)):raise ValueError("symlink")
    if not q.is_file() or not q.resolve().is_relative_to(root.resolve()):raise ValueError(f"missing input: {name}")
    return q
def resolve_doc(root,token):
    name,_,heading=token.partition("#")
    path=name if name.startswith("docs/") else "docs/"+name+("" if name.endswith(".md") else ".md")
    return safe_file(root,path),heading
def md_span(text,heading):
    if not heading:return 0,len(text)
    # Fenced examples may contain Markdown-looking headings. Only actual headings count.
    matches=[];pos=0;fence=None
    for line in text.splitlines(keepends=True):
        m=re.match(r"^\s{0,3}(`{3,}|~{3,})",line)
        if m:
            mark=m[1]
            if fence is None:fence=mark
            elif mark[0]==fence[0] and len(mark)>=len(fence):fence=None
        elif fence is None:
            h=re.match(r"^(#{1,6})\s+(.+?)\s*$",line)
            if h:matches.append((pos,len(h[1]),h[2]))
        pos+=len(line)
    exact=[i for i,x in enumerate(matches) if x[2]==heading]
    candidates=exact or [i for i,x in enumerate(matches) if x[2].startswith(heading)]
    if len(candidates)!=1:raise ValueError(f"missing/ambiguous heading: {heading}")
    i=candidates[0];start,level,_=matches[i]
    end=next((p for p,l,_ in matches[i+1:] if l<=level),len(text))
    return start,end
def _branch(c,discriminator):
    # Only match the exact known discriminant shape. Other conditions are shared and retained.
    t=c.get("if")
    if not isinstance(t,dict) or set(t)!={"properties"}:return None
    p=t["properties"]
    if set(p)!={discriminator} or set(p[discriminator])!={"const"}:return None
    return p[discriminator]["const"]
def schema_view(schema,kinds):
    """Lossless full compact JSON, or selected discriminated branches + all shared conditions.
    Keep root constraints, refs, definitions. Never use the projected schema to validate unknown kinds."""
    if kinds is None:return schema,"full"
    d="kind" if "kind" in schema.get("properties",{}) else "type"
    enum=schema.get("properties",{}).get(d,{}).get("enum",[])
    if not kinds or not set(kinds)<=set(enum):raise ValueError("unknown selector")
    branches=schema.get("allOf",[])
    known={_branch(b,d) for b in branches}
    if not set(kinds)<=known:return schema,"full-fallback"
    # Do not hide unselected branches referenced by other root rules.
    # Current schemas have only inline discriminator branches and no positional refs.
    if re.search(r'"\$(?:ref|dynamicRef|recursiveRef)"\s*:',compact(schema)):return schema,"full-fallback"
    copy=dict(schema);copy["allOf"]=[b for b in branches if _branch(b,d) is None or _branch(b,d) in kinds]
    return copy,"reading-only"
def load_rows(root):
    p=safe_file(root,"docs/TASK_MAP.tsv")
    with p.open(encoding="utf-8",newline="") as f:rows=list(csv.DictReader(f,delimiter="\t"))
    if len({x["task"] for x in rows})!=len(rows):raise ValueError("duplicate task")
    return {x["task"]:x for x in rows}
def resolve_named(root,token):
    if not re.fullmatch(r"[\w./-]+\.(?:md|json|ts|py|sql|tsv)",token):return None
    if any(x in token for x in ("..","\\")):raise ValueError("unsafe named input")
    for prefix in ("","contracts/","docs/"):
        name=prefix+token
        if (root/name).is_file():return safe_file(root,name)
    raise ValueError("missing named input: "+token)
def compile_context(task,root=ROOT,full_schema=False,max_bytes=None):
    root=root.resolve();rows=load_rows(root)
    if task not in rows:raise ValueError("unknown task")
    r=rows[task];selectors={}
    for entry in filter(None,r["schema_slices"].split(";")):
        k,eq,v=entry.partition("=")
        if not eq or not v or k in selectors:raise ValueError("bad selector")
        selectors[k]=None if v=="*" else v.split(",")
    # Keep one copy per overlapping heading range.
    docs={};manifest=[];chunks=[f'# Task {task}\nMilestone: {r["milestone"]}\nOwner: {r["owner"]}\nAcceptance: {r["acceptance"]}\nUse CLAUDE.md + STATE.md; no permission granted by this receipt.\n']
    for token in filter(None,r["read_sections"].split(";")):
        p,h=resolve_doc(root,token);s=p.read_text(encoding="utf-8")
        docs.setdefault(p,[]).append(md_span(s,h))
    raw_docs=0;selected_docs=0;raw_schema=0;selected_schema=0
    def add(p,mode,content,**extra):
        chunks.append(f'\n--- {p.relative_to(root).as_posix()} ({mode}) ---\n{content}\n')
        manifest.append(dict(path=p.relative_to(root).as_posix(),mode=mode,sourceSha256=digest(p.read_bytes()),includedBytes=len(content.encode()),**extra))
    for p,spans in docs.items():
        s=p.read_text(encoding="utf-8");merged=[]
        for a,b in sorted(spans):
            if merged and a<=merged[-1][1]:merged[-1]=(merged[-1][0],max(b,merged[-1][1]))
            else:merged.append((a,b))
        excerpt="\n".join(s[a:b] for a,b in merged)
        raw_docs+=len(p.read_bytes());selected_docs+=len(excerpt.encode())
        add(p,"headings",excerpt,ranges=[{"startLine":s.count("\n",0,a)+1,"endLine":s.count("\n",0,b)+(0 if s[b-1:b]=="\n" else 1)} for a,b in merged])
    pointers=[];seen=set();used=set()
    for token in filter(None,r["contracts_or_evidence"].split(";")):
        p=resolve_named(root,token)
        if p is None:
            # Dynamic inputs are descriptions only; never recursively scan.
            pointers.append({"note":token});continue
        if p in seen:continue
        seen.add(p)
        if p.name.endswith(".schema.json"):
            name=p.name.split(".")[0];used.add(name);j=json.loads(p.read_text(encoding="utf-8"))
            selection=selectors.get(name)
            # Validate selector even on full mode.
            view,mode=schema_view(j,selection)
            if full_schema:view,mode=j,"full"
            c=compact(view);raw_schema+=len(p.read_bytes());selected_schema+=len(c.encode())
            add(p,mode,c,selector=selection if mode=="reading-only" else None)
        else:pointers.append(dict(path=p.relative_to(root).as_posix(),sha256=digest(p.read_bytes())))
    if not set(selectors)<=used:raise ValueError("selector names absent from route")
    chunks.append("\nNamed inputs (open exact necessary paths/lines; not embedded):\n"+compact(pointers)+"\n")
    chunks.append("READING VIEWS ONLY. Full canonical JSON schemas/semantic checks validate all outputs; --full-schema for changes to schema/validator/cross-kind behavior.\n")
    body="".join(chunks)
    receipt=dict(version=1,task=task,owner=r["owner"],milestone=r["milestone"],taskMapSha256=digest(safe_file(root,"docs/TASK_MAP.tsv").read_bytes()),fullSchemaRequested=full_schema,bodySha256=digest(body.encode()),bodyBytes=len(body.encode()),rawDocBytes=raw_docs,selectedDocBytes=selected_docs,rawSchemaBytes=raw_schema,selectedSchemaBytes=selected_schema,inputs=manifest,pointers=pointers)
    result=body+"\nRECEIPT\n"+compact(receipt)+"\n"
    if max_bytes is not None and (max_bytes<1 or len(result.encode())>max_bytes):raise ValueError(f"context budget exceeded: {len(result.encode())} > {max_bytes}; split task or request approved larger budget")
    return result,receipt
def main():
    a=argparse.ArgumentParser();a.add_argument("task");a.add_argument("--stats",action="store_true");a.add_argument("--full-schema",action="store_true");a.add_argument("--max-bytes",type=int)
    args=a.parse_args()
    try:
        text,receipt=compile_context(args.task.upper(),full_schema=args.full_schema,max_bytes=args.max_bytes)
        sys.stdout.write(json.dumps(receipt,indent=2,ensure_ascii=False)+"\n" if args.stats else text)
    except (ValueError,KeyError,TypeError,OSError) as e:print(f"BLOCKED: {e}",file=sys.stderr);return 2
    return 0
if __name__=="__main__":raise SystemExit(main())
