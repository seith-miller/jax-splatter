#!/bin/zsh
# Open the shot picker. One command, no Claude needed.
#
#   ./pick.sh            index any new films into the shot library, start the picker, open it in the browser
#   ./pick.sh --no-index skip the indexing (faster when nothing new has been downloaded)
#
# The picker runs at http://localhost:8642 until you press Ctrl-C here.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
if [ "${1:-}" != --no-index ]; then uv run --quiet --with numpy python shotlib.py; fi
( sleep 1; open http://localhost:8642 ) &
uv run --quiet --with pyyaml python server.py
