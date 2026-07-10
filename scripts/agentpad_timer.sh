#!/usr/bin/env bash
set -euo pipefail

MINUTES="${1:-25}"
AGENTPAD_DIR="${AGENTPAD_HOME:-$HOME/AgentPad}"
mkdir -p "$AGENTPAD_DIR"

RUN_SCRIPT="$AGENTPAD_DIR/agentpad_timer_run.sh"

cat > "$RUN_SCRIPT" <<EOF
#!/usr/bin/env bash
set -euo pipefail

MINUTES="$MINUTES"
SECONDS_TOTAL=\$((MINUTES * 60))

echo "AgentPad-4 Focus Timer"
echo "Duration: \$MINUTES minute(s)"
echo

for ((remaining=SECONDS_TOTAL; remaining>=0; remaining--)); do
  mins=\$((remaining / 60))
  secs=\$((remaining % 60))
  printf "\\rTime left: %02d:%02d" "\$mins" "\$secs"
  sleep 1
done

echo
echo "Time is up. Review your work."

osascript -e 'display dialog "Time is up. Review your work." with title "AgentPad-4" buttons {"OK"} default button "OK"' >/dev/null 2>&1 || true
afplay /System/Library/Sounds/Glass.aiff >/dev/null 2>&1 || true

sleep 2
exit 0
EOF

chmod +x "$RUN_SCRIPT"

if command -v open >/dev/null 2>&1; then
  open -a Terminal "$RUN_SCRIPT"
else
  "$RUN_SCRIPT"
fi
