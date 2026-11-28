"""Deterministic, pure reference model for AOP's optional ARG overlay.

This is a contract model, not a host adapter. It has no telemetry, persistence,
scheduler, provider integration, distributed enforcement, or savings model.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime
from decimal import Decimal, DecimalException
from enum import Enum
from typing import Optional


class GovernanceStatus(str, Enum):
    NOT_APPLICABLE = "not_applicable"
    ACTIVE = "active"
    UNKNOWN = "unknown"
    STALE = "stale"
    CUTOVER_PENDING = "cutover_pending"


class WriteControl(str, Enum):
    ATOMIC_CAS = "atomic_cas"
    COOPERATIVE_ONLY = "cooperative_only"
    UNKNOWN = "unknown"


class AllocationPartition(str, Enum):
    NOT_REQUIRED = "not_required"
    PREPARTITIONED = "prepartitioned"
    UNKNOWN = "unknown"


class SourceStatus(str, Enum):
    SOURCE_DELTA = "SOURCE_DELTA"
    NO_SOURCE_DELTA = "NO_SOURCE_DELTA"
    UNKNOWN = "UNKNOWN"


class MissionStatus(str, Enum):
    ELIGIBLE_BACKLOG = "ELIGIBLE_BACKLOG"
    NO_ELIGIBLE_MISSION = "NO_ELIGIBLE_MISSION"
    PAUSED = "PAUSED"
    UNKNOWN = "UNKNOWN"


class Decision(str, Enum):
    AVAILABLE = "AVAILABLE"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    DEFERRED_RESOURCE = "DEFERRED_RESOURCE"
    BLOCKED = "BLOCKED"


class PortfolioWorkflow(str, Enum):
    DEFERRED_RESOURCE = "DEFERRED_RESOURCE"
    ROUTED_PENDING = "ROUTED_PENDING"


class OverlayMode(str, Enum):
    NOT_APPLICABLE = "not_applicable"
    GOVERNANCE = "governance"
    AUDIT_ONLY = "audit_only"


class GrantState(str, Enum):
    GRANTED = "granted"
    IN_FLIGHT = "in_flight"
    CONSUMED = "consumed"
    RELEASED = "released"
    EXPIRED = "expired"


class WriterResult(str, Enum):
    GRANTED = "GRANTED"
    BLOCKED = "BLOCKED"
    DEFERRED_RESOURCE = "DEFERRED_RESOURCE"


class GrantLifecycleResult(str, Enum):
    RELEASED = "RELEASED"
    EXPIRED = "EXPIRED"
    BLOCKED = "BLOCKED"
    DEFERRED_RESOURCE = "DEFERRED_RESOURCE"


class RouteOutcome(str, Enum):
    WAIT_OR_REQUIRE_ADDITIONAL_ALLOWANCE = "WAIT_OR_REQUIRE_ADDITIONAL_ALLOWANCE"
    BLOCKED_RESOURCE_CONDITION = "BLOCKED_RESOURCE_CONDITION"
    REROUTE_SURFACE = "REROUTE_SURFACE"
    ESTABLISHED_ROUTE = "ESTABLISHED_ROUTE"


class Acceptance(str, Enum):
    ACCEPTED = "ACCEPTED"
    ACCEPTED_WITH_RESIDUALS = "ACCEPTED_WITH_RESIDUALS"
    PARTIAL_NEW_EXECUTION_REQUIRED = "PARTIAL_NEW_EXECUTION_REQUIRED"
    BLOCKED_EXTERNAL_CONDITION = "BLOCKED_EXTERNAL_CONDITION"


@dataclass(frozen=True)
class PortfolioReceipt:
    """Normalized read-only snapshot of W3 portfolio_governance."""

    status: GovernanceStatus
    pool_id: Optional[str]
    ledger_ref: Optional[str]
    ledger_resolves: bool
    epoch: Optional[str]
    writer: Optional[str]
    writer_acknowledged: bool
    revision: Optional[int]
    write_control: WriteControl
    allocation_partition: AllocationPartition
    cooperative_freeze_acknowledged: bool
    observed_at: Optional[str]
    refresh_rule: str
    reset: Optional[str]
    fresh: bool
    unit: Optional[str]
    net_capacity: Optional[Decimal]  # R; already net of confirmed consumption
    protected_reserve: Optional[Decimal]  # M; human floor included exactly once
    overhead: Optional[Decimal]  # O
    outstanding_commitments: Optional[Decimal]  # C; acknowledged liabilities
    uncertainty_margin: Optional[Decimal]  # S
    source_status: SourceStatus = SourceStatus.UNKNOWN
    mission_status: MissionStatus = MissionStatus.UNKNOWN


@dataclass(frozen=True)
class BudgetDecision:
    decision: Decision
    available: Optional[Decimal]
    reason: str
    pool_id: Optional[str] = None
    ledger_ref: Optional[str] = None
    epoch: Optional[str] = None
    unit: Optional[str] = None
    writer: Optional[str] = None
    revision: Optional[int] = None
    reset: Optional[str] = None
    write_control: WriteControl = WriteControl.UNKNOWN
    allocation_partition: AllocationPartition = AllocationPartition.UNKNOWN
    cooperative_freeze_acknowledged: bool = False


def _valid_ledger_ref(value: Optional[str]) -> bool:
    """W3 ledger_ref is an opaque identifier, never a URL or credential."""
    return bool(value and value.strip() == value and "://" not in value and not any(c.isspace() for c in value))


def _finite_decimal(value: object) -> bool:
    return isinstance(value, Decimal) and value.is_finite()


def compute_available(
    receipt: PortfolioReceipt, *, pool_id: str, epoch: str, unit: str
) -> BudgetDecision:
    """Compute exact per-pool headroom only from current comparable evidence."""
    if receipt.status is GovernanceStatus.NOT_APPLICABLE:
        return BudgetDecision(Decision.NOT_APPLICABLE, None, "preserve_single_run_path")
    if receipt.status in {
        GovernanceStatus.UNKNOWN,
        GovernanceStatus.STALE,
        GovernanceStatus.CUTOVER_PENDING,
    }:
        return BudgetDecision(Decision.DEFERRED_RESOURCE, None, receipt.status.value)

    if not _valid_ledger_ref(receipt.ledger_ref) or not receipt.ledger_resolves:
        return BudgetDecision(Decision.DEFERRED_RESOURCE, None, "canonical_ledger_unresolved")
    if receipt.pool_id != pool_id or receipt.epoch != epoch or receipt.unit != unit:
        return BudgetDecision(Decision.BLOCKED, None, "pool_epoch_or_unit_mismatch")
    if not receipt.writer or not receipt.writer_acknowledged or receipt.revision is None:
        return BudgetDecision(Decision.DEFERRED_RESOURCE, None, "acknowledged_writer_or_revision_missing")
    if not receipt.fresh or not receipt.observed_at:
        return BudgetDecision(Decision.DEFERRED_RESOURCE, None, "fresh_observation_missing")
    if receipt.write_control is WriteControl.UNKNOWN:
        return BudgetDecision(Decision.DEFERRED_RESOURCE, None, "write_control_unknown")
    if receipt.write_control is WriteControl.ATOMIC_CAS:
        if receipt.allocation_partition is not AllocationPartition.NOT_REQUIRED:
            return BudgetDecision(Decision.BLOCKED, None, "cas_partition_contract_mismatch")
    elif receipt.write_control is WriteControl.COOPERATIVE_ONLY:
        if (
            receipt.allocation_partition is not AllocationPartition.PREPARTITIONED
            or not receipt.cooperative_freeze_acknowledged
        ):
            return BudgetDecision(Decision.DEFERRED_RESOURCE, None, "cooperative_prepartition_or_freeze_missing")

    values = (
        receipt.net_capacity,
        receipt.protected_reserve,
        receipt.overhead,
        receipt.outstanding_commitments,
        receipt.uncertainty_margin,
    )
    if any(value is None for value in values):
        return BudgetDecision(Decision.DEFERRED_RESOURCE, None, "accounting_input_unknown")
    if any(not _finite_decimal(value) for value in values):
        return BudgetDecision(Decision.DEFERRED_RESOURCE, None, "accounting_input_non_finite")
    if any(value < 0 for value in values if isinstance(value, Decimal)):
        return BudgetDecision(Decision.BLOCKED, None, "negative_accounting_input")

    r, m, o, c, s = values
    # free=max(0,R-M-O-C-S). R already reflects confirmed consumption.
    try:
        available = max(Decimal("0"), r - m - o - c - s)  # type: ignore[operator]
    except DecimalException:
        return BudgetDecision(Decision.DEFERRED_RESOURCE, None, "accounting_arithmetic_unavailable")
    if not _finite_decimal(available):
        return BudgetDecision(Decision.DEFERRED_RESOURCE, None, "accounting_arithmetic_non_finite")
    return BudgetDecision(
        Decision.AVAILABLE,
        available,
        "fresh_comparable_pool_epoch_unit",
        receipt.pool_id,
        receipt.ledger_ref,
        receipt.epoch,
        receipt.unit,
        receipt.writer,
        receipt.revision,
        receipt.reset,
        receipt.write_control,
        receipt.allocation_partition,
        receipt.cooperative_freeze_acknowledged,
    )


def arg_overlay_mode(
    *,
    recurring_demand: bool,
    multiple_consumers: bool,
    shared_finite_pool_evidenced: bool,
    material_constraint: bool,
    authorized_oversight_audit: bool = False,
) -> OverlayMode:
    """Apply W3's conditional trigger; audit-only carries no grant authority."""
    if authorized_oversight_audit:
        return OverlayMode.AUDIT_ONLY
    if shared_finite_pool_evidenced and (recurring_demand or multiple_consumers) and material_constraint:
        return OverlayMode.GOVERNANCE
    return OverlayMode.NOT_APPLICABLE


