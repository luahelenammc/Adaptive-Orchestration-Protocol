# SPDX-FileCopyrightText: 2026 Lua Helena Moon Martins Cardoso (Moon)
# SPDX-License-Identifier: Apache-2.0
"""Synthetic regression tests for the optional Dual Yield proposal model."""
import unittest
from datetime import datetime, timezone
from decimal import Decimal
from dual_yield_reference import Mission, PoolSnapshot, evaluate_proposal

NOW = datetime(2030, 1, 1, 10, tzinfo=timezone.utc)

def pool(**changes):
    base = PoolSnapshot(
        pool_id="pool-a", cycle_id="cycle-1", writer_epoch="writer-1",
        unit="synthetic_units", status="active", writer_acknowledged=True,
        write_control="atomic_cas", prepartitioned_and_frozen=False,
        observed_at="2030-01-01T09:55:00Z", fresh_for_seconds=3600,
        net_capacity=Decimal("100"), protected_reserve=Decimal("10"),
        overhead=Decimal("5"), outstanding_commitments=Decimal("50"),
        uncertainty_margin=Decimal("5"), reset_at="2030-01-01T12:00:00Z")
    return PoolSnapshot(**{**base.__dict__, **changes})

def mission(**changes):
    base = Mission(
        mission_id="m-1", scope_ref="scope-a", unit="synthetic_units",
        amount=Decimal("5"), estimated_duration_seconds=600,
        authorized=True, independent=True, eligible=True)
    return Mission(**{**base.__dict__, **changes})

class DualYieldTests(unittest.TestCase):
    def evaluate(self, p=None, m=None, **kw):
        args = {"regime": "UNDERPACE", "safe_ceiling": Decimal("10"), "now": NOW}
        args.update(kw)
        return evaluate_proposal(p or pool(), None if m is False else (m or mission()), **args)

    def test_proposal_is_uncommitted_and_bounded(self):
        result = self.evaluate()
        self.assertEqual(result.decision, "PROPOSE")
        self.assertEqual(result.free, Decimal("30"))
        self.assertEqual(result.cycle_id, "cycle-1")
        self.assertEqual(result.writer_epoch, "writer-1")

    def test_unknown_stale_or_invalid_pool_never_produces_numeric_proposal(self):
        for p in (pool(status="unknown"), pool(status="stale"),
                  pool(observed_at="2030-01-01T08:00:00Z"),
                  pool(net_capacity=None), pool(unit="")):
            result = self.evaluate(p=p)
            self.assertNotEqual(result.decision, "PROPOSE")
            self.assertIsNone(result.amount)

    def test_reset_and_writer_epoch_are_independent(self):
        next_cycle = self.evaluate(p=pool(cycle_id="cycle-2"))
        self.assertEqual(next_cycle.decision, "PROPOSE")
        self.assertEqual(next_cycle.writer_epoch, "writer-1")
        next_writer = self.evaluate(p=pool(writer_epoch="writer-2"))
        self.assertEqual(next_writer.decision, "PROPOSE")
        self.assertEqual(next_writer.cycle_id, "cycle-1")

    def test_unacknowledged_or_pending_writer_cutover_holds(self):
        for p in (pool(writer_acknowledged=False), pool(cutover_pending=True)):
            result = self.evaluate(p=p)
            self.assertEqual(result.decision, "HOLD")
            self.assertIsNone(result.amount)

    def test_cooperative_writer_requires_freeze_and_prepartition(self):
        self.assertEqual(self.evaluate(p=pool(write_control="cooperative_only")).decision, "HOLD")
        p = pool(write_control="cooperative_only", prepartitioned_and_frozen=True)
        self.assertEqual(self.evaluate(p=p).decision, "PROPOSE")

    def test_pause_and_empty_queue_do_not_create_work(self):
        self.assertEqual(self.evaluate(m=False).decision, "NO_ELIGIBLE_MISSION")
        self.assertEqual(self.evaluate(m=mission(paused=True)).decision, "HOLD")
        self.assertEqual(self.evaluate(m=mission(eligible=False)).decision, "NO_ELIGIBLE_MISSION")

    def test_existing_commitment_or_excess_does_not_propose(self):
        self.assertEqual(self.evaluate(m=mission(already_committed=True)).decision, "IDLE")
        self.assertEqual(self.evaluate(m=mission(amount=Decimal("31"))).decision, "IDLE")

    def test_harvest_must_finish_before_evidenced_reset(self):
        self.assertEqual(self.evaluate(regime="HARVEST").decision, "PROPOSE")
        long_task = mission(estimated_duration_seconds=9000)
        self.assertEqual(self.evaluate(m=long_task, regime="HARVEST").decision, "IDLE")
        self.assertEqual(self.evaluate(p=pool(reset_at=None), regime="HARVEST").decision, "HOLD")

    def test_negative_accounting_is_rejected_not_clamped(self):
        result = self.evaluate(p=pool(protected_reserve=Decimal("-1")))
        self.assertEqual(result.decision, "HOLD")
        self.assertIsNone(result.free)

if __name__ == "__main__":
    unittest.main()

