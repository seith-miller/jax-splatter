"""The lighting for a number, derived from its markers by Jax's rules (2026-11-28).

    python3 light_cues.py rickys_hand        # writes show/markers/rickys_hand_lights.yaml

The markers file (sections with a screen colour, and the hooks) is the source. This writes the lighting
timeline that follows from it - never edit the output; change the markers or the rules here and run again.

The rules:
  1. Up lights: the swatch colour nearest the COMPLEMENT of what the screen is showing (by hue, among the
     seven accents).
  2. Verses alternate sides, starting stage LEFT: verse 1 is the stage left up light alone, verse 2 the stage
     right alone, and so on. Every other section plays both.
  3. The T-bar pair is out, except while "Ricky's hand" is being sung (each hook, HOOK_LEN seconds): then it
     is on, in the screen's own colour.
  2b. A section marked `ups: quarters` trades the up lights on every quarter note: stage left on beat 1,
      stage right on beat 2, and so on. The T-bar still answers the hooks on top of that.
  3b. A section marked `ups: off` in the markers has no up lights at all (it plays dark).
  5. The merch table (looks.yaml, merchTop / merchUnder) stays on and follows the number's colours, less busily
     than the stage: where the stage goes dark - a section's tail, a section with `ups: off`, before the first
     section - the look is `dark-<colour>`, the stage out and the table still in that section's two colours.
     The table answers the hooks: every `-hook` look swaps its two colours and brings them up full.
  6. A number whose markers say `plan: white` (Dead Souls; Jax, 2026-12-12) is lit in the one white and nothing
     else, ONE light at a time: each verse one up light alone (stage left first), each chorus the T-bar alone,
     everything else the fog machine's own light alone. From the section named by `build_from` to the end, the
     lights come on in waves a half note apart - one, two, three, all four, and again. The merch table is white.
  4. Nothing pulses with the music. A section goes dark over its last TAIL beats and the next comes up at
     its bar line.
"""
import colorsys, json, sys
from pathlib import Path
import yaml

SHOW = Path(__file__).resolve().parent / "show"
ACCENTS = "ABCDEFG"
HOOK_LEN = 1.08      # seconds: 1.6 beats at 90, measured off the reference vocal. Only for a hook with no `dur` of
                     # its own; hooks read from a MARKS track (from_marks.py) carry the length Jax drew.
TAIL = 2.0           # beats of dark at the end of every section, as the picture fades


def complement(letter, palette):
    hue = {}
    for k in ACCENTS:
        h = palette[k] if isinstance(palette[k], str) else palette[k]["hex"]
        hue[k] = colorsys.rgb_to_hsv(*[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])[0] * 360
    want = (hue[letter] + 180) % 360
    return min((k for k in ACCENTS if k != letter), key=lambda k: min(abs(hue[k] - want), 360 - abs(hue[k] - want)))


def build_white(m):
    """Rule 6: white only, one light at a time, and the build in half-note waves."""
    beat = 60.0 / float(m["bpm"]); secs = m["sections"]; out = [{"name": "top", "at": 0.0, "look": "dark-W"}]; verse = 0
    names = [s["name"] for s in secs]; start = names.index(m["build_from"]) if m.get("build_from") in names else len(secs)
    for i, s in enumerate(secs[:start]):
        end = secs[i + 1]["at"] if i + 1 < len(secs) else float(m["duration"])
        if s["kind"] == "verse":
            look = "white-sl" if verse % 2 == 0 else "white-sr"; verse += 1
        else:
            look = "white-back" if s["kind"] == "chorus" else "white-fog"
        out.append({"name": s["name"], "at": round(s["at"], 3), "look": look})
        out.append({"name": f"{s['name']} tail", "at": round(end - TAIL * beat, 3), "look": "dark-W"})
    if start < len(secs):
        t, k, stop = secs[start]["at"], 0, float(m["duration"]) - TAIL * beat
        while t < stop - 1e-6:
            name = next(s["name"] for s in reversed(secs) if t >= s["at"] - 1e-6)
            out.append({"name": f"{name} wave", "at": round(t, 3), "look": f"white-wave-{k % 4 + 1}"}); t += 2 * beat; k += 1
        out.append({"name": "end", "at": round(stop, 3), "look": "dark-W"})
    return out


