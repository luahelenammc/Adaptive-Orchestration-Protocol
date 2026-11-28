"""Regression tests for the optional ARG reference contract; synthetic only."""
from __future__ import annotations

import unittest
from dataclasses import replace
from datetime import datetime, timezone
from decimal import Decimal

from arg_reference import (
    Acceptance,
    AllocationPartition,
    BudgetDecision,
    CanonicalLedger,
    Decision,
    GovernanceStatus,
    Grant,
    GrantLifecycleResult,
    GrantRequest,
    GrantState,
    IssuerControl,
    MissionStatus,
    OverlayMode,
    PortfolioReceipt,
    PortfolioWorkflow,
    RouteOutcome,
    SourceStatus,
    WriterResult,
    WriteControl,
    acknowledge_grant,
    arg_overlay_mode,
    closure_acceptance,
    closure_route,
    compute_available,
    cursor_after,
    deferred_workflow,
    expire_grant,
    may_run,
    mission_is_eligible,
    portfolio_workflow,
    release_grant,
    snapshot_from_ledger,
    source_or_mission_can_advance,
)


def D(value: str | None) -> Decimal | None:
    return None if value is None else Decimal(value)


def receipt(**changes) -> PortfolioReceipt:
    base = PortfolioReceipt(
        status=GovernanceStatus.ACTIVE,
        pool_id="pool-a",
        ledger_ref="synthetic-ledger-a",
        ledger_resolves=True,
        epoch="epoch-1",
        writer="writer-a",
        writer_acknowledged=True,
        revision=12,
        write_control=WriteControl.ATOMIC_CAS,
        allocation_partition=AllocationPartition.NOT_REQUIRED,
        cooperative_freeze_acknowledged=False,
        observed_at="2030-01-01T00:00:00Z",
        refresh_rule="source_defined",
        reset="reset-1",
        fresh=True,
        unit="synthetic_units",
        net_capacity=D("100"),
        protected_reserve=D("10"),
        overhead=D("20"),
        outstanding_commitments=D("30"),
        uncertainty_margin=D("5"),
        source_status=SourceStatus.SOURCE_DELTA,
        mission_status=MissionStatus.ELIGIBLE_BACKLOG,
    )
    return replace(base, **changes)


def decision(r: PortfolioReceipt | None = None, *, pool="pool-a", epoch="epoch-1", unit="synthetic_units"):
    return compute_available(r or receipt(), pool_id=pool, epoch=epoch, unit=unit)


def ledger(**changes) -> CanonicalLedger:
    base = CanonicalLedger(
        pool_id="pool-a",
        ledger_ref="synthetic-ledger-a",
        epoch="epoch-1",
        reset="reset-1",
        writer="writer-a",
        revision=12,
    )
    return replace(base, **changes)


def request(grant_id="g-1", *, amount="4", **changes) -> GrantRequest:
    fields = dict(
        grant_id=grant_id,
        pool_id="pool-a",
        ledger_ref="synthetic-ledger-a",
        epoch="epoch-1",
        reset="reset-1",
        unit="synthetic_units",
        amount=Decimal(amount),
        expires_at=datetime(2030, 1, 1, 1, tzinfo=timezone.utc),
    )
    fields.update(changes)
    return GrantRequest(**fields)


NOW = datetime(2030, 1, 1, tzinfo=timezone.utc)


