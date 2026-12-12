"""A number's bass line, from its MIDI, as notes in bounce seconds - for matte.py's sea line.

    uv run --with mido --with pyyaml python tools/midi_line.py nice_n_sleazy "<project>/aligned/10 BASS midi.mid" "<project>/aligned/11 BASS chorus runs midi.mid"

The MIDI files are on the project's grid with bar 1 at their start (drop at bar 1). Bar 1's time in the bounce comes
from the markers file (first_bar_at minus (first_bar - 1) bars). Writes lights/xxxmas/show/markers/<number>_bass.json:
{"notes": [[start, end, pitch], ...]} in seconds, sorted. Re-run when the bass MIDI changes.
"""
import json, os, sys
import mido, yaml

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MARK = os.path.join(REPO, "lights", "xxxmas", "show", "markers")
number, files = sys.argv[1], sys.argv[2:]
m = yaml.safe_load(open(os.path.join(MARK, number + ".yaml")))
beat = 60.0 / float(m["bpm"]); bar1 = float(m["first_bar_at"]) - (int(m["first_bar"]) - 1) * 4 * beat
notes = []
for f in files:
    mf = mido.MidiFile(f); tpb = mf.ticks_per_beat; t = 0; on = {}
    for msg in mido.merge_tracks(mf.tracks):
        t += msg.time
        if msg.type == "note_on" and msg.velocity > 0:
            on[msg.note] = t
        elif msg.type in ("note_off", "note_on") and msg.note in on:
            a = on.pop(msg.note); notes.append([round(bar1 + a / tpb * beat, 4), round(bar1 + t / tpb * beat, 4), msg.note])
notes.sort()
out = os.path.join(MARK, f"{number}_bass.json")
json.dump({"source": [os.path.basename(f) for f in files], "bpm": m["bpm"], "notes": notes}, open(out, "w"))
print(f"wrote {out}: {len(notes)} notes, {notes[0][0]:.2f}-{notes[-1][1]:.2f} s, pitch {min(n[2] for n in notes)}-{max(n[2] for n in notes)}")
