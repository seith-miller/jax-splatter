# songs

The act's musical body of work: crates (the DJ library), originals, sets in
progress. The canonical crate list is [crates.md](crates.md) — Spotify is the
live source; this file is the copy that survives it. Original tracks are
catalogued in record-producer-hq until they land here on release.

Tooling that feeds this: [seith-miller/djseith](https://github.com/seith-miller/djseith)
(audio ETL — download, analyze, time-stretch, stem-separate) reads playlist
URLs from its own `playlists.md`; keep that file pointed at whatever crates
are in active rotation. A TIDAL sync path (Spotify crates → TIDAL) is planned
to live in gather, not here.

New tracks are written with the ensemble and its paperwork in mind from the
start — see [writing-for-the-ensemble.md](writing-for-the-ensemble.md). Most
of it is cheap before a track exists and expensive afterwards, especially
section lengths against the choreo count grid.

Covers get a **dossier** before anyone plays them —
[covers/](covers/): who wrote it, how it was made, every tab and
transcription that exists (linked, never copied), and what our own analysis
found. Know the song before you touch it.

Every song's Bitwig project carries a **MARKS** track: MIDI notes that say
what the music and the stage are doing, for lights and video to interpret.
The versioned schema is [marks/marks.yaml](marks/marks.yaml); how to mark a
song is in [marks/README.md](marks/README.md).
