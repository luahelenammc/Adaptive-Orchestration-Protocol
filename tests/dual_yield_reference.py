# SPDX-FileCopyrightText: 2026 Lua Helena Moon Martins Cardoso (Moon)
# SPDX-License-Identifier: Apache-2.0
"""Pure, provider-free Dual Yield proposal model; never mutates ARG ledger."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import Literal

Decision = Literal["PROPOSE", "HOLD", "IDLE", "NO_ELIGIBLE_MISSION"]
Regime = Literal["CONSERVE", "NORMAL", "UNDERPACE", "ACCELERATE", "HARVEST", "HOLD"]

@dataclass(frozen=True)
class PoolSnapshot:
    pool_id: str
    cycle_id: str
    writer_epoch: str
    unit: str
    status: str
    writer_acknowledged: bool
    write_control: str
    prepartitioned_and_frozen: bool
    observed_at: str
    fresh_for_seconds: int
    net_capacity: Decimal | None
    protected_reserve: Decimal | None
    overhead: Decimal | None
    outstanding_commitments: Decimal | None
    uncertainty_margin: Decimal | None
    reset_at: str | None = None
    cutover_pending: bool = False

@dataclass(frozen=True)
class Mission:
    mission_id: str
    scope_ref: str
    unit: str
    amount: Decimal | None
    estimated_duration_seconds: int | None
    authorized: bool
    independent: bool
    eligible: bool
    paused: bool = False
    already_committed: bool = False

@dataclass(frozen=True)
class Proposal:
    decision: Decision
    reason: str
    regime: Regime | None
    pool_id: str | None = None
    cycle_id: str | None = None
    writer_epoch: str | None = None
    unit: str | None = None
    mission_id: str | None = None
    scope_ref: str | None = None
    amount: Decimal | None = None
    expires_at: str | None = None
    free: Decimal | None = None

def _valid_number(value: Decimal | None) -> bool:
    return value is not None and value.is_finite() and value >= 0

def _time(value: str | None) -> datetime | None:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00")) if value else None
        return parsed if parsed and parsed.tzinfo else None
    except (ValueError, AttributeError):
        return None

def _hold(reason: str, regime: Regime = "HOLD") -> Proposal:
    return Proposal("HOLD", reason, regime)

def evaluate_proposal(pool: PoolSnapshot, mission: Mission | None, *, regime: Regime,
                      safe_ceiling: Decimal | None, now: datetime | None = None) -> Proposal:
    """Return an uncommitted proposal. Only the canonical ARG writer can grant."""
    now = now or datetime.now(timezone.utc)
    if pool.status != "active" or pool.cutover_pending:
        return _hold("pool_unknown_stale_or_cutover")
    if not pool.pool_id or not pool.cycle_id or not pool.writer_epoch or not pool.unit:
        return _hold("pool_identity_or_epoch_missing")
    if not pool.writer_acknowledged:
        return _hold("writer_not_acknowledged")
    if pool.write_control not in {"atomic_cas", "cooperative_only"}:
        return _hold("write_control_unknown")
    if pool.write_control == "cooperative_only" and not pool.prepartitioned_and_frozen:
        return _hold("cooperative_freeze_missing")
    observed = _time(pool.observed_at)
    if observed is None or pool.fresh_for_seconds <= 0:
        return _hold("freshness_evidence_invalid")
    age = (now - observed).total_seconds()
    if age < 0 or age > pool.fresh_for_seconds:
        return _hold("pool_snapshot_stale")
    values = (pool.net_capacity, pool.protected_reserve, pool.overhead,
              pool.outstanding_commitments, pool.uncertainty_margin)
    if not all(_valid_number(v) for v in values):
        return _hold("accounting_unknown_invalid_or_negative")
    if mission is None:
        return Proposal("NO_ELIGIBLE_MISSION", "no_existing_candidate", regime)
    if not mission.eligible or not mission.authorized or not mission.independent:
        return Proposal("NO_ELIGIBLE_MISSION", "mission_not_eligible_authorized_and_independent", regime)
    if mission.paused:
        return _hold("manual_pause_preserved")
    if mission.already_committed:
        return Proposal("IDLE", "mission_already_committed", regime)
    if regime in {"HOLD", "CONSERVE"}:
        return _hold("policy_holds_expansion", regime)
    if mission.unit != pool.unit:
        return _hold("unit_mismatch", regime)
    if mission.amount is None or not _valid_number(mission.amount) or mission.amount <= 0:
        return _hold("mission_amount_unknown_invalid_or_nonpositive", regime)
    if safe_ceiling is None or not _valid_number(safe_ceiling) or safe_ceiling <= 0:
        return _hold("safe_ceiling_unknown_invalid_or_nonpositive", regime)
    free = max(Decimal(0), pool.net_capacity - pool.protected_reserve - pool.overhead
               - pool.outstanding_commitments - pool.uncertainty_margin)
    if mission.amount > safe_ceiling or mission.amount > free:
        return Proposal("IDLE", "proposal_exceeds_safe_ceiling_or_free_capacity", regime, free=free)
    expiry = None
    if pool.reset_at is not None:
        reset = _time(pool.reset_at)
        if reset is None or reset <= now:
            return _hold("reset_time_unknown_or_elapsed", regime)
        if mission.estimated_duration_seconds is None or mission.estimated_duration_seconds <= 0:
            return _hold("duration_unknown_for_reset_bound", regime)
        if now.timestamp() + mission.estimated_duration_seconds > reset.timestamp():
            return Proposal("IDLE", "mission_cannot_finish_before_evidenced_reset", regime, free=free)
        expiry = reset.isoformat()
    elif regime == "HARVEST":
        return _hold("harvest_requires_evidenced_expiry", regime)
    return Proposal("PROPOSE", "eligible_within_policy_and_evidenced_envelope", regime,
                    pool.pool_id, pool.cycle_id, pool.writer_epoch, pool.unit,
                    mission.mission_id, mission.scope_ref, mission.amount, expiry, free)

