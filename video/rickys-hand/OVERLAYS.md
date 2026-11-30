# Ricky's Hand - the overlays on the swirl

The number is cut in nicer-splicer (project `rickys-hand`, kept in `~/nicer-splicer-projects/`). The swirl is
the base track; these ride on top of it. Source clips and the rendered overlays are media, kept outside the
repo in `~/Movies/jax-splatter/rickys-hand/`.

## The hand with the eye - on every "Ricky's hand"

Jax's gesture: the left hand held up (it carries the eye), the right hand pointing at it.

| Step | How |
|---|---|
| Source | `hand-vocative-takes.mov` - four takes, opening at 6.0, 10.0, 15.2 and 18.9 s |
| Track it | `mcm face --video <clip> --max-width 0 --record takes.jsonl` (motion-capture-marionette) |
| Render the puppet | `blender -b --python render/live_drive.py -- assets/avatars/seith.glb --palms --preset jax-hand --swatch lights/xxxmas/show/palettes/jax.json --eye-hand left --render-session takes.jsonl --render-from A --render-to B --render-size 1440x1080 --render-zoom 0.72` - transparent PNGs, no window |
| Encode | VP9 WebM with alpha (`-c:v libvpx-vp9 -pix_fmt yuva420p`) -> `puppet/rickys-hand-puppet-take{1..4}.webm` |
| Place | one clip per hook (24, from `lights/xxxmas/show/markers/rickys_hand.yaml`), takes in rotation, started so the hand is open on the hook |

Colours are the signed swatch: hand Slime (D), face One-Sheet (W) turning Slime when the brows come down,
iris Electric Blue (F).

## The reaching hand - on "One hand reached out"

Jax's own hand, in silhouette, grasping up from the bottom of the screen. Chant section only.

| Step | How |
|---|---|
| Source | `hand-reach-out.mov`, second take (20.8-33.6 s); the wall before the hand enters (18.8-20.6 s) is the clean plate |
| Cut it out | `tools/hand_matte.py <clip> masks/ 18.8 20.6 20.8 33.6` - differs from the plate AND is redder than it, so the hand's shadow on the wall is not taken |
| Draw it | `tools/hand_silhouette.py masks/ out/ 20.8 A B` - Night fill, One-Sheet edge (plain black vanished into the swirl's black cells), bottom-anchored on a 1440x1080 canvas |
| Place | three clips on the three places the vocal sounds in the chant: 91.40, 104.75 and 110.50 s |

The three chant times come from the vocal stem's loudness, not from the words: the lyric aligner had no
confidence in that section. They are a proposal for Jax's ear.
