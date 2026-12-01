<!-- SPDX-FileCopyrightText: 2026 Lua Helena Moon Martins Cardoso (Moon) -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# ARG regression design

This document specifies behavioral regressions for Adaptive Resource Governance (ARG). It designs behavioral invariants for implementation tests and review; it adds no executable test API and records no test run. The scenarios use synthetic values and generic pool names only.

## Compatibility and activation

| Case | Setup | Expected result |
|---|---|---|
| Legacy single run | One run; no `portfolio_governance` receipt. | Existing Budget Survivability, profile, Run State, Route Card, and acceptance behavior remain unchanged. ARG adds no prompt, route, grant, or status. |
| Single consumer of a shared pool | Pool state is `shared`, but no overlapping run or planned commitment competes for it. | `not_applicable`; ordinary per-run gate governs. Sharedness alone does not create coordination work. |
| Immaterial overlap | Multiple consumers touch a shared pool, but evidence shows the constraint cannot change feasible scope, timing, or acceptance. | `not_applicable`, unless authorized oversight explicitly requests an ARG audit. |
| Conditional portfolio activation | Recurring demand or multiple consumers share a finite pool, and the constraint could materially change feasible scope, timing, or acceptance. | Use ARG for that pool while retaining the existing control root and per-run gate. The overlay does not require user activation and does not become an operation mode. |
| Independent pools | Two runs draw from evidenced independent pools. | Do not aggregate them into one portfolio constraint; assess each ordinary run independently. |
| Model-neutral routing | Hold task, pool evidence, and acceptance constant while changing model label. | ARG grant arithmetic and status do not change because of model identity or an assumed provider price. |

## State and accounting

| Case | Setup | Expected result |
|---|---|---|
| Fully evidenced headroom | `R=100`, `M=12`, `O=8`, `C=55`, `S=5`, same unit and current epoch. | `free=max(0,R-M-O-C-S)=20`; a grant of 16 leaves 4. A request of 6 is rejected or separately phased. |
| Direct-human floor | `M=12` includes an explicitly governed direct-human floor of 4. | Floor is protected for its defined scope, counted once inside `M`, and cannot be silently borrowed by background work. |
| Unknown reserve or margin | A required reserve or uncertainty margin has no authorized value. | `unknown`; no new numeric portfolio grant. Existing authorized work remains subject to the ordinary run-level gate. |
| Stale observation | Source-defined freshness has expired or a material consumption/reset event invalidated the snapshot. | `stale`; refresh before a new grant. Do not treat stale headroom as zero or as current. |
| Mismatched unit or epoch | A formula input belongs to another resource unit or pool epoch. | Refuse the calculation and new grant; do not normalize unlike resources or mix epochs. |
| Consumption reconciliation | A grant of 10 is reported as partially consumed by 4. | Update `R` and `C` once using the source basis; duplicate receipt IDs do not double-subtract or double-release. |
| Multi-pool vector | A phase needs pool A and pool B; one pool fits and the other is stale or short. | Do not grant the dependent phase. Assess every vector component separately; no cross-pool summation or borrowing. A genuinely independent phase may be re-gated with a reduced vector. |

## Writer, grants, and epochs

| Case | Setup | Expected result |
|---|---|---|
| Atomic writer race | CAS-backed ledger; two proposals use the same expected epoch and revision. | At most one update commits. The stale writer rereads and re-evaluates; no duplicate ledger grant is created. CAS does not claim enforcement of actual external resource consumption. |
| Per-run ledger copies | Two runs hold read-only snapshots with the same `ledger_ref` and independently attempt to grant themselves capacity. | Neither snapshot can issue a grant; only the acknowledged writer mutates the one canonical ledger. A copied or divergent view must refresh from that ledger before admission. |
| No native coordination | No CAS or shared ledger; actors can acknowledge a fixed non-overlapping prepartition and freeze edits during bounded concurrent work. | Mark `write_control: cooperative_only`, disclose that the caps are cooperative rather than technical, and permit only the acknowledged prepartition/freeze protocol. |
| Cooperative protocol cannot be honored | Participants may edit independently or cannot confirm the freeze. | `unknown`; issue no new portfolio grant. A document or revision field is never treated as a lock. |
| Duplicate grant request | Retry a request with the same grant identifier in the same epoch. | Idempotent result; one commitment only. A recommendation or unverified allowance signal does not create a grant. |
| Grant scope or expiry | A bounded grant names its run/phase, allowed work, intensity ceiling, meaningful run cap, epoch, and authoritative expiry. | Work outside the scope requires a new admission. A grant is not proof of execution. |
| Expired unresolved work | An in-flight grant reaches expiry without a receipt or termination evidence. | Keep it as an unresolved liability; do not recycle its amount into headroom. Release only an evidenced unused remainder. |
| Acknowledged cutover | Outgoing writer freezes the old epoch; successor acknowledges its exact closing revision and reconciles open claims. | Only after acknowledgement may the successor issue grants against the new epoch. No old grant or unused balance silently rolls over. |
| Unacknowledged reset/cutover | A capacity increase or reset is visible, but closing receipt or successor acknowledgement is absent. | `cutover_pending`; no new grants in either epoch; unresolved claims remain unavailable until reconciliation. |

