# Sections, until the MARKS exports arrive

One file per number that has **no MARKS track and no `markers.json` yet**: its
sections, copied by hand on 2026-12-12 from where each file's `source` says,
and renamed to schema names where the project's own names are not. They exist
so every number can have a rehearsal video now.

They are stand-ins. When a number's project delivers its `MARKS v1` MIDI and
`markers.json`, read that instead (`lights/xxxmas/from_marks.py <track> <midi>`)
and delete its file here.

    cd lights/xxxmas
    uv run --with mido --with pyyaml python from_marks.py try_it - --markers ../../songs/marks/sections/try_it.json