class ApplicabilityTests(unittest.TestCase):
    def test_single_run_or_immaterial_overlap_preserves_existing_path(self):
        self.assertEqual(
            arg_overlay_mode(
                recurring_demand=False,
                multiple_consumers=False,
                shared_finite_pool_evidenced=True,
                material_constraint=True,
            ),
            OverlayMode.NOT_APPLICABLE,
        )
        self.assertEqual(
            arg_overlay_mode(
                recurring_demand=False,
                multiple_consumers=True,
                shared_finite_pool_evidenced=True,
                material_constraint=False,
            ),
            OverlayMode.NOT_APPLICABLE,
        )

    def test_recurring_or_multi_consumer_material_shared_pool_triggers(self):
        for recurring, multiple in ((True, False), (False, True), (True, True)):
            with self.subTest(recurring=recurring, multiple=multiple):
                self.assertEqual(
                    arg_overlay_mode(
                        recurring_demand=recurring,
                        multiple_consumers=multiple,
                        shared_finite_pool_evidenced=True,
                        material_constraint=True,
                    ),
                    OverlayMode.GOVERNANCE,
                )

    def test_authorized_oversight_audit_is_audit_only(self):
        mode = arg_overlay_mode(
            recurring_demand=False,
            multiple_consumers=False,
            shared_finite_pool_evidenced=False,
            material_constraint=False,
            authorized_oversight_audit=True,
        )
        self.assertEqual(mode, OverlayMode.AUDIT_ONLY)
        budget = decision()
        result, unchanged = acknowledge_grant(
            ledger(), request(), budget=budget, mode=mode, writer="writer-a",
            expected_revision=12, current_revision=12, now=NOW,
        )
        self.assertEqual(result, WriterResult.BLOCKED)
        self.assertEqual(unchanged, ledger())


