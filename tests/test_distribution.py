"""Check exported public files and standalone installation, without a host app."""
import ast
from pathlib import Path
import posixpath
import re
import tempfile
import unittest
from zipfile import ZipFile

from scripts.package_release import build


class DistributionTests(unittest.TestCase):
    def test_project_map_links_and_functions_resolve_in_source_zip(self):
        root = Path(__file__).resolve().parents[1]
        version = (root / "VERSION").read_text(encoding="ascii").strip()
        docs = f"agent-governance-{version}/docs"
        with tempfile.TemporaryDirectory() as directory:
            source, _ = build(Path(directory))
            with ZipFile(source) as archive:
                page = archive.read(f"{docs}/PROJECT_MAP.md").decode("utf-8")
                functions = set()
                for label, link in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", page):
                    with self.subTest(link=link, label=label):
                        target = posixpath.normpath(posixpath.join(docs, link))
                        self.assertIn(target, archive.namelist())
                        symbol = re.fullmatch(r"`(\w+)\(\)`", label)
                        if symbol:
                            module = ast.parse(archive.read(target), filename=target)
                            names = {n.name for n in module.body if isinstance(n, ast.FunctionDef)}
                            self.assertIn(symbol[1], names)
                            functions.add(symbol[1])
                self.assertTrue({"render_guide", "project_amendment", "run_phase", "build"} <= functions)

    def test_reproducible_archives_and_private_history_exclusion(self):
        root = Path(__file__).resolve().parents[1]
        version = (root / "VERSION").read_text(encoding="ascii").strip()
        with tempfile.TemporaryDirectory() as directory:
            first = build(Path(directory) / "first")
            second = build(Path(directory) / "second")
            for left, right in zip(first, second):
                self.assertEqual(left.read_bytes(), right.read_bytes())
            with ZipFile(first[0]) as archive:
                names = archive.namelist()
                self.assertTrue(any(name.endswith("/LICENSE") for name in names))
                for path in (
                    "GOVERNANCE.json",
                    "methods/README.md",
                    "methods/low-level-contract/METHOD.md",
                    "methods/low-level-contract/examples/frame-decoder.md",
                    "methods/low-level-contract/examples/car-startup.md",
                ):
                    with self.subTest(path=path):
                        archived = f"agent-governance-{version}/{path}"
                        self.assertIn(archived, names)
                        self.assertEqual(archive.read(archived), (root / path).read_bytes())
                self.assertTrue(any(
                    name.endswith("/.github/workflows/release.yml")
                    for name in names
                ))
                for name in names:
                    self.assertFalse("/.git/" in name or "PREFLIGHT" in name or "REVIEW_003" in name)
                    self.assertNotIn("__pycache__", name)
                    self.assertNotIn("..", Path(name).parts)
            with ZipFile(first[1]) as archive:
                self.assertEqual(set(archive.namelist()), {
                    "project-governance-bootstrap/SKILL.md",
                    "project-governance-bootstrap/scripts/check_governance.py",
                    "project-governance-bootstrap/references/GOVERNANCE.json",
                    "project-governance-bootstrap/LICENSE",
                    "project-governance-bootstrap/references/UNIVERSAL_PROJECT_GOVERNANCE_GUIDE.md",
                })
