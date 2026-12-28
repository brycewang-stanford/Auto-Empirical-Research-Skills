"""The StatsPAI skill mirror and its marketplace entry."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from _helpers import ROOT

SKILL_DIR = "skills/00-Full-empirical-analysis-skill_StatsPAI"


def _load_checker():
    spec = importlib.util.spec_from_file_location(
        "check_plugin_source", ROOT / "scripts" / "check-plugin-source-location.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestSyncScript(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name)
        self.repo, self.source = base / "repo", base / "source"
        self.local = self.repo / SKILL_DIR
        self.local.mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        (self.local / "README.md").write_text("ours", encoding="utf-8")
        (self.local / "SKILL.md").write_text("old", encoding="utf-8")
        (self.local / "gone.md").write_text("removed upstream", encoding="utf-8")
        (self.source / "references").mkdir(parents=True)
        (self.source / "SKILL.md").write_text("new", encoding="utf-8")
        (self.source / "references" / "a.md").write_text("a", encoding="utf-8")

    def _sync(self) -> int:
        env = dict(os.environ, STATSPAI_SKILL_SOURCE=str(self.source))
        return subprocess.run(
            ["bash", str(ROOT / "scripts" / "sync-statspai-skill.sh")],
            cwd=self.repo, env=env, capture_output=True,
        ).returncode

    def test_mirrors_then_reports_parity(self):
        self.assertEqual(self._sync(), 1)
        files = sorted(
            p.relative_to(self.local).as_posix()
            for p in self.local.rglob("*") if p.is_file()
        )
        self.assertEqual(files, ["README.md", "SKILL.md", "references/a.md"])
        self.assertEqual((self.local / "SKILL.md").read_text(encoding="utf-8"), "new")
        self.assertEqual((self.local / "README.md").read_text(encoding="utf-8"), "ours")
        self.assertEqual(self._sync(), 0)

    def test_source_without_skill_leaves_the_mirror_alone(self):
        (self.source / "SKILL.md").unlink()
        self.assertEqual(self._sync(), 2)
        self.assertEqual((self.local / "SKILL.md").read_text(encoding="utf-8"), "old")


class TestMarketplaceEntry(unittest.TestCase):
    def test_statspai_is_offered_and_every_source_is_accepted(self):
        text = (ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
        names = [p["name"] for p in json.loads(text)["plugins"]]
        self.assertIn("statspai", names)
        self.assertEqual(_load_checker().main(), 0)

    def test_checker_rejects_another_repository(self):
        checker = _load_checker()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "marketplace.json"
            source = dict(checker.REMOTE_RULES["statspai"], url="https://example.com/x.git")
            path.write_text(
                json.dumps({"plugins": [{"name": "statspai", "source": source}]}),
                encoding="utf-8",
            )
            checker.MARKETPLACE = path
            self.assertEqual(checker.main(), 1)


if __name__ == "__main__":
    unittest.main()
