#!/usr/bin/env bash
# Wrapper: subagent capability probe (spawn? write-back?).
# Usage: probe.sh {arm|check|cli|require-write|record|show|clean} [args]
# Exit 3 = inconclusive: ask the user, then `probe.sh record --mode <mode>`.
# Exit 4 = require-write refused the recorded mode: ask the user for a
#          subscription CLI and measure it with `probe.sh cli --command ...`.
set -euo pipefail
exec python3 "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../python/probe.py" "$@"