@dataclass(frozen=True)
class GrantRequest:
    grant_id: str
    pool_id: str
    ledger_ref: str
    epoch: str
    reset: Optional[str]
    unit: str
    amount: Decimal
    expires_at: Optional[datetime]
    partition_ref: Optional[str] = None


@dataclass(frozen=True)
class Grant:
    grant_id: str
    pool_id: str
    ledger_ref: str
    epoch: str
    reset: Optional[str]
    unit: str
    amount: Decimal
    writer: str
    revision: int
    expires_at: datetime
    partition_ref: Optional[str] = None
    state: GrantState = GrantState.GRANTED


@dataclass(frozen=True)
class CanonicalLedger:
    """Writer-owned ledger model; run-local receipts are read-only snapshots."""

    pool_id: str
    ledger_ref: str
    epoch: str
    reset: Optional[str]
    writer: str
    revision: int
    grants: tuple[Grant, ...] = ()
    other_commitments: Optional[Decimal] = Decimal("0")
    cooperative_frozen: bool = False

    @property
    def outstanding_commitments(self) -> Optional[Decimal]:
        # A grant is counted once here; in-flight expiry remains a liability.
        if not _finite_decimal(self.other_commitments) or self.other_commitments < 0:
            return None
        if any(not _finite_decimal(g.amount) or g.amount <= 0 for g in self.grants):
            return None
        try:
            grant_liabilities = sum(
                (g.amount for g in self.grants if g.state in {GrantState.GRANTED, GrantState.IN_FLIGHT}),
                Decimal("0"),
            )
            total = self.other_commitments + grant_liabilities
        except DecimalException:
            return None
        return total if _finite_decimal(total) else None