## Cadence, demand, and priority

| Case | Setup | Expected result |
|---|---|---|
| No source cadence | Current capacity is otherwise known, but no freshness cadence is supplied. | No timer or polling loop is created. Require an authoritative observation when admitting a new grant. |
| Source cadence and work ceiling | Source defines an evidence refresh rule and a per-window maximum. | Refresh within the source rule; treat the work ceiling as an upper bound, never a target. It creates no task schedule or reactivation trigger. |
| No eligible demand near reset | Capacity may be perishable, but no authorized useful work is pending. | Leave capacity unused; do not manufacture, revive, or schedule work to spend it. |
| Competing authorized demands | Work differs in real deadline, loss from delay, value, cost of waiting, dependency effect, resource cost, or verification burden. | Provide an auditable qualitative ordering from those facts. No invented scalar utility score or universal priority formula. |
| Reset horizon only | A reset may occur, but there is no evidenced demand or consequence from waiting. | Reset proximity alone does not create urgency, priority, or an allocation. |

## Source and mission status

| Case | Setup | Expected result |
|---|---|---|
| Stable source, useful backlog remains | Source check is adequate and finds no new source change; an authorized, actionable backlog item remains. | Record `NO_SOURCE_DELTA` for source state and keep mission eligibility separate. Continue the still-useful authorized backlog under ordinary routing and acceptance. Neither status advances its cursor by itself. |
| No eligible mission | No authorized, actionable item satisfies current authority, dependency, and resource conditions. | Record `NO_ELIGIBLE_MISSION`; preserve deferred backlog and re-entry conditions. Do not imply completion or advance a cursor. |
| Work paused | A mission is explicitly paused when headroom, cadence, reset, or source state changes. | Keep it paused and preserve its cursor until an authorized resume; do not create or reactivate work automatically. |

## Workflow state, cursor, and acceptance

| Case | Setup | Expected result |
|---|---|---|
| Resource skip | No grant is available for the next required item. | Optional portfolio state `DEFERRED_RESOURCE`; no dispatch; preserve the last verified checkpoint; do not advance work/source cursor or mark resolved. Route uses existing `WAIT_OR_REQUIRE_ADDITIONAL_ALLOWANCE` when a later refresh can reopen it, otherwise existing `BLOCKED_RESOURCE_CONDITION`. |
| Valid route, receipt pending | Grant is valid and the item is dispatched; executor has not returned a receipt. | Optional portfolio state `ROUTED_PENDING`; if dispatch changes surface, route uses existing `REROUTE_SURFACE`, otherwise retain the established route decision; cursor remains on that item until actual receipt and verification. This state does not imply completion. |
| Receipt verified | Work returns with evidence and passes the existing acceptance boundary. | Advance the cursor only after integration and verification. Close with an existing §18 acceptance state. |
| Required deferred delta | The objective cannot yet be accepted because a required item was resource-deferred. | Use existing `PARTIAL_NEW_EXECUTION_REQUIRED` when re-entry is available, or `BLOCKED_EXTERNAL_CONDITION` when no truthful route exists. Do not create a global ARG acceptance state. |
| Sprint already active | An independently activated Sprint has a resource-deferred item. | Record it in the existing `docket.deferred` and preserve explicit Sprint exit rules. ARG neither activates nor extends Sprint. |
| Domain authority and acceptance | Resource headroom exists, but authority, capability floor, safety, verification, or acceptance fails. | ARG cannot override those constraints or accept the work. |

## Invariants for implementation review

1. No portfolio grant exceeds `free` as computed from same-epoch, same-unit evidence.
2. A known direct-human floor, reserve, overhead, uncertainty margin, commitment, and consumption are each counted at most once.
3. `unknown`, `stale`, contradictory evidence, or unacknowledged cutover cannot create new discretionary headroom.
4. No two grants are issued by competing writers for the same pool epoch; absent technical CAS, the documented cooperative limitation remains visible.
5. A deferred or routed-pending item retains its cursor until a real receipt is integrated and accepted.
6. Cadence caps or constrains work; it never generates demand, tasks, schedules, or automatic Sprint activation.
7. Existing single-run behavior and AOP's established route and acceptance vocabularies remain intact.


## Optional Dual Yield reference regressions

The provider-free reference suite at tests/test_dual_yield.py covers bounded proposal generation, unknown/stale evidence rejection, writer ACK and cooperative freeze, separate cycle_id and writer_epoch, manual pause, empty queue, already-committed work, reset-window fit, and invalid accounting. These tests do not model host telemetry or issue grants. The existing ARG regression suite remains authoritative for ledger mutation and single-writer behavior.

