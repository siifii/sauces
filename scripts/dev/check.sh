#!/usr/bin/env bash
# Local contributor verification: default pytest suite + Claude plugin directory checks.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

PYTEST="${ROOT}/.venv/bin/pytest"
if [[ ! -x "$PYTEST" ]]; then
  PYTEST="pytest"
fi

echo "==> Running default pytest suite..."
"$PYTEST" -q

echo "==> Validating Claude Code plugin + directory checks..."
if command -v claude >/dev/null 2>&1; then
  claude plugin validate --profile directory .
else
  npx -y @anthropic-ai/claude-code plugin validate --profile directory .
fi

echo "All checks passed."
