<!-- SPDX-FileCopyrightText: 2026 Lua Helena Moon Martins Cardoso (Moon) -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Adaptive Resource Governance (ARG)

## Purpose and boundary

Adaptive Resource Governance is a conditional portfolio-level overlay on AOP's existing Budget Survivability Gate. Apply it when recurring demand or multiple consumers share a finite pool and that constraint could materially affect feasible scope, timing, or acceptance, unless authorized oversight explicitly requests an ARG audit. Incidental or immaterial overlap remains `not_applicable`. It coordinates commitments without replacing per-run routing, authorizing execution, or operating the pool.

ARG is deliberately model-neutral. It does not map providers, model names, tiers, account plans, or product prices to resource quantities. An implementation may use an authoritative common unit supplied by its environment. Where no comparable unit exists, ordinary qualitative Budget Survivability remains available, but ARG cannot issue a numeric portfolio grant.

ARG is not an Execution Profile, Run State replacement, setup or operation mode, scheduler, agent, Sprint, or control root. The existing root remains the owner of judgment and convergence. The existing Budget Survivability Gate continues to admit each run and phase. Domain authority, capability floor, explicit Sprint activation, verification, and acceptance remain binding.

## Applicability and status

The `portfolio_governance` receipt is optional under an existing shared resource pool. Its absence is the compatibility path: a single isolated run or independent pools keep the existing single-run behavior. Do not create a portfolio ledger merely because the task is urgent, a profile is conservative, or an executor prefers additional coordination. A user or oversight request can ask for an audit, but that request does not create demand, capacity, grants, or permission to execute.

Each per-run receipt is a read-only snapshot/reference to one authoritative pool ledger, not an independent writable ledger. `ledger_ref` is a generic opaque identifier for that canonical ledger; it contains no URL or credentials. Every run sharing a pool uses the same `ledger_ref` for its current epoch. Only the acknowledged pool writer mutates the canonical ledger. A run-local copy, including its `grants` list, may carry evidence for routing or a proposed request, but it cannot issue a grant. If snapshots disagree, refresh from the canonical ledger or use the conservative unknown/cutover behavior.

| Status | Meaning | Admission effect |
|---|---|---|
| `not_applicable` | No overlapping commitments share this finite pool; no shared-pool evidence exists and the normal run does not depend on portfolio allocation; or observed overlap is immaterial to feasible scope, timing, and acceptance and no authorized oversight audit was requested. | Use the existing Budget Survivability Gate unchanged. |
| `active` | Pool identity and epoch are evidenced; one writer is acknowledged; freshness and the required accounting inputs are sufficient. | A proposed grant may be considered, subject to the existing gate and acceptance requirements. |
| `unknown` | A potentially shared portfolio exists, but a required fact or evidence source is unavailable. | Make no new discretionary portfolio grant. The ordinary gate still governs already-authorized work. |
| `stale` | The evidence is outside its source-defined freshness window or has been invalidated by a material event. | Refresh before a new grant; do not treat old headroom as current. |
| `cutover_pending` | An epoch or writer transition has begun but the closing receipt has not been acknowledged by the successor. | Issue no grant against either epoch until cutover is acknowledged. |

These statuses are intentionally distinct. Unknown or stale capacity does not mean zero capacity; it means no evidenced basis for a new portfolio allocation. It also does not automatically block an already active phase whose authority and ordinary run-level budget posture remain valid.

Keep source observation separate from mission selection. `NO_SOURCE_DELTA` means an adequately checked source had no observed change; it does not make still-authorized backlog ineligible. `NO_ELIGIBLE_MISSION` means no authorized, actionable item meets the current authority, dependency, and resource conditions; retain deferred backlog and its re-entry condition. `PAUSED` work remains paused until an authorized resume, regardless of new headroom, cadence, reset, or source change. These optional portfolio workflow states do not advance work or source cursors and do not prove completion. `NO_SOURCE_DELTA` is not the existing §18 acceptance state `NO_DELTA`.

## Evidence and minimum receipt

Record only the fields needed to govern an actual shared-pool decision. Values should carry a source or basis in the detailed receipt even when a compact Route Card shows only the status and resulting decision.

