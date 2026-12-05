#!/usr/bin/env bash
# start-display.sh — Launch the DnD cinematic display companion
#
# Usage:
#   bash start-display.sh              # LAN mode, HTTP (default): the TV and other devices can connect
#   bash start-display.sh --local      # this computer only (localhost)
#   bash start-display.sh --tls        # LAN mode, HTTPS ← use this on public/untrusted networks
#   bash start-display.sh --menu       # open on the Main Menu (combine with any of the above)
#
# LAN is the default. Guests and new devices connect instantly with no setup;
# input from a new device waits for the DM's approval, and the Main Menu, Settings
# and Quit only answer to this computer.
# TLS adds encryption but requires a one-time certificate install on each device.

# Force UTF-8 for every python this script spawns (display app, RT resolver,
# http.server) — on non-English Windows the default codepage mangles text.
export PYTHONUTF8=1

DISPLAY_DIR="$(cd "$(dirname "$0")" && pwd)"

# Find a Python that actually runs. On Windows, "python3" is often a Microsoft
# Store placeholder that prints an error instead of starting Python.
PY=""
for cand in python3 python py; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" -c "import sys; sys.exit(0 if sys.version_info[0] == 3 else 1)" >/dev/null 2>&1; then
    PY="$cand"; break
  fi
done
if [ -z "$PY" ]; then
  echo "Python 3 was not found. Install it from python.org, then try again."
  exit 1
fi

LOG="$DISPLAY_DIR/app.log"               # process log — recreated each launch
PID_FILE="$DISPLAY_DIR/app.pid"          # process pid  — recreated each launch
CERT_SERVER_PID="$DISPLAY_DIR/.cert-server.pid"
# Writable runtime dir (update-safe) — TLS certs live here so they survive
# /plugin update and devices don't have to re-trust them. Resolve via paths.py.
RT="$("$PY" -c "import sys,os;sys.path.insert(0,os.path.join('$DISPLAY_DIR','..','scripts'));from paths import runtime_dir;print(runtime_dir())" 2>/dev/null)"
[ -z "$RT" ] && { RT="${DND_CAMPAIGN_ROOT:-$HOME/.claude/dnd}/.runtime"; mkdir -p "$RT"; }

# ── Parse flags ───────────────────────────────────────────────────────────────
LAN_FLAG="--lan"
MENU_FLAG=""
TLS_MODE=false

for arg in "$@"; do
  case "$arg" in
    --lan) LAN_FLAG="--lan" ;;      # accepted for old callers; LAN is already the default
    --local) LAN_FLAG="" ;;
    --tls) TLS_MODE=true ;;
    --menu) MENU_FLAG="--menu" ;;
  esac
done

if $TLS_MODE && [[ -z "$LAN_FLAG" ]]; then
  echo "Error: --tls requires --lan (TLS is only meaningful for network access)"
  exit 1
fi

# ── Get LAN IP ────────────────────────────────────────────────────────────────
LAN_IP=""
if [[ -n "$LAN_FLAG" ]]; then
  # Python first: it works the same on Windows, macOS and Linux (a UDP "connect"
  # sends nothing; it only asks the OS which address it would use).
  LAN_IP=$("$PY" -c "import socket;s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.connect(('8.8.8.8',80));print(s.getsockname()[0])" 2>/dev/null \
        || ipconfig getifaddr en0 2>/dev/null \
        || ipconfig getifaddr en1 2>/dev/null \
        || hostname -I 2>/dev/null | awk '{print $1}')
fi

# ── TLS: generate cert if missing, then start cert server ────────────────────
if $TLS_MODE; then
  if [[ ! -f "$RT/cert.pem" || ! -f "$RT/key.pem" ]]; then
    echo "Generating self-signed certificate..."
    openssl req -x509 -newkey rsa:2048 \
      -keyout "$RT/key.pem" \
      -out    "$RT/cert.pem" \
      -days 3650 -nodes \
      -subj "/CN=dnd-display" \
      -addext "subjectAltName=IP:${LAN_IP:-127.0.0.1},IP:127.0.0.1" 2>/dev/null \
    && echo "Certificate generated (valid 10 years)." \
    || { echo "Error: openssl not found. Install it or use HTTP mode (remove --tls)."; exit 1; }
  fi

  # Start cert server (plain HTTP on :8080 so devices can download the cert from $RT)
  if [[ -f "$CERT_SERVER_PID" ]]; then
    kill "$(cat "$CERT_SERVER_PID")" 2>/dev/null || true
    rm -f "$CERT_SERVER_PID"
  fi
  "$PY" -m http.server 8080 --directory "$RT" > /dev/null 2>&1 &
  echo $! > "$CERT_SERVER_PID"
else
  # HTTP mode: shut down any leftover cert server from a previous TLS session
  if [[ -f "$CERT_SERVER_PID" ]]; then
    kill "$(cat "$CERT_SERVER_PID")" 2>/dev/null || true
    rm -f "$CERT_SERVER_PID"
  fi
fi

SCHEME=$($TLS_MODE && echo "https" || echo "http")

# ── Stop every previous display (old versions included) ──────────────────────
# Not just the last pid: on Windows an old copy can keep listening next to the
# new one and keep answering. stop-displays.sh waits until the port is free.
bash "$DISPLAY_DIR/stop-displays.sh" || exit 1

