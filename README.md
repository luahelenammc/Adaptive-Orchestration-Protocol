<!-- SPDX-FileCopyrightText: 2026 Lua Helena Moon Martins Cardoso (Moon) -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Adaptive Orchestration Protocol

**Use each model, execution surface and unit of reasoning where it helps the whole task reach an accepted result.**

Adaptive Orchestration Protocol (AOP) is a standalone, model-neutral method for routing AI work. It separates the control root, execution surface, model capability, behavioral fit, decision commitment, reasoning effort and delegation topology. It preserves continuity, evidence, convergence and acceptance while minimizing total work to an accepted state.

AOP originated in [Moon Source](https://github.com/luahelenammc/Moon-Source) and now has its own canonical source, version history, adapters and release packages. AOP is the operational orchestration architecture of the Moon Source Governance Architecture, alongside Moon Source (context and source governance) and Moon Agentic (federated agentic governance). Each retains its own release authority and independent usability. AOP is not an OpenAI policy, a model, a native feature or a promise that a runtime exposes particular tools.

## 🌌 The Moon AI ecosystem

Five independently usable public architectures with complementary roles. Moon Source, AOP and Moon Agentic form a closely integrated governance family. Follow the path that fits your task; combine them selectively, without treating the family as a mandatory stack.

- 🌙 **[Moon Source](https://github.com/luahelenammc/Moon-Source)** — context, source authority and continuity.
- 🧭 **[Moon Cortex](https://github.com/luahelenammc/Moon-Cortex)** — applied domain systems for concrete needs.
- ⚙️ **[AOP](https://github.com/luahelenammc/Adaptive-Orchestration-Protocol)** — model-neutral orchestration across available models, tools and execution surfaces. **← You are here**
- 🕸️ **[Moon Agentic](https://github.com/luahelenammc/Moon-Agentic)** — federated agentic governance (foundation candidate).
- 🔮 **[PRISMA](https://github.com/luahelenammc/PRISMA)** — documentary reconstruction and clearly labeled perspective and persona exploration.

[See how the five relate](ECOSYSTEM.md).

<!-- MOON-AI-ECOSYSTEM-BOOTSTRAP -->
**New to the Moon AI ecosystem?** Use the [Personalized AI Setup Bootstrap](https://github.com/luahelenammc/Moon-Cortex/blob/main/AI_ECOSYSTEM_BOOTSTRAP.md) for a clear introduction to the five architectures and recommendations grounded in your own available context.
<!-- /MOON-AI-ECOSYSTEM-BOOTSTRAP -->

## First use

Read the [canonical protocol](ADAPTIVE_ORCHESTRATION_PROTOCOL.md#first-use) before a task where routing choices matter. Give its instructions to the AI or compatible agent handling the work. The protocol uses only capabilities, tools, permissions and workers actually exposed by that environment; it does not create access to them.

For straightforward work, the core asks for a proportional placement pass. For sustained or high-cost work, it keeps a competent control root, routes reducible bulk to sufficient available execution, tests uncertain behavior when acceptance depends on it, resolves high-leverage commitments before dependent work scales, and closes with evidence. Version 6.6 also evaluates collaborative fit of the control root and avoidable human rework, with conditional recovery from behavioral drift. See the [Collaborative Fit regression review](docs/COLLABORATIVE_FIT_REGRESSION_2026-11-24.md). Version 6.7 adds copy-safe link transport for manual cross-surface handoffs and evidence verification at postflight. Version 6.8 added conditional portfolio governance. Version 6.9 adds an optional, bounded agentic governance organ and Dual Yield reference while preserving single-run semantics and the explicit Sprint gate. The [full body](ADAPTIVE_ORCHESTRATION_PROTOCOL.md) defines the operative rules and claim limits.

## Current release set

| Artifact | Version | Role |
|---|---:|---|
| [AOP core](ADAPTIVE_ORCHESTRATION_PROTOCOL.md) | 6.9 | Sole semantic authority |
| [Astra adapter](adapters/ADAPTIVE_ORCHESTRATION_ASTRA_ADAPTER.md) | 2.1 | Optional strategy and dated model-family calibration |
| [GPT-6 Sol/Luna adapter](adapters/ADAPTIVE_ORCHESTRATION_GPT6_SOL_LUNA_ADAPTER.md) | 2.2 | Dated executor, delegation and product-boundary calibration |
| [GPT-6.1 Terra adapter](adapters/ADAPTIVE_ORCHESTRATION_GPT6_TERRA_ADAPTER.md) | 1.1 | Dated visual, computer-use and coding calibration |
| [Grok Bot adapter](adapters/ADAPTIVE_ORCHESTRATION_GROK_BOT_ADAPTER.md) | 1.2 | Persistent-agent, source-freshness, ARG and federated governance mapping |

Adapters are optional and subordinate. The core remains usable without any model-specific adapter. Model, product, API, availability, pricing and allowance claims are dated evidence and must be rechecked when they could change a material route.

## Candidate under review

| Candidate artifact | Version | Scope |
|---|---:|---|
| [AOP core](ADAPTIVE_ORCHESTRATION_PROTOCOL.md) | 6.10 | Candidate; preserves the 6.9 routing laws and adds a dated runtime adapter |
| [ChatGPT Runtime adapter](adapters/ADAPTIVE_ORCHESTRATION_CHATGPT_RUNTIME_ADAPTER.md) | 1.0 | Dot, Work, Codex Cloud/Local, continuity, event and evidence boundaries |

The current accepted release remains 6.9 until independent postflight and release acceptance. Candidate packages are review artifacts, not a native ChatGPT integration or an installed skill.

## Optional agentic governance

[Moon Agentic](https://github.com/luahelenammc/Moon-Agentic/blob/main/MOON_AGENTIC.md) owns shared fleet composition when both origin manifests publish the matching succession marker. AOP retains the resource-grant schema, ARG, Dual Yield and ordinary routing; standalone AOP does not depend on federation.

The [Federated Agentic Governance organ](agentic/README.md) adds bounded methods for persistent or cross-runtime coordination. AOP owns execution routing and economic grant semantics; Moon Source owns source continuity and transport. ARG and Dual Yield remain conditional. The offline manifest is deliberately conservative (`PARTIAL`); the [published compatibility receipt](agentic/COMPATIBILITY_RECEIPT.md) records the verified release pair (`CONFIRMED`). Recheck live peers before a dependent federation action.

## Downloads

- [Composite protocol ZIP](downloads/adaptive-orchestration-protocol.zip) contains the core, five adapters, two linked ARG documents, and essential agentic organ documentation and contracts.
- [moon-adaptive-orchestration Agent Skill ZIP](downloads/skills/moon-adaptive-orchestration.zip) preserves the existing skill slug and includes the core, five adapters, both linked ARG documents, and essential agentic organ documentation and contracts for offline use. A source update does not install or replace a native skill automatically.
- [Release and projection procedure](docs/RELEASE_AND_PROJECTIONS.md) describes package checks and downstream compatibility.

The files above are generated from this repository. Their member lists, hashes, references and deterministic build are checked by the included scripts and CI workflow.

## Identity, authorship and license

Human creator and editorial authority: **Lua Helena Moon Martins Cardoso (Moon)**. Development included AI-assisted coauthorial work by **Áurion**; Áurion is not represented as a legal human copyright holder. Origin and migration details are in the [changelog](CHANGELOG.md) and [compatibility record](docs/MIGRATION_AND_COMPATIBILITY.md).

Protocol documentation, adapters and metadata are licensed under **CC BY 4.0**. Build and validation scripts are licensed under **Apache-2.0**. See [LICENSING.md](LICENSING.md), [NOTICE](NOTICE), [third-party notices](THIRD_PARTY_NOTICES.md) and the unmodified legal texts in [LICENSES](LICENSES/).

- [Professional context](https://www.luahelena.com.br/ia/?lang=en)
- [Moon Source context](https://www.luahelena.com.br/moonsource/?lang=en)
- [Moon Source repository](https://github.com/luahelenammc/Moon-Source)


**Optional collective work:** [Deliberation-to-execution routing](agentic/README.md#optional-deliberation-to-execution-route) explains when to keep PRISMA deliberation simulated, delegate actual work with AOP, or coordinate persistent agents through Moon Agentic.
