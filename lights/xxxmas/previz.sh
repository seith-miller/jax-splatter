#!/bin/zsh
# The XXXmas pre-visualization, two ways.
#
#   previz.sh live                 the rehearsal room: lighting-console's console + Blender following it.
#                                  Recall looks at http://127.0.0.1:8730, pick the room at /twin.
#   previz.sh still [look ...]     one PNG per look into out/, no console needed (default: every look)
#   previz.sh top [look]           the same, looking straight down: where the beams land
#
#   WALL=/path/loop.mp4            what plays on the screen (default: the XXXmas event loop, 4:3)
#   FRAME=2088                     which frame of it the still shows (default 90)
#   LIGHTING_CONSOLE=~/Code/lighting-console
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
LC=${LIGHTING_CONSOLE:-$HOME/Code/lighting-console}
BLENDER=${BLENDER:-/opt/homebrew/bin/blender}
WALL=${WALL:-$HOME/Code/jax-splatter-promo/video/xxxmas/cards/xxxmas-event-4x3.mp4}
[ -f "$WALL" ] || WALL=""
mode=${1:-still}; [ $# -gt 0 ] && shift

if [ "$mode" = live ]; then
  CONSOLE=http://127.0.0.1:8730
  if ! curl -s -m 1 "$CONSOLE/api/health" >/dev/null; then      # start the console on this show, and stop it when Blender quits
    uv run -q --with pyyaml python3 "$LC/mixer/server.py" --rig "$HERE/rig.yaml" --show "$HERE/show" --venues "$HERE/venues" --stages "$HERE/stages" &
    pid=$!; trap 'kill $pid 2>/dev/null' EXIT INT TERM
    for _ in 1 2 3 4 5 6 7 8 9 10; do curl -s -m 1 "$CONSOLE/api/health" >/dev/null && break; sleep 0.5; done
  else
    echo "a console is already up on $CONSOLE - using it (it may be on another show)"
  fi
  # put the Green Lantern up, so Blender opens on it
  curl -s -m 3 -X PUT -H 'Content-Type: application/json' -d '{"stage": "green-lantern-xxxmas"}' "$CONSOLE/api/twin" >/dev/null || true
  WALL="$WALL" "$LC/rehearse.sh"
  exit 0
fi

mkdir -p "$HERE/out"
tmp=$(mktemp -d)
uv run -q --with pyyaml python3 "$LC/mixer/stages.py" --rig "$HERE/rig.yaml" --venues "$HERE/venues" --stages "$HERE/stages" \
  --stage green-lantern-xxxmas > "$tmp/twin.json"
uv run -q --with pyyaml python3 -c "import yaml,json,sys; json.dump(yaml.safe_load(open('$HERE/show/looks.yaml')), open('$tmp/looks.json','w'))"
looks=("$@"); [ ${#looks[@]} -gt 0 ] || looks=($(python3 -c "import json; print(' '.join(json.load(open('$tmp/looks.json'))['looks']))"))
view=audience; suffix=""; [ "$mode" = top ] && { view=top; suffix="-top"; }
video=(); [ -n "$WALL" ] && video=(--video "$WALL")
for look in "${looks[@]}"; do
  LIGHTING_CONSOLE="$LC" "$BLENDER" --background --python "$HERE/previz.py" -- \
    --twin "$tmp/twin.json" --looks "$tmp/looks.json" --palette "$HERE/show/palettes/jax.json" \
    --look "$look" "${video[@]}" --frame "${FRAME:-90}" --view "$view" --render "$HERE/out/$look$suffix.png" 2>&1 | grep -E "rendered|Error|error|Traceback" || true
done
rm -rf "$tmp"
