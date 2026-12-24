"""Tests for scripts/check-catalog-coverage.py (disk vs catalog/skills.json)."""

from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from _helpers import load_module

coverage = load_module("scripts/check-catalog-coverage.py", "aers_check_catalog_coverage")

# Shipped as bare .md files until the 2026-07-22 layout normalization, now
# regular cataloged collections (see build-provenance.py).
NORMALIZED_2026_07_22 = (
    "19-CuellarC05-vera-economic-intelligence",
    "21-claesbackman-AI-research-feedback",
    "30-zirui-song-claude-skills",
    "37-IlanStrauss-ai-skills",
)


class TestCatalogCoverage(unittest.TestCase):
    def _run(self, on_disk, in_catalog):
        with tempfile.TemporaryDirectory() as tmp:
            skills = Path(tmp) / "skills"
            skills.mkdir()
            for name in on_disk:
                (skills / name).mkdir()
            catalog = Path(tmp) / "skills.json"
            catalog.write_text(
                json.dumps({"collections": [{"id": n} for n in in_catalog]}),
                encoding="utf-8",
            )
            out = io.StringIO()
            with patch.object(coverage, "SKILLS_DIR", skills), \
                    patch.object(coverage, "CATALOG", catalog), \
                    contextlib.redirect_stdout(out), \
                    contextlib.redirect_stderr(io.StringIO()):
                rc = coverage.main()
        return rc, out.getvalue()

    def test_disk_and_catalog_agree(self):
        rc, _ = self._run(["01-a", "02-b"], ["01-a", "02-b"])
        self.assertEqual(rc, 0)

    def test_folder_missing_from_catalog_fails(self):
        rc, out = self._run(["01-a", "02-b"], ["01-a"])
        self.assertEqual(rc, 1)
        self.assertIn("02-b", out)

    def test_catalog_entry_missing_on_disk_fails(self):
        rc, out = self._run(["01-a"], ["01-a", "02-b"])
        self.assertEqual(rc, 1)
        self.assertIn("02-b", out)

    def test_normalized_collection_dropped_from_catalog_fails(self):
        for name in NORMALIZED_2026_07_22:
            with self.subTest(name=name):
                rc, out = self._run(["01-a", name], ["01-a"])
                self.assertEqual(rc, 1)
                self.assertIn(name, out)


if __name__ == "__main__":
    unittest.main()
