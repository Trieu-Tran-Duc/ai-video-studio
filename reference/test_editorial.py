import json, unittest, sqlite3
from pathlib import Path
from editorial_core import *
from core import gate_decision
BASE=Path(__file__).resolve().parents[1]
def payload(name):return json.loads((BASE/"examples"/f"editorial-{name}.fixture.json").read_text())["payload"]
class EditorialTests(unittest.TestCase):
    def test_evidence_refs(self):
        p=payload("evidence");self.assertEqual(evidence_errors(p),[])
        p["claims"][0]["evidenceIds"]=["missing"];self.assertIn("DANGLING_SPAN",evidence_errors(p))
    def test_stale_or_unapproved(self):
        p=payload("evidence");p["sources"][0]["freshness"]="stale";self.assertIn("BAD_EVIDENCE",evidence_errors(p))
        p["claims"][0]["status"]="contested";self.assertIn("UNRESOLVED_FACT",evidence_errors(p))
    def test_public_aggregate_trend(self):
        p=payload("trend-snapshot")
        p.update(coverage="available",sampleSize=100,sourceRefs=[{"id":"src","sha256":"a"*64,"sourceType":"official-public-report"}],observations=[{"id":"a","theme":"math","format":"visual","frequency":20,"denominator":100,"evidenceIds":["src"]}])
        self.assertEqual(trend_errors(p),[])
        p["sourceScope"]="individual-account"
        self.assertIn("NON_AGGREGATE_TREND",trend_errors(p))
        p["sourceScope"]="public-aggregate";p["sourceRefs"][0]["sourceType"]="account-analytics"
        self.assertIn("UNAPPROVED_TREND_SOURCE",trend_errors(p))
        p["observations"][0]["denominator"]=10
        self.assertIn("BAD_FREQUENCY",trend_errors(p))
        p["observations"][0]["evidenceIds"]=["not-present"]
        self.assertIn("MISSING_OBSERVATION_EVIDENCE",trend_errors(p))
    def test_empty_trend(self):
        p=payload("trend-snapshot");self.assertEqual(trend_errors(p),[])
        p["sampleSize"]=100;self.assertIn("FABRICATED_TREND",trend_errors(p))
    def test_no_similarity_without_corpus(self):
        p=payload("concepts");self.assertEqual(concept_errors(p),[])
        p["variants"][0]["similarity"]=0;self.assertIn("UNMEASURED_SIMILARITY",concept_errors(p))
    def test_unicode_similarity(self):
        self.assertEqual(lexical_similarity("  Hình  học ","Hi\u0300nh học"),1)
        self.assertIsNone(lexical_similarity("","Nội dung"))
    def test_strategy_duplicate(self):
        from copy import deepcopy
        p=payload("concepts");new=deepcopy(p["variants"][0]);new["id"]="v2";p["variants"].append(new)
        self.assertIn("DUPLICATE_VARIANT_OR_STRATEGY",concept_errors(p))
    def test_script_and_payoff(self):
        p=payload("script-map");self.assertEqual(script_errors(p,{"c1"},eligible_candidate_ids={"v1"}),[])
        p["promises"][0]["resolution"]="open";self.assertIn("UNCLOSED_PROMISE",script_errors(p,{"c1"},eligible_candidate_ids={"v1"}))
    def test_script_range_and_provenance(self):
        p=payload("script-map");p["beats"][1]["startFrame"]=44
        p["components"][0]["sourceComponentIds"]=["unauthorized"]
        e=script_errors(p,set(),eligible_candidate_ids=set())
        for issue in ("BEAT_GAP_OR_OVERLAP","UNAPPROVED_CANDIDATE","UNAPPROVED_CLAIM","UNAPPROVED_COMPONENT"):self.assertIn(issue,e)
    def test_fast_cap(self):
        p=payload("content-plan");p["depth"]="fast";self.assertIn("FAST_CANDIDATES",plan_errors(p))
    def test_review_unknown_blocks(self):
        p=payload("editorial-review");self.assertIn("HARD_GATE_UNVERIFIED",review_errors(p))
        p["dimensions"][0]["score"]=100;self.assertIn("UNSUPPORTED_SCORE",review_errors(p))
        p["dimensions"][0]["weight"]=10;self.assertIn("RUBRIC_WEIGHTS",review_errors(p))
    def test_bundle_hash_changes_and_stale(self):
        p=json.loads((BASE/"examples/stage-bundle.fixture.json").read_text());old=bundle_hash(p)
        p["editorialArtifactHashes"].append("d"*64);new=bundle_hash(p);self.assertNotEqual(old,new)
        p["editorialArtifactHashes"].reverse();self.assertEqual(bundle_hash(p),new)
        kw=dict(mode="manual",manual_stage=True,policy_confirmed=True,hard_checks="pass",soft_ok=True,gate_state="waiting",expected_hash=old,current_hash=new,expected_revision="r1",current_revision="r1",expected_policy="p1",current_policy="p1",user_approval=True)
        self.assertEqual(gate_decision(**kw),"STALE")
    def test_editorial_sql_constraints(self):
        db=sqlite3.connect(":memory:");db.executescript((BASE/"contracts/storage.sql").read_text())
        self.assertTrue(db.execute("select name from sqlite_master where name='editorial_index'").fetchone())
        with self.assertRaises(sqlite3.IntegrityError):db.execute("insert into stage_bundle_members values('unknown','unknown','script')")
        db.close()
if __name__=="__main__":unittest.main()