```yaml
portfolio_governance:
  status: active
  pool_id: shared-pool-a
  ledger_ref: synthetic-pool-ledger-a
  epoch: epoch-03
  writer: coordinator-a
  revision: 12
  write_control: atomic_cas
  allocation_partition: not_required
  observed_at: "2030-01-01T10:00:00Z"
  refresh_rule: source_defined
  accounting:
    unit: synthetic_units
    net_capacity: 100
    protected_reserve: 12
    direct_human_floor: 4
    overhead: 8
    outstanding_commitments: 55
    uncertainty_margin: 5
    free: 20
  grants: []
  reset: unknown
  cutover: none
```

The example is synthetic and is not a provider, plan, pricing, or allowance claim. For each quantity, preserve its evidence basis: observed source reading, explicit pool-owner policy, acknowledged grant, bounded estimate, or `unknown`. A derived value is evidence only when its inputs share the same pool, epoch, unit, and freshness window.

`net_capacity` means current-epoch capacity after confirmed consumption, but before subtracting protected reserve, overhead, outstanding commitments, or the uncertainty margin. If the authoritative source reports only an epoch total, derive net capacity from that total and confirmed consumption in the same epoch. If the source reports a remaining balance that already reflects consumption, use that balance directly; do not subtract consumption twice. If the basis cannot be reconciled, set the relevant field to `unknown`.

`direct_human_floor` is a governed component of `protected_reserve` (`M`), not an extra deduction. The pool owner or authorized policy explicitly sets and documents who may use it and what qualifies as direct human work. It protects capacity for human-directed, interactive or control-root work before background or multi-run allocations. Do not infer a floor from user identity, urgency, or model preference, and do not count the floor twice in the equation. A zero floor must also be explicit.

## Accounting rules

For known, current, comparable values in one pool epoch, let `R` be `net_capacity`, `M` be `protected_reserve`, `O` be `overhead`, `C` be `outstanding_commitments`, and `S` be `uncertainty_margin`:

```text
free = max(0, R - M - O - C - S)
```

- **Protected reserve** is a pool-owner or policy-set amount withheld from new work. It is not spare headroom and cannot be silently consumed to make a proposed grant fit.
- **Overhead** is a separately evidenced buffer for coordination, verification, and retry burden that is not already included in the capacity reading or a commitment. Keep it distinct from the reserve so each has one clear owner and purpose.
- **Uncertainty margin** is a separately evidenced same-unit buffer for measurement, reconciliation, or forecast uncertainty not already covered by overhead. It is not a second copy of the same risk. A zero margin needs an authoritative reading or explicit policy; an unknown required margin means no new numeric grant.
- **Outstanding commitments** include acknowledged grants that are not yet consumed or released, including approved future phases and in-flight work. A proposed or recommended grant does not count as an acknowledged allocation.
- **Consumption** reduces `net_capacity` once and reduces the corresponding outstanding commitment once. Reconcile from a newer source reading instead of applying the same consumption report twice.
- **Release or expiry** frees a commitment only when the writer has evidence that the authorized scope ended or the grant expired. Do not infer release from silence or interruption.

If any necessary input is unknown, stale, contradictory, in a different unit or epoch, or unsupported by an authority that can set it, no new numeric grant is available. Estimates may inform conservative phasing or a qualitative route; they do not become measured capacity. Never translate human review, quality, or rework into invented resource units.

## One writer and grant protocol

There is exactly one acknowledged writer for each pool and epoch, mutating one authoritative pool ledger referenced by all run-local snapshots. Other participants can submit a proposed request or an observed consumption/release receipt, but they cannot independently reserve or grant the same pool. A nested Run State receipt is read-only and cannot be treated as a writable copy of the ledger. If the backing ledger supports atomic compare-and-swap (CAS), the writer checks the expected pool epoch and revision and the ledger rejects stale writes atomically. A revision field in a document by itself is not CAS and is not a lock.

