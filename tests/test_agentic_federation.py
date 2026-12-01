# SPDX-FileCopyrightText: 2026 Lua Helena Moon Martins Cardoso (Moon)
# SPDX-License-Identifier: Apache-2.0
"""Offline, deterministic federation manifest contract checks."""
import hashlib,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class FederationManifestTests(unittest.TestCase):
 def test_contract_identity_and_staged_status(self):
  m=json.loads((ROOT/"agentic/federation.json").read_text(encoding="utf-8"))
  self.assertEqual(m["project_id"],"federated-agentic-governance")
  self.assertEqual(m["organ_id"],"aop.agentic-orchestration")
  self.assertEqual(m["contract_versions"],["agentic-governance/1"])
  self.assertEqual(m["compatibility_status"],"PARTIAL")
 def test_aop_schema_is_pinned_by_manifest(self):
  m=json.loads((ROOT/"agentic/federation.json").read_text(encoding="utf-8"))
  raw=(ROOT/"agentic/contracts/resource-grant.schema.json").read_bytes()
  self.assertEqual(m["exports"][0]["sha256"],hashlib.sha256(raw).hexdigest())
 def test_peer_import_is_versioned_pinned_and_read_only(self):
  m=json.loads((ROOT/"agentic/federation.json").read_text(encoding="utf-8"))
  ref=m["imports"][0]
  self.assertEqual(ref["authority"],"read_only_reference")
  self.assertEqual(ref["version"],"1.0.0")
  self.assertEqual(ref["sha256"],"c9859e1df8f32e2aea61a94e35f08478880cb9661a190f988c2d785cc17c7bae")
 def test_manifest_cannot_create_permission_or_trigger(self):
  m=json.loads((ROOT/"agentic/federation.json").read_text(encoding="utf-8"))
  self.assertNotIn("permissions",m)
  self.assertNotIn("trigger",m)
if __name__=="__main__":unittest.main()

