#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Lua Helena Moon Martins Cardoso (Moon)
# SPDX-License-Identifier: Apache-2.0
"""Validate AOP identity, package members, content hashes and skill references."""
from __future__ import annotations
import hashlib, json, re, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CORE="ADAPTIVE_ORCHESTRATION_PROTOCOL.md"
ADAPTERS=["adapters/ADAPTIVE_ORCHESTRATION_ASTRA_ADAPTER.md","adapters/ADAPTIVE_ORCHESTRATION_GPT6_SOL_LUNA_ADAPTER.md","adapters/ADAPTIVE_ORCHESTRATION_GPT6_TERRA_ADAPTER.md","adapters/ADAPTIVE_ORCHESTRATION_GROK_BOT_ADAPTER.md","adapters/ADAPTIVE_ORCHESTRATION_CHATGPT_RUNTIME_ADAPTER.md"]
GOVERNANCE_DOCS=["docs/ADAPTIVE_RESOURCE_GOVERNANCE.md","docs/ARG_REGRESSION_DESIGN.md"]
AGENTIC_FILES=["agentic/README.md","agentic/federation.json","agentic/DUAL_YIELD_GOVERNANCE.md","agentic/RESOURCE_CONTROLLER_AND_ROUTING.md","agentic/contracts/resource-grant.schema.json","agentic/examples/dual-yield/README.md","agentic/examples/dual-yield/synthetic-pool.json"]
MEMBERS=[CORE,*ADAPTERS,*GOVERNANCE_DOCS,*AGENTIC_FILES]
EXPECTED={CORE:"6.10",ADAPTERS[0]:"2.1",ADAPTERS[1]:"2.2",ADAPTERS[2]:"1.1",ADAPTERS[3]:"1.2",ADAPTERS[4]:"1.0"}
errors=[]
def need(ok,msg):
 if not ok: errors.append(msg)
core=(ROOT/CORE).read_text(encoding="utf-8")
need("https://github.com/luahelenammc/Adaptive-Orchestration-Protocol" in core,"core canonical repository metadata missing")
need("remains independently versioned" in core and "6.10 is a candidate" in core,"independent version metadata missing")
need("6.9 is the latest accepted public release; 6.10 is a candidate under review" in core,"candidate/current release distinction is missing")
need("Public Release Candidate · Version 6.10" in core,"core candidate title mismatch")
need("public release candidate" in core,"core candidate status is missing")
need("Use Adaptive Orchestration Protocol 6.10 (public release candidate)." in core,"attached-use version prompt is stale")
need("pending merge/readback" not in core,"core retains candidate merge status")
need("Adaptive Orchestration Protocol 6.3 is the current public release" not in core,"stale 6.3 current-release claim")
need("Adaptive Orchestration remains independently versioned at 6.3" not in core,"stale 6.3 lifecycle claim")
for path,version in EXPECTED.items():
 text=(ROOT/path).read_text(encoding="utf-8")
 version_lines=[line for line in text.splitlines()[:45] if "version" in line.casefold() or "adapter" in line.casefold()]
 need(any(version in line for line in version_lines), f"version marker missing or changed: {path}")
 need("MOON-SOURCE-PUBLIC-STAMP" not in text, f"Moon Source ownership stamp remains in standalone artifact: {path}")
