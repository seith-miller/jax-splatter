"""The highway: the third NES world. From the back seat of Jax's convertible: Jax driving one-handed, Dead Air beside
him turning round to throw things, and Snarlemange in the rear-view mirror. Same swatch, same twelves, cued from the MARKS reading:

    a new section     the country changes (city / works / falls)
    a chorus starts   a gantry goes over exactly on the note; a moment later he comes through it, in the mirror
    TITLE, odd        his eyes flare in the mirror, and the beams come over the roof and land on the road ahead
    TITLE, even       by turns: Dead Air turns round and throws something over our heads, or Jax turns round and puts three
                      shots into him, still driving; in the mirror it lands, and the hide comes away there
    every other bar   something slower in the lane; the car is round it on the downbeat"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import nes
from nes import C, LW, LH, blit, sprite, text

_H = Path(__file__).parent / "heads"
FRONT = {w: tuple((_H / f"front-{w}-{k}.txt").read_text().split("\n") for k in ("whole", "flayed")) for w in (30, 44)}
HZ, DASH = 66, 104                                    # the horizon, and where the road would meet the car
RD = DASH - HZ
MX0, MY0, MX1, MY1 = 63, 38, 137, 61                  # the mirror's glass
FT = [(14, 30), (32, 26), (22, 44), (8, 42), (36, 44), (22, 18), (30, 38), (12, 22)]      # where rockets land, on the 44-wide face
EYES = ((14, 34), (31, 34))
LANDS = {"city": "G", "works": "R", "falls": "K"}

def direct(reading):
    show = nes.direct(reading)
    secs = reading["sections"]; bar = (secs[-1]["at"] - secs[0]["at"]) / (secs[-1]["bar"] - secs[0]["bar"])
    show["beat"] = bar / 4; show["traffic"] = []; k = 0; at = secs[0]["at"] + 2 * bar
    while at < secs[-1]["at"]:
        if all(abs(at - la) > 1.5 for la, _ in show["laser"]) and all(not (-3.2 < at - st < 1.0) for st in show["stairs"]):
            show["traffic"].append((at, 1 if k % 2 else -1)); k += 1
        at += 2 * bar
    return show

_faces = {}
def face(w, wounds, flare):
    """Snarlemange head on, from the model: whole, with the flayed model showing wherever he has been hit."""
    key = (w, len(wounds), flare)
    if key not in _faces:
        whole, flayed = FRONT[w]; rows = [list(r) for r in whole]; k_ = w / 44
        for n, (cx, cy) in enumerate(wounds):
            cx, cy, rad = int(cx * k_), int(cy * k_), int(5 * k_) + 1 + n % 2
            for y in range(cy - rad, cy + rad + 1):
                for x in range(cx - rad, cx + rad + 1):
                    q = (x - cx) ** 2 + (y - cy) ** 2 + ((x * 3 + y * 5 + n) % 4) * rad
                    if 0 <= y < len(rows) and 0 <= x < len(rows[y]) and rows[y][x] != "." and q <= rad * rad:
                        u = flayed[y][x] if x < len(flayed[y]) else "."
                        rows[y][x] = u if u in "RTWN" else "N" if (x + 2 * y) % 5 == 0 else "R"
        for ex, ey in EYES:                           # his eyes: the one thing in the mirror that is always lit
            ex, ey = int(ex * k_), int(ey * k_)
            for dy in range(-flare, 2 + flare):
                for dx in range(-flare, 2 + flare):
                    if 0 <= ey + dy < len(rows) and 0 <= ex + dx < len(rows[0]): rows[ey + dy][ex + dx] = "W" if flare and abs(dx) + abs(dy) < 2 else "P" if flare or (dx, dy) == (0, 0) else "R"
        _faces[key] = sprite(["".join(r) for r in rows])
    return _faces[key]

def next_throw(show, t):                              # which one she is winding up for
    return next((i for i, (at, _) in enumerate(show["rocket"]) if i % 2 == 0 and at - 1.1 <= t < at), 0)
def landed_now(show, t):                              # just thrown: her arm stays through
    return any(i % 2 == 0 and at <= t < at + 0.6 for i, (at, _) in enumerate(show["rocket"]))
def thing(d, x, y, s, i):
    """What Dead Air throws: a video tape, a bottle, a remote, a boot. Whatever is in the car."""
    k = i % 4
    if k == 0: d.rectangle([x - 3 * s, y - 2 * s, x + 3 * s, y + 2 * s], fill=C["I"], outline=C["Y"]); d.rectangle([x - 2 * s, y - s, x + 2 * s, y], fill=C["W"])
    elif k == 1: d.rectangle([x - s, y - 2 * s, x + s, y + 3 * s], fill=C["K"]); d.rectangle([x - s // 2, y - 4 * s, x + s // 2, y - 2 * s], fill=C["K"]); d.line([x - s, y - s, x - s, y + 2 * s], fill=C["W"])
    elif k == 2: d.rectangle([x - s, y - 3 * s, x + s, y + 3 * s], fill=C["Y"], outline=C["T"]); d.rectangle([x - s // 2, y - 2 * s, x + s // 2, y - 2 * s + s // 2], fill=C["R"])
    else: d.rectangle([x - s, y - 3 * s, x + s, y + 2 * s], fill=C["Y"]); d.rectangle([x - s, y + s, x + 3 * s, y + 2 * s], fill=C["Y"]); d.line([x - s, y + 2 * s, x + 3 * s, y + 2 * s], fill=C["T"])

def low(t, show=None):
    a = int(t * 12); tt = a / 12
    turned = False; jturn = False; flash = None; scene = "city"; charge, fire, k_fire, rocket, boom, landed, gantry, steer, traffic = 0, False, 0.0, None, None, [], None, 0.0, []
    if show:
        for at, name in show["scenes"]:
            if at <= t: scene = name
        for at, dur in show["laser"]:
            if at - 0.5 <= t < at - 0.08: charge = 2
            if at - 0.08 <= t < at + dur: fire, k_fire = True, (t - at + 0.08) / (dur + 0.08)
            if at <= t < at + 0.5: steer += 0.35 * math.sin((t - at) / 0.5 * math.pi)
        for i, (at, dur) in enumerate(show["rocket"]):
            if at <= t < at + 0.45: boom = ((t - at) / 0.45, i)
            if at <= t: landed.append(i)
            if i % 2:                                 # Jax's turn: three shots, a half-beat apart, the first on the note
                if at - 0.7 <= t < at + show["beat"] + 0.5: jturn = True
                for n in range(3):
                    if 0 <= t - (at + n * show["beat"] / 2) < 0.13: flash = (n, i)
                continue
            if at - 0.6 <= t < at: rocket = ((t - (at - 0.6)) / 0.6, i)
            if at - 1.1 <= t < at + 0.6: turned = True
        for at in show["stairs"]:
            if at - 3.0 <= t < at + 1.2: gantry = at
        for at, lane in show.get("traffic", []):
            if -0.2 < at - t < 2.6: traffic.append((at, lane))
            k = min(1.0, max(0.0, (1.1 - abs(t - at)) / 0.6)); steer += -lane * 0.9 * k * k * (3 - 2 * k)
    land = LANDS[scene]
    curve = 0.8 * math.sin(0.35 * tt) + 0.5 * math.sin(0.13 * tt + 1.0)
    turn = (-0.8 / 0.35 * math.cos(0.35 * tt) - 0.5 / 0.13 * math.cos(0.13 * tt + 1.0)) * 9        # how far round the sky has gone
    cx = lambda p: 100 + curve * 55 * (1 - p) ** 2 - steer * 34 * p
    hw = lambda p: 6 + 104 * p
    im = Image.new("RGB", (LW, LH), C["N"]); d = ImageDraw.Draw(im)
    for y in range(40, HZ):                           # a glow low in the sky
        k = (y - 40) / 24
        for x in range(LW):
            if (x + y) % 2 == 0 and ((x * 3 + y * 5) % 7) / 7 < k * 0.8: d.point((x, y), C[land] if (x + 2 * y) % 4 == 0 else C["I"])
    mx = int(150 - turn * 0.5) % 320 - 40
    d.ellipse([mx, 20, mx + 22, 42], fill=C["T"]); d.ellipse([mx + 5, 18, mx + 27, 40], fill=C["N"])
    for x, y, c in nes.stars:
        if y < 58 and (x + y + a // 3) % 9: d.point(((x - int(turn * 0.5)) % LW, y), C[c])
    for x, h, w, kind in nes.towers:                  # what is on the horizon
        bx = int(x - turn) % 312 - 40; h = int(h * 0.55)
        if scene == "works":
            d.rectangle([bx, HZ - h - 8, bx + 4 + kind, HZ], fill=C["I"]); d.rectangle([bx - 1, HZ - h - 10, bx + 5 + kind, HZ - h - 8], fill=C["R" if (a // 3 + x) % 2 else "O"])
        else:
            d.rectangle([bx, HZ - h, bx + w, HZ], fill=C["I"]); d.line([bx, HZ - h, bx, HZ], fill=C["Y"])
            for wy in range(HZ - h + 3, HZ - 2, 4):
                for wx in range(bx + 3, bx + w - 1, 4):
                    if (wx * 13 + wy * 7 + x) % 5 == 0: d.point((wx, wy), C["S" if scene == "falls" else "O" if (wx + wy) % 3 else "B"])
    f = np.asarray(im).copy()
    xs = np.arange(LW)
    for y in range(HZ, DASH):                         # the road, a line at a time
        p = (y - HZ + 1) / RD; z = 1 / p; band = int(z * 1.6 + tt * 16) % 2; c_, w_ = cx(p), hw(p)
        f[y] = C["N"]
        if band: f[y, (xs + y) % 2 == 0] = C[land]
        road = np.abs(xs - c_) < w_; f[y, road] = C["I"]
        f[y, road & ((xs * 7 + y * 13 + int(tt * 40) * 3) % 41 == 0)] = C["Y"]
        f[y, (np.abs(xs - c_) >= w_) & (np.abs(xs - c_) < w_ + max(1, w_ * 0.08))] = C["R" if band else "W"]
        if band: f[y, np.abs(xs - c_) < max(0.6, w_ * 0.025)] = C["T"]
    f[HZ - 1] = C["Y"]
    im = Image.fromarray(f); d = ImageDraw.Draw(im)
    for k in range(6):                                # lamp posts coming up both sides
        z = 0.9 + ((k - tt * 1.6) % 6) * 2.2; p = 1 / z
        if p > 1.05: continue
        y = HZ + RD * p
        for side in (-1, 1):
            x = cx(p) + side * (hw(p) + 14 * p)
            d.line([x, y - 46 * p, x, y], fill=C["Y"], width=max(1, int(2 * p))); d.line([x, y - 46 * p, x - side * 9 * p, y - 46 * p], fill=C["Y"])
            d.rectangle([x - side * 9 * p - 1 - p, y - 46 * p, x - side * 9 * p + 1 + p, y - 46 * p + 1 + 2 * p], fill=C["O"])
    if gantry is not None and t < gantry:             # the gantry: it is overhead exactly on the note
        p = 1 / (1 + (gantry - t) * 6); y = HZ + RD * p; x0, x1 = cx(p) - hw(p) - 6 * p, cx(p) + hw(p) + 6 * p; top = y - 78 * p
        for x in (x0, x1): d.line([x, top, x, y], fill=C["Y"], width=max(1, int(4 * p)))
        d.rectangle([x0, top, x1, top + 9 * p], fill=C["Y"]); d.rectangle([cx(p) - 26 * p, top - 3 * p, cx(p) + 26 * p, top + 13 * p], fill=C["K"], outline=C["W"])
        for i in range(-2, 3): d.line([cx(p) + i * 9 * p - 2 * p, top + 5 * p, cx(p) + i * 9 * p + 2 * p, top + 5 * p], fill=C["W"])
    for at, lane in sorted(traffic, reverse=True):    # something slower, in the lane
        p = min(1.5, 1 / max(0.6, 1 + (at - t) * 5)); y = HZ + RD * p
        x = cx(p) + lane * hw(p) * 0.45 + (lane * (p - 1) * 320 if p > 1 else 0); w = 22 * p; h = 26 * p
        d.rectangle([x - w, y - h, x + w, y - 3 * p], fill=C["Y"], outline=C["I"]); d.rectangle([x - w * 0.8, y - h * 0.92, x + w * 0.8, y - h * 0.55], fill=C["I"])
        d.rectangle([x - w, y - h * 0.4, x - w * 0.6, y - h * 0.25], fill=C["R"]); d.rectangle([x + w * 0.6, y - h * 0.4, x + w, y - h * 0.25], fill=C["R"])
        d.line([x - w, y - 5 * p, x + w, y - 5 * p], fill=C["T"])
        d.rectangle([x - w, y - 3 * p, x - w * 0.6, y], fill=C["N"]); d.rectangle([x + w * 0.6, y - 3 * p, x + w, y], fill=C["N"])
    if fire:                                          # his beams, over the roof and onto the road ahead
        p = 0.9 - 0.55 * k_fire; tx, ty = cx(p), HZ + RD * p
        for off in (-5, 5):
            d.line([(100 + off, 12), (tx + off * p, ty)], fill=C["P"], width=3); d.line([(100 + off, 12), (tx + off * p, ty)], fill=C["W"] if a % 2 else C["P"])
        for i in range(14): d.point((tx + ((i * 37 + a * 11) % 23) - 11, ty - ((i * 23 + a * 7) % 11)), C["O"] if i % 3 else C["W"])
        d.ellipse([tx - 6 * p - 2, ty - 2, tx + 6 * p + 2, ty + 1], fill=C["W"])
    # ---- the car, from the back seat. A convertible: no roof, a windscreen frame with the mirror hung on it.
    d.polygon([(40, 100), (160, 100), (150, 92), (50, 92)], fill=C["P"]); d.line([(50, 92), (150, 92)], fill=C["W"]); d.line([(100, 92), (100, 100)], fill=C["R"])     # the bonnet
    d.line([(34, 100), (40, 33)], fill=C["Y"], width=2); d.line([(166, 100), (160, 33)], fill=C["Y"], width=2); d.line([(40, 33), (160, 33)], fill=C["Y"], width=3); d.line([(40, 32), (160, 32)], fill=C["T"])
    d.line([(100, 34), (100, MY0 - 2)], fill=C["Y"], width=3)
    d.polygon([(34, 99), (166, 99), (166, 108), (34, 108)], fill=C["I"]); d.line([(34, 99), (166, 99)], fill=C["Y"])              # the dash
    d.rectangle([95, 102, 105, 105], fill=C["N"]); d.line([96, 103 + a % 2, 104, 103 + a % 2], fill=C["S"])
    for sgn in (-1, 1):                               # the doors: pink tops, dark inside
        e = lambda x: 100 + sgn * (x - 100)
        d.polygon([(e(0), 150), (e(0), 124), (e(34), 106), (e(38), 150)], fill=C["I"])
        d.polygon([(e(0), 116), (e(34), 99), (e(34), 106), (e(0), 124)], fill=C["P"]); d.line([(e(0), 116), (e(34), 99)], fill=C["W"])
    d.rectangle([38, 108, 162, 150], fill=C["N"])
    d.line([(100, 112), (100, 124)], fill=C["Y"], width=2); d.rectangle([98, 109, 102, 112], fill=C["P"])                          # the gear stick
    lean = int(round(steer * 3)); bob = [0, 0, 1, 0][a % 4]
    # the wheel, round Jax: he drives with one hand
    wx_, wy_ = 64, 97
    d.ellipse([wx_ - 30, wy_ - 18, wx_ + 30, wy_ + 18], outline=C["Y"], width=3); d.ellipse([wx_ - 30, wy_ - 18, wx_ + 30, wy_ + 18], outline=C["T"])
    han = math.radians(-32) + steer * 0.7; hx_, hy_ = wx_ + 30 * math.cos(han), wy_ + 18 * math.sin(han)
    jx = 64 + lean
    if not jturn:
        # Jax, from behind: the cap, bare shoulders, the harness across his back
        d.line([(jx - 20, 106), (18, 108), (6, 113)], fill=C["T"], width=5); d.line([(22, 107), (15, 109)], fill=C["Y"], width=6)      # his left arm, along the door
        d.rectangle([3, 111, 8, 116], fill=C["T"])
        d.polygon([(jx - 26, 116), (jx - 20, 101), (jx + 20, 101), (jx + 26, 116)], fill=C["T"])
        d.line([(jx - 14, 101), (jx, 110), (jx + 14, 101)], fill=C["I"], width=2); d.line([(jx - 24, 111), (jx + 24, 111)], fill=C["I"], width=2); d.line([(jx, 110), (jx, 116)], fill=C["I"], width=2)
        d.ellipse([jx - 2, 108, jx + 2, 112], outline=C["W"])
        d.rectangle([jx - 4, 95, jx + 4, 101], fill=C["T"]); d.rectangle([jx - 10, 82, jx + 10, 96], fill=C["T"]); d.line([(jx - 10, 82), (jx - 10, 96)], fill=C["Y"])
        d.point([(jx - 11, 89), (jx + 11, 89)], C["T"])
        d.rectangle([jx - 11, 78, jx + 11, 84], fill=C["Y"]); d.rectangle([jx - 13, 73, jx + 13, 78], fill=C["Y"]); d.line([(jx - 11, 84), (jx + 11, 84)], fill=C["I"]); d.line([(jx - 13, 73), (jx + 13, 73)], fill=C["T"])
        d.line([(jx - 11, 81), (jx + 11, 81)], fill=C["I"])
        d.line([(jx + 21, 104), (hx_ + 3, hy_ + 9), (hx_, hy_)], fill=C["T"], width=5); d.line([(hx_ + 2, hy_ + 7), (hx_ + 1, hy_ + 3)], fill=C["Y"], width=6)     # the driving arm
        d.rectangle([hx_ - 4, hy_ - 4, hx_ + 3, hy_ + 2], fill=C["T"])
        for i in range(3): d.line([hx_ - 3 + i * 3, hy_ - 4, hx_ - 3 + i * 3, hy_ - 1], fill=C["Y"])
    else:                                             # Jax turned round in his seat: the left hand has the wheel, the right has a gun
        lx_, ly_ = wx_ + 30 * math.cos(math.radians(200) + steer * 0.7), wy_ + 18 * math.sin(math.radians(200) + steer * 0.7)
        d.line([(jx - 21, 105), (lx_ + 2, ly_ + 6), (lx_, ly_)], fill=C["T"], width=5); d.rectangle([lx_ - 3, ly_ - 4, lx_ + 4, ly_ + 2], fill=C["T"]); d.line([(lx_ + 1, ly_ + 5), (lx_ + 1, ly_ + 3)], fill=C["Y"], width=6)
        d.polygon([(jx - 26, 116), (jx - 20, 101), (jx + 20, 101), (jx + 26, 116)], fill=C["T"])
        d.line([(jx - 15, 101), (jx, 109)], fill=C["I"], width=2); d.line([(jx + 15, 101), (jx, 109)], fill=C["I"], width=2); d.line([(jx - 24, 112), (jx + 24, 112)], fill=C["I"], width=2)
        d.ellipse([jx - 2, 107, jx + 2, 111], fill=C["T"], outline=C["W"])
        d.rectangle([jx - 4, 95, jx + 4, 101], fill=C["T"]); d.rectangle([jx - 10, 83, jx + 10, 96], fill=C["T"]); d.line([(jx - 10, 97), (jx + 10, 97)], fill=C["Y"])
        d.rectangle([jx - 9, 86, jx + 9, 89], fill=C["N"]); d.point([(jx - 6, 87), (jx + 4, 87)], C["W"]); d.line([(jx - 3, 93), (jx + 3, 93)], fill=C["Y"])     # shades, a straight mouth
        d.rectangle([jx - 13, 73, jx + 13, 79], fill=C["Y"]); d.rectangle([jx - 11, 79, jx + 11, 82], fill=C["I"]); d.line([(jx - 13, 73), (jx + 13, 73)], fill=C["T"]); d.point((jx, 76), C["W"])
        d.rectangle([jx - 12, 82, jx + 12, 84], fill=C["I"]); d.line([(jx - 8, 82), (jx - 3, 82)], fill=C["W"])                                           # the peak of the cap
        kick = 3 if flash is not None else 0; gx_, gy_ = jx + 33, 96 - kick                                                                      # the gun, at us - past us, at him
        d.line([(jx + 21, 105), (gx_ - 1, gy_ + 12)], fill=C["T"], width=6); d.line([(gx_ - 3, gy_ + 13), (gx_ - 1, gy_ + 10)], fill=C["Y"], width=7)
        d.rectangle([gx_ - 5, gy_ + 1, gx_ + 4, gy_ + 9], fill=C["T"])
        for k in range(3): d.line([gx_ - 4 + k * 3, gy_ + 5, gx_ - 4 + k * 3, gy_ + 9], fill=C["Y"])
        d.rectangle([gx_ - 4, gy_ - 7, gx_ + 4, gy_ + 2], fill=C["Y"], outline=C["I"]); d.rectangle([gx_ - 1, gy_ - 4, gx_ + 1, gy_ - 2], fill=C["N"]); d.point((gx_, gy_ - 8), C["T"])
        if flash is not None:
            for k in range(8): an = k * math.pi / 4 + flash[0]; d.line([(gx_, gy_ - 3), (gx_ + 13 * math.cos(an), gy_ - 3 + 13 * math.sin(an))], fill=C["O"], width=2)
            d.ellipse([gx_ - 6, gy_ - 9, gx_ + 6, gy_ + 3], fill=C["W"]); d.ellipse([gx_ - 2, gy_ - 5, gx_ + 2, gy_ - 1], fill=C["P"])
    # Dead Air beside him: the back of the set - or, when she turns to throw, the screen
    ax, ay = 136, 72 + bob
    d.polygon([(ax - 24, 116), (ax - 18, 102), (ax + 18, 102), (ax + 24, 116)], fill=C["T"]); d.rectangle([ax - 4, ay + 26, ax + 4, 102], fill=C["T"])
    d.line([(ax - 22, 109), (ax + 22, 109)], fill=C["B"], width=4); d.line([(ax - 12, 102), (ax, 108), (ax + 12, 102)], fill=C["B"], width=2)      # the sports bra, from behind
    d.line([ax - 8, ay, ax - 15, ay - 13], fill=C["Y"]); d.line([ax + 8, ay, ax + 15, ay - 13], fill=C["Y"])
    d.rectangle([ax - 17, ay, ax + 17, ay + 26], fill=C["G"], outline=C["B"]); d.rectangle([ax - 2, ay - 2, ax + 2, ay], fill=C["O"])
    if turned:
        d.rectangle([ax - 13, ay + 3, ax + 9, ay + 23], fill=C["W"], outline=C["I"]); d.rectangle([ax + 12, ay + 5, ax + 14, ay + 7], fill=C["O"]); d.rectangle([ax + 12, ay + 11, ax + 14, ay + 13], fill=C["P"])
        for yy in range(ay + 5, ay + 22, 3): d.line([ax - 11, yy + a % 2, ax + 7, yy + a % 2], fill=C["B"])
        k_ = rocket[0] if rocket is not None else 1.0                                               # her arm: back, then through
        ex_, ey_ = (ax + 34, ay + 2) if rocket is None and boom is None and not landed_now(show, t) else (ax + 30 - 8 * k_, ay - 10 + 16 * k_)
        d.line([(ax + 19, 104), (ax + 29, 96), (ex_, ey_)], fill=C["T"], width=4); d.rectangle([ex_ - 2, ey_ - 3, ex_ + 2, ey_ + 1], fill=C["T"])
        if rocket is None and boom is None and not landed_now(show, t): thing(d, ex_, ey_ - 5, 1, next_throw(show, t))
    else:
        for i in range(4): d.line([ax - 11, ay + 6 + i * 4, ax + 11, ay + 6 + i * 4], fill=C["I"])
    for x0 in (38, 110):                              # the seat backs, between us and them
        d.rectangle([x0, 116, x0 + 52, 150], fill=C["R"]); d.line([(x0, 116), (x0 + 52, 116)], fill=C["P"]); d.line([(x0, 116), (x0, 150)], fill=C["N"]); d.line([(x0 + 52, 116), (x0 + 52, 150)], fill=C["N"])
        for xx in range(x0 + 9, x0 + 50, 11): d.line([(xx, 119), (xx, 150)], fill=C["N"])
    if rocket is not None and rocket[0] < 0.5:        # what she threw, coming back over our heads
        k, i = rocket; q = k / 0.5; thing(d, ax + 26 - 30 * q, ay - 4 - 70 * q + 30 * q * q, 1 + int(q * 3), i)
    f = np.asarray(im).copy()
    # ---- the mirror: the road behind, and him
    mf = np.zeros_like(f); mf[:] = C["N"]
    mim = Image.fromarray(mf); md = ImageDraw.Draw(mim); mcx = (MX0 + MX1) // 2 + int(curve * 8)
    md.polygon([(mcx - 3, MY0 + 9), (mcx + 3, MY0 + 9), (mcx + 46, MY1), (mcx - 46, MY1)], fill=C["I"]); md.line([MX0, MY0 + 9, MX1, MY0 + 9], fill=C[land])
    for k in range(4):
        q = ((k + tt * 3) % 4) / 4; y = MY0 + 9 + q * q * 17; md.line([mcx - 1 - q * 2, y, mcx + 1 + q * 2, y], fill=C["T"])
    if gantry is not None and 0.15 <= t - gantry < 1.1:                                              # what is left of the gantry
        age = t - gantry - 0.15
        for k in range(16): md.rectangle([mcx - 30 + (k * 23) % 60 + (k % 5 - 2) * age * 14, MY0 + 4 + (k * 7) % 9 + age * age * 60 - age * 10] * 1 + [mcx - 30 + (k * 23) % 60 + (k % 5 - 2) * age * 14 + 2, MY0 + 5 + (k * 7) % 9 + age * age * 60 - age * 10], fill=C["YTK"[k % 3]])
    mf = np.asarray(mim).copy()
    close = charge or fire or boom is not None or math.sin(tt * 0.45) > 0.55
    w = 44 if close else 30; spr = face(w, [FT[i % len(FT)] for i in landed], 1 if (charge or fire) else 0)
    fx = mcx - w // 2 + [0, 1, 0, -1][a % 4]; fy = MY0 + 13 - int(34 * w / 44) + [0, -1, -2, -1][a % 4] + (2 if boom is not None else 0)
    blit(mf, spr, fx, fy)
    mim = Image.fromarray(mf); md = ImageDraw.Draw(mim)
    spot = lambda i: (fx + FT[i % len(FT)][0] * w / 44, min(MY1 - 4, fy + FT[i % len(FT)][1] * w / 44))
    if rocket is not None and rocket[0] >= 0.5:      # ...and going away, in the mirror
        k, i = rocket; k = (k - 0.5) / 0.5; x1, y1 = spot(i); x0, y0 = MX1 - 10, MY1 + 2
        arc = [8, 2, 12, 4, 14, 0, 10, 6][i % 8]; rx_ = x0 + (x1 - x0) * k; ry_ = y0 + (y1 - y0) * k - arc * math.sin(k * math.pi)
        s_ = 2 - int(k * 1.6); md.rectangle([rx_ - s_, ry_ - s_ // 2, rx_ + s_, ry_ + s_ // 2], fill=C["W"]); md.point((rx_ + s_ + 1, ry_), C["O"])
    if boom is not None:
        k, i = boom; bx_, by_ = spot(i); r = int(3 + k * 9)
        for rr, c in ((r, "O"), (max(1, r - 3), "W" if k < 0.4 else "O"), (max(1, r - 6), "P")):
            if k < 0.75 or rr == r: md.ellipse([bx_ - rr, by_ - rr, bx_ + rr, by_ + rr], outline=C[c] if k > 0.5 else None, fill=None if k > 0.5 else C[c])
    if flash is not None:                             # each shot lands, in the mirror
        n, i = flash; bx_, by_ = spot(i); bx_ += (n - 1) * 5; by_ += (n % 2) * 3 - 1
        for k in range(6): md.point((bx_ + (k * 5) % 7 - 3, by_ + (k * 3) % 5 - 2), C["W"] if k % 2 else C["O"])
    mf = np.asarray(mim)
    f[MY0:MY1, MX0:MX1] = mf[MY0:MY1, MX0:MX1]
    f[MY0 - 2:MY0, MX0 - 2:MX1 + 2] = C["Y"]; f[MY1:MY1 + 2, MX0 - 2:MX1 + 2] = C["Y"]; f[MY0:MY1, MX0 - 2:MX0] = C["Y"]; f[MY0:MY1, MX1:MX1 + 2] = C["Y"]
    f[MY0 - 2, MX0 - 2:MX1 + 2] = C["T"]
    f[0:11] = C["N"]; f[11] = C["Y"]
    text(f, "JAX", 6, 3, "P")
    for i in range(3): f[3:8, 22 + i * 6:26 + i * 6] = C["P"]; f[4:7, 23 + i * 6:25 + i * 6] = C["W"]
    f[3:8, 70:132] = C["Y"]; f[4:7, 71:71 + (20 if close else 44)] = C["S"]
    text(f, f"{int(tt * 137) % 100000:05d}", 170, 3, "W")
    return f
