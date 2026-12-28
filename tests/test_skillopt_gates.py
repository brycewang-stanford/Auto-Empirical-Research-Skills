"""Regression checks for SkillOpt-style gates in first-party empirical skills."""

from __future__ import annotations

import re
import unittest

from _helpers import ROOT


CORE_SKILLS = [
    ROOT / "skills" / "00.1-Full-empirical-analysis-skill_Python" / "SKILL.md",
    ROOT / "skills" / "00.2-Full-empirical-analysis-skill_Stata" / "SKILL.md",
    ROOT / "skills" / "00.3-Full-empirical-analysis-skill_R" / "SKILL.md",
]

# Mirrored from the released StatsPAI plugin, which states its gate in its own
# words and keeps the per-request gates in a reference file.
STATSPAI_SKILL = ROOT / "skills" / "00-Full-empirical-analysis-skill_StatsPAI"


class TestSkillOptStyleGates(unittest.TestCase):
    def test_core_empirical_skills_keep_validation_gate(self):
        required_terms = [
            "SkillOpt-style execution gate",
            "best_skill:",
            "train_signal:",
            "selection_split:",
            "heldout_gate:",
            "accepted_patterns:",
            "rejected_patterns:",
            "patch_scope:",
            "reject_if:",
            "Route card",
            "Bounded edit",
            "Selection split discipline",
            "Held-out gate",
            "Reject buffer",
            "Slow/meta update",
            "Promote only after validation",
        ]

        for skill_path in CORE_SKILLS:
            with self.subTest(skill=skill_path.relative_to(ROOT)):
                text = skill_path.read_text(encoding="utf-8")
                for term in required_terms:
                    self.assertIn(term, text)

    def test_statspai_skill_keeps_validation_gate(self):
        text = (STATSPAI_SKILL / "SKILL.md").read_text(encoding="utf-8")
        for term in (
            "name: statspai-analysis",
            "Contract before estimating",
            "sp.preflight",
            "Inspect, then report",
            "Answer with evidence",
            "Do not search and report the winner",
            "references/operating-loop.md",
        ):
            with self.subTest(term=term):
                self.assertIn(term, text)
        gates = (STATSPAI_SKILL / "references" / "operating-loop.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("## Acceptance gates by request type", gates)

    def test_statspai_reference_files_named_in_skill_exist(self):
        text = (STATSPAI_SKILL / "SKILL.md").read_text(encoding="utf-8")
        named = set(re.findall(r"references/[a-z-]+\.md", text))
        self.assertGreater(len(named), 5)
        for rel in sorted(named):
            with self.subTest(file=rel):
                self.assertTrue((STATSPAI_SKILL / rel).is_file())


if __name__ == "__main__":
    unittest.main()
