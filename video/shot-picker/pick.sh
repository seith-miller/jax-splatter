#!/bin/zsh
# Open the shot picker. One command, no Claude needed.
#
#   ./pick.sh            cut any new films into shots, sort them into categories, start the picker, open it
#   ./pick.sh --no-index skip the indexing (faster when nothing new has been downloaded)
#
# The picker runs at http://localhost:8642 until you press Ctrl-C here.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
if [ "${1:-}" != --no-index ]; then
  uv run --quiet --with numpy python shotlib.py
  uv run --quiet --python 3.12 --with torch --with open_clip_torch --with pillow --with numpy python tags.py
fi
( sleep 1; open http://localhost:8642 ) &
uv run --quiet --python 3.12 --with pyyaml --with torch --with open_clip_torch --with pillow --with numpy python server.py
