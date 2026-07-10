#!/usr/bin/env bash
set -euo pipefail

AGENTPAD_DIR="${AGENTPAD_HOME:-$HOME/AgentPad}"
REPO_FILE="$AGENTPAD_DIR/current_repo.txt"

mkdir -p "$AGENTPAD_DIR"

ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"

printf "%s\n" "$ROOT" > "$REPO_FILE"

echo "AgentPad-4 active repo set to:"
echo "$ROOT"

if command -v osascript >/dev/null 2>&1; then
  osascript -e "display notification \"Active repo set to $(basename "$ROOT")\" with title \"AgentPad-4\""
fi
