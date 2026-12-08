# SPDX-License-Identifier: Apache-2.0
"""Pure synthetic route and multipool proposal checks; no host calls or writer."""
from decimal import Decimal
from arg_reference import compute_available, Decision

def route(*, direct=False, available=False, authorized=False, environment=False,
          cloud=False, fallback=False, fallback_authorized=False, refusal=False,
          uncertain_effect=False, sprint_explicit=False):
    if refusal or uncertain_effect:
        return "RECONCILE", False
    if direct:
        return "DIRECT", sprint_explicit
    if available and authorized and (not cloud or environment):
        return "CANDIDATE", sprint_explicit
    if fallback and fallback_authorized:
        return "FALLBACK_CANDIDATE", sprint_explicit
    return "HOLD", False

def continuity(*, compatible, recoverable, base_current, mandate, conflict,
               durable, same_task=True, verified_checkpoint=True):
    if not mandate or conflict or not base_current or not compatible:
        return "RECONCILE"
    if compatible and recoverable and same_task and verified_checkpoint:
        return "RESUME"
    return "RECOVER_DURABLE" if durable and verified_checkpoint else "HOLD"

def locality_access(*, requested, observed, authorized):
    return requested == observed and authorized

def salvage(verified, required, *, uncertain_effect=False, refusal=False):
    remaining = set(required) - set(verified)
    return ("RECONCILE" if uncertain_effect or refusal else "REENTER" if remaining else "ACCEPT", remaining)

def multipool(bindings, receipts, debits, *, independent_pairs=(), eligible=True):
    """Read-only proposal over canonical pools. Bindings: route -> observed pool or None.
    Debits: (route, stable debit ID, Decimal amount), same ID within a pool = replay.
    Each receipt retains its own epoch/unit/writer; no cross-unit total is returned.
    Different pools need pairwise independence evidence; ambiguous branches hold.
    Amounts are incremental, not already reflected in R/O/C/S.
    """
    if not eligible:
        return {}
    groups, out = {}, {}
    for surface, debit_id, amount in debits:
        pool = bindings.get(surface)
        if not pool or pool not in receipts:
            out[surface] = ("HOLD_UNKNOWN_POOL", None)
            continue
        group = groups.setdefault(pool, {})
        if not debit_id or not isinstance(amount, Decimal) or not amount.is_finite() or amount < 0:
            group[None] = None
        elif debit_id in group and group[debit_id] != amount:
            group[None] = None
        else:
            group[debit_id] = amount
    # Unresolved overlap is not independence. An independently proven third pool can proceed.
    pairs = {frozenset(x) for x in independent_pairs}
    known = set(groups)
    unknown = {"unresolved-route:" + k for k in out}
    for pool, items in groups.items():
        if None in items:
            out[pool] = ("HOLD_CONFLICTING_DEBIT", None)
            continue
        if any(frozenset((pool, other)) not in pairs for other in (known | unknown) - {pool}):
            out[pool] = ("HOLD_OVERLAP", None)
            continue
        receipt = receipts[pool]
        budget = compute_available(receipt, pool_id=pool, epoch=receipt.epoch, unit=receipt.unit)
        if budget.decision != Decision.AVAILABLE:
            out[pool] = ("HOLD_RESOURCE", None)
            continue
        total = sum(items.values(), Decimal(0))
        out[pool] = ("PROPOSE" if total <= budget.available else "HOLD_CAPACITY", total)
    return out

def resource_fallback(*, source_pool, target_pool, independence, authorized, target_admitted):
    return bool(source_pool and target_pool and source_pool != target_pool and independence
                and authorized and target_admitted)
