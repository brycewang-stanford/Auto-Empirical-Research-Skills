#!/usr/bin/env python3
"""Build the router bundle: a copy of AERS that registers ~24 skills, not ~1,300.

Why this exists
---------------
GitHub-link installers such as WorkBuddy / CodeBuddy register *every* file named
``SKILL.md`` they find (a recursive ``**/SKILL.md`` scan). Installed from this
repo, that flat-registers hundreds of vendored child skills next to the root
router: duplicate names override each other, the routing tiers in
``catalog/curation.json`` are bypassed, and the runtime truncates the listing.

The bundle keeps exactly two kinds of ``SKILL.md``:

* the root router (``SKILL.md``), and
* the ``core`` tier from ``catalog/skills-enriched.json`` (itself derived from
  ``core_prefixes`` in ``catalog/curation.json``), so the flagship skills still
  match directly.

Every other ``SKILL.md`` is renamed to ``SKILL.routed.md`` in place: still on
disk, still reachable through the router and ``scripts/find-skill.py``, but
invisible to a ``SKILL.md`` scan. ``path`` fields in ``catalog/*.json`` and
explicit ``.../SKILL.md`` references in text files are rewritten to match, and
the router gets a short note explaining the convention.

The source tree is never modified; the bundle is a build artifact.

    python3 scripts/build-router-dist.py                 # -> dist/router/
    python3 scripts/build-router-dist.py --out /tmp/aers-router
    python3 scripts/build-router-dist.py --verify-only --out dist/router

Stdlib only, Python 3.9+.
"""

from __future__ import annotations

import argparse
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "dist" / "router"

SKILL_FILENAME = "SKILL.md"
ROUTED_FILENAME = "SKILL.routed.md"
MANIFEST = "ROUTER_BUNDLE.json"

# What the bundle ships. The router only needs the skills, the catalog, the
# docs it links to, and its search script — not the maintainer tooling
# (tests, benchmark, eval-harness, plugins, CI config, demo notebooks).
INCLUDE_PREFIXES = ("skills/", "catalog/", "docs/")
INCLUDE_FILES = {
    "SKILL.md",
    "LICENSE",
    "INSTALL.md",
    "CITATION.cff",
    "scripts/find-skill.py",
}
INCLUDE_ROOT_GLOB = re.compile(r"^README(-[A-Za-z-]+)?\.md$")

# Text files whose explicit `.../SKILL.md` references get rewritten.
TEXT_SUFFIXES = {".md", ".markdown", ".txt", ".yml", ".yaml", ".toml", ".py", ".sh", ".json"}

# A path ending in SKILL.md: one or more `segment/` parts, not preceded by a
# path character (so URLs like https://github.com/.../SKILL.md are left alone —
# they point at the main branch, where SKILL.md exists).
SKILL_REF = re.compile(r"(?<![\w./-])((?:[\w.\-]+/)+)SKILL\.md\b")

ROUTER_NOTE_ANCHOR = "\n## Workflow\n"
ROUTER_NOTE = f"""
> **Router bundle.** This copy of AERS is built for runtimes that register
> every `SKILL.md` they find (WorkBuddy, CodeBuddy and similar GitHub-link
> installers). Only this router and the `core` skills listed in
> `{MANIFEST}` keep a file named `SKILL.md`. Every other skill's
> instructions live in `{ROUTED_FILENAME}` in the same folder, so the runtime
> does not register it on its own. When this document, the catalog, or another
> skill points you at a skill folder, read its `SKILL.md` — or
> `{ROUTED_FILENAME}` if there is no `SKILL.md`. Catalog `path` fields and
> `scripts/find-skill.py` results already name the right file.
"""
CORE_NOTE_MARK = "<!-- aers-router-bundle -->"
CORE_NOTE = f"""

{CORE_NOTE_MARK}
> **Router bundle note.** In this install, skills outside the core set keep
> their instructions in `{ROUTED_FILENAME}`, not `SKILL.md`. If a skill path
> named above has no `SKILL.md`, read `{ROUTED_FILENAME}` in the same folder.
"""


class BuildError(RuntimeError):
    pass


# --------------------------------------------------------------------------- inputs


def git_files(root: Path) -> List[str]:
    """Tracked files, submodules included (the paper-workflow orchestrator is one)."""
    out = subprocess.run(
        ["git", "ls-files", "-z", "--recurse-submodules"],
        cwd=root, check=True, capture_output=True,
    ).stdout.decode("utf-8")
    return [p for p in out.split("\0") if p]


