"""Read a MARKS track: the notes Jax drew plus the song's cue markers, checked against marks.yaml.

    uv run --with mido --with pyyaml python songs/marks/marks.py "<project>/aligned/22 MARKS v1 midi.mid"
    ... --markers markers.json     the cue markers from a file (the shape `bw markers` prints)
    ... --bpm 90                   the tempo, when it is not in the markers file
    ... --out reading.yaml         write the reading there (default: print it)

    ... marks.py - --markers sections.json     NO MARKS TRACK YET: `-` in place of the MIDI file reads the
                                   sections alone, so a number can be rehearsed before its notes are drawn

    ... --bridge                   take the markers and tempo from the project OPEN in Bitwig right now, and
                                   save them as markers.json beside the MIDI file for every later read

Where the markers and the tempo come from: --markers / --bpm, else a `markers.json` beside the MIDI file
(what `bw markers` prints, plus "bpm"). The Bitwig Bridge is used ONLY with --bridge: it reads whichever
project is on screen, and with a different song open it would marry one song's notes to another's sections
without complaint (it did, 2026-12-12). So --bridge is run once, with the right project open, and the
snapshot it saves is what every later read uses.

It prints a READING: sections (from the markers) and notes (from the track), in bars, beats and seconds.
Everything wrong is listed at once and then it stops with status 1; nothing is guessed or repaired.
Lights turn a reading into a number's markers file with lights/xxxmas/from_marks.py.
"""
import argparse, json, os, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BRIDGE_REPO = Path(os.environ.get("BITWIG_BRIDGE", "~/Code/bitwig-bridge")).expanduser()


class MarksError(Exception):
    def __init__(self, problems):
        super().__init__("\n".join(problems)); self.problems = problems


def load_schema(path=None):
    import yaml
    return yaml.safe_load(Path(path or HERE / "marks.yaml").read_text())


def _bridge():
    sys.path.insert(0, str(BRIDGE_REPO))
    from bitwig_bridge import Bridge
    return Bridge(timeout=2.0)


def find_inputs(midi, markers=None, bpm=None, bridge=False):
    """(markers list, bpm, where they came from). See the module docstring."""
    src, doc = None, None
    if midi == "-" and not markers:
        raise MarksError(["sections only (`-`): pass --markers <file> - there is no MIDI file to look beside"])
    beside = Path(midi).with_name("markers.json")
    if markers:
        doc, src = json.loads(Path(markers).read_text()), str(markers)
    elif beside.exists() and not bridge:
        doc, src = json.loads(beside.read_text()), str(beside)
    if doc is not None:
        rows = doc["markers"] if isinstance(doc, dict) else doc
        bpm = bpm or (doc.get("bpm") if isinstance(doc, dict) else None)
        if not bpm:
            raise MarksError([f"no tempo: pass --bpm or put \"bpm\" in {src}"])
        return rows, float(bpm), src
    if not bridge:
        raise MarksError([f"no cue markers: there is no markers.json beside {Path(midi).name}. With THIS song's project "
                          f"open in Bitwig, run again with --bridge (it saves markers.json), or pass --markers and --bpm"])
    b = _bridge()
    rows = b.call("markers")["markers"]
    if not bpm:
        bpm = float(re.match(r"[\d.]+", str(b.call("transport")["tempo"])).group())
    beside.write_text(json.dumps({"bpm": float(bpm), "markers": rows}, indent=1) + "\n")
    return rows, float(bpm), f"the project open in Bitwig, saved to {beside}"


def read_notes(midi):
    """(track names, [(pitch, start beats, length beats, velocity)]) from a MIDI file. No tempo map: beats only."""
    import mido
    mid = mido.MidiFile(str(midi))
    names, notes, tempos = [], [], 0
    for tr in mid.tracks:
        t, on = 0, {}
        for msg in tr:
            t += msg.time
            if msg.type == "track_name":
                names.append(msg.name)
            elif msg.type == "set_tempo" and t > 0:
                tempos += 1
            elif msg.type == "note_on" and msg.velocity > 0:
                on.setdefault(msg.note, []).append((t, msg.velocity))
            elif msg.type in ("note_off", "note_on") and on.get(msg.note):
                start, vel = on[msg.note].pop(0)
                notes.append((msg.note, start / mid.ticks_per_beat, (t - start) / mid.ticks_per_beat, vel))
    return names, sorted(notes, key=lambda n: (n[1], n[0])), tempos


