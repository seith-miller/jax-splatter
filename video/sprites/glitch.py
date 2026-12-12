"""The dynamic glitch filter: glitches that FIRE, in time with the music, on top of any picture.

    events = from_marks(reading)                      # a number's MARKS reading -> glitch events
    lo = glitch_low(lo, t, events)                    # on the small frame: cartridge damage (tiles in the wrong place)
    big = glitch_big(tape(big, n), t, n, events)      # on the full frame: tears, colour split, the picture rolling, a stuck frame

An event is {at, dur, kind, amt}: it hits at `at` and dies away over `dur` seconds. Kinds:
    tear    bands of the picture knocked sideways
    split   the colours pulled apart
    tiles   8 x 8 tiles of the game swapped for tiles from somewhere else
    roll    the picture slips vertically and catches
    freeze  the picture sticks for the length of the event
Nothing here brightens the frame, so a burst is never a flash.

What fires what (the lighting/video side's reading of the notes, not part of the MARKS schema):
    a new section   roll
    TITLE           tiles + split, for as long as the line is sung
    HIT             tear + split, a quarter second
    PEAK            roll + tear + tiles, over a second
    SILENCE         freeze, for its length
    ENTER           roll, short
    BUILD           tears growing over its length
"""
import numpy as np

def from_marks(reading):
    ev = [{"at": s["at"], "dur": 0.45, "kind": "roll", "amt": 0.7} for s in reading["sections"]]
    n = reading.get("notes") or {}
    for r in n.get("TITLE", []): ev += [{"at": r["at"], "dur": r["dur"], "kind": "tiles", "amt": 0.8}, {"at": r["at"], "dur": r["dur"], "kind": "split", "amt": 0.7}]
    for r in n.get("HIT", []): ev += [{"at": r["at"], "dur": 0.25, "kind": "tear", "amt": 0.8}, {"at": r["at"], "dur": 0.25, "kind": "split", "amt": 0.6}]
    for r in n.get("PEAK", []): ev += [{"at": r["at"], "dur": 1.2, "kind": k, "amt": 1.0} for k in ("roll", "tear", "tiles")]
    for r in n.get("SILENCE", []): ev.append({"at": r["at"], "dur": r["dur"], "kind": "freeze", "amt": 1.0})
    for r in n.get("ENTER", []): ev.append({"at": r["at"], "dur": 0.4, "kind": "roll", "amt": 0.5})
    for r in n.get("BUILD", []): ev.append({"at": r["at"], "dur": r["dur"], "kind": "tear", "amt": -0.8})     # negative: grows, not decays
    return sorted(ev, key=lambda e: e["at"])

def level(events, kind, t):
    """How hard `kind` is on at time t: 0..1, the strongest live event. A hit starts full and dies away; a build climbs."""
    best, which = 0.0, None
    for i, e in enumerate(events):
        if e["kind"] == kind and e["at"] <= t < e["at"] + e["dur"]:
            k = (t - e["at"]) / e["dur"]
            v = abs(e["amt"]) * (k if e["amt"] < 0 else (1 - k) ** 1.5 if kind != "freeze" else 1.0)
            if v > best: best, which = v, i
    return best, which

def glitch_low(lo, t, events, tile=8):
    v, i = level(events, "tiles", t)
    if v <= 0: return lo
    H, W = lo.shape[:2]; out = lo.copy()
    r = np.random.default_rng(i * 1000 + int(t * 15))           # the damage re-deals fifteen times a second
    for _ in range(int(v * 46)):
        sx, sy = r.integers(0, W // tile) * tile, r.integers(2, H // tile) * tile      # row 0-1 is the status bar: leave it readable
        dx, dy = r.integers(0, W // tile) * tile, r.integers(2, H // tile) * tile
        w = tile * int(r.integers(1, 4))
        blk = lo[sy:sy + tile, sx:sx + w]
        out[dy:dy + blk.shape[0], dx:dx + blk.shape[1]] = blk[:, :out[dy:dy + blk.shape[0], dx:dx + blk.shape[1]].shape[1]]
    return out

_held = {}
def glitch_big(big, t, n, events):
    H, W = big.shape[:2]
    v, i = level(events, "freeze", t)
    if v > 0:
        if _held.get("i") != i: _held.update(i=i, frame=big.copy())
        big = _held["frame"]
    out = big
    v, i = level(events, "roll", t)
    if v > 0:                                                    # the picture slips down and catches, a bar of hash at the seam
        off = int(v * v * H * 0.45)
        out = np.roll(out, off, 0); r = np.random.default_rng(n)
        out[max(0, off - 14):off + 14] = (r.integers(0, 2, (min(H, off + 14) - max(0, off - 14), W, 1)) * 90 + 10).astype(np.uint8)
    v, i = level(events, "tear", t)
    if v > 0:
        r = np.random.default_rng(i * 977 + n // 2); out = out.copy()
        for _ in range(2 + int(v * 6)):
            y = int(r.integers(0, H - 20)); h = int(r.integers(8, 20 + int(v * 110))); out[y:y + h] = np.roll(out[y:y + h], int(r.integers(-1, 2) * (20 + v * 220)), 1)
    v, i = level(events, "split", t)
    if v > 0:
        k = int(8 + v * 54); out = out.copy()
        out[:, :, 0] = np.roll(out[:, :, 0], k, 1); out[:, :, 2] = np.roll(out[:, :, 2], -k, 1)
    return out
