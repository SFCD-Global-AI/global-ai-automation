#!/usr/bin/env sh
# Easy installer for GLOBAL AI AUTOMATION (Linux/macOS).
# Usage: sh install.sh [--dry-run] [--app]
set -eu
DRY=0; APP=0
for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY=1 ;;
    --app) APP=1 ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done
PY="$(command -v python3 || command -v python || true)"
if [ -z "$PY" ]; then
  echo "Python 3.10+ not found. Install it from https://www.python.org/downloads/ and run again." >&2
  exit 1
fi
"$PY" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)' || {
  echo "Python 3.10+ is required." >&2; exit 1; }
echo "Installing ai-automation-toolkit for the current user (no admin needed)..."
if [ "$DRY" = 1 ]; then
  echo "DRY RUN: $PY -m pip install --user --upgrade ai-automation-toolkit"
  echo "DRY RUN: $PY -m automation_cli doctor"
  exit 0
fi
"$PY" -m pip install --user --upgrade ai-automation-toolkit
"$PY" -m automation_cli doctor
echo "Done. Start:  automation-toolkit app"
echo "Or:           $PY -m automation_cli app"
if [ "$APP" = 1 ]; then exec "$PY" -m automation_cli app; fi
