# SPDX-License-Identifier: Apache-2.0
import unittest
from dataclasses import replace
from decimal import Decimal as D
from arg_reference import (CanonicalLedger, snapshot_from_ledger, GovernanceStatus,
                           arg_overlay_mode, OverlayMode)
from runtime_reconciliation_reference import (route, continuity, locality_access, salvage,
                                             multipool, resource_fallback)
from test_dual_yield import NOW, pool, mission
from dual_yield_reference import evaluate_proposal

def receipt(name="p", unit="u", **kw):
    l = CanonicalLedger(name, "ledger-"+name, "epoch", None, "writer-"+name, 1)
    return replace(snapshot_from_ledger(l, net_capacity=D(100), protected_reserve=D(20),
                   overhead=D(10), uncertainty_margin=D(5), unit=unit), **kw)

class RuntimeReconciliationTests(unittest.TestCase):
    def test_R01_standalone(self):
        self.assertEqual(route(direct=True), ("DIRECT", False))
        self.assertEqual(arg_overlay_mode(recurring_demand=False, multiple_consumers=False,
                         shared_finite_pool_evidenced=False, material_constraint=False), OverlayMode.NOT_APPLICABLE)
    def test_R02_work_debit_attribution(self):
        rs={"coord":receipt("coord"),"exec":receipt("exec")}
        b={"dot":"coord","work":"exec"}
        self.assertEqual(multipool(b,rs,[("dot","coordination",D(2)),("work","execution",D(12))],
            independent_pairs=[("coord","exec")]),{"coord":("PROPOSE",D(2)),"exec":("PROPOSE",D(12))})
    def test_R03_cloud_environment(self):
        self.assertEqual(route(available=True, authorized=True, cloud=True, environment=True)[0], "CANDIDATE")
        self.assertEqual(route(available=True, authorized=False, cloud=True, environment=True)[0], "HOLD")
    def test_R04_cloud_fallback(self):
        self.assertEqual(route(available=True, authorized=True, cloud=True)[0], "HOLD")
        self.assertEqual(route(cloud=True, fallback=True, fallback_authorized=True)[0], "FALLBACK_CANDIDATE")
        self.assertEqual(route(cloud=True, fallback=True)[0], "HOLD")
    def c(self, **kw):
        return continuity(**(dict(compatible=True, recoverable=True, base_current=True,
                      mandate=True, conflict=False, durable=True) | kw))
    def test_R05_resume(self):
        self.assertEqual(self.c(), "RESUME")
    def test_R06_expiry(self):
        self.assertEqual(self.c(recoverable=False), "RECOVER_DURABLE")
        self.assertEqual(self.c(same_task=False), "RECOVER_DURABLE")
        self.assertEqual(self.c(recoverable=False, durable=False), "HOLD")
    def test_R07_stale_base(self):
        self.assertEqual(self.c(base_current=False), "RECONCILE")
        self.assertEqual(self.c(compatible=False), "RECONCILE")
    def test_R08_locality(self):
        self.assertFalse(locality_access(requested="local", observed="cloud", authorized=True))
        self.assertFalse(locality_access(requested="local", observed="local", authorized=False))
        self.assertTrue(locality_access(requested="local", observed="local", authorized=True))
    def test_R09_shared_alias(self):
        result = multipool({"work":"p","codex":"p"}, {"p":receipt()},
                 [("work","d",D(30)),("codex","d",D(30)),("work","review",D(5))])
        self.assertEqual(result, {"p":("PROPOSE",D(35))})
        self.assertEqual(multipool({"work":"p","codex":"p"}, {"p":receipt()},
                 [("work","d",D(40)),("codex","e",D(30))])["p"][0], "HOLD_CAPACITY")
    def test_R10_independent_units(self):
        result = multipool({"work":"p","other":"q"}, {"p":receipt(),"q":receipt("q","v")},
                 [("work","d",D(50)),("other","d",D(50))], independent_pairs=[("p","q")])
        self.assertEqual(result, {"p":("PROPOSE",D(50)), "q":("PROPOSE",D(50))})
    def test_R11_overlap(self):
        b={"work":"p","other":"q","third":"z"}
        rs={n:receipt(n) for n in ("p","q","z")}
        d=[(s,"d",D(1)) for s in b]
        result=multipool(b,rs,d,independent_pairs=[("p","z"),("q","z")])
        self.assertEqual(result, {"p":("HOLD_OVERLAP",None),"q":("HOLD_OVERLAP",None),"z":("PROPOSE",D(1))})
        self.assertEqual(multipool({"work":"p"}, {"p":receipt()}, [("work","d",D(1)),("unknown","d",D(1))])["p"], ("HOLD_OVERLAP",None))
        # A route name equal to a canonical pool ID is still not evidence of aliasing.
        self.assertEqual(multipool({"work":"p"}, {"p":receipt()}, [("work","d",D(1)),("p","d",D(1))])["p"], ("HOLD_OVERLAP",None))
    def test_R12_unknown_stale_writer(self):
        for rec in (receipt(status=GovernanceStatus.UNKNOWN),receipt(fresh=False),receipt(writer_acknowledged=False)):
            self.assertEqual(multipool({"work":"p"},{"p":rec},[("work","d",D(1))])["p"],("HOLD_RESOURCE",None))
    def test_R13_exhaustion_fallback(self):
        self.assertTrue(resource_fallback(source_pool="p",target_pool="q",independence=True,authorized=True,target_admitted=True))
        self.assertFalse(resource_fallback(source_pool="p",target_pool="p",independence=True,authorized=True,target_admitted=True))
        self.assertFalse(resource_fallback(source_pool="p",target_pool="q",independence=False,authorized=True,target_admitted=True))
    def test_R14_harvest(self):
        x=evaluate_proposal(pool(),mission(),regime="HARVEST",safe_ceiling=D(10),now=NOW)
        self.assertEqual((x.decision,x.free),("PROPOSE",D(30)))
        self.assertEqual(evaluate_proposal(pool(),mission(estimated_duration_seconds=9000),regime="HARVEST",safe_ceiling=D(10),now=NOW).decision,"IDLE")
    def test_R15_empty(self):
        self.assertEqual(evaluate_proposal(pool(),None,regime="HARVEST",safe_ceiling=D(10),now=NOW).decision,"NO_ELIGIBLE_MISSION")
        self.assertEqual(multipool({}, {}, [], eligible=False),{})
    def test_R16_salvage(self):
        self.assertEqual(salvage({"a"},{"a","b"}),("REENTER",{"b"}))
    def test_R17_refusal_or_effect(self):
        self.assertEqual(route(direct=True, refusal=True)[0],"RECONCILE")
        self.assertEqual(salvage({"a"},{"a","b"},uncertain_effect=True),("RECONCILE",{"b"}))
    def test_R28_sprint(self):
        self.assertFalse(route(available=True,authorized=True)[1])
        self.assertTrue(route(direct=True,sprint_explicit=True)[1])
    def test_R30_debit_replay_and_conflict(self):
        b={"work":"p","codex":"p"}; rs={"p":receipt()}
        self.assertEqual(multipool(b,rs,[("work","d",D(5)),("codex","d",D(5))]),{"p":("PROPOSE",D(5))})
        self.assertEqual(multipool(b,rs,[("work","d",D(5)),("codex","d",D(6))]),{"p":("HOLD_CONFLICTING_DEBIT",None)})