# The version this launcher belongs to; checked against the running display below.
EXPECTED_VERSION="$("$PY" -c "import json,os,sys;print(json.load(open(os.path.join(sys.argv[1],'..','..','.claude-plugin','plugin.json'),encoding='utf-8')).get('version',''))" "$DISPLAY_DIR" 2>/dev/null)"
[ -z "$EXPECTED_VERSION" ] && EXPECTED_VERSION="$(tr -d '[:space:]' < "$DISPLAY_DIR/../../../VERSION" 2>/dev/null)"

# ── Dependency check (first run) ──────────────────────────────────────────────
# The display companion is optional — core gameplay (dice, combat, tracker, XP,
# state) is pure stdlib and runs without it. But if the user asked for the
# display, fail with the exact one-time install command rather than a silent
# "server may not have started" further down.
if ! "$PY" -c "import flask, flask_cors" 2>/dev/null; then
  echo "The display companion needs its Python dependencies (one-time install):"
  echo "    pip3 install -r \"$DISPLAY_DIR/requirements.txt\""
  echo ""
  echo "Core gameplay works without the display — you can keep playing and add"
  echo "the companion later by running the command above, then /dnd display start."
  exit 1
fi

# ── Start Flask ───────────────────────────────────────────────────────────────
APP_ARGS="$LAN_FLAG $MENU_FLAG"
$TLS_MODE && APP_ARGS="$APP_ARGS --tls"

LOCAL_URL="${SCHEME}://localhost:5001"
CHECK_URL="${SCHEME}://127.0.0.1:5001"

# The version the display that answers on the port says it is ("" = an old copy
# that does not report one).
_running_version() {
  curl -sk -m 2 "$CHECK_URL/menu/health" 2>/dev/null \
    | "$PY" -c "import json,sys;print(json.load(sys.stdin).get('version',''))" 2>/dev/null
}

_start_app() {
  nohup "$PY" "$DISPLAY_DIR/dnd-display-app.py" $APP_ARGS > "$LOG" 2>&1 &
  echo $! > "$PID_FILE"
}

_start_app
VERSION_OK=false
for try in 1 2; do
  # Wait up to 5 s for the server to become ready
  UP=false
  for i in $(seq 1 10); do
    sleep 0.5
    curl -sk "$CHECK_URL/ping" > /dev/null 2>&1 && { UP=true; break; }
  done
  $UP || break                       # did not start at all: reported below
  RUNNING_VERSION="$(_running_version)"
  if [[ -z "$EXPECTED_VERSION" || "$RUNNING_VERSION" == "$EXPECTED_VERSION" ]]; then
    VERSION_OK=true; break
  fi
  # Something else answers: an old display survived. Stop everything and start again once.
  echo "An older display (version ${RUNNING_VERSION:-unknown}) was still answering; stopping it and starting version $EXPECTED_VERSION again."
  bash "$DISPLAY_DIR/stop-displays.sh" || break
  _start_app
done
if $UP && ! $VERSION_OK; then
  echo ""
  echo "WARNING: the display that answers is version ${RUNNING_VERSION:-unknown}, not $EXPECTED_VERSION."
  echo "Close every window running the D&D display (or restart the computer), then start again."
  exit 1
fi

for i in 1; do
  if curl -sk "$CHECK_URL/ping" > /dev/null 2>&1; then
    echo ""
    echo "Display started — $LOCAL_URL   (version $RUNNING_VERSION)"
    [[ -n "$LAN_IP" ]] && echo "On the TV / other devices open:  ${SCHEME}://${LAN_IP}:5001"

    if $TLS_MODE; then
      echo ""
      echo "══════════════════════════════════════════════════════════════"
      echo "  TLS MODE — one-time certificate install required per device"
      echo "══════════════════════════════════════════════════════════════"
      echo ""
      echo "  A plain HTTP server is running on :8080 so devices can"
      echo "  download the cert without needing to trust it first."
      echo ""
      echo "  Step 1 — on each new device, open:"
      echo "           http://${LAN_IP}:8080/cert.pem"
      echo ""
      echo "  iOS (iPhone / iPad):"
      echo "    Safari will say 'Allow' to download → tap Allow"
      echo "    Settings → General → VPN & Device Management → install profile"
      echo "    Settings → General → About → Certificate Trust Settings → enable"
      echo ""
      echo "  Android:"
      echo "    Chrome downloads the file → open it → install as CA Certificate"
      echo ""
      echo "  Mac (other than this machine):"
      echo "    Open cert.pem → Keychain Access → mark as Always Trust"
      echo ""
      echo "  Step 2 — open  https://${LAN_IP}:5001  in the device browser."
      echo "  No further warnings after the cert is trusted."
      echo ""
      echo "  The cert server on :8080 runs until the display is stopped."
      echo ""
      echo "  NOTE: TLS is only needed on public or untrusted networks."
      echo "  For home/trusted LANs, plain HTTP (--lan, no --tls) is"
      echo "  simpler: guests connect instantly with no setup required."
      echo "══════════════════════════════════════════════════════════════"
    fi

    open "$LOCAL_URL" 2>/dev/null || true
    exit 0
  fi
done

echo "Warning: display server may not have started. Check $LOG for details."
exit 1
