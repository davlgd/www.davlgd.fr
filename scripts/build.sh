#!/usr/bin/env bash
# Keep the same entry point for local builds and the Cellar workflow.
set -euo pipefail
cd "$(dirname "$0")/.."
exec python3 scripts/journal.py