def acknowledge_grant(
    ledger: CanonicalLedger,
    request: GrantRequest,
    *,
    budget: BudgetDecision,
    mode: OverlayMode,
    writer: str,
    expected_revision: int,
    current_revision: int,
    now: datetime,
) -> tuple[WriterResult, CanonicalLedger]:
    """Atomically model one writer update; reject stale snapshots and copies."""
    if mode is OverlayMode.AUDIT_ONLY or mode is OverlayMode.NOT_APPLICABLE:
        return WriterResult.BLOCKED, ledger
    if budget.decision is not Decision.AVAILABLE or not _finite_decimal(budget.available):
        return WriterResult.DEFERRED_RESOURCE, ledger
    if ledger.outstanding_commitments is None:
        return WriterResult.DEFERRED_RESOURCE, ledger
    if any(g.grant_id == request.grant_id for g in ledger.grants):
        return WriterResult.BLOCKED, ledger
    if (
        writer != ledger.writer
        or writer != budget.writer
        or request.pool_id != ledger.pool_id
        or request.ledger_ref != ledger.ledger_ref
        or request.ledger_ref != budget.ledger_ref
        or request.epoch != ledger.epoch
        or request.epoch != budget.epoch
        or request.reset != ledger.reset
        or request.reset != budget.reset
        or request.unit != budget.unit
        or expected_revision != ledger.revision
        or expected_revision != budget.revision
        or current_revision != expected_revision
    ):
        return WriterResult.BLOCKED, ledger
    if budget.write_control is WriteControl.COOPERATIVE_ONLY:
        if not ledger.cooperative_frozen or not request.partition_ref:
            return WriterResult.DEFERRED_RESOURCE, ledger
    if not _finite_decimal(request.amount):
        return WriterResult.BLOCKED, ledger
    if (
        request.amount <= 0
        or request.amount > budget.available
        or request.expires_at is None
        or request.expires_at <= now
        or not _valid_ledger_ref(request.ledger_ref)
    ):
        return WriterResult.BLOCKED, ledger
    try:
        projected_commitments = ledger.outstanding_commitments + request.amount  # type: ignore[operator]
    except DecimalException:
        return WriterResult.DEFERRED_RESOURCE, ledger
    if not _finite_decimal(projected_commitments):
        return WriterResult.DEFERRED_RESOURCE, ledger
    grant = Grant(
        request.grant_id,
        request.pool_id,
        request.ledger_ref,
        request.epoch,
        request.reset,
        request.unit,
        request.amount,
        writer,
        expected_revision + 1,
        request.expires_at,
        request.partition_ref,
    )
    return WriterResult.GRANTED, replace(ledger, revision=ledger.revision + 1, grants=(*ledger.grants, grant))


