"""Offline reproducible document-byte measurements, not token consumption."""
from pathlib import Path
import json
from context_compiler import ROOT,load_rows,compile_context
def run():
    rows=[]
    for t in load_rows(ROOT):
        text,r=compile_context(t,ROOT)
        rows.append(dict(task=t,rawDocs=r["rawDocBytes"],selectedDocs=r["selectedDocBytes"],rawSchemas=r["rawSchemaBytes"],selectedSchemas=r["selectedSchemaBytes"],compiledBytes=len(text.encode())))
    sums={k:sum(r[k] for r in rows) for k in ("rawDocs","selectedDocs","rawSchemas","selectedSchemas","compiledBytes")}
    raw=sums["rawDocs"]+sums["rawSchemas"];selected=sums["selectedDocs"]+sums["selectedSchemas"]
    return dict(scope="synthetic offline task routing, repeated per task; full selected doc/schema bytes vs trimmed/compact; excludes tools, pointers opened later, system and real CLI overhead",actualTokens=None,sums=sums,readingBytesReductionPct=round((1-selected/raw)*100,2),compilerOutputVsFullSourceReductionPct=round((1-sums["compiledBytes"]/raw)*100,2),tasks=rows)
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
