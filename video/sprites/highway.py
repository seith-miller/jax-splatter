"""The highway: the third NES world. Out through the windscreen of Jax's car, his hands on the wheel, Dead Air in the
passenger seat, and Snarlemange in the rear-view mirror. Same swatch, same twelves, cued from the MARKS reading:

    a new section     the country changes (city / works / falls)
    a chorus starts   a gantry goes over exactly on the note; a moment later he comes through it, in the mirror
    TITLE, odd        his eyes flare in the mirror, and the beams come over the roof and land on the road ahead
    TITLE, even       Dead Air fires back; in the mirror the rocket goes off on him, and the hide comes away there
    every other bar   something slower in the lane; the car is round it on the downbeat"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import nes
from nes import C, LW, LH, blit, sprite, text

_H = Path(__file__).parent / "heads"
FRONT = {w: tuple((_H / f"front-{w}-{k}.txt").read_text().split("\n") for k in ("whole", "flayed")) for w in (30, 44)}
HZ, DASH = 64, 112                                    # the horizon, and the top of the dashboard
MX0, MY0, MX1, MY1 = 62, 17, 138, 43                  # the mirror's glass
FT = [(14, 30), (32, 26), (22, 44), (8, 42), (36, 44), (22, 18), (30, 38), (12, 22)]      # where rockets land, on the 44-wide face
EYES = ((14, 34), (31, 34))
LANDS = {"city": "G", "works": "R", "falls": "K"}

def direct(reading):
    show = nes.direct(reading)
    secs = reading["sections"]; bar = (secs[-1]["at"] - secs[0]["at"]) / (secs[-1]["bar"] - secs[0]["bar"])
    show["traffic"] = []; k = 0; at = secs[0]["at"] + 2 * bar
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

def low(t, show=None):
    a = int(t * 12); tt = a / 12
    scene = "city"; charge, fire, k_fire, rocket, boom, landed, gantry, steer, traffic = 0, False, 0.0, None, None, [], None, 0.0, []
    if show:
        for at, name in show["scenes"]:
            if at <= t: scene = name
        for at, dur in show["laser"]:
            if at - 0.5 <= t < at - 0.08: charge = 2
            if at - 0.08 <= t < at + dur: fire, k_fire = True, (t - at + 0.08) / (dur + 0.08)
            if at <= t < at + 0.5: steer += 0.35 * math.sin((t - at) / 0.5 * math.pi)
        for i, (at, dur) in enumerate(show["rocket"]):
            if at - 0.6 <= t < at: rocket = ((t - (at - 0.6)) / 0.6, i)
            if at <= t < at + 0.45: boom = ((t - at) / 0.45, i)
            if at <= t: landed.append(i)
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
        p = (y - HZ + 1) / (DASH - HZ); z = 1 / p; band = int(z * 1.6 + tt * 16) % 2; c_, w_ = cx(p), hw(p)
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
        y = HZ + 48 * p
        for side in (-1, 1):
            x = cx(p) + side * (hw(p) + 14 * p)
            d.line([x, y - 46 * p, x, y], fill=C["Y"], width=max(1, int(2 * p))); d.line([x, y - 46 * p, x - side * 9 * p, y - 46 * p], fill=C["Y"])
            d.rectangle([x - side * 9 * p - 1 - p, y - 46 * p, x - side * 9 * p + 1 + p, y - 46 * p + 1 + 2 * p], fill=C["O"])
    if gantry is not None and t < gantry:             # the gantry: it is overhead exactly on the note
        p = 1 / (1 + (gantry - t) * 6); y = HZ + 48 * p; x0, x1 = cx(p) - hw(p) - 6 * p, cx(p) + hw(p) + 6 * p; top = y - 78 * p
        for x in (x0, x1): d.line([x, top, x, y], fill=C["Y"], width=max(1, int(4 * p)))
        d.rectangle([x0, top, x1, top + 9 * p], fill=C["Y"]); d.rectangle([cx(p) - 26 * p, top - 3 * p, cx(p) + 26 * p, top + 13 * p], fill=C["K"], outline=C["W"])
        for i in range(-2, 3): d.line([cx(p) + i * 9 * p - 2 * p, top + 5 * p, cx(p) + i * 9 * p + 2 * p, top + 5 * p], fill=C["W"])
    for at, lane in sorted(traffic, reverse=True):    # something slower, in the lane
        p = min(1.5, 1 / max(0.6, 1 + (at - t) * 5)); y = HZ + 48 * p
        x = cx(p) + lane * hw(p) * 0.45 + (lane * (p - 1) * 320 if p > 1 else 0); w = 22 * p; h = 26 * p
        d.rectangle([x - w, y - h, x + w, y - 3 * p], fill=C["Y"], outline=C["I"]); d.rectangle([x - w * 0.8, y - h * 0.92, x + w * 0.8, y - h * 0.55], fill=C["I"])
        d.rectangle([x - w, y - h * 0.4, x - w * 0.6, y - h * 0.25], fill=C["R"]); d.rectangle([x + w * 0.6, y - h * 0.4, x + w, y - h * 0.25], fill=C["R"])
        d.line([x - w, y - 5 * p, x + w, y - 5 * p], fill=C["T"])
        d.rectangle([x - w, y - 3 * p, x - w * 0.6, y], fill=C["N"]); d.rectangle([x + w * 0.6, y - 3 * p, x + w, y], fill=C["N"])
    if fire:                                          # his beams, over the roof and onto the road ahead
        p = 0.9 - 0.55 * k_fire; tx, ty = cx(p), HZ + 48 * p
        for off in (-5, 5):
            d.line([(100 + off, 12), (tx + off * p, ty)], fill=C["P"], width=3); d.line([(100 + off, 12), (tx + off * p, ty)], fill=C["W"] if a % 2 else C["P"])
        for i in range(14): d.point((tx + ((i * 37 + a * 11) % 23) - 11, ty - ((i * 23 + a * 7) % 11)), C["O"] if i % 3 else C["W"])
        d.ellipse([tx - 6 * p - 2, ty - 2, tx + 6 * p + 2, ty + 1], fill=C["W"])
    # ---- the car: bonnet, pillars, dashboard
    d.polygon([(26, DASH), (174, DASH), (156, DASH - 9), (44, DASH - 9)], fill=C["P"]); d.line([(44, DASH - 9), (156, DASH - 9)], fill=C["W"]); d.line([(100, DASH - 9), (100, DASH)], fill=C["R"])
    d.polygon([(0, 11), (13, 11), (4, DASH), (0, DASH)], fill=C["N"]); d.line([(13, 11), (4, DASH)], fill=C["Y"])
    d.polygon([(LW, 11), (LW - 13, 11), (LW - 4, DASH), (LW, DASH)], fill=C["N"]); d.line([(LW - 13, 11), (LW - 4, DASH)], fill=C["Y"])
    d.rectangle([0, 11, LW, 15], fill=C["N"]); d.line([0, 15, LW, 15], fill=C["Y"])
    bob = [0, 0, 1, 0][a % 4]
    # Dead Air, from behind: the back of the set, the aerials
    dx, dy = 157, 88 + bob
    d.line([dx + 6, dy, dx - 1, dy - 13], fill=C["Y"]); d.line([dx + 20, dy, dx + 27, dy - 13], fill=C["Y"])
    d.rectangle([dx, dy, dx + 27, dy + 26], fill=C["G"], outline=C["B"])
    for i in range(4): d.line([dx + 5, dy + 5 + i * 4, dx + 22, dy + 5 + i * 4], fill=C["I"])
    d.rectangle([dx + 11, dy - 2, dx + 15, dy], fill=C["O"])
    if rocket is not None and rocket[0] < 0.25: d.ellipse([dx - 7, dy + 2, dx + 1, dy + 10], fill=C["O"]); d.ellipse([dx - 5, dy + 4, dx - 1, dy + 8], fill=C["W"])     # she fires back
    d.polygon([(0, DASH + 5), (24, DASH), (176, DASH), (LW, DASH + 5), (LW, LH), (0, LH)], fill=C["I"]); d.line([(0, DASH + 5), (24, DASH), (176, DASH), (LW, DASH + 5)], fill=C["Y"])
    for gx_, gy_, r, sp in ((116, 130, 10, 0.7), (140, 132, 7, 0.23)):                               # dials; the needles wander, they do not keep time
        d.ellipse([gx_ - r, gy_ - r, gx_ + r, gy_ + r], fill=C["N"], outline=C["Y"])
        an = math.pi * (1.15 + 0.5 * (0.5 + 0.5 * math.sin(tt * sp)))
        d.line([gx_, gy_, gx_ + (r - 2) * math.cos(an), gy_ + (r - 2) * math.sin(an)], fill=C["O"]); d.point((gx_, gy_), C["W"])
    wx_, wy_, rx, ry, ang = 58, 142, 36, 26, steer * 0.7
    rim = lambda deg: (wx_ + rx * math.cos(math.radians(deg) + ang), wy_ + ry * math.sin(math.radians(deg) + ang))
    d.ellipse([wx_ - rx, wy_ - ry, wx_ + rx, wy_ + ry], outline=C["Y"], width=4); d.ellipse([wx_ - rx, wy_ - ry, wx_ + rx, wy_ + ry], outline=C["T"])
    for deg in (-165, -15, 90): d.line([(wx_, wy_), rim(deg)], fill=C["Y"], width=3)
    d.ellipse([wx_ - 7, wy_ - 5, wx_ + 7, wy_ + 5], fill=C["N"], outline=C["Y"]); d.rectangle([wx_ - 1, wy_ - 1, wx_ + 1, wy_ + 1], fill=C["P"])
    for deg, bx_ in ((-140, 18), (-40, 100)):         # Jax's hands, at ten and two: bare arms, leather cuffs
        hx_, hy_ = rim(deg)
        d.line([(hx_, hy_ + 3), (bx_, LH)], fill=C["T"], width=6); d.line([(hx_ + (bx_ - hx_) * 0.25, hy_ + 3 + (LH - hy_) * 0.25), (hx_ + (bx_ - hx_) * 0.4, hy_ + 3 + (LH - hy_) * 0.4)], fill=C["Y"], width=7)
        d.rectangle([hx_ - 4, hy_ - 3, hx_ + 4, hy_ + 4], fill=C["T"])
        for i in range(3): d.line([hx_ - 3 + i * 3, hy_ - 3, hx_ - 3 + i * 3, hy_], fill=C["Y"])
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
    if rocket is not None:                            # her rocket, going away
        k, i = rocket; x1, y1 = spot(i); x0, y0 = MX1 - 6, MY1 + 2
        arc = [8, 2, 12, 4, 14, 0, 10, 6][i % 8]; rx_ = x0 + (x1 - x0) * k; ry_ = y0 + (y1 - y0) * k - arc * math.sin(k * math.pi)
        s_ = 2 - int(k * 1.6); md.rectangle([rx_ - s_, ry_ - s_ // 2, rx_ + s_, ry_ + s_ // 2], fill=C["W"]); md.point((rx_ + s_ + 1, ry_), C["O"])
    if boom is not None:
        k, i = boom; bx_, by_ = spot(i); r = int(3 + k * 9)
        for rr, c in ((r, "O"), (max(1, r - 3), "W" if k < 0.4 else "O"), (max(1, r - 6), "P")):
            if k < 0.75 or rr == r: md.ellipse([bx_ - rr, by_ - rr, bx_ + rr, by_ + rr], outline=C[c] if k > 0.5 else None, fill=None if k > 0.5 else C[c])
    mf = np.asarray(mim)
    f[MY0:MY1, MX0:MX1] = mf[MY0:MY1, MX0:MX1]
    f[MY0 - 2:MY0, MX0 - 2:MX1 + 2] = C["Y"]; f[MY1:MY1 + 2, MX0 - 2:MX1 + 2] = C["Y"]; f[MY0:MY1, MX0 - 2:MX0] = C["Y"]; f[MY0:MY1, MX1:MX1 + 2] = C["Y"]
    f[MY0 - 2, MX0 - 2:MX1 + 2] = C["T"]; f[11:MY0 - 2, 98:102] = C["Y"]
    f[0:11] = C["N"]; f[11] = C["Y"]
    text(f, "JAX", 6, 3, "P")
    for i in range(3): f[3:8, 22 + i * 6:26 + i * 6] = C["P"]; f[4:7, 23 + i * 6:25 + i * 6] = C["W"]
    f[3:8, 70:132] = C["Y"]; f[4:7, 71:71 + (20 if close else 44)] = C["S"]
    text(f, f"{int(tt * 137) % 100000:05d}", 170, 3, "W")
    return f