def snapshot_from_ledger(
    ledger: CanonicalLedger,
    *,
    net_capacity: Decimal,
    protected_reserve: Decimal,
    overhead: Decimal,
    uncertainty_margin: Decimal,
    unit: str = "synthetic_units",
    observed_at: str = "2030-01-01T00:00:00Z",
    fresh: bool = True,
    write_control: WriteControl = WriteControl.ATOMIC_CAS,
    allocation_partition: AllocationPartition = AllocationPartition.NOT_REQUIRED,
) -> PortfolioReceipt:
    """Produce a run-local read-only reference from one ledger revision."""
    return PortfolioReceipt(
        GovernanceStatus.ACTIVE,
        ledger.pool_id,
        ledger.ledger_ref,
        True,
        ledger.epoch,
        ledger.writer,
        True,
        ledger.revision,
        write_control,
        allocation_partition,
        ledger.cooperative_frozen,
        observed_at,
        "source_defined",
        ledger.reset,
        fresh,
        unit,
        net_capacity,
        protected_reserve,
        overhead,
        ledger.outstanding_commitments,
        uncertainty_margin,
    )


def portfolio_workflow(
    *, grant_acknowledged: bool, actually_dispatched: bool, executor_receipt_received: bool
) -> Optional[PortfolioWorkflow]:
    """A proposal is neither a grant nor a routed dispatch."""
    if not grant_acknowledged or not actually_dispatched or executor_receipt_received:
        return None
    return PortfolioWorkflow.ROUTED_PENDING


def deferred_workflow() -> PortfolioWorkflow:
    return PortfolioWorkflow.DEFERRED_RESOURCE


def cursor_after(
    current: int,
    proposed_next: int,
    *,
    executor_receipt_received: bool,
    verified: bool,
    acceptance: Optional[Acceptance],
) -> int:
    """Only actual, verified receipt with an accepting AOP status moves cursor."""
    if (
        executor_receipt_received
        and verified
        and acceptance in {Acceptance.ACCEPTED, Acceptance.ACCEPTED_WITH_RESIDUALS}
    ):
        return proposed_next
    return current