class AccountingTests(unittest.TestCase):
    def test_known_pool_arithmetic_subtracts_each_term_once(self):
        result = decision()
        self.assertEqual(result.decision, Decision.AVAILABLE)
        self.assertEqual(result.available, Decimal("35"))

    def test_decimal_fractional_arithmetic_is_exact(self):
        result = decision(receipt(
            net_capacity=D("10.5"),
            protected_reserve=D("1.25"),
            overhead=D("0.75"),
            outstanding_commitments=D("2.2"),
            uncertainty_margin=D("0.3"),
        ))
        self.assertEqual(result.available, Decimal("6.00"))

    def test_availability_floors_at_zero(self):
        result = decision(receipt(
            net_capacity=D("10"), protected_reserve=D("8"), overhead=D("3"),
            outstanding_commitments=D("2"), uncertainty_margin=D("1"),
        ))
        self.assertEqual(result.available, Decimal("0"))

    def test_unknown_stale_or_cutover_has_none_not_measured_zero(self):
        for status in (GovernanceStatus.UNKNOWN, GovernanceStatus.STALE, GovernanceStatus.CUTOVER_PENDING):
            with self.subTest(status=status):
                result = decision(receipt(status=status))
                self.assertEqual(result.decision, Decision.DEFERRED_RESOURCE)
                self.assertIsNone(result.available)

    def test_not_applicable_keeps_no_overlay_numeric_value(self):
        result = decision(receipt(status=GovernanceStatus.NOT_APPLICABLE))
        self.assertEqual(result.decision, Decision.NOT_APPLICABLE)
        self.assertIsNone(result.available)

    def test_each_unknown_required_quantity_withholds_headroom(self):
        for field in ("net_capacity", "protected_reserve", "overhead", "outstanding_commitments", "uncertainty_margin"):
            with self.subTest(field=field):
                result = decision(receipt(**{field: None}))
                self.assertEqual(result.decision, Decision.DEFERRED_RESOURCE)
                self.assertIsNone(result.available)

    def test_pool_epoch_and_unit_are_isolated(self):
        for kwargs in ({"pool": "pool-b"}, {"epoch": "epoch-2"}, {"unit": "other"}):
            with self.subTest(kwargs=kwargs):
                result = decision(**kwargs)
                self.assertEqual(result.decision, Decision.BLOCKED)
                self.assertIsNone(result.available)

    def test_unresolved_ledger_ref_withholds_numeric_headroom(self):
        for bad_ref in (None, "https://private.invalid/ledger", "two words"):
            with self.subTest(ref=bad_ref):
                result = decision(receipt(ledger_ref=bad_ref))
                self.assertEqual(result.decision, Decision.DEFERRED_RESOURCE)
                self.assertIsNone(result.available)
        unresolved = decision(receipt(ledger_resolves=False))
        self.assertEqual(unresolved.decision, Decision.DEFERRED_RESOURCE)
        self.assertIsNone(unresolved.available)

    def test_missing_writer_ack_revision_or_fresh_observation_defers(self):
        for changes in (
            {"writer_acknowledged": False}, {"writer": None}, {"revision": None},
            {"fresh": False}, {"observed_at": None},
        ):
            with self.subTest(changes=changes):
                result = decision(receipt(**changes))
                self.assertEqual(result.decision, Decision.DEFERRED_RESOURCE)
                self.assertIsNone(result.available)

    def test_unknown_write_control_defers(self):
        result = decision(receipt(write_control=WriteControl.UNKNOWN))
        self.assertEqual(result.decision, Decision.DEFERRED_RESOURCE)
        self.assertIsNone(result.available)

    def test_cooperative_mode_requires_prepartition_and_acknowledged_freeze(self):
        missing = decision(receipt(
            write_control=WriteControl.COOPERATIVE_ONLY,
            allocation_partition=AllocationPartition.PREPARTITIONED,
        ))
        self.assertEqual(missing.decision, Decision.DEFERRED_RESOURCE)
        valid = decision(receipt(
            write_control=WriteControl.COOPERATIVE_ONLY,
            allocation_partition=AllocationPartition.PREPARTITIONED,
            cooperative_freeze_acknowledged=True,
        ))
        self.assertEqual(valid.decision, Decision.AVAILABLE)
        self.assertEqual(valid.available, Decimal("35"))

    def test_negative_measure_blocks_instead_of_minting_headroom(self):
        result = decision(receipt(outstanding_commitments=D("-1")))
        self.assertEqual(result.decision, Decision.BLOCKED)
        self.assertIsNone(result.available)

    def test_nonfinite_accounting_values_are_unknown_not_numeric(self):
        nonfinite = (Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity"))
        fields = ("net_capacity", "protected_reserve", "overhead", "outstanding_commitments", "uncertainty_margin")
        for field in fields:
            for value in nonfinite:
                with self.subTest(field=field, value=str(value)):
                    result = decision(receipt(**{field: value}))
                    self.assertEqual(result.decision, Decision.DEFERRED_RESOURCE)
                    self.assertIsNone(result.available)


class LedgerAndGrantTests(unittest.TestCase):
    def test_read_only_snapshot_requires_writer_update_of_canonical_ledger(self):
        original = ledger()
        snapshot = snapshot_from_ledger(
            original, net_capacity=D("100"), protected_reserve=D("10"),
            overhead=D("20"), uncertainty_margin=D("5"),
        )
        budget = compute_available(snapshot, pool_id="pool-a", epoch="epoch-1", unit="synthetic_units")
        result, updated = acknowledge_grant(
            original, request(), budget=budget, mode=OverlayMode.GOVERNANCE,
            writer="writer-a", expected_revision=12, current_revision=12, now=NOW,
        )
        self.assertEqual(result, WriterResult.GRANTED)
        self.assertEqual(original.revision, 12)
        self.assertEqual(updated.revision, 13)
        self.assertEqual(updated.outstanding_commitments, Decimal("4"))

    def test_stale_run_copy_cannot_issue_duplicate_or_parallel_grant(self):
        canonical = ledger()
        snap = snapshot_from_ledger(
            canonical, net_capacity=D("100"), protected_reserve=D("10"),
            overhead=D("20"), uncertainty_margin=D("5"),
        )
        stale_budget = compute_available(snap, pool_id="pool-a", epoch="epoch-1", unit="synthetic_units")
        first, canonical = acknowledge_grant(
            canonical, request("g-1", amount="20"), budget=stale_budget,
            mode=OverlayMode.GOVERNANCE, writer="writer-a", expected_revision=12,
            current_revision=12, now=NOW,
        )
        self.assertEqual(first, WriterResult.GRANTED)
        second, unchanged = acknowledge_grant(
            canonical, request("g-2", amount="20"), budget=stale_budget,
            mode=OverlayMode.GOVERNANCE, writer="writer-a", expected_revision=12,
            current_revision=12, now=NOW,
        )
        self.assertEqual(second, WriterResult.BLOCKED)
        self.assertEqual(unchanged, canonical)
        duplicate, unchanged = acknowledge_grant(
            canonical, request("g-1", amount="1"), budget=stale_budget,
            mode=OverlayMode.GOVERNANCE, writer="writer-a", expected_revision=12,
            current_revision=12, now=NOW,
        )
        self.assertEqual(duplicate, WriterResult.BLOCKED)
        self.assertEqual(unchanged, canonical)

    def test_request_checks_epoch_reset_pool_unit_expiry_and_amount(self):
        budget = decision()
        for req in (
            request(epoch="epoch-old"),
            request(reset="reset-old"),
            request(pool_id="pool-b"),
            request(unit="other"),
            request(amount="36"),
            request(expires_at=None),
            request(expires_at=NOW),
        ):
            with self.subTest(req=req):
                result, unchanged = acknowledge_grant(
                    ledger(), req, budget=budget, mode=OverlayMode.GOVERNANCE,
                    writer="writer-a", expected_revision=12, current_revision=12, now=NOW,
                )
                self.assertIn(result, {WriterResult.BLOCKED, WriterResult.DEFERRED_RESOURCE})
                self.assertEqual(unchanged, ledger())

    def test_unacknowledged_writer_and_wrong_revision_cannot_grant(self):
        budget = decision()
        for kwargs in (
            {"writer": "other"}, {"expected_revision": 11}, {"current_revision": 13},
        ):
            with self.subTest(kwargs=kwargs):
                result, unchanged = acknowledge_grant(
                    ledger(), request(), budget=budget, mode=OverlayMode.GOVERNANCE,
                    writer=kwargs.get("writer", "writer-a"),
                    expected_revision=kwargs.get("expected_revision", 12),
                    current_revision=kwargs.get("current_revision", 12), now=NOW,
                )
                self.assertEqual(result, WriterResult.BLOCKED)
                self.assertEqual(unchanged, ledger())

    def test_nonfinite_grant_amounts_are_denied_before_comparison(self):
        budget = decision()
        for value in (Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity")):
            with self.subTest(amount=str(value)):
                result, unchanged = acknowledge_grant(
                    ledger(), request(amount=value), budget=budget,
                    mode=OverlayMode.GOVERNANCE, writer="writer-a", expected_revision=12,
                    current_revision=12, now=NOW,
                )
                self.assertEqual(result, WriterResult.BLOCKED)
                self.assertEqual(unchanged, ledger())

    def test_nonfinite_headroom_is_deferred_and_not_used_for_grant(self):
        for value in (Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity")):
            with self.subTest(available=str(value)):
                bad_budget = replace(decision(), available=value)
                result, unchanged = acknowledge_grant(
                    ledger(), request(), budget=bad_budget, mode=OverlayMode.GOVERNANCE,
                    writer="writer-a", expected_revision=12, current_revision=12, now=NOW,
                )
                self.assertEqual(result, WriterResult.DEFERRED_RESOURCE)
                self.assertEqual(unchanged, ledger())

    def test_nonfinite_existing_grant_or_commitment_blocks_reuse_and_release(self):
        for value in (Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity")):
            with self.subTest(value=str(value)):
                invalid_commitments = ledger(other_commitments=value)
                self.assertIsNone(invalid_commitments.outstanding_commitments)
                bad_commitment_snapshot = snapshot_from_ledger(
                    invalid_commitments, net_capacity=D("100"), protected_reserve=D("10"),
                    overhead=D("20"), uncertainty_margin=D("5"),
                )
                bad_commitment_decision = compute_available(
                    bad_commitment_snapshot, pool_id="pool-a", epoch="epoch-1",
                    unit="synthetic_units",
                )
                self.assertEqual(bad_commitment_decision.decision, Decision.DEFERRED_RESOURCE)
                self.assertIsNone(bad_commitment_decision.available)
                denied, _ = acknowledge_grant(
                    invalid_commitments, request("new-from-invalid-commitment"),
                    budget=decision(), mode=OverlayMode.GOVERNANCE, writer="writer-a",
                    expected_revision=12, current_revision=12, now=NOW,
                )
                self.assertEqual(denied, WriterResult.DEFERRED_RESOURCE)
                invalid_grant = Grant(
                    "bad-grant", "pool-a", "synthetic-ledger-a", "epoch-1", "reset-1",
                    "synthetic_units", value, "writer-a", 13,
                    datetime(2030, 1, 1, 1, tzinfo=timezone.utc),
                )
                invalid_ledger = ledger(grants=(invalid_grant,))
                self.assertIsNone(invalid_ledger.outstanding_commitments)
                snapshot = snapshot_from_ledger(
                    invalid_ledger, net_capacity=D("100"), protected_reserve=D("10"),
                    overhead=D("20"), uncertainty_margin=D("5"),
                )
                result = compute_available(snapshot, pool_id="pool-a", epoch="epoch-1", unit="synthetic_units")
                self.assertEqual(result.decision, Decision.DEFERRED_RESOURCE)
                self.assertIsNone(result.available)
                ack, _ = acknowledge_grant(
                    invalid_ledger, request("new-grant"), budget=decision(),
                    mode=OverlayMode.GOVERNANCE, writer="writer-a", expected_revision=12,
                    current_revision=12, now=NOW,
                )
                self.assertEqual(ack, WriterResult.DEFERRED_RESOURCE)
                expired, same = expire_grant(
                    invalid_grant, now=datetime(2030, 1, 1, 2, tzinfo=timezone.utc),
                    non_start_or_termination_evidenced=True, resource_refresh_current=True,
                )
                self.assertEqual(expired, GrantLifecycleResult.BLOCKED)
                self.assertEqual(same, invalid_grant)
                released, same = release_grant(
                    invalid_grant, scope_end_evidenced=True, resource_refresh_current=True,
                )
                self.assertEqual(released, GrantLifecycleResult.BLOCKED)
                self.assertEqual(same, invalid_grant)

    def test_audit_only_and_not_applicable_modes_never_issue(self):
        for mode in (OverlayMode.AUDIT_ONLY, OverlayMode.NOT_APPLICABLE):
            with self.subTest(mode=mode):
                result, unchanged = acknowledge_grant(
                    ledger(), request(), budget=decision(), mode=mode,
                    writer="writer-a", expected_revision=12, current_revision=12, now=NOW,
                )
                self.assertEqual(result, WriterResult.BLOCKED)
                self.assertEqual(unchanged, ledger())

    def test_granted_and_in_flight_amounts_count_once_as_commitments(self):
        grant = Grant(
            "g-1", "pool-a", "synthetic-ledger-a", "epoch-1", "reset-1",
            "synthetic_units", Decimal("4.5"), "writer-a", 13,
            datetime(2030, 1, 1, 1, tzinfo=timezone.utc),
        )
        canonical = ledger(grants=(grant,))
        self.assertEqual(canonical.outstanding_commitments, Decimal("4.5"))
        in_flight = replace(grant, state=GrantState.IN_FLIGHT)
        self.assertEqual(replace(canonical, grants=(in_flight,)).outstanding_commitments, Decimal("4.5"))
        self.assertEqual(replace(canonical, grants=(replace(grant, state=GrantState.CONSUMED),)).outstanding_commitments, Decimal("0"))

    def test_expired_in_flight_grant_is_not_recycled(self):
        grant = Grant(
            "g-1", "pool-a", "synthetic-ledger-a", "epoch-1", "reset-1",
            "synthetic_units", Decimal("4"), "writer-a", 13,
            datetime(2030, 1, 1, 1, tzinfo=timezone.utc), state=GrantState.IN_FLIGHT,
        )
        result, unchanged = expire_grant(
            grant, now=datetime(2030, 1, 1, 2, tzinfo=timezone.utc),
            non_start_or_termination_evidenced=True, resource_refresh_current=True,
        )
        self.assertEqual(result, GrantLifecycleResult.BLOCKED)
        self.assertEqual(unchanged.state, GrantState.IN_FLIGHT)

    def test_unstarted_expiry_and_release_need_evidence_and_fresh_readback(self):
        grant = Grant(
            "g-1", "pool-a", "synthetic-ledger-a", "epoch-1", "reset-1",
            "synthetic_units", Decimal("4"), "writer-a", 13,
            datetime(2030, 1, 1, 1, tzinfo=timezone.utc),
        )
        blocked, same = expire_grant(
            grant, now=datetime(2030, 1, 1, 2, tzinfo=timezone.utc),
            non_start_or_termination_evidenced=False, resource_refresh_current=True,
        )
        self.assertEqual(blocked, GrantLifecycleResult.DEFERRED_RESOURCE)
        self.assertEqual(same, grant)
        released, updated = release_grant(
            grant, scope_end_evidenced=True, resource_refresh_current=True,
        )
        self.assertEqual(released, GrantLifecycleResult.RELEASED)
        self.assertEqual(updated.state, GrantState.RELEASED)

    def test_old_epoch_grants_do_not_match_new_epoch_snapshot(self):
        old = request()
        new_epoch_ledger = ledger(epoch="epoch-2", revision=1)
        fresh = receipt(epoch="epoch-2", revision=1)
        budget = decision(fresh, epoch="epoch-2")
        result, unchanged = acknowledge_grant(
            new_epoch_ledger, old, budget=budget, mode=OverlayMode.GOVERNANCE,
            writer="writer-a", expected_revision=1, current_revision=1, now=NOW,
        )
        self.assertEqual(result, WriterResult.BLOCKED)
        self.assertEqual(unchanged, new_epoch_ledger)

    def test_cutover_freezes_both_old_and_new_issuer_until_ack(self):
        control = IssuerControl("writer-old")
        pending = control.request_cutover("writer-new")
        self.assertIsNotNone(pending)
        self.assertFalse(pending.can_issue("writer-old"))
        self.assertFalse(pending.can_issue("writer-new"))
        self.assertIsNone(pending.acknowledge_cutover("writer-other"))
        settled = pending.acknowledge_cutover("writer-new")
        self.assertTrue(settled.can_issue("writer-new"))

    def test_cooperative_ceiling_requires_frozen_prepartition_for_writer(self):
        cooperative_receipt = receipt(
            write_control=WriteControl.COOPERATIVE_ONLY,
            allocation_partition=AllocationPartition.PREPARTITIONED,
            cooperative_freeze_acknowledged=True,
        )
        budget = decision(cooperative_receipt)
        unfrozen = ledger(cooperative_frozen=False)
        result, unchanged = acknowledge_grant(
            unfrozen, request(partition_ref="partition-a"), budget=budget,
            mode=OverlayMode.GOVERNANCE, writer="writer-a", expected_revision=12,
            current_revision=12, now=NOW,
        )
        self.assertEqual(result, WriterResult.DEFERRED_RESOURCE)
        self.assertEqual(unchanged, unfrozen)
        frozen = ledger(cooperative_frozen=True)
        result, updated = acknowledge_grant(
            frozen, request(partition_ref="partition-a"), budget=budget,
            mode=OverlayMode.GOVERNANCE, writer="writer-a", expected_revision=12,
            current_revision=12, now=NOW,
        )
        self.assertEqual(result, WriterResult.GRANTED)
        self.assertEqual(updated.revision, 13)


class WorkflowAndCompatibilityTests(unittest.TestCase):
    def test_deferred_resource_never_dispatches_or_advances_cursor(self):
        self.assertEqual(deferred_workflow(), PortfolioWorkflow.DEFERRED_RESOURCE)
        self.assertIsNone(portfolio_workflow(
            grant_acknowledged=False, actually_dispatched=False, executor_receipt_received=False,
        ))
        self.assertEqual(cursor_after(
            7, 8, executor_receipt_received=False, verified=False, acceptance=None,
        ), 7)

    def test_blocked_decision_is_not_deferred_or_accepted_and_keeps_cursor(self):
        blocked = decision(receipt(unit="incomparable_unit"))
        deferred = decision(receipt(status=GovernanceStatus.STALE))
        self.assertEqual(blocked.decision, Decision.BLOCKED)
        self.assertEqual(deferred.decision, Decision.DEFERRED_RESOURCE)
        self.assertNotEqual(blocked.decision, deferred.decision)
        self.assertEqual(cursor_after(
            7, 8, executor_receipt_received=False, verified=False, acceptance=None,
        ), 7)

    def test_routed_pending_requires_acknowledged_grant_and_actual_dispatch(self):
        self.assertIsNone(portfolio_workflow(
            grant_acknowledged=False, actually_dispatched=True, executor_receipt_received=False,
        ))
        self.assertIsNone(portfolio_workflow(
            grant_acknowledged=True, actually_dispatched=False, executor_receipt_received=False,
        ))
        self.assertEqual(portfolio_workflow(
            grant_acknowledged=True, actually_dispatched=True, executor_receipt_received=False,
        ), PortfolioWorkflow.ROUTED_PENDING)
        self.assertIsNone(portfolio_workflow(
            grant_acknowledged=True, actually_dispatched=True, executor_receipt_received=True,
        ))

    def test_source_and_mission_statuses_are_distinct_and_never_advance_alone(self):
        self.assertNotEqual(SourceStatus.NO_SOURCE_DELTA.value, "NO_DELTA")
        self.assertEqual(MissionStatus.NO_ELIGIBLE_MISSION.value, "NO_ELIGIBLE_MISSION")
        self.assertFalse(source_or_mission_can_advance(
            source=SourceStatus.NO_SOURCE_DELTA,
            mission=MissionStatus.ELIGIBLE_BACKLOG,
        ))
        self.assertFalse(source_or_mission_can_advance(
            source=SourceStatus.SOURCE_DELTA,
            mission=MissionStatus.NO_ELIGIBLE_MISSION,
        ))
        self.assertTrue(mission_is_eligible(
            source=SourceStatus.NO_SOURCE_DELTA,
            mission=MissionStatus.ELIGIBLE_BACKLOG,
        ))
        self.assertFalse(mission_is_eligible(
            source=SourceStatus.SOURCE_DELTA,
            mission=MissionStatus.NO_ELIGIBLE_MISSION,
        ))

    def test_paused_work_stays_paused_when_capacity_cadence_or_source_changes(self):
        self.assertEqual(receipt(mission_status=MissionStatus.PAUSED).mission_status, MissionStatus.PAUSED)
        self.assertFalse(may_run(paused=True, seconds_since_last_run=999999, cadence_seconds=10))

    def test_cadence_cap_is_upper_bound_never_an_automatic_trigger(self):
        self.assertFalse(may_run(paused=False, seconds_since_last_run=9, cadence_seconds=10))
        self.assertTrue(may_run(paused=False, seconds_since_last_run=10, cadence_seconds=10))
        self.assertFalse(may_run(paused=False, seconds_since_last_run=100, cadence_seconds=0))

    def test_cursor_moves_only_after_real_verified_acceptance(self):
        for acceptance in (
            None,
            Acceptance.PARTIAL_NEW_EXECUTION_REQUIRED,
            Acceptance.BLOCKED_EXTERNAL_CONDITION,
        ):
            with self.subTest(acceptance=acceptance):
                self.assertEqual(cursor_after(
                    7, 8, executor_receipt_received=True, verified=True, acceptance=acceptance,
                ), 7)
        for acceptance in (Acceptance.ACCEPTED, Acceptance.ACCEPTED_WITH_RESIDUALS):
            self.assertEqual(cursor_after(
                7, 8, executor_receipt_received=True, verified=True, acceptance=acceptance,
            ), 8)
        self.assertEqual(cursor_after(
            7, 8, executor_receipt_received=True, verified=False,
            acceptance=Acceptance.ACCEPTED,
        ), 7)

    def test_closure_maps_workflow_to_existing_aop_route_and_acceptance_vocab(self):
        self.assertEqual(
            closure_route(deferred=True, refresh_can_reopen=True, surface_changed=False),
            RouteOutcome.WAIT_OR_REQUIRE_ADDITIONAL_ALLOWANCE,
        )
        self.assertEqual(
            closure_route(deferred=True, refresh_can_reopen=False, surface_changed=False),
            RouteOutcome.BLOCKED_RESOURCE_CONDITION,
        )
        self.assertEqual(
            closure_route(deferred=False, refresh_can_reopen=False, surface_changed=True),
            RouteOutcome.REROUTE_SURFACE,
        )
        self.assertEqual(
            closure_route(deferred=False, refresh_can_reopen=False, surface_changed=False),
            RouteOutcome.ESTABLISHED_ROUTE,
        )
        self.assertEqual(
            closure_acceptance(required_item_deferred=True, reentry_available=True),
            Acceptance.PARTIAL_NEW_EXECUTION_REQUIRED,
        )
        self.assertEqual(
            closure_acceptance(required_item_deferred=True, reentry_available=False),
            Acceptance.BLOCKED_EXTERNAL_CONDITION,
        )
        self.assertIsNone(closure_acceptance(required_item_deferred=False, reentry_available=True))


if __name__ == "__main__":
    unittest.main()
