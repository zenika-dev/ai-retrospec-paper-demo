#!/usr/bin/env bash
# Wrapper: gate-aware checkpoint. Runs the phase's deterministic gate, commits
# retrospec/ + specs/ (never the analyzed source), and is the ONLY writer of
# retrospec/state.json phase status.
# Exit 1 = gate failed: phase left in_progress, nothing committed.
# Usage: checkpoint.sh <phase> [message] [--state PATH] [--dry-run]
set -euo pipefail
exec python3 "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../python/checkpoint.py" "$@"
