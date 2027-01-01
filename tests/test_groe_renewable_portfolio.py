"""Synthetic assurance; no production inputs, identity, rights, or mutations."""
from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import time
import unittest

from cios.applications.flora import integration_attestation as att
from cios.applications.flora.memory import structured_facts as vocab
from cios.applications.flora.research_intelligence import source_registration as reg
from cios.applications.flora.research_intelligence import standing_source_commission as commission
from cios.applications.flora.research_intelligence import standing_source_transition as transition
from tools.research import groe_factory_inventory as inv, groe_factory_reviewer as reviewer
from tools.research import groe_factory_delivery as factory

def stamp(t):
    return t.isoformat().replace("+00:00","Z")

def source_plan():
    now=datetime.now(timezone.utc)
    policy={"schema":"groe-standing-source-registration-v1","decision_state":"approved",
            "authority_reference":"synthetic-policy","reviewer_sha":"a"*40,
            "valid_from":stamp(now-timedelta(days=2)),"valid_until":stamp(now+timedelta(days=1)),
            "categories":[{"category_id":"stats","publisher":"Synthetic publisher","document_category":"official_statistics",
                "prefixes":["https://example.org/stats/"],"lanes":["monetary","structured"],
                "lawful_acquisition_reference":"test-acquisition","cumulative_review_reference":"test-cumulative",
                "terms_review_reference":"test-terms","purpose_approval":"minimal_public_facts_owner_private_staging_and_retention",
                "exceptions":[],"max_revisions":20,"max_atoms_per_revision":20}]}
    pin=att.digest(policy)
    return dict(commit="b"*40,approval="synthetic-commission",expires=int(time.time())+3600,
                policy=policy,policy_sha256=pin),att.Trust("a"*40,"test",pin)

def renewal(old,*,change=None):
    new=deepcopy(old)
    new["previous_policy_sha256"]=old["policy_sha256"]
    new["approval"]="synthetic-renewal"
    new["policy"]["valid_until"]=stamp(datetime.now(timezone.utc)+timedelta(days=60))
    if change:change(new["policy"])
    new["policy_sha256"]=att.digest(new["policy"])
    return new,att.Trust(new["policy"]["reviewer_sha"],"test",new["policy_sha256"])

def registration(pin):
    return dict(authority_revision=pin,category_id="stats",publisher="Synthetic publisher",
                document_category="official_statistics",lanes=["monetary"],first_verified_at="2026-01-01T00:00:00Z",
                previously_current=False,groups={"c"*64:{"lane":"monetary","atoms":3}})

