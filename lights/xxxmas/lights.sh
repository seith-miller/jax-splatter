#!/bin/zsh
# The lighting dashboard. Plug in the USB-DMX cable and the lights, then run this.
#
#   ./lights.sh          start the console on the cable and open its page: faders for every light, the looks,
#                        blackout, master. Leave it running; ./run.sh uses it to play a number.
#   ./lights.sh stop     stop the console (lights go dark)
#
# With no cable it still opens, on a dummy driver, so you can look around - but nothing will light.
# Run it again after plugging the cable in: it notices and restarts the console on the hardware.
#   DRIVER=open-dmx|enttec-pro   which cable (default open-dmx, the plain FTDI kind)
set -u
setopt null_glob
HERE="$(cd "$(dirname "$0")" && pwd)"
LC=${LIGHTING_CONSOLE:-$HOME/Code/lighting-console}
CONSOLE=http://127.0.0.1:8730
ports=(/dev/tty.usbserial* /dev/tty.usbmodem*); port=${ports[1]:-}
stop() { pkill -f "mixer/server.py" 2>/dev/null; sleep 0.5; }
if [ "${1:-}" = stop ]; then stop; echo "console stopped"; exit 0; fi

want=dummy; [ -n "$port" ] && want=${DRIVER:-open-dmx}
up=$(curl -s -m 1 "$CONSOLE/api/health")
if [ -n "$up" ]; then
  if { [ "$want" = dummy ] && echo "$up" | grep -q dummy; } || { [ "$want" != dummy ] && ! echo "$up" | grep -q dummy; }; then
    echo "console already up: $up"
  else
    echo "restarting the console on: $want"; stop; up=""
  fi
fi
if [ -z "$up" ]; then
  nohup uv run -q --with pyserial --with pyyaml python3 "$LC/mixer/server.py" --rig "$HERE/rig.yaml" --show "$HERE/show" --venues "$HERE/venues" --stages "$HERE/stages" \
    --driver "$want" > /tmp/xxxmas-console.log 2>&1 &
  for _ in 1 2 3 4 5 6 7 8 9 10; do curl -s -m 1 "$CONSOLE/api/health" >/dev/null && break; sleep 0.5; done
  curl -s -m 1 "$CONSOLE/api/health" >/dev/null || { echo "the console did not start:"; tail -5 /tmp/xxxmas-console.log; exit 1; }
fi
echo "cable:   ${port:-NONE - nothing will light until a USB-DMX cable is plugged in and you run this again}"
echo "driver:  $(curl -s -m 1 "$CONSOLE/api/health" | python3 -c 'import json,sys; print(json.load(sys.stdin)["driver"])')"
echo "page:    $CONSOLE"
open "$CONSOLE"
