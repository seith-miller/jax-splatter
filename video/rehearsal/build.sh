#!/bin/zsh
# The rehearsal videos, in two steps, so a note on one number never means rendering everything again.
#
#   ./build.sh picture 06        the number's PICTURE alone (the slow part), stored in ~/Movies/jax-splatter/rehearsal/src/
#   ./build.sh hud 06            the words, the lights and the rehearsal mix over the stored picture (minutes)
#   ./build.sh both 06           one after the other
#   ./build.sh hud all           every number (three at a time)
#   ./build.sh hud 06 --start 60 --seconds 20      a piece of it
#
# A note about the picture: change the recipe below (or the code it runs), `picture NN`, `hud NN`.
# A note about the words, the lights or the sound: `hud NN` only.
# The stored picture's frame 0 is bar 1. Numbers 01 and 02 are film mattes made on the video/lust-for-life branch
# (worktree ~/Code/jax-splatter-lust-for-life): `./build.sh clean` in that number's folder, then `picture NN` here.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
O=~/Movies/jax-splatter/rehearsal; S=$O/src; mkdir -p $S
LFL=~/Code/jax-splatter-lust-for-life/video
py=(uv run -q --with numpy --with pyyaml --with pillow python)
#        track                      master                      audio-offset  title
typeset -A T M A N
T[01]=lust_for_life;             M[01]=lust-for-life;             A[01]=0;   N[01]="LUST FOR LIFE"
T[02]=nice_n_sleazy;             M[02]=nice-n-sleazy;             A[02]=0;   N[02]="NICE 'N' SLEAZY"
T[03]=piss_on_me;                M[03]=piss-on-me;                A[03]=8.0; N[03]="PISS ON ME"
T[04]=dead_souls;                M[04]=dead-souls;                A[04]=0;   N[04]="DEAD SOULS"
T[05]=rickys_hand;               M[05]=rickys-hand;               A[05]=0;   N[05]="RICKY'S HAND"
T[06]=put_your_pussy_on_my_face; M[06]=put-your-pussy-on-my-face; A[06]=0;   N[06]="PUT YOUR PUSSY ON MY FACE"
T[07]=try_it;                    M[07]=try-it;                    A[07]=0;   N[07]="TRY IT"
T[08]=deceptacon;                M[08]=deceptacon;                A[08]=0;   N[08]="DECEPTACON"
T[09]=be_your_man;               M[09]=your-man;                  A[09]=0;   N[09]="BE YOUR MAN"

picture() {                      # THE RECIPES: what each number's picture is
  local n=$1 t=${T[$1]} out=$S/$1-${T[$1]}-picture.mp4
  case $n in
    01) ffmpeg -y -v error -i $LFL/lust-for-life/out/lust-for-life-matte-clean.mp4 -vf "tpad=start_duration=18.779" -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -an $out ;;   # the silent-film matte, grain kept; it begins 18.779 s after bar 1
    02) cp $LFL/nice-n-sleazy/out/nice-n-sleazy-matte-clean.mp4 $out ;;                   # the matte, clean finish, no bass line
    03) uv run -q --with pyyaml --with numpy python ../piss-on-me/assemble.py --out $out ;;            # the hygiene and swimming films, rough
    04) (cd ../rickys-hand && $py swirl.py --track $t --mono --iris --out $out) ;;        # the moire, black and white, in a silent-film iris
    05) cp ~/nicer-splicer-projects/rickys-hand/builds/bld_606056e076.mp4 $out ;;         # THE CUT Jax likes (2026-11-30, ../rickys-hand/OVERLAYS.md): the swirl, the puppet hands on every hook, the reaching hand in the chant
    06) (cd ../rickys-hand && $py swirl.py --track $t --pair --glitter --out $out) ;;     # swirl and glitter, no black
    07) $py rehearsal.py $t --bare --world track --swap ice --out $out ;;                 # the track racer
    08) $py rehearsal.py $t --bare --world chase --swap pink --out $out ;;                # the chase
    09) $py rehearsal.py $t --bare --world chase --swap blood --out $out ;;               # not decided: the chase stands in
  esac
  echo "picture $out"
}
hud() {
  local n=$1; shift
  $py rehearsal.py ${T[$n]} --master ${M[$n]} --audio-offset ${A[$n]} --title "${N[$n]}" --under $S/$n-${T[$n]}-picture.mp4 \
      --out "$O/$n-${T[$n]}-REHEARSAL.mp4" "$@" 2>&1 | grep -v "Broken pipe\|muxing\|trailer\|closing file\|Last message" || true
}
what=$1; which=$2; shift 2
[ $which = all ] && which=(01 02 03 04 05 06 07 08 09)
k=0
for n in $which; do
  ( [ $what != hud ] && picture $n; [ $what != picture ] && hud $n "$@"; true ) &
  k=$((k + 1)); [ $((k % 3)) = 0 ] && wait
done
wait
