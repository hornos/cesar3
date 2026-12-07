#!/usr/bin/env bash
# One-liner installer for the Caesar III Hungarian language pack (Augustus 4.x).
#
# Remote one-liner (once pushed to GitHub):
#   curl -fsSL https://raw.githubusercontent.com/<OWNER>/<REPO>/main/scripts/quick-install.sh | bash
#   curl -fsSL https://raw.githubusercontent.com/<OWNER>/<REPO>/main/scripts/quick-install.sh | bash -s -- /path/to/caesar-iii
#
# Local one-liner (from anywhere):
#   bash /home/sysop/cesar3/scripts/quick-install.sh [/path/to/caesar-iii]
set -euo pipefail

REPO_URL="${CESAR3_REPO_URL:-https://github.com/<OWNER>/<REPO>.git}"
BRANCH="${CESAR3_BRANCH:-main}"

# If invoked from a local checkout, use it directly without cloning.
SCRIPT_PATH="${BASH_SOURCE[0]:-}"
if [[ -n "$SCRIPT_PATH" && -f "$SCRIPT_PATH" ]]; then
    LOCAL_ROOT="$(cd "$(dirname "$SCRIPT_PATH")/.." && pwd)"
    if [[ -x "$LOCAL_ROOT/scripts/install.sh" && -f "$LOCAL_ROOT/translations/c3eng_hu.json" ]]; then
        exec "$LOCAL_ROOT/scripts/install.sh" "$@"
    fi
fi

# Piped execution (e.g. curl ... | bash): clone into a temporary directory.
if [[ "$REPO_URL" == *"<OWNER>"* ]]; then
    echo "error: set CESAR3_REPO_URL to the published GitHub repository URL before piping." >&2
    exit 1
fi

for cmd in git python3; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        echo "error: required command not found: $cmd" >&2
        exit 1
    fi
done

TMP="$(mktemp -d "${TMPDIR:-/tmp}/caesar3-hu.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT

echo "Fetching Caesar III Hungarian language pack ($BRANCH)..."
git clone --depth 1 --branch "$BRANCH" "$REPO_URL" "$TMP/cesar3"
"$TMP/cesar3/scripts/install.sh" "$@"
