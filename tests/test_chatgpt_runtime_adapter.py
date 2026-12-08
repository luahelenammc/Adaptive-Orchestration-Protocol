# SPDX-FileCopyrightText: 2026 Lua Helena Moon Martins Cardoso (Moon)
# SPDX-License-Identifier: Apache-2.0
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "adapters/ADAPTIVE_ORCHESTRATION_CHATGPT_RUNTIME_ADAPTER.md"


class ChatGPTRuntimeAdapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = ADAPTER.read_text(encoding="utf-8")

    def test_dated_adapter_and_evidence_classes_are_present(self):
        for marker in ("adapter version:** 1.0", "2026-12-08", "DOCUMENTED", "HOST_OBSERVED", "RUN_VERIFIED", "USER_REPORTED", "UNKNOWN"):
            with self.subTest(marker=marker):
                self.assertIn(marker, self.text)

    def test_dot_work_and_codex_are_separate_runtimes(self):
        for marker in ("A Dot's memory", "ChatGPT Work", "Codex Cloud", "Codex Local", "Codex Cloud (Legacy)"):
            with self.subTest(marker=marker):
                self.assertIn(marker, self.text)
        self.assertIn("each new task has an isolated workspace", self.text)
        self.assertIn("new task does not recover another task's uncommitted changes", self.text)

    def test_locality_continuity_and_resource_unknowns_are_not_inferred(self):
        for marker in ("Local access is separate from Cloud access", "not an SLA", "Do not infer a fixed pool", "UNKNOWN", "reconcile an uncertain external effect before retry"):
            with self.subTest(marker=marker):
                self.assertIn(marker, self.text)

    def test_official_sources_are_recorded(self):
        for source in ("20001530", "20001545", "20001275", "20001625", "11369540", "10291617", "6825453"):
            with self.subTest(source=source):
                self.assertIn(source, self.text)


if __name__ == "__main__":
    unittest.main()
