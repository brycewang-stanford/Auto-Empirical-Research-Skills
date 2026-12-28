#!/usr/bin/env bash
# sync-statspai-skill.sh
#
# Mirror the maintained StatsPAI skill (`statspai-analysis`) into
# skills/00-Full-empirical-analysis-skill_StatsPAI/, then report whether
# anything changed.
#
# Source: brycewang-stanford/statspai-plugin, plugins/statspai/skills/statspai-analysis/.
# That repository copies the directory from the tag of the latest StatsPAI
# release every day, so this mirror describes the version `pip install statspai`
# gives, not the development branch.
#
# Until 2026-12-28 the source was StatsPAI:StatsPAI_full_data_analysis_skill/.
# That directory is a frozen archive written against 1.19.0; do not go back to it.
#
# Everything in the directory is mirrored (SKILL.md, references/,
# validate_api_claims.py) except README.md, which is written in this repository.
#
# STATSPAI_SKILL_SOURCE=<dir> mirrors a local checkout instead (tests, offline use).
#
# Exit codes:
#   0 — no drift (local already matches upstream)
#   1 — drift applied (local was updated; caller should commit/PR)
#   2 — fetch error (network failure, or the source has no SKILL.md)

set -euo pipefail

UPSTREAM_URL="https://github.com/brycewang-stanford/statspai-plugin.git"
UPSTREAM_PATH="plugins/statspai/skills/statspai-analysis"
LOCAL_DIR="skills/00-Full-empirical-analysis-skill_StatsPAI"

REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "$REPO_ROOT"

if [[ ! -d "$LOCAL_DIR" ]]; then
  echo "ERROR: $LOCAL_DIR not found (run from repo root)" >&2
  exit 2
fi

SOURCE="${STATSPAI_SKILL_SOURCE:-}"
if [[ -z "$SOURCE" ]]; then
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' EXIT
  git clone --quiet --depth 1 "$UPSTREAM_URL" "$tmp/plugin" || {
    echo "ERROR: failed to clone $UPSTREAM_URL" >&2
    exit 2
  }
  SOURCE="$tmp/plugin/$UPSTREAM_PATH"
fi

# An empty or moved source must never empty the mirror.
if [[ ! -s "$SOURCE/SKILL.md" ]]; then
  echo "ERROR: $SOURCE/SKILL.md is missing or empty" >&2
  exit 2
fi

compare() {
  diff -rq --exclude README.md --exclude __pycache__ --exclude .DS_Store "$SOURCE" "$LOCAL_DIR"
}

if compare; then
  echo "[ok ] $LOCAL_DIR in sync"
  exit 0
fi

find "$LOCAL_DIR" -mindepth 1 -maxdepth 1 ! -name README.md -exec rm -rf {} +
for entry in "$SOURCE"/*; do
  name="$(basename "$entry")"
  [[ "$name" == README.md || "$name" == __pycache__ ]] && continue
  cp -R "$entry" "$LOCAL_DIR/"
done
find "$LOCAL_DIR" -name __pycache__ -type d -prune -exec rm -rf {} +
echo "[upd] $LOCAL_DIR mirrored from upstream"
exit 1