need("https://github.com/luahelenammc/Moon-Source/blob/main/portables/adaptive-orchestration/ADAPTIVE_ORCHESTRATION_PROTOCOL.md" not in core,"core points to old canonical path")
need("### Copy-Safe Link Transport" in core and "final user-visible report" in core and "one per line" in core and "independently resolve relevant locators" in core,"copy-safe transport contract missing")
need("### Adaptive Resource Governance (ARG) overlay" in core and "ledger_ref" in core and "free = max(0, R - M - O - C - S)" in core,"ARG core contract missing")
need("DEFERRED_RESOURCE" in core and "ROUTED_PENDING" in core and "NO_SOURCE_DELTA" in core and "NO_ELIGIBLE_MISSION" in core,"ARG workflow contract missing")
grok=(ROOT/ADAPTERS[3]).read_text(encoding="utf-8")
need("### Conditional Adaptive Resource Governance mapping" in grok and "ledger_ref" in grok and "free = max(0, R - M - O - C - S)" in grok,"Grok conditional ARG mapping missing")
chatgpt=(ROOT/ADAPTERS[4]).read_text(encoding="utf-8")
need("Official sources consulted on 2026-12-08" in chatgpt and "DOCUMENTED" in chatgpt and "HOST_OBSERVED" in chatgpt and "RUN_VERIFIED" in chatgpt,"ChatGPT runtime evidence boundary missing")
need("each new task has an isolated workspace" in chatgpt and "Do not infer a fixed pool" in chatgpt,"ChatGPT runtime geometry or resource boundary missing")
provenance=json.loads((ROOT/"PROVENANCE.json").read_text(encoding="utf-8"))
need(provenance["protocol_version"]==EXPECTED[CORE],"root provenance protocol version mismatch")
need(provenance.get("release_status")=="release_candidate","root provenance candidate status mismatch")
need(provenance["adapter_versions"]["grok_bot"]==EXPECTED[ADAPTERS[3]],"root provenance Grok adapter version mismatch")
need(provenance["adapter_versions"].get("chatgpt_runtime")==EXPECTED[ADAPTERS[4]],"root provenance ChatGPT adapter version mismatch")
citation=(ROOT/"CITATION.cff").read_text(encoding="utf-8")
need('version: "6.9"' in citation and "date-released: 2026-12-01" in citation,"citation release metadata mismatch")
need("candidate" not in citation and "pending merge" not in citation,"citation retains candidate status")
readme=(ROOT/"README.md").read_text(encoding="utf-8")
need("## Current release set" in readme and "| [AOP core](ADAPTIVE_ORCHESTRATION_PROTOCOL.md) | 6.9 |" in readme,"README core version mismatch")
need("| [Grok Bot adapter](adapters/ADAPTIVE_ORCHESTRATION_GROK_BOT_ADAPTER.md) | 1.2 |" in readme,"README Grok adapter version mismatch")
need("## Candidate under review" in readme and "6.10" in readme and "ChatGPT Runtime adapter" in readme,"README candidate metadata is missing")
need("Candidate version 6.8" not in readme and "pending merge" not in readme,"README retains candidate status")
skill=(ROOT/"skills/moon-adaptive-orchestration/SKILL.md").read_text(encoding="utf-8")
need("Copy-Safe Link Transport" in skill,"skill does not project copy-safe transport")
need("Adaptive Resource Governance overlay" in skill and "canonical ledger" in skill,"skill does not project conditional ARG")
need("moon-adaptive-orchestration" in skill,"skill slug missing")
if (ROOT/"downloads/adaptive-orchestration-protocol.zip").exists():
 with zipfile.ZipFile(ROOT/"downloads/adaptive-orchestration-protocol.zip") as z:
  need(z.namelist()==sorted(MEMBERS),"composite ZIP member set/order differs from contract")
  for name in MEMBERS:
   need(z.read(name)==(ROOT/name).read_bytes(),f"composite ZIP bytes differ: {name}")
  need("docs/ADAPTIVE_RESOURCE_GOVERNANCE.md" in z.namelist() and "docs/ARG_REGRESSION_DESIGN.md" in z.namelist(),"composite ZIP omits linked ARG documents")
if (ROOT/"downloads/skills/moon-adaptive-orchestration.zip").exists():
 with zipfile.ZipFile(ROOT/"downloads/skills/moon-adaptive-orchestration.zip") as z:
  names=set(z.namelist())
  base="moon-adaptive-orchestration/"
  required={base+"SKILL.md",base+"references/PROVENANCE.json",base+"LICENSE-CC-BY-4.0.txt",base+"references/ADAPTIVE_ORCHESTRATION_PROTOCOL.md",*(base+"references/"+p for p in ADAPTERS),*(base+"references/"+p for p in GOVERNANCE_DOCS)}
  need(required<=names,"skill ZIP is missing a declared reference, provenance or license")
  provenance=json.loads(z.read(base+"references/PROVENANCE.json"))
  need(provenance["source_version"]==EXPECTED[CORE],"skill provenance version mismatch")
  need(provenance.get("release_status")=="release_candidate","skill provenance candidate status mismatch")
  need(z.read(base+"SKILL.md")== (ROOT/"skills/moon-adaptive-orchestration/SKILL.md").read_bytes(),"skill frontend bytes differ")
  for path in MEMBERS:
   need(z.read(base+"references/"+path)==(ROOT/path).read_bytes(),f"skill reference bytes differ: {path}")
  for path,digest in provenance["included_reference_sha256"].items():
   need(base+path in names,f"skill provenance points to missing package path: {path}")
   if base+path in names: need(hashlib.sha256(z.read(base+path)).hexdigest()==digest,f"skill reference hash mismatch: {path}")
if errors:
 print("AOP validation failed:")
 for err in errors: print("- "+err)
 raise SystemExit(1)
print("AOP identity, versions, compatibility metadata, ZIP members and skill provenance validated")

# Agentic contract staging is intentionally honest until the peer is on its default branch.
manifest=json.loads((ROOT/"agentic/federation.json").read_text(encoding="utf-8"))
need(manifest["project_id"]=="federated-agentic-governance","agentic project ID mismatch")
need(manifest["organ_id"]=="aop.agentic-orchestration","agentic organ ID mismatch")
need("agentic-governance/1" in manifest["contract_versions"],"agentic contract version mismatch")
need(manifest["compatibility_status"]=="PARTIAL","unpublished peer must remain staged")
need(manifest["imports"][0]["authority"]=="read_only_reference" and len(manifest["imports"][0]["sha256"])==64,"Source envelope must be a pinned read-only reference")
for path in AGENTIC_FILES:
    need((ROOT/path).is_file(),f"missing agentic package member: {path}")

