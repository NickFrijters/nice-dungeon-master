#!/usr/bin/env bash
# stop-displays.sh — stop EVERY running copy of the display, old or new.
#
#   bash stop-displays.sh            # stop them all and wait until port 5001 is free
#
# Used by start-display.sh (and scripts/dev-restart.sh) before a new display starts.
# A playtest on Windows (5 December 2026) found an old display still running next
# to the new one: Git Bash's pkill cannot see python.exe, and Windows let both
# copies listen on port 5001 (one on 127.0.0.1, one on 0.0.0.0), so the old copy
# kept answering. So this script stops displays three ways:
#   1. the pid the launcher wrote last time (app.pid);
#   2. every process whose command line names dnd-display-app (pkill, and on
#      Windows PowerShell, which does see python.exe);
#   3. whatever still listens on the display port (lsof/fuser, or on Windows
#      Get-NetTCPConnection).
# It then waits until nothing answers on the port any more. Exit code 0 = the
# port is free, 1 = something still answers (the caller should say so).

DISPLAY_DIR="$(cd "$(dirname "$0")" && pwd)"
PORT="${DND_DISPLAY_PORT:-5001}"
PID_FILE="$DISPLAY_DIR/app.pid"

_answers() {
  curl -sk -m 1 "http://127.0.0.1:$PORT/ping" >/dev/null 2>&1 \
    || curl -sk -m 1 "https://127.0.0.1:$PORT/ping" >/dev/null 2>&1
}

_stop_all() {
  if [[ -f "$PID_FILE" ]]; then
    kill -9 "$(cat "$PID_FILE")" 2>/dev/null || true
    rm -f "$PID_FILE"
  fi
  pkill -9 -f "[Pp]ython[^ ]* .*dnd-display-app" 2>/dev/null || true   # python processes only, not a shell that merely names it
  if command -v powershell.exe >/dev/null 2>&1; then
    powershell.exe -NoProfile -Command "
      Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" |
        Where-Object { \$_.CommandLine -like '*dnd-display-app*' } |
        ForEach-Object { Stop-Process -Id \$_.ProcessId -Force -ErrorAction SilentlyContinue };
      Get-NetTCPConnection -LocalPort $PORT -State Listen -ErrorAction SilentlyContinue |
        ForEach-Object { Stop-Process -Id \$_.OwningProcess -Force -ErrorAction SilentlyContinue }
    " >/dev/null 2>&1 || true
  else
    if command -v lsof >/dev/null 2>&1; then
      for p in $(lsof -t -iTCP:"$PORT" -sTCP:LISTEN 2>/dev/null); do kill -9 "$p" 2>/dev/null || true; done
    elif command -v fuser >/dev/null 2>&1; then
      fuser -k "$PORT/tcp" >/dev/null 2>&1 || true
    fi
  fi
}

for attempt in 1 2 3; do
  _stop_all
  for i in $(seq 1 10); do
    _answers || exit 0
    sleep 0.3
  done
done
echo "An old display is still answering on port $PORT and could not be stopped."
echo "Close every window running the D&D display (or restart the computer), then try again."
exit 1