def read(midi, markers, bpm, schema=None, beats_per_bar=4):
    """The reading, or MarksError listing everything wrong."""
    schema = schema or load_schema()
    major = str(schema["version"]).split(".")[0]
    want = f"MARKS v{major}"
    problems, warnings = [], []
    spb = 60.0 / float(bpm)

    def where(beats):
        return {"bar": int(beats // beats_per_bar) + 1, "beat": round(beats % beats_per_bar + 1, 3),
                "beats": round(beats, 4), "at": round(beats * spb, 3)}

    # ---- sections, from the cue markers
    stems, pat = schema["sections"]["stems"], re.compile(schema["sections"]["name"])
    end_name = schema["sections"]["end"]
    rows = sorted(markers, key=lambda r: float(r["beats"]))
    ends = [r for r in rows if r["name"] == end_name]
    if not ends:
        problems.append(f"markers: no {end_name} marker - the reader cannot tell where the number stops")
    end = float(ends[0]["beats"]) if ends else None
    sections, seen = [], {}
    for r in rows:
        name, b = r["name"], float(r["beats"])
        if name == end_name:
            continue
        if end is not None and b >= end:
            warnings.append(f"marker {name!r} at bar {where(b)['bar']} is after {end_name}; ignored")
            continue
        stem = re.match(r"[A-Z]*", name).group()
        if not pat.match(name) or stem not in stems:
            problems.append(f"marker {name!r} at bar {where(b)['bar']}: not a schema name "
                            f"(a stem from {', '.join(stems)} plus an optional number)")
            continue
        seen[stem] = seen.get(stem, 0) + 1
        digits = name[len(stem):]
        sections.append({"name": name, **stems[stem], "n": int(digits) if digits else seen[stem], **where(b)})
    if len({s["name"] for s in sections}) != len(sections):
        dup = sorted({s["name"] for s in sections if [x["name"] for x in sections].count(s["name"]) > 1})
        problems.append(f"markers: the same name twice ({', '.join(dup)}); number them")
    for i, s in enumerate(sections):
        nxt = sections[i + 1]["beats"] if i + 1 < len(sections) else end
        s["end"] = None if nxt is None else round(nxt * spb, 3)

    def section_at(beats):
        name = None
        for s in sections:
            if beats >= s["beats"] - 1e-6:
                name = s["name"]
        return name

    # ---- notes, from the track
    names, raw, tempos = ([want], [], 0) if midi == "-" else read_notes(midi)      # `-`: no MARKS track yet
    if not any(want in n for n in names) and want not in Path(midi).name:
        problems.append(f"{Path(midi).name}: neither the track name ({', '.join(names) or 'none'}) nor the file name "
                        f"says {want!r}; this reader speaks schema {schema['version']}")
    if tempos:
        problems.append(f"{Path(midi).name}: has {tempos} tempo change(s) after the start; export without tempo events")
    pitches = {int(k): v for k, v in schema["pitches"].items()}
    notes, last_end = {}, {}
    for pitch, start, length, vel in raw:
        p, at = pitches.get(pitch), where(start)
        spot = f"note {pitch} at bar {at['bar']} beat {at['beat']}"
        if p is None:
            problems.append(f"{spot}: outside the two octaves (36-47, 60-71)"); continue
        if p["state"] != "active":
            problems.append(f"{spot}: {p['key']} is {p['state']}{' (' + p['name'] + ')' if p.get('name') else ''} "
                            f"in {schema['version']} - not drawn"); continue
        if start < last_end.get(pitch, -1) - 1e-6:
            problems.append(f"{spot}: overlaps the {p['name']} note before it")
        last_end[pitch] = start + length
        if end is not None and start >= end:
            warnings.append(f"{p['name']} at bar {at['bar']} is after {end_name}; ignored"); continue
        row = {**at, "section": section_at(start)}
        if p["type"] == "held":
            row["dur"] = round(length * spb, 3)
        if p["name"] == "ENERGY":
            row["level"] = vel
        notes.setdefault(p["name"], []).append(row)
    if problems:
        raise MarksError(problems)
    return {"marks": str(schema["version"]), "bpm": float(bpm), "beats_per_bar": beats_per_bar,
            "duration": round(end * spb, 3), "end_bar": where(end)["bar"],
            "sections": sections, "notes": notes,
            "not_marked": sorted(p["name"] for p in pitches.values() if p["state"] == "active" and p["name"] not in notes),
            "warnings": warnings}


def dump(reading, midi, src):
    """The reading as YAML text, one row a line."""
    row = lambda d: "{" + ", ".join(f"{k}: {json.dumps(v)}" for k, v in d.items()) + "}"
    out = [f"# GENERATED by songs/marks/marks.py - do not edit. Redraw the notes or move the markers, and read again.",
           f"# notes:   {'NONE - no MARKS track yet. Sections only: nothing below says what happens inside them' if midi == '-' else midi}",
           f"# markers: {src}",
           f"marks: \"{reading['marks']}\"", f"bpm: {reading['bpm']}", f"beats_per_bar: {reading['beats_per_bar']}",
           f"duration: {reading['duration']}        # the END marker, bar {reading['end_bar']}", "", "sections:"]
    out += [f"  - {row(s)}" for s in reading["sections"]]
    out += ["", "notes:"] if reading["notes"] else ["", "notes: {}"]
    for name, rows in reading["notes"].items():
        out += [f"  {name}:"] + [f"    - {row(r)}" for r in rows]
    out += ["", f"not_marked: [{', '.join(reading['not_marked'])}]        # not drawn in this song: not the same as never"]
    return "\n".join(out) + "\n"


def summary(reading):
    parts = [f"{len(reading['sections'])} sections to bar {reading['end_bar']} ({reading['duration']} s at {reading['bpm']:g})"]
    parts += [f"{len(v)} {k}" for k, v in reading["notes"].items()]
    return ", ".join(parts)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("midi"); ap.add_argument("--markers"); ap.add_argument("--bpm", type=float)
    ap.add_argument("--out"); ap.add_argument("--beats-per-bar", type=int, default=4)
    ap.add_argument("--bridge", action="store_true")
    a = ap.parse_args()
    try:
        rows, bpm, src = find_inputs(a.midi, a.markers, a.bpm, a.bridge)
        reading = read(a.midi, rows, bpm, beats_per_bar=a.beats_per_bar)
    except MarksError as err:
        print(f"NOT READ - {len(err.problems)} problem(s):", file=sys.stderr)
        for p in err.problems:
            print(f"  - {p}", file=sys.stderr)
        return 1
    text = dump(reading, a.midi, src)
    if a.out:
        Path(a.out).write_text(text)
    else:
        print(text, end="")
    print(f"read: {summary(reading)}", file=sys.stderr)
    print(f"markers and tempo from: {src}", file=sys.stderr)
    for w in reading["warnings"]:
        print(f"warning: {w}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
