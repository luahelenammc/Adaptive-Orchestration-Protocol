<!-- SPDX-FileCopyrightText: 2026 Lua Helena Moon Martins Cardoso (Moon) -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Dual Yield governance

## Purpose and boundary

Dual Yield is an optional extension of AOP's [Adaptive Resource Governance (ARG)](../docs/ADAPTIVE_RESOURCE_GOVERNANCE.md) for a materially constrained, finite shared pool. It addresses two forms of waste: avoidable consumption without an accepted useful delta, and eligible authorized work expiring while capacity remains unused. It does not optimize raw utilization, invent backlog, reduce human reserve automatically, or create work.

It is a policy and proposal method, not an ARG ledger writer, scheduler, background service, provider integration, or production runtime. Existing ARG and per-run Budget Survivability gates remain sovereign. Every proposal still needs existing authorization, capability, verification, and acceptance gates. No new overhead applies to a single run, independent pools, ordinary chat, or standalone agent work.

## Eligibility before economics

A candidate must be an existing, authorized, independent work unit with an identified owner, source/revision, dependencies, route, checkpoint, expected useful delta, bounded scope/cost, duration, and no conflicting claimant or commitment. A source observation with no delta does not erase eligible backlog. If no such work exists, record NO_ELIGIBLE_MISSION and remain idle. Never manufacture tasks to consume a balance.

Preserve AOP's accounting once:

`free = max(0, R - M - O - C - S)`

where R is current-cycle net capacity, M is protected reserve (including any human floor once), O is separately evidenced overhead, C is outstanding commitment, and S is uncertainty margin. Values must share an evidenced pool, cycle, unit, and freshness window. Unknown, stale, contradictory, incomparable, or unauthorized inputs produce no numeric proposal. Do not turn unknown into zero or estimate into telemetry.

## Regimes are policy parameters

The labels below are optional descriptions, not new AOP global states or universal thresholds:

| Regime | Meaning |
|---|---|
| CONSERVE | Protect reserve or pause expansion when evidence or human capacity is pressured. |
| NORMAL | Admit ordinary authorized work through existing gates. |
| UNDERPACE | Consider a small incremental proposal when policy says progress is below pace and eligible work exists. |
| ACCELERATE | Consider bounded additional work only within the authorized ceiling and after ordinary gates. |
| HARVEST | Consider an independent unit that can finish before evidenced expiry/reset, with a checkpoint. |
| HOLD | Missing or stale evidence, pending writer handoff, pause, or incompatible constraints. |

Regimes are selected from explicit pool-owner policy and observed evidence. They do not set numerical targets by themselves. CONSERVE and HOLD take precedence over acceleration. UNDERPACE is not permission to spend. HARVEST is not a reset-time exception to ARG.

## Cycle and writer epochs

Track cycle_id and writer_epoch separately. A confirmed reset can change cycle_id while the same acknowledged writer remains; a writer handoff can change writer_epoch without resetting capacity. Neither event implies the other. On writer handoff, freeze new proposals until the old writer's closing receipt and successor ACK reconcile outstanding/in-flight liabilities. A cycle reset requires a fresh evidenced reading and closure of old-cycle grants; balances and grants never roll over automatically.

Use real CAS if the authoritative ledger has it. A revision number alone is not a lock. Otherwise use ARG's disclosed cooperative-only prepartition/freeze protocol. If pool or writer evidence is unknown/stale, no new numeric proposal can be made.

## Decision and proposal flow

The bundled pure reference model implements conservative decisions:

1. Reject unknown/stale pools, missing writer ACK, invalid accounting, unacknowledged cutover, and invalid or non-independent work.
2. Compute free capacity with the existing ARG equation.
3. Reject work already committed, beyond a caller-provided safe ceiling, beyond available capacity, or unable to finish before an evidenced reset/expiry when a time bound applies.
4. Return NO_ELIGIBLE_MISSION, HOLD, IDLE, or an uncommitted proposal carrying pool, cycle, writer epoch, unit, scope, amount, and expiry.

Only the acknowledged canonical ARG writer may review and issue the proposal. A repeated message/grant ID is idempotent at the writer; proposal generation itself never mutates the ledger.

The model accepts caller-supplied regime/limits rather than embedding a utilization corridor, cadence, reset schedule, account quota, provider cost, or universal forecast. Forecasts and qualitative trends are not telemetry. Do not sum incomparable pools or count a commitment both in observed trend and outstanding commitments.

See the [pure reference implementation and tests](../tests/test_dual_yield.py) and [synthetic example](examples/dual-yield/README.md).

