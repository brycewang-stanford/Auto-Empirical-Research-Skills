"""Tests for scripts/build-router-dist.py (the WorkBuddy / CodeBuddy router bundle)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from _helpers import load_module

rd = load_module("scripts/build-router-dist.py")

ROUTER = """---
name: auto-empirical-research-skills
description: router
---

# Router

Use this root skill when the full repository is installed.

## Workflow

1. Route.
"""

FILES = {
    "SKILL.md": ROUTER,
    "README.md": "readme\n",
    "LICENSE": "license\n",
    "skills/00-core/SKILL.md": "---\nname: core\n---\nThen load skills/10-ext/a/SKILL.md.\n",
    "skills/10-ext/a/SKILL.md": "---\nname: a\n---\nSee ../b/SKILL.md and ./SKILL.md.\n",
    "skills/10-ext/b/SKILL.md": "---\nname: b\n---\nbody\n",
    "skills/10-ext/b/nested/skill.md": "lower-case variant a case-insensitive scan would match\n",
    "skills/10-ext/b/refs/notes.md": "https://github.com/o/r/blob/main/skills/10-ext/b/SKILL.md\n",
    "docs/SKILL_CATALOG.md": "[a](../skills/10-ext/a/SKILL.md) [core](../skills/00-core/SKILL.md)\n",
    "tests/test_x.py": "maintainer-only\n",
}

CATALOG = {
    "summary": {},
    "skills": [
        {"name": "core", "path": "skills/00-core/SKILL.md", "tier": "core"},
        {"name": "a", "path": "skills/10-ext/a/SKILL.md", "tier": "extended"},
        {"name": "b", "path": "skills/10-ext/b/SKILL.md", "tier": "extended"},
    ],
}


class RouterDistTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        tmp = Path(self._tmp.name)
        self.src, self.out = tmp / "src", tmp / "out"
        for rel, text in FILES.items():
            p = self.src / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        for name in ("skills.json", "skills-enriched.json"):
            p = self.src / "catalog" / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(CATALOG), encoding="utf-8")
        files = rd.select_files(list(FILES) + ["catalog/skills.json", "catalog/skills-enriched.json"])
        self.assertNotIn("tests/test_x.py", files)
        self.manifest = rd.build(self.src, self.out, files, rd.core_skill_paths(self.src))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def read(self, rel: str) -> str:
        return (self.out / rel).read_text(encoding="utf-8")

    def test_only_router_and_core_stay_registrable(self) -> None:
        self.assertEqual(rd.verify(self.out), [])
        self.assertEqual(self.manifest["registered_skills"], ["SKILL.md", "skills/00-core/SKILL.md"])
        self.assertTrue((self.out / "skills/10-ext/a/SKILL.routed.md").exists())
        self.assertFalse((self.out / "skills/10-ext/a/SKILL.md").exists())
        self.assertTrue((self.out / "skills/10-ext/b/nested/SKILL.routed.md").exists())
        self.assertFalse((self.out / "tests").exists())

    def test_references_and_catalog_follow_the_rename(self) -> None:
        self.assertIn("skills/10-ext/a/SKILL.routed.md", self.read("skills/00-core/SKILL.md"))
        self.assertIn("../b/SKILL.routed.md and ./SKILL.routed.md", self.read("skills/10-ext/a/SKILL.routed.md"))
        doc = self.read("docs/SKILL_CATALOG.md")
        self.assertIn("../skills/10-ext/a/SKILL.routed.md", doc)
        self.assertIn("../skills/00-core/SKILL.md", doc)  # core link untouched
        # URLs point at the main branch, where SKILL.md exists: leave them alone.
        self.assertIn("blob/main/skills/10-ext/b/SKILL.md", self.read("skills/10-ext/b/refs/notes.md"))
        paths = [s["path"] for s in json.loads(self.read("catalog/skills-enriched.json"))["skills"]]
        self.assertEqual(paths[1], "skills/10-ext/a/SKILL.routed.md")

    def test_notes_are_added(self) -> None:
        self.assertIn("**Router bundle.**", self.read("SKILL.md"))
        self.assertIn(rd.CORE_NOTE_MARK, self.read("skills/00-core/SKILL.md"))

    def test_verify_catches_a_stray_skill_file(self) -> None:
        (self.out / "skills/10-ext/b/SKILL.md").write_text("x", encoding="utf-8")
        self.assertTrue(any("unexpected registrable" in p for p in rd.verify(self.out)))

    def test_refuses_to_wipe_a_foreign_directory(self) -> None:
        foreign = Path(self._tmp.name) / "foreign"
        foreign.mkdir()
        (foreign / "keep.txt").write_text("x", encoding="utf-8")
        with self.assertRaises(rd.BuildError):
            rd.prepare_out(foreign, self.src)
        self.assertTrue((foreign / "keep.txt").exists())

    def test_missing_core_skill_fails_loudly(self) -> None:
        with self.assertRaises(rd.BuildError):
            rd.build(self.src, Path(self._tmp.name) / "out2", ["SKILL.md"], {"skills/00-core/SKILL.md"})


if __name__ == "__main__":
    unittest.main()