class SourceTransitionTests(unittest.TestCase):
    def setUp(self):
        self.folder=tempfile.TemporaryDirectory()
        self.path=Path(self.folder.name)/"lifecycle.json"
        self.old,self.trust=source_plan()
        self.doc={"schema_version":"1.0","revisions":[
            {"url":"https://example.org/stats/2025","sha256":"d"*64,"lifecycle":"current"},
            {"url":"https://example.org/stats/withdrawn","sha256":"e"*64,"lifecycle":"withdrawn"},
            {"url":"https://example.org/explicit","sha256":"f"*64,"lifecycle":"current"}],"metadata":"preserve"}
        self.path.write_text(json.dumps(self.doc))
        commission.apply(self.path,self.old,trust=self.trust)
        self.doc=json.loads(self.path.read_text())
        for row in self.doc["revisions"][:2]:
            row[reg.REGISTRATION]=registration(self.old["policy_sha256"])
        self.path.write_text(json.dumps(self.doc))

    def tearDown(self):
        self.folder.cleanup()

    def test_renew_same_category_and_preserve_lifecycle_budget(self):
        plan,trust=renewal(self.old)
        result=transition.apply(self.path,plan,trust=trust)
        current=json.loads(self.path.read_text())
        self.assertEqual(result["registration_authority_pointers_carried"],1)
        self.assertEqual(current["revisions"][1:],self.doc["revisions"][1:])
        old_reg=self.doc["revisions"][0][reg.REGISTRATION]
        self.assertEqual(current["revisions"][0][reg.REGISTRATION],
                         old_reg|{"authority_revision":plan["policy_sha256"]})
        self.assertTrue(reg.current_registration(current,current["revisions"][0],now=datetime.now(timezone.utc)))
        self.assertFalse(reg.current_registration(current,current["revisions"][1],now=datetime.now(timezone.utc)))
        self.assertEqual(result["source_revision_writes"],0)
        self.assertEqual(json.loads((self.path.parent/(transition.PREFIX+self.old["policy_sha256"])/"before.json").read_text()),self.doc)
        raw=self.path.read_bytes()
        self.assertEqual(transition.apply(self.path,plan,trust=trust)["state"],"already_transitioned_no_write")
        self.assertEqual(self.path.read_bytes(),raw)

    def test_changed_category_is_held_and_no_resurrection(self):
        plan,trust=renewal(self.old,change=lambda p:p["categories"][0].update(max_atoms_per_revision=30))
        result=transition.apply(self.path,plan,trust=trust)
        current=json.loads(self.path.read_text())
        self.assertEqual(result["registration_authority_pointers_carried"],0)
        self.assertEqual(current["revisions"],self.doc["revisions"])
        self.assertFalse(reg.current_registration(current,current["revisions"][0],now=datetime.now(timezone.utc)))
        # Explicitly reviewed later policy can re-add category definitions but
        # cannot revive an older registration with a stale authority pointer.
        successor,newtrust=renewal(plan,change=lambda p:p["categories"][0].update(max_atoms_per_revision=20))
        successor["policy"]["valid_until"]=stamp(datetime.now(timezone.utc)+timedelta(days=61))
        successor["policy_sha256"]=att.digest(successor["policy"])
        newtrust=att.Trust("a"*40,"test",successor["policy_sha256"])
        transition.apply(self.path,successor,trust=newtrust)
        current=json.loads(self.path.read_text())
        self.assertFalse(reg.current_registration(current,current["revisions"][0],now=datetime.now(timezone.utc)))

    def test_wrong_predecessor_and_pin_and_expiry_cannot_write(self):
        for tamper in ("predecessor","pin","expires","authority"):
            with self.subTest(tamper=tamper):
                plan,trust=renewal(self.old)
                if tamper=="predecessor":plan["previous_policy_sha256"]="1"*64
                if tamper=="pin":plan["policy_sha256"]="2"*64
                if tamper=="expires":plan["expires"]=int(time.time())-1
                if tamper=="authority":
                    plan["policy"]["authority_reference"]="another"
                    plan["policy_sha256"]=att.digest(plan["policy"])
                    trust=att.Trust("a"*40,"test",plan["policy_sha256"])
                raw=self.path.read_bytes()
                with self.assertRaises((ValueError,PermissionError)):
                    transition.apply(self.path,plan,trust=trust)
                self.assertEqual(self.path.read_bytes(),raw)

    def test_incomplete_journal_prevents_any_future_transition(self):
        plan,trust=renewal(self.old)
        (self.path.parent/(transition.PREFIX+self.old["policy_sha256"])).mkdir()
        raw=self.path.read_bytes()
        with self.assertRaises(OSError):
            transition.apply(self.path,plan,trust=trust)
        self.assertEqual(self.path.read_bytes(),raw)

    def test_expired_predecessor_can_be_renewed_only_with_exact_approval(self):
        expired=deepcopy(self.doc)
        expired[reg.POLICY]["valid_until"]=stamp(datetime.now(timezone.utc)-timedelta(days=1))
        predecessor=att.digest(expired[reg.POLICY])
        expired["revisions"][0][reg.REGISTRATION]["authority_revision"]=predecessor
        plan,trust=renewal(self.old)
        plan["previous_policy_sha256"]=predecessor
        after,carried=transition.prepare(expired,plan,now=datetime.now(timezone.utc),trust=trust)
        self.assertEqual(carried,1)
        self.assertEqual(after[reg.POLICY],plan["policy"])

