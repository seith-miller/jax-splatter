"""A number's MARKS track -> its markers file, the one light_cues.py and the video read.

    uv run --with mido --with pyyaml python from_marks.py rickys_hand "<project>/aligned/22 MARKS v1 midi.mid"
    ... --markers markers.json --bpm 90        as songs/marks/marks.py (default: markers.json beside the MIDI file)
    python from_marks.py try_it - --markers ../../songs/marks/sections/try_it.json     no MARKS track yet: sections only
    ... --bridge                               take them from the project OPEN in Bitwig now, and save markers.json
    python3 light_cues.py rickys_hand          then: the lighting timeline

It reads the track with songs/marks/marks.py (schema: songs/marks/marks.yaml) and
  - writes the whole reading to show/marks/<track>.yaml (generated; every note, for whatever reads it next)
  - in show/markers/<track>.yaml: moves each section to where its cue marker is, sets duration and bpm, and
    rewrites `hooks:` from the TITLE notes (each with its own length). Colours, looks, `ups:`, fog cues and
    every comment are left alone: those are lighting decisions and are made in that file.
A song with no markers file yet gets a new one, with a colour PROPOSED for each kind of section by Jax's
rule (one colour per kind, neighbours from different colour families). The proposal is marked as one.
It stops, changing nothing, if the track and the file disagree about which sections exist.
"""
import argparse, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "songs" / "marks"))
import marks  # noqa: E402

SHOW = HERE / "show"


def hooks_block(reading):
    rows = reading["notes"].get("TITLE") or []
    return "hooks:\n" + "".join(
        f"  - {{bar: {h['bar']}, beat: {h['beat']}, at: {h['at']}, dur: {h['dur']}, section: {h['section']}, source: marks}}\n"
        for h in rows)


# The swatch's three colour families, and where each kind of section starts from (Ricky's Hand, Jax 2026-11-28).
HUE = {"A": "warm", "B": "warm", "C": "warm", "D": "green", "E": "green", "F": "blue", "G": "blue"}
FIRST = {"intro": "G", "verse": "F", "pre": "C", "chorus": "A", "tag": "A", "post": "A", "bridge": "D", "break": "D",
         "drop": "B", "chant": "D", "inst": "C", "solo": "C", "riff": "C", "outro": "G"}


def propose_colours(sections):
    """{kind: letter}: one colour per kind, and where two different families of section meet, the colours come
    from different colour families. Stays as close to FIRST as that allows."""
    import itertools
    kinds = list(dict.fromkeys(s["kind"] for s in sections))
    pairs = {(a["kind"], b["kind"]) for a, b in zip(sections, sections[1:]) if a["family"] != b["family"]}
    options = [[FIRST[k]] + [c for c in "ACFDGBE" if c != FIRST[k]] for k in kinds]
    best = None
    for combo in itertools.product(*[range(7)] * len(kinds)):
        pick = {k: options[i][j] for i, (k, j) in enumerate(zip(kinds, combo))}
        if any(HUE[pick[a]] == HUE[pick[b]] for a, b in pairs):
            continue
        cost = sum(combo)
        if best is None or cost < best[0]:
            best = (cost, pick)
    return best[1] if best else {k: FIRST[k] for k in kinds}


def scaffold(track, reading):
    col = propose_colours(reading["sections"])
    rows = "".join(f"  - {{name: {s['name']}, kind: {s['kind']}, family: {s['family']}, bar: {s['bar']}, at: {s['at']}, color: {col[s['kind']]}}}\n"
                   for s in reading["sections"])
    return (f"# {track}: structure read from its MARKS track by lights/xxxmas/from_marks.py.\n"
            f"# Sections move with the cue markers (run from_marks.py again); everything else here is edited by hand.\n"
            f"# `color` is each section's swatch letter (palettes/jax.json). These are PROPOSED by rule, not chosen by\n"
            f"# Jax: one colour per kind of section ({', '.join(f'{k} {v}' for k, v in col.items())}), and neighbouring\n"
            f"# sections from different colour families. Change a letter here and build again.\n"
            f"track: {track}\nversion: 0\nduration: {reading['duration']}\nbpm: {reading['bpm']:g}\nfirst_beat: 0.0\n\n"
            f"sections:\n{rows}\ncues: []\n\n# Every title line, from the TITLE notes. Generated: move the notes, not these.\n" + hooks_block(reading))


def update(text, reading):
    import yaml
    have = [s["name"] for s in (yaml.safe_load(text).get("sections") or [])]
    want = [s["name"] for s in reading["sections"]]
    if have != want:
        raise marks.MarksError([f"the markers file has sections {have}", f"the MARKS reading has    {want}",
                                "add, remove or rename the section lines by hand (they carry colours), then run again"])
    for s in reading["sections"]:
        pat = re.compile(r"(- \{name: " + re.escape(s["name"]) + r",.*?\bbar: )[\d.]+(,\s*at: )[\d.]+")
        text, n = pat.subn(lambda m: f"{m.group(1)}{s['bar']}{m.group(2)}{s['at']}", text, count=1)
        if n != 1:
            raise marks.MarksError([f"could not find the `bar:` and `at:` of section {s['name']} to move it"])
    text = re.sub(r"(?m)^duration: [\d.]+", f"duration: {reading['duration']}", text, count=1)
    text = re.sub(r"(?m)^bpm: [\d.]+", f"bpm: {reading['bpm']:g}", text, count=1)
    if reading["notes"].get("TITLE"):                       # no TITLE notes = not marked: the hooks stay as they are
        i = text.find("\nhooks:")
        text = (text[:i + 1] if i >= 0 else text.rstrip("\n") + "\n\n") + hooks_block(reading)
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("track"); ap.add_argument("midi"); ap.add_argument("--markers"); ap.add_argument("--bpm", type=float)
    ap.add_argument("--beats-per-bar", type=int, default=4); ap.add_argument("--bridge", action="store_true")
    a = ap.parse_args()
    path = SHOW / "markers" / f"{a.track}.yaml"
    try:
        rows, bpm, src = marks.find_inputs(a.midi, a.markers, a.bpm, a.bridge)
        reading = marks.read(a.midi, rows, bpm, beats_per_bar=a.beats_per_bar)
        new = update(path.read_text(), reading) if path.exists() else scaffold(a.track, reading)
    except marks.MarksError as err:
        print(f"NOT READ - nothing changed. {len(err.problems)} problem(s):", file=sys.stderr)
        for p in err.problems:
            print(f"  - {p}", file=sys.stderr)
        return 1
    (SHOW / "marks").mkdir(exist_ok=True)
    (SHOW / "marks" / f"{a.track}.yaml").write_text(marks.dump(reading, a.midi if a.midi == '-' else Path(a.midi).name, src))
    made = not path.exists()
    path.write_text(new)
    print(f"read: {marks.summary(reading)}")
    print(f"markers and tempo from: {src}")
    for w in reading["warnings"]:
        print(f"warning: {w}")
    print(f"{'NEW ' if made else ''}{path.relative_to(HERE)}" + (f": colours are a proposal; now python3 light_cues.py {a.track}" if made else f": now python3 light_cues.py {a.track}"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
