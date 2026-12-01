"""Tests for GitHub Actions workflow policy validation."""

from __future__ import annotations

import contextlib
import io
import os
import re
import shutil
import subprocess
import tempfile
import unittest

from _helpers import ROOT, load_module

workflow_policy = load_module(
    "scripts/validate-workflows.py",
    "aers_validate_workflows",
)


class TestWorkflowPolicy(unittest.TestCase):
    def _with_workflow(self, text: str):
        tmp = tempfile.TemporaryDirectory()
        root = workflow_policy.Path(tmp.name)
        workflows_dir = root / ".github" / "workflows"
        workflows_dir.mkdir(parents=True)
        path = workflows_dir / "test.yml"
        path.write_text(text, encoding="utf-8")
        old_root = workflow_policy.ROOT
        old_workflows_dir = workflow_policy.WORKFLOWS_DIR
        workflow_policy.ROOT = root
        workflow_policy.WORKFLOWS_DIR = workflows_dir
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, workflow_policy, "ROOT", old_root)
        self.addCleanup(setattr, workflow_policy, "WORKFLOWS_DIR", old_workflows_dir)
        return path

    def test_current_repo_workflows_pass_policy(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(workflow_policy.main([]), 0)

    def test_pull_request_write_permissions_fail(self):
        path = self._with_workflow(
            """
name: Bad PR workflow
on:
  pull_request:
permissions:
  contents: write
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          persist-credentials: false
"""
        )
        errors = workflow_policy.validate_workflow(path)
        self.assertTrue(any("grants write permission" in error for error in errors))

    def test_scheduled_write_permissions_are_allowed_for_sync_workflows(self):
        path = self._with_workflow(
            """
name: Sync
on:
  schedule:
    - cron: "0 6 * * 1"
permissions:
  contents: write
  pull-requests: write
jobs:
  sync:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          persist-credentials: false
"""
        )
        errors = workflow_policy.validate_workflow(path)
        self.assertFalse([error for error in errors if "grants write permission" in error])

    def test_pull_request_write_all_fails(self):
        path = self._with_workflow(
            """
name: Bad PR workflow
on: [pull_request]
permissions: write-all
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          persist-credentials: false
"""
        )
        errors = workflow_policy.validate_workflow(path)
        self.assertTrue(any("write-all" in error for error in errors))

    def test_floating_or_missing_action_refs_fail(self):
        path = self._with_workflow(
            """
name: Floating actions
on:
  workflow_dispatch: {}
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@main
        with:
          persist-credentials: false
      - uses: actions/setup-python
"""
        )
        errors = workflow_policy.validate_workflow(path)
        self.assertTrue(any("floating ref" in error for error in errors))
        self.assertTrue(any("must pin a ref" in error for error in errors))

    def test_local_actions_and_docker_images_are_not_ref_pinned(self):
        path = self._with_workflow(
            """
name: Local actions
on:
  workflow_dispatch: {}
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: ./actions/local
      - uses: docker://alpine:3.20
"""
        )
        errors = workflow_policy.validate_workflow(path)
        self.assertEqual(errors, [])


def _job_block(text: str, job: str) -> str:
    """Return the lines of one job under ``jobs:`` (two-space job indent)."""
    lines = text.splitlines()
    start = lines.index(f"  {job}:")
    block = [lines[start]]
    for line in lines[start + 1:]:
        if re.match(r"^  [A-Za-z0-9_-]+:\s*$", line) or (line and not line.startswith(" ")):
            break
        block.append(line)
    return "\n".join(block)


def _check_step_script(job_text: str) -> str:
    """Return the ``run: |`` body of the step with ``id: check``."""
    lines = job_text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == "id: check")
    run_at = next(i for i in range(start, len(lines)) if lines[i].strip() == "run: |")
    indent = len(lines[run_at + 1]) - len(lines[run_at + 1].lstrip())
    body = []
    for line in lines[run_at + 1:]:
        if line.strip() and len(line) - len(line.lstrip()) < indent:
            break
        body.append(line[indent:])
    return "\n".join(body) + "\n"


class TestLinkCheckTriageIsReachable(unittest.TestCase):
    """The link-check jobs record the checker's exit code instead of failing,
    so the triage-issue job has to be gated on that recorded code."""

    WORKFLOWS = (
        ("check-tools-links.yml", "tools-links", "make tools-links", "tools-link-triage"),
        ("check-external-links.yml", "links", "make external-links", "external-link-triage"),
    )

    def test_check_step_exits_zero_when_the_checker_fails(self):
        bash = shutil.which("bash")
        if bash is None:
            self.skipTest("bash not available")
        for name, job, make_cmd, _ in self.WORKFLOWS:
            text = (ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8")
            script = _check_step_script(_job_block(text, job))
            self.assertIn(make_cmd, script)
            with tempfile.TemporaryDirectory() as tmp, self.subTest(workflow=name):
                out = os.path.join(tmp, "out")
                proc = subprocess.run(
                    [bash, "-e", "-c", script.replace(make_cmd, "false")],
                    env={"GITHUB_OUTPUT": out, "PATH": os.environ.get("PATH", "")},
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(proc.returncode, 0)
                with open(out, encoding="utf-8") as fh:
                    self.assertEqual(fh.read().strip(), "exit=1")

    def test_triage_issue_is_gated_on_the_recorded_exit_code(self):
        for name, job, _, _ in self.WORKFLOWS:
            text = (ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8")
            check_job = _job_block(text, job)
            triage = _job_block(text, "triage-issue")
            with self.subTest(workflow=name):
                self.assertRegex(
                    check_job,
                    r"\n    outputs:\n      exit: \$\{\{ steps\.check\.outputs\.exit \}\}",
                )
                self.assertNotIn("failure()", triage)
                self.assertIn(f"if: needs.{job}.outputs.exit != '0'", triage)

    def test_triage_issue_downloads_the_triage_note_it_posts(self):
        for name, _, _, artifact in self.WORKFLOWS:
            text = (ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8")
            triage = _job_block(text, "triage-issue")
            with self.subTest(workflow=name):
                self.assertIn("readFileSync('docs/LINK_TRIAGE.md'", triage)
                self.assertRegex(
                    triage,
                    r"uses: actions/download-artifact@\S+\n\s+with:\n"
                    rf"\s+name: {artifact}\n\s+path: docs\n",
                )


if __name__ == "__main__":
    unittest.main()