def example(sector):
    subject="Example plc";scope="Example Group";period="2025-01-01/2025-12-31";basis="statutory"
    data=dict(issuer=subject,measure="Revenue",scope=scope,period="Year ended 31 Dec 2025",basis=basis,unit="£000",revenue="12,125")
    raw=json.dumps(data).encode();url="https://example.org/"+sector+"/annual"
    sha=sha256(raw).hexdigest()
    row=dict(id="atomic-"+sector,enterprise=subject,classification="reported fact",novelty="new_candidate",
             metrics=[dict(metric="revenue",scope=scope,period="FY25",basis=basis,unit="GBP",value=12125000)],
             source_refs=[dict(source_id="S",location="Revenue")])
    path=inv.ROOT+"2026-12-30-run-60-"+sector+"-observations.json"
    groups,errors=inv.inventory({path:dict(records=[row],sources=[dict(id="S",url=url,sha256=sha)])})
    assert not errors and len(groups)==1
    g=groups[0]
    b=dict(sector=sector,subject=subject,field="revenue",scope=scope,period=period,basis=basis,unit="GBP million",
           kind="decimal",url=url,sha256=sha,format="json",selector=["revenue"],
           context=[[[k],data[k]] for k in ("issuer","measure","scope","period","basis","unit")],
           publisher=subject,published="2026-02-02",retrieved="2026-02-03",locator="Revenue row",label="Revenue",
           review_ref="synthetic-source-mapping",
           money_normalization=dict(candidate_axes=[row["metrics"][0][k] for k in reviewer.AXES],
                source_axes=[data[k] for k in ("issuer","measure","scope","period","basis","unit")],source_sign="signed"))
    p=dict(sector=sector,subject=subject,allowed_axes=[[scope,"revenue",basis,"actual","GBP"]],max_atoms=10,
           confidence=90,valid_until=stamp(datetime.now(timezone.utc)+timedelta(days=1)),
           version=vocab.POLICY,lane="monetary",max_groups_per_cycle=10,proposal_group=g.digest)
    return g,row,p,b,raw

class AtomicReviewerTests(unittest.TestCase):
    def test_all_six_industries_without_per_group_coverage(self):
        items=[example(sector) for sector in inv.SECTORS]
        config=dict(schema=reviewer.PUBLIC_SCHEMA,policies=[i[2] for i in items],
                    bindings=[i[3] for i in items],legacy_reviews=[])
        converted,_=reviewer.public_catalogue(config);policies,bindings,_=reviewer.legacy_catalogue(converted)
        for g,row,p,b,raw in items:
            with self.subTest(sector=g.sector):
                plan=reviewer.plan_for(g,row,policies,bindings)
                packet=factory.prepare(g,row,plan,lambda *_:raw,checkpoint="1"*40,blob="2"*40)
                self.assertEqual(packet["review"]["group_sha256"],g.digest)
                self.assertIsNone(packet["offer"])
                self.assertNotIn("attestation",packet)
        originals={g.pairs[0]:raw for g,_,_,_,raw in items}
        result=reviewer.run([i[0] for i in items],{i[0].digest:(i[1],"2"*40) for i in items},config,
            checkpoint="1"*40,read_original=lambda u,h:originals[u,h],
            submit_reviewed=lambda _:self.fail("dry review must not submit"))
        self.assertEqual(result["outcomes"],{"verified_unsigned":6})

    def test_atomic_alias_reuse_never_admits_extra_or_changed_semantics(self):
        g,row,p,b,raw=example("banking")
        cfg=dict(schema=reviewer.PUBLIC_SCHEMA,policies=[p],bindings=[b],legacy_reviews=[])
        for tamper in ("extra","value","context","alias","revision","unmapped_pair","ambiguous"):
            with self.subTest(tamper=tamper):
                r=deepcopy(row);c=deepcopy(cfg);gg=g;content=raw
                if tamper=="extra":r["observation"]="Extra claim that must not be discarded"
                if tamper=="value":r["metrics"][0]["value"]=12125001
                if tamper=="context":content=raw+b" "
                if tamper=="alias":r["metrics"][0]["scope"]="Different group"
                if tamper=="revision":gg=replace(g,pairs=((g.pairs[0][0],"f"*64),))
                if tamper=="unmapped_pair":gg=replace(g,pairs=(*g.pairs,("https://example.org/new","f"*64)))
                if tamper=="ambiguous":
                    other=deepcopy(b);other["period"]="2024-01-01/2024-12-31";c["bindings"].append(other)
                gg=replace(gg,digest=inv.canonical_digest(r))
                result=reviewer.run([gg],{gg.digest:(r,"2"*40)},c,
                    checkpoint="1"*40,read_original=lambda *_:content)
                self.assertNotIn("verified_unsigned",result["outcomes"])