def closure_route(*, deferred: bool, refresh_can_reopen: bool, surface_changed: bool) -> RouteOutcome:
    """Map ARG workflow at closure to the pre-existing AOP route vocabulary."""
    if deferred:
        return (
            RouteOutcome.WAIT_OR_REQUIRE_ADDITIONAL_ALLOWANCE
            if refresh_can_reopen
            else RouteOutcome.BLOCKED_RESOURCE_CONDITION
        )
    return RouteOutcome.REROUTE_SURFACE if surface_changed else RouteOutcome.ESTABLISHED_ROUTE


def closure_acceptance(*, required_item_deferred: bool, reentry_available: bool) -> Optional[Acceptance]:
    if not required_item_deferred:
        return None
    return (
        Acceptance.PARTIAL_NEW_EXECUTION_REQUIRED
        if reentry_available
        else Acceptance.BLOCKED_EXTERNAL_CONDITION
    )


def source_or_mission_can_advance(*, source: SourceStatus, mission: MissionStatus) -> bool:
    """Status observations alone never resolve work or move its cursor."""
    return False


def mission_is_eligible(*, source: SourceStatus, mission: MissionStatus) -> bool:
    """A quiet source does not erase an otherwise eligible authorized backlog."""
    return mission is MissionStatus.ELIGIBLE_BACKLOG


def may_run(*, paused: bool, seconds_since_last_run: int, cadence_seconds: int) -> bool:
    """Cadence is a maximum frequency; no timer or automatic work is created."""
    if paused or cadence_seconds <= 0 or seconds_since_last_run < 0:
        return False
    return seconds_since_last_run >= cadence_seconds


def expire_grant(
    grant: Grant,
    *,
    now: datetime,
    non_start_or_termination_evidenced: bool,
    resource_refresh_current: bool,
) -> tuple[GrantLifecycleResult, Grant]:
    """Expired in-flight work remains a commitment until resolved evidence."""
    if not _finite_decimal(grant.amount) or grant.amount <= 0:
        return GrantLifecycleResult.BLOCKED, grant
    if grant.state is GrantState.IN_FLIGHT:
        return GrantLifecycleResult.BLOCKED, grant
    if grant.state is not GrantState.GRANTED or now < grant.expires_at:
        return GrantLifecycleResult.BLOCKED, grant
    if not non_start_or_termination_evidenced or not resource_refresh_current:
        return GrantLifecycleResult.DEFERRED_RESOURCE, grant
    return GrantLifecycleResult.EXPIRED, replace(grant, state=GrantState.EXPIRED)


def release_grant(
    grant: Grant, *, scope_end_evidenced: bool, resource_refresh_current: bool
) -> tuple[GrantLifecycleResult, Grant]:
    if not _finite_decimal(grant.amount) or grant.amount <= 0:
        return GrantLifecycleResult.BLOCKED, grant
    if grant.state not in {GrantState.GRANTED, GrantState.IN_FLIGHT}:
        return GrantLifecycleResult.BLOCKED, grant
    if not scope_end_evidenced or not resource_refresh_current:
        return GrantLifecycleResult.DEFERRED_RESOURCE, grant
    return GrantLifecycleResult.RELEASED, replace(grant, state=GrantState.RELEASED)


@dataclass(frozen=True)
class IssuerControl:
    active_issuer: str
    pending_cutover_to: Optional[str] = None
    closing_receipt_acknowledged: bool = True

    def can_issue(self, issuer: str) -> bool:
        return self.pending_cutover_to is None and self.closing_receipt_acknowledged and issuer == self.active_issuer

    def request_cutover(self, new_issuer: str) -> Optional["IssuerControl"]:
        if self.pending_cutover_to is not None or new_issuer == self.active_issuer:
            return None
        return replace(self, pending_cutover_to=new_issuer, closing_receipt_acknowledged=False)

    def acknowledge_cutover(self, issuer: str) -> Optional["IssuerControl"]:
        if self.pending_cutover_to != issuer:
            return None
        return IssuerControl(active_issuer=issuer)
