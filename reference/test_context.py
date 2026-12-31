import json,sys,tempfile,unittest
from pathlib import Path
from copy import deepcopy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from context_compiler import compile_context, schema_view, load_rows, md_span, safe_file, compact
from context_core import context_errors
class CompilerTests(unittest.TestCase):
    def test_all_routes(self):
        for task,row in load_rows(ROOT).items():
            with self.subTest(task=task):
                out,r=compile_context(task,ROOT)
                self.assertEqual(r["owner"],row["owner"])
                self.assertIn(r["bodySha256"],out)
                self.assertTrue(r["inputs"])
    def test_determinism(self):
        self.assertEqual(compile_context("E05",ROOT),compile_context("E05",ROOT))
    def test_cap_fail_closed(self):
        with self.assertRaisesRegex(ValueError,"budget exceeded"):compile_context("E05",ROOT,max_bytes=1)
    def test_unknown_task(self):
        with self.assertRaises(ValueError):compile_context("../README",ROOT)
    def test_path_escape(self):
        with self.assertRaises(ValueError):safe_file(ROOT,"../README.md")
        with self.assertRaises(ValueError):safe_file(ROOT,"C:\\passwords")
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            try:(p/"link").symlink_to(ROOT/"README.md")
            except OSError:self.skipTest("symlink not allowed on host")
            with self.assertRaises(ValueError):safe_file(p,"link")
    def test_markdown_fence(self):
        s="## Example\n~~~\n## Fake\n~~~\n### Nested\nX\n## Later\nY"
        a,b=md_span(s,"Example");self.assertIn("Nested",s[a:b]);self.assertNotIn("Later",s[a:b])
        with self.assertRaises(ValueError):md_span(s,"Fake")
    def test_ambiguous_heading(self):
        with self.assertRaises(ValueError):md_span("## A1\nx\n## A2\ny","A")
    def test_full_schema_and_slices(self):
        _,r=compile_context("E05",ROOT);_,f=compile_context("E05",ROOT,full_schema=True)
        self.assertLess(r["selectedSchemaBytes"],f["selectedSchemaBytes"])
        self.assertTrue(all(x["mode"]!="reading-only" for x in f["inputs"]))
    def test_shared_constraints_preserved(self):
        j=json.loads((ROOT/"contracts/facebook.schema.json").read_text())
        v,mode=schema_view(j,["channel-profile"]);self.assertEqual(mode,"reading-only")
        self.assertEqual(v["properties"],j["properties"])
        for a in j["allOf"]:
            if "const" not in a["if"]["properties"].get("kind",{}):self.assertIn(a,v["allOf"])
        self.assertNotEqual(len(v["allOf"]),len(j["allOf"]))
        self.assertEqual(schema_view(j,None),(j,"full"))
        with self.assertRaises(ValueError):schema_view(j,["nonexistent"])
    def test_ref_fallback(self):
        j=json.loads((ROOT/"contracts/facebook.schema.json").read_text());j["$ref"]="#/allOf/0"
        self.assertEqual(schema_view(j,["channel-profile"]),(j,"full-fallback"))
class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.r=json.loads((ROOT/"examples/context.fixture.json").read_text())
        self.k={("a"*64,"locked words")};self.scope={"projectId":"fixture","projectRevision":"r1","assignmentRevision":"a1","taskId":"task","attemptId":"attempt"};self.m=deepcopy(self.r["model"]);self.scope.update({k:deepcopy(self.r[k]) for k in ("policyHash","promptHash","schemaHash","inputHash","packHashes","selectorVersion")})
    def errors(self):return context_errors(self.r,self.k,self.k,self.scope,self.m)
    def test_valid(self):self.assertEqual(self.errors(),[])
    def test_mandatory_omitted(self):
        self.r["included"]=[];self.assertIn("MANDATORY_MISSING",self.errors())
    def test_scope_and_model(self):
        self.r["projectRevision"]="r2";self.assertIn("STALE_CONTEXT",self.errors())
        self.r["projectRevision"]="r1";self.r["model"]["modelId"]="another";self.assertIn("STALE_CONTEXT",self.errors())
    def test_stale_serialized_input(self):
        self.r["inputHash"]="b"*64;self.assertIn("STALE_CONTEXT",self.errors())
        self.r["inputHash"]="a"*64;self.r["packHashes"]=[];self.assertIn("STALE_CONTEXT",self.errors())
    def test_unknown_and_over_budget(self):
        self.r["inputUpper"]=None;self.assertIn("UNKNOWN_UPPER",self.errors())
        self.r["inputUpper"]=8192;self.assertIn("CONTEXT_LIMIT",self.errors())
    def test_duplicate_and_cross_scope(self):
        self.r["included"]*=2;self.assertIn("DUPLICATE_CONTEXT",self.errors())
        self.r["included"][0]=dict(artifactHash="b"*64,locator="another",mandatory=False);self.assertIn("UNAUTHORIZED_CONTEXT",self.errors())
