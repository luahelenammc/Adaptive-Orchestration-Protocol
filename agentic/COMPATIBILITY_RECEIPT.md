<!-- SPDX-FileCopyrightText: 2026 Lua Helena Moon Martins Cardoso (Moon) -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Federated Agentic Governance — compatibility receipt

**Observed release pair:** 2026-12-01 · **Contract:** `agentic-governance/1` · **Result:** CONFIRMED for the checked commits.

- AOP: [7883e7804bc85ec4e51091e77c7d94c4da9e4cd6](https://github.com/luahelenammc/Adaptive-Orchestration-Protocol/commit/7883e7804bc85ec4e51091e77c7d94c4da9e4cd6), [PR #8](https://github.com/luahelenammc/Adaptive-Orchestration-Protocol/pull/8), validation [PASS](https://github.com/luahelenammc/Adaptive-Orchestration-Protocol/actions/runs/46674062026).
- Moon Source: [58ebda698dfbce354d4e652ae3250468dbb3638c](https://github.com/luahelenammc/Moon-Source/commit/58ebda698dfbce354d4e652ae3250468dbb3638c), [PR #137](https://github.com/luahelenammc/Moon-Source/pull/137), validation [PASS](https://github.com/luahelenammc/Moon-Source/actions/runs/46674478154).

The publication readback fetched both merged manifests and all three schema bodies by commit from GitHub, calculated SHA-256 over their UTF-8 bytes, and compared project/organ identities, supported contract, export/import paths, versions, read-only authority and reciprocal pins. All comparisons passed.

| Schema | SHA-256 |
|---|---|
| AOP resource grant | `34c991a338b444ee2df3eae98dff41c41a135dbc744d8f5c5ef0aaf656b00c61` |
| Source mission envelope | `c9859e1df8f32e2aea61a94e35f08478880cb9661a190f988c2d785cc17c7bae` |
| Source registry | `65bce09b90c41f636d1fb4c5d9e57916188cda3c918161a722b46ac46e84efdd` |

The static manifest's PARTIAL value is the fail-closed offline declaration, not a live compatibility verdict. An immutable receipt is evidence for the observed pair only. Use `python scripts/check_agentic_federation.py --peer` for opt-in read-only current peer verification. An unavailable/incompatible peer still blocks only dependent federation work. This receipt does not certify live transport, scheduling, authorization enforcement, host integration or savings.
