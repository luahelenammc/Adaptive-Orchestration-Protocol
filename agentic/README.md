<!-- SPDX-FileCopyrightText: 2026 Lua Helena Moon Martins Cardoso (Moon) -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Federated Agentic Governance — AOP organ

[Moon Agentic](https://github.com/luahelenammc/Moon-Agentic/blob/main/MOON_AGENTIC.md) owns fleet composition when both origin manifests publish `moon-agentic-composition-succession/1`. Until both are observed, the previous governing method remains in force. AOP retains its routing, ARG, Dual Yield, grant schema and economic ledger authority. The legacy fleet procedure remains an offline compatibility snapshot, not a competing current composition authority. See [compatibility receipt](https://github.com/luahelenammc/Moon-Agentic/blob/main/docs/COMPATIBILITY_RECEIPT.md).

Federated Agentic Governance is a bounded, optional method for systems coordinating persistent or trigger-driven agents across authorized runtimes. It is not a new kernel, hosted service, scheduler, bot, or claim of persistent consciousness.

This AOP organ owns execution orchestration: admission, route selection, economic grants, resource governance, and fallback decisions. The paired [Moon Source organ](https://github.com/luahelenammc/Moon-Source/tree/main/agentic) owns source authority, continuity packets, transport envelopes, registry metadata, checkpoints, return handling, and accountability. Both projects remain independently usable and independently released.

## Start here

1. Use AOP's ordinary [routing protocol](../ADAPTIVE_ORCHESTRATION_PROTOCOL.md) as the control-root method.
2. Activate this organ only when work needs persistence or coordination across authorized triggers or runtimes. Single-run, standalone, and monoagent tasks add no required overhead.
3. Admit work through the existing [ARG overlay](../docs/ADAPTIVE_RESOURCE_GOVERNANCE.md) only when its shared finite-pool condition applies. Dual Yield is an optional decision aid; it never issues a grant.
4. Inspect [federation.json](federation.json) for the declared peer and staged contract status. It cannot grant permission or create a trigger.

## AOP-owned method

- [Dual Yield governance](DUAL_YIELD_GOVERNANCE.md) considers eligible work that could expire while avoiding unproductive execution.
- [Resource controller and cross-runtime method](RESOURCE_CONTROLLER_AND_ROUTING.md) defines RGC duties, fallback, and fleet rollout.
- [Resource grant schema](contracts/resource-grant.schema.json) defines an AOP-owned request or read-only reference to an ARG grant.
- [Synthetic example](examples/dual-yield/README.md) is provider-free.

AOP remains the sole authority for routing and acceptance. ARG remains the AOP authority for canonical resource-ledger mutation. This organ can propose bounded work; only an acknowledged pool writer may grant it under ARG and the ordinary execution gates.

## Federation and compatibility

Contract identifier: agentic-governance/1. AOP owns economic admission and grant semantics. Moon Source owns the transport envelope and continuity semantics. The Source schema is referenced by stable path and URI in federation.json; it is not copied or treated as locally authoritative.

Staging status is PARTIAL / PEER_UNAVAILABLE until the matching Source manifest and envelope schema are published on its default branch and a read-only compatibility check confirms them. Local/offline AOP use remains available. No automatic cross-repository writes, downloads, polling, or execution are implied. See the [Source envelope schema](https://github.com/luahelenammc/Moon-Source/blob/main/agentic/contracts/mission-envelope.schema.json).

A valid JSON packet, registry entry, or schema is not authorization, identity proof, a signature, a grant, or a trigger. External data is input to validate, never trusted instruction. If a peer is unavailable or incompatible, continue AOP-only work and block only the dependent federated step; preserve checkpoints.

## Claim ceiling

This is a protocol and deterministic reference model. It does not connect to provider telemetry, enforce host limits, operate an agent fleet, or measure savings/effectiveness. A skill package download does not install a native skill.

Created by Lua Helena Moon Martins Cardoso (Moon), with AI-assisted coauthorial development by Áurion. [License and attribution](../LICENSING.md).

