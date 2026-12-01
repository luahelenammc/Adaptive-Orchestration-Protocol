#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Lua Helena Moon Martins Cardoso (Moon)
# SPDX-License-Identifier: Apache-2.0
"""Read-only AOP federation check; peer network access is opt-in."""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/"agentic/federation.json"
def fetch(url):
    req=Request(url,headers={"User-Agent":"AOP-read-only-federation-check/1.0","Accept":"application/json"})
    with urlopen(req,timeout=10) as response:return response.read()
def digest(raw):return hashlib.sha256(raw).hexdigest()
def raw_url(repo,path):return f"https://raw.githubusercontent.com/{repo}/main/{path}"
def require(ok,msg):
    if not ok:raise ValueError(msg)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--peer",action="store_true",help="opt in to a read-only check of the public Moon Source default branch")
    args=parser.parse_args()
    manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
    require(manifest.get("project_id")=="federated-agentic-governance","wrong project_id")
    require(manifest.get("organ_id")=="aop.agentic-orchestration","wrong organ_id")
    require("agentic-governance/1" in manifest.get("contract_versions",[]),"contract version missing")
    require(manifest.get("entrypoint")=="agentic/README.md","entrypoint mismatch")
    require(manifest.get("compatibility_status")=="PARTIAL","staged compatibility must remain PARTIAL")
    require(len(manifest.get("exports",[]))==1,"expected one AOP schema export")
    exported=manifest["exports"][0]
    local_schema=(ROOT/exported["path"]).read_bytes()
    require(exported["sha256"]==digest(local_schema),"local resource schema digest mismatch")
    schema=json.loads(local_schema)
    require(schema.get("$id","").endswith("/"+exported["path"]),"resource schema id/path mismatch")
    require(len(manifest.get("imports",[]))==1,"expected one Source envelope import")
    imported=manifest["imports"][0]
    require(imported.get("authority")=="read_only_reference","peer import must remain read-only")
    require(imported.get("repo")=="luahelenammc/Moon-Source","peer repository mismatch")
    require(imported.get("schema_path")=="agentic/contracts/mission-envelope.schema.json","Source envelope path mismatch")
    require(imported.get("version")=="1.0.0" and len(imported.get("sha256",""))==64,"peer schema must be versioned and pinned")
    if not args.peer:
        print(f"AOP manifest/schema valid ({digest(local_schema)}); compatibility PARTIAL (offline check)")
        return 0
    repo=imported["repo"]
    try:
        peer=json.loads(fetch(raw_url(repo,imported["manifest_path"])))
        require(peer.get("project_id")==manifest["project_id"],"peer project_id mismatch")
        require(peer.get("organ_id")==imported["organ_id"],"peer organ_id mismatch")
        require("agentic-governance/1" in peer.get("contract_versions",[]),"peer contract mismatch")
        peer_export=next(x for x in peer.get("exports",[]) if x.get("path")==imported["schema_path"])
        peer_schema=fetch(raw_url(repo,imported["schema_path"]))
        require(digest(peer_schema)==imported["sha256"]==peer_export.get("sha256"),"peer schema digest mismatch")
        peer_import=next(x for x in peer.get("imports",[]) if x.get("organ_id")==manifest["organ_id"])
        require(peer_import.get("schema_path")==exported["path"],"peer import path does not point to AOP schema")
        require(peer_import.get("version")==exported["version"],"peer import version mismatch")
        require(peer_import.get("sha256")==exported["sha256"],"peer import digest mismatch")
        print(f"CONFIRMED: reciprocal manifests and schema pins match; peer SHA-256 {digest(peer_schema)}")
        return 0
    except (HTTPError,URLError,TimeoutError,OSError,ValueError,KeyError,StopIteration,json.JSONDecodeError) as exc:
        print(f"PARTIAL / PEER_UNAVAILABLE or incompatible: {exc}",file=sys.stderr)
        return 2
if __name__=="__main__":
    try:raise SystemExit(main())
    except (ValueError,KeyError,OSError,json.JSONDecodeError) as exc:
        print(f"local federation manifest/schema invalid: {exc}",file=sys.stderr);raise SystemExit(1)

