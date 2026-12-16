#!/usr/bin/env bash
# Wrapper: deterministic lints.
# Usage: lint.sh {gate|state|anchors|coverage|traceability|specs|granularity|mermaid|verify-coverage} [args]
set -euo pipefail
exec python3 "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../python/lint.py" "$@"