def git_state(root: Path) -> Dict[str, object]:
    def run(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=root, check=True,
                              capture_output=True, text=True).stdout.strip()
    try:
        return {"source_commit": run("rev-parse", "HEAD"),
                "source_dirty": bool(run("status", "--porcelain"))}
    except (OSError, subprocess.CalledProcessError):
        return {"source_commit": None, "source_dirty": None}


def core_skill_paths(root: Path) -> Set[str]:
    data = json.loads((root / "catalog" / "skills-enriched.json").read_text(encoding="utf-8"))
    core = {s["path"] for s in data["skills"] if s.get("tier") == "core"}
    if not core:
        raise BuildError("catalog/skills-enriched.json has no core-tier skills; run `make catalog`")
    return core


def select_files(files: Iterable[str]) -> List[str]:
    keep = []
    for f in files:
        if f in INCLUDE_FILES or f.startswith(INCLUDE_PREFIXES):
            keep.append(f)
        elif "/" not in f and INCLUDE_ROOT_GLOB.match(f):
            keep.append(f)
    return sorted(keep)


# --------------------------------------------------------------------------- plan


def is_skill_file(rel: str) -> bool:
    # Case-insensitive: a scan on macOS / Windows would match `skill.md` too.
    return posixpath.basename(rel).lower() == SKILL_FILENAME.lower()


def plan_renames(files: Iterable[str], core: Set[str]) -> Dict[str, str]:
    """Map every non-root, non-core SKILL.md to its SKILL.routed.md path."""
    renames = {}
    for f in files:
        if not is_skill_file(f) or f == SKILL_FILENAME or f in core:
            continue
        renames[f] = posixpath.join(posixpath.dirname(f), ROUTED_FILENAME)
    return renames


# --------------------------------------------------------------------------- rewrites


def rewrite_refs(text: str, rel: str, renames: Dict[str, str]) -> "tuple[str, int]":
    """Point explicit `<dir>/SKILL.md` references at renamed skills to SKILL.routed.md.

    A reference is resolved relative to the referring file first, then to the
    repo root (docs and the router use root-relative `skills/...` paths).
    """
    here = posixpath.dirname(rel)
    count = 0

    def sub(m: "re.Match[str]") -> str:
        nonlocal count
        prefix = m.group(1)
        for base in (here, ""):
            target = posixpath.normpath(posixpath.join(base, prefix, SKILL_FILENAME))
            if target in renames:
                count += 1
                return prefix + ROUTED_FILENAME
        return m.group(0)

    return SKILL_REF.sub(sub, text), count


def rewrite_json_paths(obj, renames: Dict[str, str]) -> "tuple[object, int]":
    """Replace any string value that is exactly a renamed path."""
    if isinstance(obj, dict):
        n = 0
        for k, v in obj.items():
            obj[k], c = rewrite_json_paths(v, renames)
            n += c
        return obj, n
    if isinstance(obj, list):
        n = 0
        for i, v in enumerate(obj):
            obj[i], c = rewrite_json_paths(v, renames)
            n += c
        return obj, n
    if isinstance(obj, str) and obj in renames:
        return renames[obj], 1
    return obj, 0


def add_router_note(text: str) -> str:
    if ROUTER_NOTE_ANCHOR not in text:
        raise BuildError(f"root SKILL.md has no {ROUTER_NOTE_ANCHOR.strip()!r} heading to anchor the bundle note")
    return text.replace(ROUTER_NOTE_ANCHOR, ROUTER_NOTE + ROUTER_NOTE_ANCHOR, 1)


# --------------------------------------------------------------------------- build


def prepare_out(out: Path, root: Path) -> None:
    out = out.resolve()
    if out == root or out in root.parents:
        raise BuildError(f"refusing to build into {out}: it contains the source tree")
    if out.exists():
        if any(out.iterdir()) and not (out / MANIFEST).exists():
            raise BuildError(f"{out} is not empty and has no {MANIFEST}; refusing to wipe it")
        shutil.rmtree(out)
    out.mkdir(parents=True)


