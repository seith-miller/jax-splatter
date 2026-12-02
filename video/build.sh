#!/bin/zsh
# Rebuild a matte number's video after you change something. One command, no Claude needed.
# Run the link in the number's folder (video/lust-for-life/build.sh, video/nice-n-sleazy/build.sh): the folder
# says which number.
#
#   ./build.sh                    the whole working video, labelled, with the bounce; then open it
#   ./build.sh 60 30              just 30 seconds starting at 1:00
#   ./build.sh clean              the copy without the PREPRODUCTION band or labels, no audio
#
# WHAT TO EDIT, then run this:
#   lights/xxxmas/show/markers/<number>.yaml
#       sections      - the bar each section starts on, its kind, and (optional) its colours `pal`
#       first_bar_at  - where the first bar lands in the audio file (change it when a new bounce has a different lead-in)
#   video/<number>/picks.yaml   - the shot for each section, written by the shot picker (../shot-picker/pick.sh)
#   video/matte.py (top of the file)
#       KIND   - how each kind of section looks: colours, how the washes fold and drift, how often it tears
#       GRAIN_W, CRUSH - how grainy the matte is; how hard the finish is
#
# AUDIO: out/MIX.wav if you have put one there; otherwise the newest bounce in the Bitwig project JS_<number>.
# After a change, check it for flashing: python3 ~/Code/dildozer/src/dildozer/video/flashcheck.py out/<file>.mp4
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
n=$(basename "$HERE"); markers="../../lights/xxxmas/show/markers/${n//-/_}.yaml"
run=(uv run --quiet --with numpy --with pyyaml --with pillow python matte.py)
if [ "${1:-}" = clean ]; then "${run[@]}" --out "out/$n-matte-clean.mp4"; exit 0; fi
if [ -f out/MIX.wav ]; then audio=out/MIX.wav; note="MIX"
else audio=$(ls -t "$HOME/Documents/Bitwig Studio/Projects/JS_$n/"JS_$n\ 20*.wav | head -1)
     note="BOUNCE $(echo "$audio" | sed -n 's/.* 20[0-9][0-9]-\([0-9-]*\) .*/\1/p')"; fi
ver=$(sed -n 's/^video_version: *\(v[0-9]*\).*/\1/p' "$markers"); ver=${ver:-v1}
args=(); name="$n-PREPROD-$ver"
if [ $# -ge 2 ]; then args=(--start "$1" --seconds "$2"); name="$name-from$1s"; fi
"${run[@]}" --labels --note "$note" --audio "$audio" "${args[@]}" --out "out/$name.mp4"
open "out/$name.mp4"