Without CAS, set `write_control: cooperative_only`; one-writer enforcement is cooperative, not technical. Before concurrent work, the pool owner prepartitions non-overlapping caps by run or phase, acknowledges the allocations, and freezes ledger edits until that bounded work stops. Reconcile updates under one writer after the freeze. Disclose that these are cooperative ceilings, not hard caps. If participants cannot reliably honor the partition or freeze, mark the pool `unknown` and issue no new portfolio grant. Do not describe a document, prose protocol, or revision field as a lock.

Each ledger update names the expected `pool_id`, `epoch`, and `revision`. With CAS, the writer rejects an update against an older revision or a different epoch, serializes competing requests, and returns the updated revision with its decision. In cooperative mode, no concurrent ledger edits occur during the freeze; reconcile all reports against the frozen allocation before issuing later grants. Grant identifiers are unique within the epoch so retries are idempotent.

A grant records its identifier, receiving run or phase, bounded work scope, allowed work, intensity ceiling, amount or qualitative envelope, epoch, writer revision, expiry, and state. Include `max_runs` when run count is a meaningful bound. The writer issues it only after the ordinary Budget Survivability Gate passes and the pool has headroom. An expiry is an authoritative time or event, not a guessed reset. A grant is an allocation ceiling, not proof that the work ran or that the full amount was consumed. A later phase needs its own admission if it expands scope or exceeds that ceiling.

Recommended grant states are `proposed`, `granted`, `in_flight`, `consumed`, `released`, and `expired`. `granted` and `in_flight` remain commitments. A writer converts a grant to `consumed` only from a reported or observed use; it records partial consumption and releases only the evidenced remainder. At expiry, an unstarted grant can be released only when non-start is evidenced. An unresolved in-flight grant remains a liability after its expiry until consumption or termination is reconciled; do not recycle it into new headroom. Duplicate receipt IDs do not change the ledger twice.

When a run requires more than one finite pool, record a demand vector and check every pool independently. Each component must fit that pool's free amount, epoch, and authority. Unknown status for any required pool withholds expansion of the dependent work; do not add unlike units into one total, borrow headroom between pools, or call an unverified component zero. A bounded phase that genuinely removes one dependency may be evaluated with a new, smaller demand vector and the ordinary route gates.

## Freshness, cadence, and reset handling

Refresh governance at each new admission and after material grant, consumption, release, interruption, reroute, reset, or cutover evidence. Before expanding a phase or adding parallel work, recheck that the same epoch and current revision still apply.

Honor a source-defined refresh rule when one exists. If no cadence is supplied, do not invent a timer, polling loop, or schedule. Require a fresh authoritative observation at the point of a new grant; if that read is unavailable, use `unknown` or `stale` according to the last evidence and make no new allocation. Cadence describes when evidence is adequate; it does not create an AOP scheduler.

Where a pool defines a work cadence or per-window cap, treat it as an upper bound on useful work admitted or consumed in that window, never a target to fill. It does not create a task schedule, reactivation trigger, or entitlement. Only existing authorized demand can receive a grant. If no eligible demand exists, leave perishable capacity unused; do not manufacture work to spend it near a reset.

A reset boundary is a new epoch only when an authoritative source or pool owner identifies it. A time estimate, apparent increase, or plan label is not proof of a reset or a grant. Before cutover, the outgoing writer stops new admissions and freezes the old epoch. Its closing receipt names the last epoch and revision and records observed capacity, protected reserve, overhead, open commitments, grant IDs, and unresolved liabilities. The successor acknowledges that exact receipt, names the next epoch, and reconciles open claims before issuing new grants. Record the acknowledgement against both epoch IDs and the closing revision.

Until the successor acknowledges the cutover, set `status: cutover_pending`. Do not let two writers issue grants for the same pool, or allow an unacknowledged writer to continue issuing against the old epoch. Unused old capacity and grants do not roll forward automatically. Carry unresolved obligations into the new ledger only when the pool authority confirms how they map; otherwise preserve them as unknown liabilities and withhold that headroom until resolved.

## Decision behavior

ARG narrows which portfolio allocations can be claimed; it does not select a model, change the task's capability floor, decide whether work is acceptable, or choose the control root. Apply the existing fallback order when headroom is insufficient: remove waste, checkpoint or phase, reduce redundant tools or fanout, defer or request additional allowance, then stop with the existing truthful resource outcome when necessary.

