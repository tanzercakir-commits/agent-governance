"""Offline checks for the distributed guide and the task-start command."""
from contextlib import redirect_stdout
import hashlib
from importlib import import_module
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts.build_guide import GUIDE, snapshot

checker = import_module("skills.project-governance-bootstrap.scripts.check_governance")
ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/project-governance-bootstrap"
MANIFEST = ROOT / "GOVERNANCE.json"
OLD = b"# Universal Project Governance Bootstrap Guide\n\n## 1. Start\nReview.\n## 2. End\n"


class SnapshotTests(unittest.TestCase):
    def test_distributed_baselines_and_embedded_checker_match_the_source(self):
        guide = (ROOT / GUIDE).read_bytes()
        body, footer = guide.rsplit(b"\n## Agent Governance snapshot\n\n```json\n", 1)
        data = MANIFEST.read_bytes()
        self.assertEqual(footer, data + b"```\n")
        self.assertEqual((SKILL / "references/GOVERNANCE.json").read_bytes(), data)
        self.assertIn(b"```python\n" + Path(checker.__file__).read_bytes() + b"```", body)
        record = checker.read_manifest(io.BytesIO(data))
        self.assertEqual(record["version"], (ROOT / "VERSION").read_text().strip())
        self.assertEqual(record["rules_sha256"], hashlib.sha256(body).hexdigest())
        self.assertIn("1C", record["sections"])
        self.assertIn("22", record["sections"])
        self.assertEqual(snapshot(guide, record["version"]), data)
        with self.assertRaises(ValueError):
            snapshot(guide + b"unrecorded change\n", record["version"])

    def test_old_source_can_be_fingerprinted_without_running_its_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / GUIDE).write_bytes(OLD)
            (root / "VERSION").write_text("0.1.1\n")
            data = subprocess.check_output([sys.executable, "-B", ROOT / "scripts/build_guide.py",
                                            "--snapshot-from", root])
            self.assertEqual(json.loads(data)["version"], "0.1.1")
            self.assertEqual(json.loads(data)["rules_sha256"], hashlib.sha256(OLD).hexdigest())
            self.assertEqual(set(root.iterdir()), {root / GUIDE, root / "VERSION"})

    def test_headings_in_examples_are_data_and_duplicate_ids_are_rejected(self):
        example = b"````markdown\n```text\n## 3. Example\n```\n````\n"
        data = json.loads(snapshot(OLD + example, "1.0.0"))
        self.assertEqual(list(data["sections"]), ["1", "2"])
        self.assertEqual(data["sections"]["2"], hashlib.sha256(b"## 2. End\n" + example).hexdigest())
        for invalid in (b"## 1. Duplicate\n", b"```text\n"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                snapshot(OLD + invalid, "1.0.0")


class StartupTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.baseline = self.root / ".governance/agent-governance.json"
        self.baseline.parent.mkdir()
        self.adopted = snapshot(OLD, "0.2.0")
        self.baseline.write_bytes(self.adopted)

    def run_offline(self, candidate, expected_exit):
        path = self.root / "candidate.json"
        path.write_bytes(candidate)
        output = io.StringIO()
        with patch.object(checker, "build_opener") as network, redirect_stdout(output):
            code = checker.main(["--baseline", str(self.baseline), "--against", str(path)])
            network.assert_not_called()
        self.assertEqual(code, expected_exit)
        self.assertEqual(self.baseline.read_bytes(), self.adopted)
        return json.loads(output.getvalue())

    def test_same_version_detects_added_changed_and_removed_sections(self):
        updated = OLD.split(b"## 2.")[0] + b"New rule.\n## 1B. Daily work\n"
        result = self.run_offline(snapshot(updated, "0.2.0"), 1)
        self.assertEqual(result["status"], "REVIEW")
        self.assertEqual(result["added"], ["1B"])
        self.assertEqual(result["changed"], ["1"])
        self.assertEqual(result["removed"], ["2"])
        self.assertTrue(result["rules_changed"])

    def test_version_only_and_preamble_changes_are_visible(self):
        version = self.run_offline(snapshot(OLD, "0.3.0-dev"), 1)
        self.assertEqual(version["status"], "REVIEW")
        self.assertFalse(version["rules_changed"])
        preamble = self.run_offline(snapshot(OLD.replace(b"\n\n", b"\nNew rule.\n"), "0.2.0"), 1)
        self.assertTrue(preamble["rules_changed"])
        self.assertEqual(preamble["changed"], [])

    def test_installed_command_uses_default_baseline_without_writes(self):
        local = self.baseline.parent / "check_governance.py"
        local.write_bytes(Path(checker.__file__).read_bytes())
        result = subprocess.check_output([sys.executable, "-I", "-B", ".governance/check_governance.py",
                                          "--against", self.baseline], cwd=self.root)
        self.assertEqual(json.loads(result)["status"], "MATCH")
        self.assertEqual(json.loads(result)["source"], "snapshot")
        self.assertEqual(set(local.parent.iterdir()), {local, self.baseline})
        self.assertEqual(self.baseline.read_bytes(), self.adopted)

    def test_corrupt_or_unsupported_data_cannot_match(self):
        for raw in (b"{}", b"\xff", self.adopted + b" " * checker.LIMIT,
                    self.adopted.replace(b"/v1", b"/v2"),
                    self.adopted.replace(b'"version":', b'"version": "0.2.0", "version":'),
                    self.adopted.replace(b'"1": "', b'"1": "invalid'),
                    self.adopted.replace(b'"0.2.0"', b'null')):
            with self.subTest(prefix=raw[:60]):
                self.assertEqual(self.run_offline(raw, 2)["status"], "UNKNOWN")

    def test_single_bounded_read_and_unavailable_upstream(self):
        response = io.BytesIO(self.adopted)
        response.status = 200
        with patch.object(checker, "build_opener") as opener:
            request = opener.return_value.open
            request.side_effect = [response, TimeoutError("private details")]
            for expected_code, status in ((0, "MATCH"), (2, "UNKNOWN")):
                output = io.StringIO()
                with redirect_stdout(output):
                    self.assertEqual(checker.main(["--baseline", str(self.baseline)]), expected_code)
                self.assertEqual(json.loads(output.getvalue())["status"], status)
                self.assertNotIn("private details", output.getvalue())
                request.assert_called_once_with(
                    "https://raw.githubusercontent.com/tanzercakir-commits/agent-governance/main/GOVERNANCE.json",
                    timeout=5)
                request.reset_mock()

    def test_missing_baseline_is_never_filled_from_upstream(self):
        missing = self.root / "missing.json"
        output = io.StringIO()
        with patch.object(checker, "build_opener") as opener, redirect_stdout(output):
            self.assertEqual(checker.main(["--baseline", str(missing)]), 2)
            opener.assert_not_called()
        self.assertEqual(json.loads(output.getvalue())["stage"], "baseline")
        self.assertFalse(missing.exists())
