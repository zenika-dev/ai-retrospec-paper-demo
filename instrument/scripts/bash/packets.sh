#!/usr/bin/env bash
# Wrapper: session-budget packet planner. Usage: packets.sh {plan|check|judge} [args]
set -euo pipefail
exec python3 "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../python/packets.py" "$@"
