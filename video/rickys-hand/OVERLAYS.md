# Ricky's Hand - the overlays on the swirl

The number is cut in nicer-splicer (project `rickys-hand`, kept in `~/nicer-splicer-projects/`). The swirl is
the base track; these ride on top of it. Source clips and the rendered overlays are media, kept outside the
repo in `~/Movies/jax-splatter/rickys-hand/`.

## The puppet hands - on every "Ricky's hand"

Jax's gesture: the left hand held up, the right hand pointing at it. Both hands are bare (the eye and face
patch were tried and dropped, 2026-11-29) and they arrive TOGETHER: one fade, one push toward the camera.

| Step | How |
|---|---|
| Source | `hand-vocative-takes.mov` - four takes, opening at 6.0, 10.0, 15.2 and 18.9 s |
| Track it | `mcm face --video <clip> --max-width 0 --record takes.jsonl` (motion-capture-marionette) |
| Render the puppet | `blender -b --python render/live_drive.py -- assets/avatars/seith.glb --palms --preset jax-hand --swatch lights/xxxmas/show/palettes/jax.json --hand E --eye-hand none --render-session takes.jsonl --render-from A --render-to B --render-size 1440x1080 --render-zoom 0.72 --render-hold 0.25` - transparent PNGs, no window. A and B bracket only the span where BOTH hands are tracked, so neither pops in late |
| Entrance | `tools/overlay_entrance.py frames/ out/` - 0.30 s fade in with a push from 84% to 100% over 0.5 s, a slow drift to 104%, 0.25 s fade out |
| Encode | VP9 WebM with alpha (`-c:v libvpx-vp9 -pix_fmt yuva420p`) -> `puppet/rickys-hand-puppet-take{1..4}.webm` |
| Place | one clip per hook (24, from `lights/xxxmas/show/markers/rickys_hand.yaml`), takes in rotation, started 0.15 s before the hook so the fade is half done on it |

Colour is the signed swatch: Slime Ink (E). Slime (D) read as blown out.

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
