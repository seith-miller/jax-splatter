#!/bin/zsh
# Run a number on the rig: video on the screen, lights following it. For tech rehearsal.
#
#   ./run.sh                       Ricky's Hand, fullscreen, from the top
#   ./run.sh rickys_hand --from 60 start a minute in
#   ./run.sh rickys_hand --window  video in a window
#   ./run.sh rickys_hand --no-video lights only
#   ./run.sh --check               is the cable seen? is a console up? then stop
#
# ORDER THAT WORKS: lights and USB-DMX cable in FIRST, then this. If a console is already running (the Blender
# pre-visualization starts one with no hardware), quit that first: this script will tell you.
# In the player: space pauses, left/right arrows seek, q quits. The lights follow all three.
#   DRIVER=open-dmx|enttec-pro     which cable (default open-dmx, the plain FTDI kind)
#   LATENCY=0.05                   seconds the lights lead the picture; tune by eye
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
LC=${LIGHTING_CONSOLE:-$HOME/Code/lighting-console}
CONSOLE=${CONSOLE:-http://127.0.0.1:8730}
setopt null_glob
ports=(/dev/tty.usbserial* /dev/tty.usbmodem*); port=${ports[1]:-}
up=$(curl -s -m 1 "$CONSOLE/api/health")
echo "cable:   ${port:-NONE FOUND - no USB-DMX interface is plugged in}"
echo "console: ${up:-not running}"
[ "${1:-}" = "--check" ] && exit 0

pid=""
if [ -z "$up" ]; then
  driver=dummy; [ -n "$port" ] && driver=${DRIVER:-open-dmx}
  [ -z "$port" ] && echo "!! no cable: running on the dummy driver. The lights will NOT come on."
  uv run -q --with pyserial --with pyyaml python3 "$LC/mixer/server.py" --rig "$HERE/rig.yaml" --show "$HERE/show" --venues "$HERE/venues" --stages "$HERE/stages" --driver "$driver" > /tmp/xxxmas-console.log 2>&1 &
  pid=$!; trap '[ -n "$pid" ] && kill $pid 2>/dev/null' EXIT INT TERM
  for _ in 1 2 3 4 5 6 7 8 9 10; do curl -s -m 1 "$CONSOLE/api/health" >/dev/null && break; sleep 0.5; done
  curl -s -m 1 "$CONSOLE/api/health" >/dev/null || { echo "the console did not start - see /tmp/xxxmas-console.log"; tail -5 /tmp/xxxmas-console.log; exit 1; }
elif [ -n "$port" ] && echo "$up" | grep -q dummy; then
  echo "!! a console is already up WITHOUT hardware. Run ./lights.sh (it restarts the console on the cable), then this again."
  exit 1
fi
track=${1:-rickys_hand}; [ $# -gt 0 ] && shift
CONSOLE="$CONSOLE" uv run -q --with pyyaml python3 -B "$HERE/run_number.py" "$track" "$@"