def series_example(sector):
    old,row,p,b,raw=example(sector)
    future=deepcopy(row);future["id"]="series-"+sector
    period="2024-01-01/2024-12-31"
    future["metrics"][0].update(period=period,unit="GBP million",value=42)
    source=dict(issuer=row["enterprise"],measure="Revenue",scope="Example Group",period=period,basis="statutory",
                unit="GBP million",revenue="42",published="2025-02-03")
    raw_=json.dumps(source).encode();url="https://example.org/"+sector+"/2024/annual.json"
    pair=(url,sha256(raw_).hexdigest())
    g=replace(old,id=future["id"],digest=inv.canonical_digest(future),pairs=(pair,))
    template=dict(sector=sector,subject=row["enterprise"],field="revenue",scope="Example Group",basis="statutory",
        unit="GBP million",kind="decimal",format="json",url_template="https://example.org/"+sector+"/{year}/annual.json",
        period_kind="calendar_year",selector=["revenue"],
        context=[[[k],("{period}" if k=="period" else source[k])] for k in ("issuer","measure","scope","period","basis","unit")],
        publication_selector=["published"],publisher=row["enterprise"],label="Revenue",review_ref="synthetic-series")
    return g,future,p,b,template,raw_

class SeriesReviewerTests(unittest.TestCase):
    def test_new_revision_across_all_six_without_per_revision_catalogue(self):
        items=[series_example(sector) for sector in inv.SECTORS]
        cfg=dict(schema=reviewer.PUBLIC_SCHEMA,policies=[i[2] for i in items],bindings=[i[3] for i in items],
                 legacy_reviews=[],series_rules=[i[4] for i in items])
        originals={i[0].pairs[0]:i[5] for i in items}
        calls=[]
        def read(u,h):
            calls.append((u,h));return originals[u,h]
        groups=[i[0] for i in items];rows={i[0].digest:(i[1],"2"*40) for i in items}
        report=reviewer.run(groups,rows,cfg,checkpoint="1"*40,read_original=read)
        self.assertEqual(report["outcomes"],{"verified_unsigned":6})
        self.assertEqual(len(calls),6)
        # The unchanged existing production submit contract receives the
        # complete verified group only; synthetic callback claims no write.
        calls.clear();seen=[]
        def held(packet):
            seen.append(packet["review"]["group_id"])
            self.assertIsNone(packet["offer"]);self.assertNotIn("attestation",packet)
            return {"status":"held","promoted_groups":0,"canonical_mutations":0}
        report=reviewer.run(groups,rows,cfg,checkpoint="1"*40,read_original=read,
                            mode="deliver",budget=2,window=1,submit_reviewed=held)
        self.assertEqual(report["outcomes"],{"held":2,"deferred_cycle_capacity":4})
        self.assertEqual(len(calls),2);self.assertEqual(len(seen),2)

    def test_series_never_trusts_research_semantic_or_url_or_publication_ambiguity(self):
        g,row,p,b,rule,raw=series_example("energy")
        cfg=dict(schema=reviewer.PUBLIC_SCHEMA,policies=[p],bindings=[b],legacy_reviews=[],series_rules=[rule])
        for tamper in ("url","date","scope","value","pub","context","extra","ambiguity","wrong_hash","extra_source"):
            with self.subTest(tamper=tamper):
                r=deepcopy(row);c=deepcopy(cfg);gg=g;content=raw
                if tamper=="url":gg=replace(g,pairs=(("https://example.org/energy/2023/annual.json",g.pairs[0][1]),))
                if tamper=="date":r["metrics"][0]["period"]="2024-01-01/2024-11-30"
                if tamper=="scope":r["metrics"][0]["scope"]="Some other perimeter"
                if tamper=="value":r["metrics"][0]["value"]=43
                if tamper in ("pub","context"):
                    d=json.loads(raw);d.update(**({"published":"2023-02-03"} if tamper=="pub" else {"measure":"Other"}))
                    content=json.dumps(d).encode();gg=replace(g,pairs=((g.pairs[0][0],sha256(content).hexdigest()),))
                if tamper=="extra":r["recommendation"]="Unreviewed"
                if tamper=="ambiguity":
                    other=deepcopy(rule);other["selector"]=["unrelated"];c["series_rules"].append(other)
                if tamper=="wrong_hash":content+=b" "
                if tamper=="extra_source":gg=replace(g,pairs=(*g.pairs,("https://example.org/other","f"*64)))
                gg=replace(gg,digest=inv.canonical_digest(r))
                report=reviewer.run([gg],{gg.digest:(r,"2"*40)},c,checkpoint="1"*40,read_original=lambda *_:content)
                self.assertNotIn("verified_unsigned",report["outcomes"])

if __name__=="__main__":
    unittest.main()
