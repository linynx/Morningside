#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
exec uv run --frozen python -B output/hero44/check53.py "$@"
