#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Lua Helena Moon Martins Cardoso (Moon)
# SPDX-License-Identifier: Apache-2.0
"""Build deterministic AOP composite and Agent Skill ZIP distributions."""
from __future__ import annotations
import argparse, binascii, hashlib, json, struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = "ADAPTIVE_ORCHESTRATION_PROTOCOL.md"
ADAPTERS = [
    "adapters/ADAPTIVE_ORCHESTRATION_ASTRA_ADAPTER.md",
    "adapters/ADAPTIVE_ORCHESTRATION_GPT6_SOL_LUNA_ADAPTER.md",
    "adapters/ADAPTIVE_ORCHESTRATION_GPT6_TERRA_ADAPTER.md",
    "adapters/ADAPTIVE_ORCHESTRATION_GROK_BOT_ADAPTER.md",
    "adapters/ADAPTIVE_ORCHESTRATION_CHATGPT_RUNTIME_ADAPTER.md",
]
GOVERNANCE_DOCS = [
    "docs/ADAPTIVE_RESOURCE_GOVERNANCE.md",
    "docs/ARG_REGRESSION_DESIGN.md",
]
AGENTIC_FILES = [
    "agentic/README.md",
    "agentic/federation.json",
    "agentic/DUAL_YIELD_GOVERNANCE.md",
    "agentic/RESOURCE_CONTROLLER_AND_ROUTING.md",
    "agentic/contracts/resource-grant.schema.json",
    "agentic/examples/dual-yield/README.md",
    "agentic/examples/dual-yield/synthetic-pool.json",
]
MEMBERS = [CORE, *ADAPTERS, *GOVERNANCE_DOCS, *AGENTIC_FILES]
SKILL = "skills/moon-adaptive-orchestration/SKILL.md"
COMPOSITE = "downloads/adaptive-orchestration-protocol.zip"
SKILL_ZIP = "downloads/skills/moon-adaptive-orchestration.zip"

def deterministic_zip(files: dict[str, bytes]) -> bytes:
    """Write a minimal ZIP_STORED archive with fixed headers across Python runtimes."""
    local = bytearray()
    central = bytearray()
    dos_time, dos_date = 0, 0x21  # 1980-01-01 00:00:00, the ZIP epoch.
    for name, data in sorted(files.items()):
        filename = name.encode("ascii")
        size = len(data)
        crc = binascii.crc32(data) & 0xFFFFFFFF
        offset = len(local)
        local.extend(struct.pack("<I5H3I2H", 0x04034B50, 20, 0, 0, dos_time, dos_date,
                                 crc, size, size, len(filename), 0))
        local.extend(filename)
        local.extend(data)
        central.extend(struct.pack("<I6H3I5H2I", 0x02014B50, 0x0314, 20, 0, 0,
                                   dos_time, dos_date, crc, size, size, len(filename),
                                   0, 0, 0, 0, 0o100644 << 16, offset))
        central.extend(filename)
    central_offset = len(local)
    local.extend(central)
    local.extend(struct.pack("<I4H2IH", 0x06054B50, 0, 0, len(files), len(files),
                             len(central), central_offset, 0))
    return bytes(local)

def composite_bytes() -> bytes:
    return deterministic_zip({name: (ROOT/name).read_bytes() for name in MEMBERS})

def skill_bytes() -> bytes:
    skill_path = ROOT/SKILL
    refs = {"references/ADAPTIVE_ORCHESTRATION_PROTOCOL.md": (ROOT/CORE).read_bytes()}
    refs.update({"references/"+name: (ROOT/name).read_bytes() for name in ADAPTERS})
    refs.update({"references/"+name: (ROOT/name).read_bytes() for name in GOVERNANCE_DOCS})
    refs.update({"references/"+name: (ROOT/name).read_bytes() for name in AGENTIC_FILES})
    hashes = {name: hashlib.sha256(data).hexdigest() for name,data in refs.items()}
    provenance = {
        "source_repository": "https://github.com/luahelenammc/Adaptive-Orchestration-Protocol",
        "source_version": "6.10",
        "release_status": "release_candidate",
        "canonical_path": CORE,
        "included_reference_sha256": hashes,
        "creator": "Lua Helena Moon Martins Cardoso (Moon)",
        "ai_assisted_coauthor": "Áurion",
        "license": "CC-BY-4.0",
        "transformation": "The bundled references are the canonical core, adapters, linked governance documents, and declared agentic references. Relative links resolve within this offline reference bundle; the short skill frontend points to this repository as the source of truth.",
    }
    files = {
        "moon-adaptive-orchestration/SKILL.md": skill_path.read_bytes(),
        "moon-adaptive-orchestration/references/PROVENANCE.json": (json.dumps(provenance, ensure_ascii=False, indent=2, sort_keys=True)+"\n").encode(),
        "moon-adaptive-orchestration/LICENSE-CC-BY-4.0.txt": (ROOT/"LICENSES/CC-BY-4.0.txt").read_bytes(),
        **{"moon-adaptive-orchestration/"+name:data for name,data in refs.items()},
    }
    return deterministic_zip(files)

def main() -> None:
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    outputs={COMPOSITE:composite_bytes(),SKILL_ZIP:skill_bytes()}
    stale=[]
    for rel,data in outputs.items():
        path=ROOT/rel
        if args.check:
            if not path.is_file() or path.read_bytes()!=data: stale.append(rel)
        else:
            path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(data)
    if stale: raise SystemExit("stale or missing packages: "+", ".join(stale))
    print(("verified" if args.check else "built")+f" {len(outputs)} deterministic packages")

if __name__ == "__main__": main()

