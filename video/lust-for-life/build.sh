#!/bin/zsh
# Rebuild Lust for Life after you change something. One command, no Claude needed.
#
#   ./build.sh                    the whole working video (about a minute), then open it
#   ./build.sh 60 30              just 30 seconds starting at 1:00
#   ./build.sh clean              the copy without the PREPRODUCTION band or labels, no audio
#
# WHAT TO EDIT, then run this:
#   lights/xxxmas/show/markers/lust_for_life.yaml
#       sections      - the bar each section starts on
#       first_bar_at  - where bar 9 lands in the audio file (change it when a new bounce has a different lead-in)
#   video/lust-for-life/picks.yaml  - the shot for each section, written by the shot picker (../shot-picker/pick.sh)
#   video/lust-for-life/matte.py    (top of the file)
#       SHOTS  - which film plays in each section, from where, how fast, mirrored or not
#       KIND   - how each kind of section looks: square size, colours, how the swirl turns, how often it tears
#       SRC    - the film files and the grey level that counts as white
#
# AUDIO: uses out/MIX.wav if you have put one there; otherwise the newest bounce in the Bitwig project folder.
# After a change, check it for flashing: python3 ~/Code/dildozer/src/dildozer/video/flashcheck.py out/<file>.mp4
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
run=(uv run --quiet --with numpy --with pyyaml --with pillow python matte.py)
if [ "${1:-}" = clean ]; then "${run[@]}" --out out/lust-for-life-matte-clean.mp4; exit 0; fi
if [ -f out/MIX.wav ]; then audio=out/MIX.wav; note="MIX"
else audio=$(ls -t "$HOME/Documents/Bitwig Studio/Projects/JS_lust-for-life/"JS_lust-for-life\ 20*.wav | head -1)
     note="BOUNCE $(echo "$audio" | sed -n 's/.* 20[0-9][0-9]-\([0-9-]*\) .*/\1/p')"; fi
ver=$(sed -n 's/^VERSION, DATE = "\(v[0-9]*\)".*/\1/p' matte.py)
args=(); name="lust-for-life-PREPROD-$ver"
if [ $# -ge 2 ]; then args=(--start "$1" --seconds "$2"); name="$name-from$1s"; fi
"${run[@]}" --labels --note "$note" --audio "$audio" "${args[@]}" --out "out/$name.mp4"
open "out/$name.mp4"
