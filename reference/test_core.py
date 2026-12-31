import unittest
import sqlite3
import json
from pathlib import Path
from core import *
BASE=Path(__file__).resolve().parent.parent

class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.a=Model("anthropic","anthropic-messages","fixture-account-a","fixture-model-a",frozenset({"text"}))
        self.b=Model("openai","codex-sdk","fixture-account-b","fixture-model-b",frozenset({"code","text"}))
        self.reg={self.a.key:self.a,self.b.key:self.b}
    def test_blank_mandatory_models(self):
        self.assertEqual(preflight({"director":{"text"},"judge":{"text"}},{},self.reg,True),
                         ["director:MODEL_REQUIRED","judge:MODEL_REQUIRED"])
    def test_different_agents_explicit(self):
        self.assertEqual(preflight({"director":{"text"},"animator":{"code"}},
            {"director":Assignment("director",(self.a.key,)),"animator":Assignment("animator",(self.b.key,))},self.reg,True),[])
    def test_wrong_capability(self):
        self.assertIn("animator:MODEL_UNAVAILABLE_OR_INCOMPATIBLE",preflight({"animator":{"code"}},
            {"animator":Assignment("animator",(self.a.key,))},self.reg,True))
    def test_no_hidden_fallback(self):
        ass=Assignment("director",(self.a.key,))
        self.assertEqual(resolve_model(ass,self.a.key),self.a.key)
        with self.assertRaises(ValueError): resolve_model(ass,self.b.key)
    def test_explicit_fallback(self):
        ass=Assignment("director",(self.a.key,),(self.b.key,))
        with self.assertRaises(ValueError): resolve_model(ass,self.b.key)
        self.assertEqual(resolve_model(ass,self.b.key,allow_fallback=True),self.b.key)
    def test_dynamic_role_blocks(self):
        self.assertIn("repair:MODEL_REQUIRED",preflight({"director":{"text"},"repair":{"code"}},
            {"director":Assignment("director",(self.a.key,))},self.reg,True))
    def test_unconfirmed_even_if_configured(self):
        self.assertEqual(preflight({"director":{"text"}},{"director":Assignment("director",(self.a.key,))},self.reg,False),["CONFIG_NOT_CONFIRMED"])
    def test_invalid_tournament(self):
        self.assertIn("director:INVALID_SELECTION_MODE",preflight({"director":{"text"}},
            {"director":Assignment("director",(self.a.key,),mode="tournament",max_candidates=2)},self.reg,True))
    def test_gate_paths(self):
        kw=dict(mode="manual",manual_stage=True,policy_confirmed=True,hard_checks="pass",soft_ok=True,
                gate_state="waiting",expected_hash="h",current_hash="h",expected_revision="v",
                current_revision="v",expected_policy="p",current_policy="p",user_approval=False)
        self.assertEqual(gate_decision(**kw),"WAITING_APPROVAL")
        self.assertEqual(gate_decision(**(kw|{"user_approval":True})),"USER_APPROVED")
        self.assertEqual(gate_decision(**(kw|{"current_hash":"changed","user_approval":True})),"STALE")
        self.assertEqual(gate_decision(**(kw|{"hard_checks":"fail","user_approval":True})),"BLOCKED")
        self.assertEqual(gate_decision(**(kw|{"mode":"autopilot"})),"AUTO_APPROVED")
        self.assertEqual(gate_decision(**(kw|{"mode":"autopilot","hard_checks":"unknown"})),"BLOCKED")
        self.assertEqual(gate_decision(**(kw|{"mode":"autopilot","already_waiting":True})),"WAITING_APPROVAL")
        self.assertEqual(gate_decision(**(kw|{"mode":"hybrid","manual_stage":True})),"WAITING_APPROVAL")
    def test_openai_subsets(self):
        u=normalize_openai({"input_tokens":4500,"output_tokens":400,"total_tokens":4900,
              "input_tokens_details":{"cached_tokens":3000},"output_tokens_details":{"reasoning_tokens":100}})
        self.assertEqual(u["total"],4900);self.assertEqual(u["uncachedInput"],1500)
    def test_invalid_overlap(self):
        with self.assertRaises(ValueError):
            normalize_openai({"input_tokens":10,"input_tokens_details":{"cached_tokens":20}})
    def test_anthropic_add_cache(self):
        u=normalize_anthropic({"input_tokens":1000,"cache_read_input_tokens":3000,
                                "cache_creation_input_tokens":500,"output_tokens":400})
        self.assertEqual(u["inputTotal"],4500);self.assertEqual(u["total"],4900)
    def test_missing_fields(self):
        self.assertIsNone(normalize_anthropic({"input_tokens":4,"output_tokens":5})["total"])
        self.assertIsNone(normalize_openai({"input_tokens":4})["total"])
    def test_usage_dedupe(self):
        led={}
        upsert_usage(led,"r",{"total":10},final=False)
        upsert_usage(led,"r",{"total":20},final=True)
        upsert_usage(led,"r",{"total":10},final=False)
        self.assertEqual(sum(x["snapshot"]["total"] for x in led.values()),20)
    def test_cap(self):
        self.assertFalse(can_reserve(100,40,50,20,user_allows_unknown=False,nonprice_caps_confirmed=True))
        self.assertTrue(can_reserve(100,40,50,10,user_allows_unknown=False,nonprice_caps_confirmed=True))
        self.assertFalse(can_reserve(100,0,0,None,user_allows_unknown=True,nonprice_caps_confirmed=True))
        self.assertTrue(can_reserve(None,0,0,None,user_allows_unknown=True,nonprice_caps_confirmed=True))
    def test_invalidation(self):
        self.assertEqual(affected_descendants({"s2"},[("s1","final"),("s2","vo2"),("s2","r2"),("r2","final"),("vo2","final")]),{"s2","vo2","r2","final"})
    def test_progress(self):
        self.assertTrue(valid_progress(6,12));self.assertFalse(valid_progress(13,12));self.assertFalse(valid_progress(0,0))
    def test_candidate_eligibility(self):
        self.assertEqual(choose_candidate([{"id":"a","hardChecks":"fail","score":100,"confidence":1,"evidence":["x"]},
            {"id":"b","hardChecks":"pass","score":85,"confidence":0.9,"evidence":["y"]}])["id"],"b")
    def test_sql_registry_constraints(self):
        db=sqlite3.connect(":memory:")
        db.executescript((BASE/"contracts/storage.sql").read_text(encoding="utf-8"))
        with self.assertRaises(sqlite3.IntegrityError):
            db.execute("INSERT INTO engine_registry(id,version,upstream_commit,license_status,proved_cpu,enabled,evidence_json) VALUES ('x','v',NULL,'pending',0,1,'{}')")
        db.close()

    def test_budget_bad_values(self):
        for cap, settled, reserved, upper in [(100,-1,0,20),(100,0,0,-1),(100,0,True,1),(-1,0,0,0)]:
            self.assertFalse(can_reserve(cap,settled,reserved,upper,user_allows_unknown=True,nonprice_caps_confirmed=True))
    def test_usage_sequence_and_conflict(self):
        led={}
        upsert_usage(led,"x",{"total":10},final=False,seq=2)
        upsert_usage(led,"x",{"total":1},final=False,seq=1)
        self.assertEqual(led["x"]["snapshot"]["total"],10)
        upsert_usage(led,"x",{"total":20},final=True,seq=3)
        with self.assertRaises(ValueError): upsert_usage(led,"x",{"total":21},final=True,seq=4)
        self.assertEqual(led["x"]["snapshot"]["total"],20)
    def test_candidate_invalid_values(self):
        for k,v in [("score",True),("score",float("nan")),("confidence",2),("costMicroUSD",-5)]:
            c={"id":"a","hardChecks":"pass","score":90,"confidence":0.9,"evidence":["x"]}
            c[k]=v
            self.assertIsNone(choose_candidate([c]))
    def test_registry_strict(self):
        db=sqlite3.connect(":memory:")
        db.executescript((BASE/"contracts/storage.sql").read_text())
        sql="INSERT INTO engine_registry VALUES (?,?,?,?,?,?,?,?,?,?)"
        for sha,gpu,win,secure in [("",0,1,1),("f"*40,None,1,1),("f"*40,1,1,1),("f"*40,0,0,1),("f"*40,0,1,0),("z"*40,0,1,1)]:
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute(sql,("x","fixture",sha,"approved",1,1,"{}",gpu,win,secure))
        db.execute(sql,("fixture-only","v","a"*40,"approved",1,1,"{}",0,1,1))
        db.close()
    def test_visual_key_semantics(self):
        scene=json.loads((BASE/"examples/visual-scene.fixture.json").read_text())
        self.assertEqual(validate_visual_semantics(scene,set(),set()),[])
        scene["layers"][0]["tracks"][0]["keys"][1]["frame"]=90
        self.assertIn("KEY_RANGE_OR_ORDER",validate_visual_semantics(scene,set(),set()))
    def test_timeline_contiguity(self):
        payload=json.loads((BASE/"examples/timeline.fixture.json").read_text())["payload"]
        frames={("s1","a"*64):90,("s2","b"*64):90}
        self.assertEqual(validate_timeline_video(payload,frames),[])
        payload["video"][1]["startFrame"]=89
        self.assertIn("GAP_OR_OVERLAP",validate_timeline_video(payload,frames))
        self.assertIn("INVALID_SOURCE_RANGE_OR_HASH",validate_timeline_video(payload,{}))

if __name__=="__main__":
    unittest.main()