When the overlay materially changes a route, the Route Card may add a short `Portfolio budget` line with pool status, grant decision, and the shortest reason. Keep the existing `Budget` outcome visible. Omit the line when ARG is not applicable or does not change the route.

Resource refusal does not create a new AOP route or acceptance state. An optional portfolio ledger may record a skipped item as `DEFERRED_RESOURCE`: no dispatch or grant occurred, the last verified checkpoint is preserved, and neither work nor source cursor advances. Use the existing `WAIT_OR_REQUIRE_ADDITIONAL_ALLOWANCE` when a refresh or later allowance could reopen that item, or `BLOCKED_RESOURCE_CONDITION` when no evidenced resource route is available. After a valid grant dispatches an item but before its executor receipt returns, record `ROUTED_PENDING`. When dispatch changes the execution surface, use the existing `REROUTE_SURFACE` route outcome; otherwise retain the established route decision. The same cursor remains on that item until its actual receipt and verification support advancement. These are optional portfolio workflow/ledger states, not AOP route or acceptance states and not a new global status taxonomy. At closure use §18's existing acceptance vocabulary: required deferred work is `PARTIAL_NEW_EXECUTION_REQUIRED` when re-entry is available, or `BLOCKED_EXTERNAL_CONDITION` when the resource boundary prevents a truthful route. If Sprint is independently active, put the deferred item in its existing `docket.deferred`; ARG never activates Sprint.

When multiple authorized demands compete for a bounded pool, prioritize from evidence about real deadlines, loss from delay, outcome value, cost of waiting, dependency/unblocking effects, and resource/verification cost. Keep the comparison qualitative and auditable; do not collapse these dimensions into an invented scalar utility score. A reset horizon may be one real constraint, but it does not create priority by itself or authorize demand that does not exist.

## Synthetic examples

### Shared pool with known headroom

An abstract pool has `R = 100`, `M = 12`, `O = 8`, `C = 55`, and `S = 5`, all in the same current epoch and synthetic unit. Free headroom is `20`. A proposed grant of `16` can be considered; if acknowledged, commitments become `71` and free headroom becomes `4`. Another request for `6` does not fit. The writer can reject it, split it into a separately admitted phase within the remaining bound, or defer it. It cannot borrow from the reserve or uncertainty margin.

### Unknown reserve during overlapping work

Two phases are known to share a pool, but the reserve is not available from the pool owner. The status is `unknown`; the overlay issues no new portfolio grant. If a current phase already has an acknowledged grant, the normal Budget Survivability Gate still governs that bounded phase. A new sibling phase must wait for an authoritative reserve value or use a non-shared route with its own evidence.

### Reset without acknowledged cutover

An apparent reset is visible, but the old writer has not produced a closing receipt and the successor has not acknowledged it. The status is `cutover_pending`, even if a fresh-looking capacity value appears. No new grant is recorded until the old commitments and new epoch are reconciled. This prevents a single capacity change from being counted both as unused old headroom and as a new grant.

## Limits

ARG is a coordination and evidence protocol, not a guarantee of quota visibility, exact forecasting, resource savings, improved acceptance, or distributed transaction safety. Its guarantees depend on a real shared ledger, an authoritative pool identity, a single writer, and truthful observations. Without those conditions, the safe result is a bounded qualitative route or an explicit unknown state. The protocol makes no account-specific, provider-cost, reset-schedule, or model-efficiency claim.


## Optional Dual Yield extension

The [Dual Yield governance method](../agentic/DUAL_YIELD_GOVERNANCE.md) is an optional proposal layer for eligible work that might otherwise expire unused. It does not change ARG applicability, the free-capacity equation, canonical ledger, writer authority, or per-run admission. The pure reference can decline or propose work, but only the acknowledged pool writer may issue a grant. Unknown/stale evidence, pending writer handoff, manual pause, or incomparable units block numeric proposals. A reset and writer-epoch change are separate events.

The optional [Resource Controller and Cross-runtime Routing reference](../agentic/RESOURCE_CONTROLLER_AND_ROUTING.md) describes bounded roles; it is not a scheduler or provider integration.

