# MARKS — the note track that tells lights and video what the song is doing

One MIDI track in each `JS_<song>` Bitwig project, named **`MARKS v1`**. Its
notes describe **the music and the stage, never the lights or the picture**.
Jax marks what is happening; the lighting and video sides interpret it.

**The schema is [marks.yaml](marks.yaml)**, version **1.0**, draft. That file
is the only definition of the pitches and the marker names. This page is how
to use it and why it is the way it is.

## Marking a song

1. **Name the cue markers** for the sections: `INTRO`, `V1`, `CH1`, `RIFF`,
   `CHANT`, `OUTRO`, and `END` where the number stops. The allowed stems are
   in the schema under `sections.stems`.
2. **Add a MIDI track named `MARKS v1`** with one clip from bar 1 to `END`.
3. **Draw what happens**, by ear. Use only the notes you need; a note you
   never use means "not marked in this song".
4. **Export the clip** as MIDI into the project's `aligned/` folder.

### The keys you draw

Lower octave, black keys only (C1–B1): what is true right now.

| Key | Name | Hold it while |
|---|---|---|
| C♯1 | `VOX` | the lead voice is singing, phrase by phrase |
| D♯1 | `GROUP` | more than one voice: gang, choir, chant |
| F♯1 | `LEAD` | an instrument has the lead line |
| G♯1 | `ENERGY` | sets how big the music is until the next one; **velocity is the level** |

Upper octave (C3–B3): what just happened.

| Key | Name | Means |
|---|---|---|
| A3 | `TITLE` | the title line is being sung, held for its length |
| B3 | `SILENCE` | everything stops, held for its length |
| C♯3 | `HIT` | an accent worth answering; a few per song, never every beat |
| D♯3 | `BUILD` | held while the tension rises |
| F♯3 | `PEAK` | the biggest moment of the number |
| G♯3 | `ENTER` | someone enters, held while they are on |
| A♯3 | `BIT` | a prop or a bit, held while it is out |

Start is when, length is how long, pitch is what. Velocity matters on
`ENERGY` and nowhere else. Notes are read where you put them, never snapped.

## Decisions (2026-12-12)

Reconciled from the lighting thread's event list and the record producer
thread's `lights-cue-map.md` draft v1. Jax gave the lighting thread the final
call.

| Question | Decision | Why |
|---|---|---|
| What the notes describe | The music and the stage only | Both threads agreed. Lighting words (strobe, fog, sides) stay out. |
| Track name | `MARKS v1`, not `LIGHTS` | The notes are not lighting cues and video reads them too. The version rides in the name. |
| Two octaves, a gap between | Adopted: MIDI 36–47 and 60–71 | Two lanes in the piano roll. |
| The seven events | Adopted unchanged | |
| Who is carrying it (`VOX`, `GROUP`) | Adopted | |
| `SOLO` note | Renamed `LEAD` | `SOLO` is already a section marker. |
| Section notes on the white keys | **Reserved, not drawn** in 1.x | The cue markers already hold the structure and the Bridge reads them. A generated copy in the notes has to be regenerated every time a marker moves. The seven keys are kept for the day the track is sent live. |
| Section kinds: riff and chant | Kept distinct, as marker stems | A marker's stem gives its kind (`RIFF`, `CHANT`) and each kind sits in one of the seven families (`inst`, `break`). Ricky's Hand keeps lighting them separately and no key is spent. |
| Energy of a section | Its own note, `ENERGY`, on a spare black key | Velocity on a generated section note would be overwritten by the generator. A hand-drawn note survives, and energy can change inside a section. |
| Velocity elsewhere | Ignored in 1.x | One less thing to get right while marking. |

## Versions

`marks.yaml` carries `version: MAJOR.MINOR`.

- **MINOR** adds without changing what exists: a spare pitch gets a meaning,
  a marker stem is added, a reserved key goes active. Old clips stay valid.
- **MAJOR** changes or removes a meaning. The track name changes with it
  (`MARKS v2`), so a reader can tell which meanings a clip was drawn under,
  and v1 clips stay readable until they are redrawn.
- Every change is a commit to `marks.yaml` plus a line here.

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-12 | First version. Draft until one number has been lit from it. |

## Reading a track

```bash
# check a track and print what it says
uv run --with mido --with pyyaml python songs/marks/marks.py "<project>/aligned/22 MARKS v1 midi.mid"

# turn it into the number's lighting markers file, then the lighting timeline
cd lights/xxxmas
uv run --with mido --with pyyaml python from_marks.py rickys_hand "<project>/aligned/22 MARKS v1 midi.mid"
uv run --with pyyaml python light_cues.py rickys_hand
```

[marks.py](marks.py) is the reader. It loads `marks.yaml`, reads the notes
from the MIDI file and the sections from the cue markers, and lists
everything wrong at once; it repairs nothing.

**Where the cue markers and tempo come from:** a `markers.json` beside the
MIDI file (what `bw markers` prints, plus `"bpm"`), or `--markers` and
`--bpm`. To make that file, open **this song's** project in Bitwig and run
the reader once with `--bridge`: it reads the markers and tempo off the open
project and saves `markers.json`. The Bridge is never used without that
flag. It reads whichever project is on screen, and on 2026-12-12 it paired
Ricky's Hand's notes with another song's sections without any error.

`lights/xxxmas/from_marks.py` writes the full reading to
`lights/xxxmas/show/marks/<track>.yaml` and updates the number's markers
file: sections move to their cue markers, and `hooks:` is rewritten from
the `TITLE` notes, each with the length it was drawn. Colours, looks, fog
and comments in that file are untouched. A song with no markers file gets a
new one with a colour proposed for each kind of section, marked as a
proposal.

What lights do with each note today: sections and `TITLE` drive the
timeline. The other notes are read, checked and saved in the reading, and
nothing acts on them yet.

## Not built yet

- **Rules for the other notes** (`SILENCE`, `PEAK`, `ENTER`, `ENERGY` and
  the rest): read, not yet acted on.
- **Video**: `video/rehearsal/rehearsal.py` draws a rehearsal video for
  any number straight from its reading. Each number's own video package
  still takes its hooks from the lighting markers file, which
  `from_marks.py` now writes.
- **Ricky's Hand's cue markers from its own project.** Its real `MARKS v1`
  track is read (24 title lines, at the times already on file), but against
  the sections already in its markers file: no `markers.json` has been saved
  from the project yet. `video/rickys-hand/tools/hooks_from_midi.py` is
  superseded and goes when that is done.
- **Sending the track live** to the rig over a MIDI port, in place of the
  export. That is when the reserved white keys get written.

## Before a number's MARKS track exists

[sections/](sections/) holds the sections of the eight numbers with no MARKS
export yet, copied from the charts and project notes (2026-12-12). `-` in place
of the MIDI file reads sections alone, so every number has a rehearsal video
and a lighting timeline now. Those readings say `notes: NONE`; nothing in them
says what happens inside a section. Colours in the new markers files are
proposals by rule, not Jax's choices.

