#!/usr/bin/env bash
# Compare a local project tree with a Git clone of pfaz69/Milky (or renamed repo).
# Run on YOUR machine, not in Cloud Agent (unless you mounted the local folder).
#
# Usage:
#   export LOCAL_DIR="$HOME/Projects/Galaxy"
#   export GITHUB_CLONE="$HOME/Projects/Milky-github"
#   bash scripts/local_github_audit.sh

set -euo pipefail

LOCAL_DIR="${LOCAL_DIR:-$HOME/Projects/Galaxy}"
GITHUB_CLONE="${GITHUB_CLONE:-$HOME/Projects/Milky-github}"
REPORT="${REPORT:-local_github_audit.txt}"

if [[ ! -d "$LOCAL_DIR" ]]; then
  echo "Missing LOCAL_DIR: $LOCAL_DIR" >&2
  exit 1
fi

if [[ ! -d "$GITHUB_CLONE/.git" ]]; then
  echo "Clone GitHub repo first, e.g.:" >&2
  echo "  git clone https://github.com/pfaz69/Milky.git \"$GITHUB_CLONE\"" >&2
  echo "  cd \"$GITHUB_CLONE\" && git fetch origin && git checkout main" >&2
  exit 1
fi

{
  echo "=== Local vs GitHub audit ==="
  echo "Local:  $LOCAL_DIR"
  echo "GitHub clone: $GITHUB_CLONE"
  echo "Date: $(date -Iseconds)"
  echo

  echo "--- Git remote HEAD (main) file list ---"
  (cd "$GITHUB_CLONE" && git fetch origin -q && git ls-tree -r --name-only origin/main | sort)
  echo

  echo "--- Local Python files (excluding venv / __pycache__) ---"
  find "$LOCAL_DIR" -type f -name '*.py' \
    ! -path '*/.venv/*' ! -path '*/venv/*' ! -path '*/__pycache__/*' \
    | sed "s|^$LOCAL_DIR/||" | sort
  echo

  echo "--- Files only in LOCAL (by basename, .py) ---"
  comm -23 \
    <(find "$LOCAL_DIR" -type f -name '*.py' ! -path '*/.venv/*' ! -path '*/venv/*' | xargs -n1 basename | sort -u) \
    <(cd "$GITHUB_CLONE" && git ls-tree -r --name-only origin/main | grep '\.py$' | xargs -n1 basename | sort -u) \
    || true
  echo

  echo "--- Basenames on GitHub main (.py) not found in LOCAL ---"
  comm -13 \
    <(find "$LOCAL_DIR" -type f -name '*.py' ! -path '*/.venv/*' ! -path '*/venv/*' | xargs -n1 basename | sort -u) \
    <(cd "$GITHUB_CLONE" && git ls-tree -r --name-only origin/main | grep '\.py$' | xargs -n1 basename | sort -u) \
    || true
  echo

  echo "--- Size of local tree (MB, excluding .git if present) ---"
  du -sh "$LOCAL_DIR" 2>/dev/null | awk '{print $1}'
  echo

  echo "--- Optional: diff same basenames (checksum) ---"
  while IFS= read -r ghpath; do
  base=$(basename "$ghpath")
  localfile=$(find "$LOCAL_DIR" -name "$base" -type f ! -path '*/.venv/*' ! -path '*/venv/*' 2>/dev/null | head -1)
  ghfile="$GITHUB_CLONE/$ghpath"
  if [[ -n "$localfile" && -f "$ghfile" ]]; then
    lsum=$(md5sum "$localfile" 2>/dev/null || md5 -q "$localfile")
    gsum=$(md5sum "$ghfile" 2>/dev/null || md5 -q "$ghfile")
    if [[ "$lsum" != "$gsum" ]]; then
      echo "DIFF: $base"
      echo "  local:  $localfile"
      echo "  github: $ghfile"
    fi
  fi
  done < <(cd "$GITHUB_CLONE" && git ls-tree -r --name-only origin/main | grep '\.py$' || true)

} | tee "$REPORT"

echo
echo "Report written to: $REPORT"
echo "Attach this file in Cursor chat (or paste) for an agent review."