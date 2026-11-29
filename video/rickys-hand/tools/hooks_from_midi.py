"""Read the HOOKS MIDI track back into the markers file: one hook per note, at the note's start.

Jax moves, adds and deletes notes in Bitwig against the vocal, exports the HOOKS track as MIDI (or saves over
aligned/21 HOOKS midi.mid), then:

    uv run --with mido --with pyyaml python tools/hooks_from_midi.py [file.mid]
    ./build.sh

Every hook read this way is marked `measured: ear` - Jax placed it. The file must start at bar 1.
"""
import os, re, sys
import mido, yaml

HERE = os.path.dirname(os.path.abspath(__file__))
MARKERS = os.path.join(HERE, "..", "..", "..", "lights", "xxxmas", "show", "markers", "rickys_hand.yaml")
src = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Documents/Bitwig Studio/Projects/JS_rickys-hand/aligned/21 HOOKS midi.mid")
mid = mido.MidiFile(src); text = open(MARKERS).read(); m = yaml.safe_load(text)
beat = 60.0 / float(m["bpm"]); starts = []
for tr in mid.tracks:
    t = 0
    for msg in tr:
        t += msg.time
        if msg.type == "note_on" and msg.velocity > 0:
            starts.append(t / mid.ticks_per_beat)
starts = sorted(set(round(b, 3) for b in starts))
def section(at):
    name = None
    for s in m["sections"]:
        if at >= s["at"] - 1e-6:
            name = s["name"]
    return name
rows = "".join(f"  - {{bar: {int(b // 4) + 1}, beat: {round(b % 4 + 1, 2)}, at: {round(b * beat, 3)}, section: {section(b * beat)}, measured: ear}}\n" for b in starts)
head = text[:text.index("\nhooks:\n")]
open(MARKERS, "w").write(head + "\nhooks:\n" + rows)
print(f"{len(starts)} hooks from {os.path.basename(src)} -> the markers file. Now ./build.sh")
