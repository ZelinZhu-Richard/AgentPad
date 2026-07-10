#!/usr/bin/env bash
set -euo pipefail

AGENTPAD_HOME="${AGENTPAD_HOME:-$HOME/AgentPad}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

mkdir -p "$AGENTPAD_HOME"
mkdir -p "$AGENTPAD_HOME/scripts"

for script in \
  agentpad_comeback.sh \
  agentpad_timer.sh \
  agentpad_git_checkpoint.sh \
  agentpad_set_repo.sh
do
  cp "$REPO_ROOT/scripts/$script" "$AGENTPAD_HOME/scripts/$script"
  chmod +x "$AGENTPAD_HOME/scripts/$script"
done

echo "Installed AgentPad scripts to: $AGENTPAD_HOME/scripts"
echo "You can override the path with AGENTPAD_HOME if needed."
