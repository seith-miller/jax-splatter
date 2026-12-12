# video

The act's video identity: live visuals direction, synced-video sets, VJ
material. Individual event rigs (OBS scenes, lower-thirds) live with the
event in interzone; renders and shot catalogs are produced by the djseith
pipeline. What belongs here is direction and act-level material.

- [interstitials.md](interstitials.md) — the between-song broadcast: the
  core's entertainment news covering Jax as a C-list has-been.
- [playback-rig.md](playback-rig.md) — the rig that runs tracks, video
  packages and cues.
- [sprites/](sprites/) — the chase: a late-NES belt-scroller through a VHS
  pass and a glitch filter, every action cued from a number's MARKS reading.
  A sketch; previews only.
- [rehearsal/](rehearsal/) — the rehearsal video for any number, drawn from
  its MARKS reading: section colour, section name, bars to the next section,
  a flag for each note sounding, the lights. What plays on the screen until
  the number's own video exists. Its audio is the number's official
  rehearsal mix, `<project>/aligned/REHEARSAL MIX v<n>.wav`, exported from
  bar 1. `rehearsal.py <track> --project JS_<song>`.
- [preprod.py](preprod.py) — the pre-production band every working copy carries.