def build(track):
    m = yaml.safe_load((SHOW / "markers" / f"{track}.yaml").read_text())
    if m.get("plan") == "white":
        pal = json.loads((SHOW / "palettes" / "jax.json").read_text()); pal["name"] = f"{track}_lights"
        (SHOW / "palettes" / f"{track}_lights.json").write_text(json.dumps(pal, indent=1) + "\n")
        return m, build_white(m)
    looks = yaml.safe_load((SHOW / "looks.yaml").read_text())["looks"]
    palette = json.loads((SHOW / "palettes" / "jax.json").read_text())["colors"]
    beat = 60.0 / float(m["bpm"])
    secs, out, verse = m["sections"], [], 0
    out.append({"name": "top", "at": 0.0, "look": f"dark-{secs[0]['color']}"})                  # rule 5
    for i, s in enumerate(secs):
        end = secs[i + 1]["at"] if i + 1 < len(secs) else float(m["duration"])
        assert s.get("color"), f"{s['name']}: no colour chosen yet (color: in markers/{track}.yaml)"
        base = f"screen-{s['color']}"
        if s["kind"] == "verse":
            base += "-sl" if verse % 2 == 0 else "-sr"       # rule 2: stage left first
            verse += 1
        if str(s.get("ups", "")).lower() in ("off", "false"):                                    # rule 3b
            assert not any(s["at"] <= h["at"] < end for h in m.get("hooks") or []), f"{s['name']}: dark, but has hooks"
            out.append({"name": s["name"], "at": round(s["at"], 3), "look": f"dark-{s['color']}"})
            continue
        if str(s.get("ups", "")).lower() == "quarters":                                          # rule 2b
            hooks = [(h["at"], float(h.get("dur", HOOK_LEN))) for h in m.get("hooks") or [] if s["at"] <= h["at"] < end]
            stop = end - TAIL * beat
            times = sorted({round(s["at"] + k * beat, 3) for k in range(int(round((stop - s["at"]) / beat)))}
                           | {round(h, 3) for h, _ in hooks} | {round(h + d, 3) for h, d in hooks if h + d < stop})
            last = None
            for t in times:
                side = "-sl" if int((t - s["at"]) / beat + 0.01) % 2 == 0 else "-sr"
                look = base + side + ("-hook" if any(h <= t + 1e-6 < h + d for h, d in hooks) else "")
                assert look in looks, f"{look} is not a look"
                assert looks[look]["upSL" if side == "-sl" else "upSR"]["color"] == complement(s["color"], palette)
                if look != last:
                    out.append({"name": s["name"], "at": t, "look": look}); last = look
            out.append({"name": f"{s['name']} tail", "at": round(stop, 3), "look": f"dark-{s['color']}"})
            continue
        up = next(r for r in ("upSL", "upSR") if looks[base][r]["level"] > 0)
        assert looks[base][up]["color"] == complement(s["color"], palette), f"{base}: up lights are not the complement"   # rule 1
        out.append({"name": s["name"], "at": round(s["at"], 3), "look": base})
        for h in (h for h in m.get("hooks") or [] if s["at"] <= h["at"] < end):                  # rule 3
            assert f"{base}-hook" in looks, f"{base}-hook is not a look"
            out.append({"name": f"{s['name']} hook bar {h['bar']}", "at": round(h["at"], 3), "look": f"{base}-hook"})
            out.append({"name": s["name"], "at": round(h["at"] + float(h.get("dur", HOOK_LEN)), 3), "look": base})
        out.append({"name": f"{s['name']} tail", "at": round(end - TAIL * beat, 3), "look": f"dark-{s['color']}"})   # rule 4
    out.sort(key=lambda x: x["at"])
    pal = json.loads((SHOW / "palettes" / "jax.json").read_text()); pal["name"] = f"{track}_lights"   # the console only accepts a track that has a palette
    (SHOW / "palettes" / f"{track}_lights.json").write_text(json.dumps(pal, indent=1) + "\n")
    return m, out


if __name__ == "__main__":
    track = sys.argv[1] if len(sys.argv) > 1 else "rickys_hand"
    m, out = build(track)
    doc = (f"# GENERATED by lights/xxxmas/light_cues.py from markers/{track}.yaml - do not edit.\n"
           f"# The lighting timeline for the number: every change of look, in order.\n"
           f"track: {track}_lights\nversion: {m.get('version', 0)}\nduration: {m['duration']}\nbpm: {m['bpm']}\nfirst_beat: {m['first_beat']}\n\nsections:\n"
           + "".join(f"  - {{name: \"{x['name']}\", at: {x['at']}, look: {x['look']}}}\n" for x in out) + "\ncues:" + ("\n" + "".join(f"  - {{name: {c['name']}, at: {c['at']}, dur: {c['dur']}}}\n" for c in m.get("cues") or []) if m.get("cues") else " []\n"))
    path = SHOW / "markers" / f"{track}_lights.yaml"
    path.write_text(doc)
    print(f"wrote {path} ({len(out)} changes)")
