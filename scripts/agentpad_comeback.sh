#!/usr/bin/env bash
set -euo pipefail

AGENTPAD_DIR="${AGENTPAD_HOME:-$HOME/AgentPad}"
REPO_FILE="$AGENTPAD_DIR/current_repo.txt"

mkdir -p "$AGENTPAD_DIR"

if [[ -f "$REPO_FILE" ]]; then
  ROOT="$(cat "$REPO_FILE")"
else
  ROOT="$PWD"
fi

if [[ ! -d "$ROOT" ]]; then
  ROOT="$PWD"
fi

cd "$ROOT"

LOG_FILE="$ROOT/AGENTPAD-COMEBACK.md"
NOW="$(date '+%Y-%m-%d %H:%M:%S')"
REPO_NAME="$(basename "$ROOT")"
BRANCH="$(git branch --show-current 2>/dev/null || echo "no-git-branch")"
STATUS="$(git status --short 2>/dev/null || echo "not a git repo")"

cat >> "$LOG_FILE" <<EOF

## Come back later: $NOW

Repo: $REPO_NAME  
Path: $ROOT  
Branch: $BRANCH  

Current git status:

\`\`\`text
$STATUS
\`\`\`

What I was doing:
- TODO: fill this in before stopping.

Next action:
- TODO: write the next concrete step.

AI handoff prompt:
- Read this comeback entry.
- Summarize the current state.
- Tell me the next smallest useful action.
- Do not make unrelated edits.

EOF

if command -v osascript >/dev/null 2>&1; then
  osascript -e "display notification \"Comeback note added\" with title \"AgentPad-4\""
fi

open "$LOG_FILE" 2>/dev/null || true
