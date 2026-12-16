#!/usr/bin/env bash
# Wrapper: anomaly-candidate generator. Usage: anomaly-scan.sh scan [--stack ...] [--out ...]
set -euo pipefail
exec python3 "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../python/anomaly_scan.py" "$@"
