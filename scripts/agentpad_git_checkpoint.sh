#!/usr/bin/env bash
set -euo pipefail

AGENTPAD_DIR="${AGENTPAD_HOME:-$HOME/AgentPad}"
REPO_FILE="$AGENTPAD_DIR/current_repo.txt"

mkdir -p "$AGENTPAD_DIR"

if [[ ! -f "$REPO_FILE" ]]; then
  osascript -e 'display dialog "No AgentPad repo is set. Run agentpad_set_repo.sh inside your target repo first." buttons {"OK"} default button "OK"' >/dev/null 2>&1 || true
  echo "No AgentPad repo is set."
  exit 1
fi

ROOT="$(cat "$REPO_FILE")"

if [[ ! -d "$ROOT" ]]; then
  osascript -e 'display dialog "The saved AgentPad repo path does not exist." buttons {"OK"} default button "OK"' >/dev/null 2>&1 || true
  echo "Saved repo path does not exist: $ROOT"
  exit 1
fi

if [[ ! -d "$ROOT/.git" ]]; then
  osascript -e 'display dialog "The saved AgentPad folder is not a Git repo." buttons {"OK"} default button "OK"' >/dev/null 2>&1 || true
  echo "Saved path is not a Git repo: $ROOT"
  exit 1
fi

RUN_SCRIPT="$AGENTPAD_DIR/agentpad_git_checkpoint_run.sh"
ROOT_ESCAPED="$(printf "%q" "$ROOT")"

cat > "$RUN_SCRIPT" <<EOF
#!/usr/bin/env bash
set -euo pipefail

cd $ROOT_ESCAPED

echo "AgentPad-4 Git Checkpoint"
echo "Repo: \$(pwd)"
echo

echo "Current branch:"
git branch --show-current || true
echo

echo "Git status:"
git status
echo

CHANGES="\$(git status --porcelain)"

if [[ -z "\$CHANGES" ]]; then
  echo "No changes to checkpoint."
  echo
  read -r -p "Press Enter to close..."
  exit 0
fi

echo "Diff summary:"
git diff --stat || true
echo

echo "Untracked files:"
git ls-files --others --exclude-standard || true
echo

echo "This script will NOT push automatically."
echo "Review before committing."
echo

read -r -p "Commit all changes? Type y to continue: " confirm

if [[ "\$confirm" != "y" ]]; then
  echo "Cancelled. Nothing committed."
  echo
  read -r -p "Press Enter to close..."
  exit 0
fi

read -r -p "Commit message, or press Enter for default checkpoint message: " msg

if [[ -z "\$msg" ]]; then
  msg="checkpoint: \$(date '+%Y-%m-%d %H:%M')"
fi

git add -A
git commit -m "\$msg"

echo
echo "Commit created."
echo

read -r -p "Push to GitHub? Type push to continue: " push_confirm

if [[ "\$push_confirm" == "push" ]]; then
  git push
  echo "Pushed to GitHub."
else
  echo "Committed locally. Not pushed."
fi

echo
read -r -p "Done. Press Enter to close..."
EOF

chmod +x "$RUN_SCRIPT"

if command -v open >/dev/null 2>&1; then
  open -a Terminal "$RUN_SCRIPT"
else
  "$RUN_SCRIPT"
fi