def build(root: Path, out: Path, files: List[str], core: Set[str],
          state: Optional[Dict[str, object]] = None) -> Dict[str, object]:
    missing_core = sorted(core - set(files))
    if missing_core:
        hint = " (is the skills/69-Paper-WorkFlow submodule initialized?)" if any(
            p.startswith("skills/69-") for p in missing_core) else ""
        raise BuildError(f"core skills not in the source file list{hint}: {missing_core}")

    renames = plan_renames(files, core)
    prepare_out(out, root)
    rewritten_refs = 0
    skipped: List[str] = []

    for rel in files:
        src = root / rel
        if not src.exists() and not src.is_symlink():
            skipped.append(rel)  # tracked but deleted in the working tree
            continue
        dest_rel = renames.get(rel, rel)
        dest = out / dest_rel
        dest.parent.mkdir(parents=True, exist_ok=True)

        if src.is_symlink():
            os.symlink(os.readlink(src), dest)
            continue

        suffix = src.suffix.lower()
        if rel.startswith("catalog/") and suffix == ".json":
            data, n = rewrite_json_paths(json.loads(src.read_text(encoding="utf-8")), renames)
            rewritten_refs += n
            dest.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            continue
        if suffix in TEXT_SUFFIXES:
            try:
                text = src.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                shutil.copy2(src, dest)
                continue
            text, n = rewrite_refs(text, rel, renames)
            rewritten_refs += n
            if rel == SKILL_FILENAME:
                text = add_router_note(text)
            elif rel in core:
                text = text.rstrip("\n") + "\n" + CORE_NOTE
            dest.write_text(text, encoding="utf-8")
            shutil.copymode(src, dest)
            continue
        shutil.copy2(src, dest)

    registered = sorted({SKILL_FILENAME} | core)
    manifest = {
        "generated_by": "scripts/build-router-dist.py",
        **(state or {}),
        "routed_filename": ROUTED_FILENAME,
        "registered_skills": registered,
        "counts": {
            "files": len(files) - len(skipped),
            "registered_skills": len(registered),
            "routed_skills": len(renames),
            "references_rewritten": rewritten_refs,
        },
        "skipped_missing_files": skipped,
    }
    (out / MANIFEST).write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


# --------------------------------------------------------------------------- verify


def verify(out: Path) -> List[str]:
    """Return a list of problems; empty means the bundle is safe to publish."""
    problems: List[str] = []
    manifest_path = out / MANIFEST
    if not manifest_path.exists():
        return [f"{MANIFEST} missing — not a router bundle"]
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    expected = set(manifest["registered_skills"])

    found = set()
    for dirpath, dirnames, filenames in os.walk(out):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for name in filenames:
            if name.lower() == SKILL_FILENAME.lower():
                found.add(Path(dirpath, name).relative_to(out).as_posix())
    for extra in sorted(found - expected):
        problems.append(f"unexpected registrable skill file: {extra}")
    for gone in sorted(expected - found):
        problems.append(f"registered skill missing from bundle: {gone}")

    for name in ("skills.json", "skills-enriched.json"):
        cat = out / "catalog" / name
        if not cat.exists():
            problems.append(f"catalog/{name} missing")
            continue
        for s in json.loads(cat.read_text(encoding="utf-8"))["skills"]:
            if not (out / s["path"]).is_file():
                problems.append(f"catalog/{name}: path does not exist in bundle: {s['path']}")

    router = out / SKILL_FILENAME
    if router.exists() and "**Router bundle.**" not in router.read_text(encoding="utf-8"):
        problems.append("root SKILL.md lacks the router-bundle note")
    for rel in sorted(expected - {SKILL_FILENAME}):
        p = out / rel
        if p.exists() and CORE_NOTE_MARK not in p.read_text(encoding="utf-8"):
            problems.append(f"core skill lacks the router-bundle note: {rel}")
    return problems


# --------------------------------------------------------------------------- cli


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT, help="output directory (default: dist/router)")
    ap.add_argument("--verify-only", action="store_true", help="only verify an existing bundle")
    args = ap.parse_args(argv)
    out = args.out if args.out.is_absolute() else Path.cwd() / args.out

    try:
        if not args.verify_only:
            state = git_state(ROOT)
            if state.get("source_dirty"):
                print("warning: working tree has uncommitted changes; the bundle includes them", file=sys.stderr)
            files = select_files(git_files(ROOT))
            m = build(ROOT, out, files, core_skill_paths(ROOT), state)
            c = m["counts"]
            print(f"built {out}: {c['files']} files, {c['registered_skills']} registered skills, "
                  f"{c['routed_skills']} routed, {c['references_rewritten']} references rewritten")
            for rel in m["skipped_missing_files"]:
                print(f"warning: tracked file missing from working tree, skipped: {rel}", file=sys.stderr)
    except BuildError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    problems = verify(out)
    for p in problems:
        print(f"FAIL: {p}", file=sys.stderr)
    if problems:
        return 1
    print("verify: ok — only the router and core skills are registrable")
    return 0


if __name__ == "__main__":
    sys.exit(main())
