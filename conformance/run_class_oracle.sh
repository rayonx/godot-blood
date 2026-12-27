#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

python3 -B "$root/gen/api.py" > /dev/null
exec timeout --kill-after=10 3600 python3 -B "$root/conformance/class_oracle.py"
