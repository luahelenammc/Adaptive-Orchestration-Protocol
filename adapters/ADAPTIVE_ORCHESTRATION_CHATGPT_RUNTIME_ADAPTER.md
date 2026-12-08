<!-- SPDX-FileCopyrightText: 2026 Lua Helena Moon Martins Cardoso (Moon) -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Adaptive Orchestration ChatGPT Runtime Adapter

*Dated product adapter; subordinate to the model-neutral AOP core*

## Meta

- **adapter version:** 1.0
- **status:** public release candidate with AOP 6.10; not a product integration
- **evidence date:** 2026-12-08
- **authority:** subordinate to the current AOP core and actual user/workspace permissions
- **scope:** ChatGPT Chat and Work, Dots, Codex Cloud/Local, task continuity, connected-app events and resource evidence
- **claim ceiling:** official documentation establishes documented product behavior, not this account's entitlement, configuration, access, successful execution or measured savings

## Evidence classes

Use these labels in a route receipt:

- `DOCUMENTED`: an official product document describes a capability or default.
- `HOST_OBSERVED`: this account, workspace, environment or task visibly exposes it.
- `RUN_VERIFIED`: the authorized operation completed and its result was read back.
- `USER_REPORTED`: Moon or another user reports a state that has not been independently observed.
- `UNKNOWN`: the evidence needed to resolve the state is unavailable, stale or ambiguous.

A document, environment name, selected model, connected-app label or task field is not evidence that a particular operation ran. Keep model, interaction surface, control root, execution harness, locality, environment, task, data location, persistence, capability, authority and evidence distinct when the task materially depends on them. Ordinary tasks need no expanded route record.

## Runtime geometry

| Surface or runtime | Documented affordance | Route boundary |
|---|---|---|
| Chat | Conversation, research and everyday assistance. | Chat can remain the control root when it can complete and verify the work; it does not imply Work or Codex tools. |
| Dot | A proactive assistant with its own cloud computer, connected apps and continuing task context; it can create tasks in Codex Cloud environments. | A Dot's memory or continuing responsibility is not a verified checkpoint, grant, trigger, local-computer permission or completed effect. Review its actual task and activity. |
| Work | Longer, multi-step work and deliverables; connected-app event tasks are available to eligible users and workspaces. | Cloud and local work are distinct. An app connection or event trigger does not authorize every action or prove a task was configured. |
| Codex Cloud | Coding tasks on OpenAI-managed computers in a prepared, published environment. | An environment is reusable setup; each new task has an isolated workspace. Continue the original task to recover its unfinished state. A new task does not recover another task's uncommitted changes. |
| Codex Local | Coding work against local folders and developer tools when exposed and authorized. | Local access is separate from Cloud access. A cloud task does not inherit the user's local files, browser session or device. |
| Codex Cloud (Legacy) | A legacy product experience with separate migration and task history. | Do not equate it with current Codex Cloud, Codex CLI/SDK, Agents API or remote access to a task on the user's computer. |

Before selecting Codex Cloud, observe that the repository and a suitable published environment are available to the task. Environment selection alone does not establish repository access, network access, credentials, dependencies, secrets or permissions. Do not add credentials or create an environment solely to test a routing hypothesis.

## Continuity and locality

Prefer resuming an existing task only when its objective and scope still match, its state is recoverable and intact, its base is current, its mandate remains valid, no conflicting claimant exists and the expected benefit exceeds resume/review costs. Read back the branch and effects before resuming.

OpenAI documents that saved Codex Cloud VM state is recoverable by default for up to seven days after the last turn starts or resumes. This is a VM-state recovery window, not an SLA, durable artifact guarantee or promise that every conversation, credential, browser session or task survives. Commit or preserve accepted work in a durable artifact. If state is lost, recover from verified commits, patches or artifacts and create a superseding task with an explicit checkpoint reference.

Dot access to a local computer is a separate, optional authorization that starts turned off. A Cloud environment cannot be treated as a proxy for that authorization. Likewise, opening Codex remote access to a task on a computer is not the same as executing in an OpenAI-managed Cloud workspace.

## Resource and event boundaries

Usage is account- and workspace-dependent. Current OpenAI documentation describes shared Work/Codex allowances for supported plans while that rollout proceeds; account settings and workspace controls decide the state actually available. Inspect the account's usage surface when numeric admission matters. Do not infer a fixed pool, quota, remaining balance, reset, exchange rate or cost from a model name or product label. Count coordinator work, execution, context transfer, resumption, retries and review qualitatively unless a common measured unit is available; deduplicate any verified shared-pool debit.

Scheduled Work events can respond to supported Gmail, Slack or GitHub activity for eligible accounts. Creating or connecting an app does not create a task, make every event available or authorize its action. Separate `event_received`, `event_eligible`, `mission_admitted` and `external_action`; deduplicate replay by source event and stable unit of work, preserve pause/revocation, and reconcile an uncertain external effect before retry. Codex automations are a separate mechanism. Do not create a schedule, webhook or automation from documentation alone.

## Bounded routing guidance

- Use a direct route when the current root and tools are sufficient; do not add agents, tasks or resources for ceremony.
- Use Codex Cloud for repository work only when the repository, prepared environment, necessary capabilities and authority are observed. Keep the control root responsible for the objective, scope, review and acceptance.
- Use local Work/Codex or separately authorized remote access when the object is on the user's computer. If the required local object is unavailable, report the boundary and preserve the checkpoint instead of implying Cloud has it.
- Use a Dot as a persistent coordinator only within its observed mandate and actual task transport. Bound each delegated mission; distinguish READY, DISPATCHED, ACK, RUNNING, RETURNED and ACCEPTED by evidence. A role label is not proof of transport or execution.
- On denial, explicit refusal, stale base, expired state or uncertain external effects, stop the affected route, preserve valid work and reconcile before a retry. An alternative route needs its own observed capability and authorization.

The Codex Cloud and Dot route is optional. AOP standalone routing and single-run behavior remain available without Dots, Work, Cloud environments, events or a federated collective.

## Official sources consulted on 2026-12-08

1. [Getting started with your dot](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot)
2. [Using Codex Cloud](https://help.openai.com/en/articles/20001545-using-codex-cloud)
3. [ChatGPT Work and Codex](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex)
4. [Understanding ChatGPT and Codex usage limits](https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-usage-limits)
5. [Using Codex with your ChatGPT plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan)
6. [Scheduled tasks in ChatGPT](https://help.openai.com/en/articles/10291617-scheduled-tasks-in-chatgpt)
7. [ChatGPT release notes](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)

Availability, plan rules, interfaces and limits change. Recheck the relevant official source and host state before a material route; a later observation supersedes this dated adapter without changing the AOP core automatically.
