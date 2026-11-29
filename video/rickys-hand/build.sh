#!/bin/zsh
# Rebuild Ricky's Hand after you change something. One command, no Claude needed.
#
#   ./build.sh                    everything: re-light from the rules, render the working video, open it
#   ./build.sh 60 30              just 30 seconds starting at 1:00 (fast: about a minute)
#
# WHAT TO EDIT, then run this:
#   lights/xxxmas/show/markers/rickys_hand.yaml
#       sections   - where each section starts (bar, at), its screen colour (a swatch letter),
#                    and `ups: off` for a section with no up lights
#       hooks      - every "Ricky's hand": the T-bar comes on at each one
#       cues       - fog hits: {name: fog, at: seconds, dur: seconds}
#   lights/xxxmas/show/looks.yaml
#       the looks themselves: which colour and how bright each light is
#   lights/xxxmas/light_cues.py   (top of the file)
#       HOOK_LEN, TAIL - how long the T-bar stays on, how long the dark at a section's end
#   video/rickys-hand/swirl.py    (top of the file)
#       FADE_DOWN, FADE_UP, KIND - the picture's fades and how each kind of section moves
#
# AUDIO: uses out/MIX.wav if you have exported one from Bitwig (from bar 1); otherwise the scratch stems.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
python3 ../../lights/xxxmas/light_cues.py rickys_hand
if [ -f out/MIX.wav ]; then audio=out/MIX.wav; note="BITWIG MIX"; else audio=out/SCRATCH-reference-stems.wav; note="SCRATCH AUDIO"; fi
ver=$(sed -n 's/^VERSION, DATE, NOTE = "\(v[0-9]*\)".*/\1/p' swirl.py)
args=(); name="rickys-hand-PREPROD-$ver"
if [ $# -ge 2 ]; then args=(--start "$1" --seconds "$2"); name="$name-from$1s"; fi
uv run --quiet --with numpy --with pyyaml --with pillow python swirl.py --labels --note "$note" --audio "$audio" "${args[@]}" --out "out/$name.mp4"
open "out/$name.mp4"
