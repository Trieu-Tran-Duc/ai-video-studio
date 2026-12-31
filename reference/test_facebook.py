import unittest,json,sqlite3
from pathlib import Path
from facebook_core import *
from editorial_core import bundle_hash
from core import gate_decision
BASE=Path(__file__).resolve().parents[1]
def record(n):return json.loads((BASE/"examples"/f"facebook-{n}.fixture.json").read_text())
def payload(n):return record(n)["payload"]
H="a"*64;B="b"*64;C="c"*64;D="d"*64
NOW="2026-12-31T01:00:00Z"
class FacebookTests(unittest.TestCase):
    def test_scope(self):
        r=record("channel-profile");self.assertEqual(scope_errors(r),[])
        r["projectId"]="wrong";self.assertIn("INVALID_PROJECT_SCOPE",scope_errors(r))
        r=record("publication-kit");r["projectId"]=r["projectRevision"]=None;self.assertIn("PROJECT_REQUIRED",scope_errors(r))
    def test_audience_unknown(self):
        p=payload("channel-profile");self.assertEqual(channel_errors(p),[])
        p["audienceSegments"][0]["evidenceStatus"]="public-aggregate";self.assertIn("AUDIENCE_EVIDENCE_MISSING",channel_errors(p))
    def test_cluster_ref(self):
        p=payload("channel-profile");p["topicClusters"][0]["audienceIds"]=["wrong"];self.assertIn("UNKNOWN_AUDIENCE",channel_errors(p))
    def test_series_calendar_manual(self):
        p=payload("series-plan");self.assertEqual(series_errors(p,{"cluster1"}),[])
        p["episodes"][0].update(status="posted-manual",plannedAt=NOW)
        e=series_errors(p,{"cluster1"});self.assertIn("OUT_OF_SCOPE_STATUS",e);self.assertIn("BAD_SCHEDULE",e)
    def test_policy_unverified_stale(self):
        p=payload("policy-snapshot");self.assertIn("POLICY_UNVERIFIED",policy_errors(p,NOW,86400))
        self.assertIn("POLICY_STALE",policy_errors(p,"2027-02-01T00:00:00Z",86400))
    def test_origin_unknown_block(self):
        p=payload("media-origin")
        e=origin_errors(p,B,{C},NOW)
        for key in ("RIGHTS_UNVERIFIED","WATERMARK_REVIEW","DISCLOSURE_UNVERIFIED","VALUE_REVIEW"):self.assertIn(key,e)
    def test_authorized_watermark_not_automatic_failure(self):
        p=payload("media-origin");a=p["assets"][0];a.update(rightsState="approved",rightsEvidenceHashes=[H],disclosureNeed="required")
        a["watermark"].update(state="user-brand",method="manual",evidenceHashes=[H])
        p["contributions"][0]["evidenceHashes"]=[H]
        self.assertEqual(origin_errors(p,B,{C},NOW),[])
        self.assertIn("ASSET_COVERAGE",origin_errors(p,B,{C,D},NOW))
        a["rightsExpiresAt"]="2026-12-30T00:00:00Z";self.assertIn("RIGHTS_UNVERIFIED",origin_errors(p,B,{C},NOW))
    def test_watermark_no_fake_detection(self):
        p=payload("media-origin");p["assets"][0]["watermark"]["state"]="none-observed"
        self.assertIn("WATERMARK_EVIDENCE",origin_errors(p,B,{C},NOW))
    def test_final_kit_from_actual_media(self):
        p=payload("publication-kit");self.assertEqual(kit_errors(p,B),[])
        p["phase"]="final";self.assertIn("EXPORT_UNVERIFIED",kit_errors(p,B));self.assertIn("THUMB_UNVERIFIED",kit_errors(p,B))
        r={"width":1080,"height":1920,"fps":30,"frameCount":90,"durationMs":3000}
        p.update(exportHash=B,rendition=r,selectedThumbnailId="thumb",thumbnailCandidates=[dict(id="thumb",assetHash=C,rightsEvidenceHashes=[H],source="rendered-frame",frameIndex=10,cropNote="fixture")],originManifestHash=D,visibility="public",disclosureStatus="required-confirmed")
        self.assertEqual(kit_errors(p,B,r),[])
        p["thumbnailCandidates"][0]["frameIndex"]=90;self.assertIn("THUMB_FRAME",kit_errors(p,B,r))
    def test_local_gate_pass_requires_all_checks_evidence(self):
        p=payload("readiness-report");p["localStatus"]="pass"
        self.assertIn("UNVERIFIED_HARD_GATE",readiness_errors(p,{H},B))
        for c in p["checks"]:c.update(status="pass",evidenceHashes=[H])
        self.assertEqual(readiness_errors(p,{H},B),[]) # structural fixture only
        self.assertIn("UNVERIFIED_HARD_GATE",readiness_errors(p,set(),B))
        p["checks"].pop();self.assertIn("MISSING_OR_DUPLICATE_CHECK",readiness_errors(p,{H},B))
    def test_eligibility_not_assessed(self):
        p=payload("readiness-report");p["platformEligibility"]="eligible-observed"
        self.assertIn("OUT_OF_SCOPE_ELIGIBILITY",readiness_errors(p,set(),B))
    def test_trend_unavailable_and_no_fake_coverage(self):
        p=payload("readiness-report");self.assertEqual(trend_qa_errors(p,set(),set()),[])
        p["trendSnapshotHashes"]=[H]
        self.assertIn("TREND_COVERAGE_MISMATCH",trend_qa_errors(p,{H},set()))
        p["trendCoverage"]="available"
        self.assertIn("UNVERIFIED_TREND_REFS",trend_qa_errors(p,set(),set()))
        self.assertEqual(trend_qa_errors(p,{H},set()),[])
    def test_qa_basis(self):
        p=payload("readiness-report");p["dimensions"]=[dict(id="trend-audience-fit",weight=10,score=90,confidence="high",basis="public-aggregate",evidenceHashes=[C],reason="synthetic")]
        self.assertIn("UNSUPPORTED_TREND_SCORE",trend_qa_errors(p,{H},{C}))
        p.update(trendCoverage="partial",trendSnapshotHashes=[H])
        self.assertEqual(trend_qa_errors(p,{H},{C}),[])
        p["dimensions"][0]["basis"]="hypothesis"
        self.assertIn("HYPOTHESIS_HIGH_CONFIDENCE",trend_qa_errors(p,{H},{C}))
    def test_soft_pass_not_from_hypothesis(self):
        p=payload("readiness-report")
        p["dimensions"]=[dict(id=k,weight=w,score=90,confidence="medium",basis="project-evidence",evidenceHashes=[H],reason="fixture") for k,w in RUBRIC.items()]
        self.assertFalse(soft_pass_eligible(p,{H},80))
        p.update(trendCoverage="available",trendSnapshotHashes=[C])
        next(d for d in p["dimensions"] if d["id"]=="trend-audience-fit")["basis"]="public-aggregate"
        self.assertTrue(soft_pass_eligible(p,{H},80,{C}))
        self.assertFalse(soft_pass_eligible(p,set(),80,{C}))
        p["dimensions"][0]["basis"]="hypothesis"
        self.assertFalse(soft_pass_eligible(p,{H},80,{C}))
        p["dimensions"][0]["basis"]="project-evidence";p["dimensions"][0]["score"]=None
        self.assertFalse(soft_pass_eligible(p,{H},80,{C}))
    def test_platform_bundle_sort_legacy_and_stale(self):
        legacy=json.loads((BASE/"examples/stage-bundle.fixture.json").read_text());old=bundle_hash(legacy)
        p=json.loads((BASE/"examples/stage-bundle-facebook.fixture.json").read_text());new=bundle_hash(p)
        self.assertNotEqual(old,new);p["platformArtifactHashes"].reverse();self.assertEqual(new,bundle_hash(p))
        self.assertEqual(old,bundle_hash(legacy))
        p["channelProfileHash"]=C;self.assertNotEqual(new,bundle_hash(p))
        kw=dict(mode="manual",manual_stage=True,policy_confirmed=True,hard_checks="pass",soft_ok=True,gate_state="waiting",expected_hash=new,current_hash=bundle_hash(p),expected_revision="r1",current_revision="r1",expected_policy="p1",current_policy="p1",user_approval=True)
        self.assertEqual(gate_decision(**kw),"STALE")
    def test_explicit_target_and_platform_bundle(self):
        p=json.loads((BASE/"examples/stage-bundle-facebook.fixture.json").read_text())
        selection={"target":"facebook","channelProfileHash":H,"policyHash":C,"seriesId":None,"episodeId":None}
        self.assertEqual(target_bundle_errors(selection,p,{C,D}),[])
        self.assertIn("PLATFORM_REFS",target_bundle_errors(selection,p,{C}))
        self.assertIn("GENERIC_HAS_FB_REFS",target_bundle_errors({"target":"generic"},p,set()))
    def test_sql_channel_fk(self):
        db=sqlite3.connect(":memory:");db.executescript((BASE/"contracts/storage.sql").read_text())
        self.assertTrue(db.execute("select name from sqlite_master where name='facebook_index'").fetchone())
        with self.assertRaises(sqlite3.IntegrityError):db.execute("insert into facebook_index values('r','missing','r1',NULL,NULL,NULL,'channel-profile',?,NULL,?)",(H,NOW))
        db.close()
if __name__=="__main__":unittest.main()
