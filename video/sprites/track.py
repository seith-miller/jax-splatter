"""The track: the second NES world. One car on a circuit seen from up and to the side, Snarlemange behind it and gaining.
Same swatch, same twelves, same cue table idea as the chase (nes.py): everything that happens is timed from the MARKS
reading so the thing you would clap on lands on the note.

    a new section     the ground changes (city / works / falls)
    a chorus starts   the car crosses a chequered line, and the lap counter turns over
    TITLE, odd        Snarlemange fires his eyes up the road; the car hops the beam
    TITLE, even       Dead Air puts a rocket in him from the passenger seat; the hide comes off where it lands
    every other bar   cones across half the road; the car is round them on the downbeat, he goes through them"""
import math
import numpy as np
from PIL import Image, ImageDraw
import nes
from nes import C, LW, LH, blit, text

nes.FONT.update({"L": ["#..", "#..", "#..", "#..", "###"], "P": ["###", "#.#", "###", "#..", "#.."]})
# ---- the circuit: a closed, lumpy loop. World units; the car does V of them a second.
N = 450
_th = np.linspace(0, 2 * np.pi, N, endpoint=False)
_r = 300 * (1 + 0.22 * np.sin(3 * _th) + 0.10 * np.sin(2 * _th + 1.0))
PTS = np.stack([_r * np.cos(_th), _r * np.sin(_th)], 1)
_seg = np.linalg.norm(np.roll(PTS, -1, 0) - PTS, axis=1)
ARC = np.concatenate([[0], np.cumsum(_seg)[:-1]]); LEN = float(_seg.sum())
TAN = np.roll(PTS, -1, 0) - np.roll(PTS, 1, 0); TAN /= np.linalg.norm(TAN, axis=1)[:, None]
V, HALF, KX, KY = 150.0, 22.0, 0.7, 0.35
GROUNDS = {"city": ("N", "I", "G"), "works": ("N", "I", "R"), "falls": ("N", "K", "S")}

def at_arc(s):
    """Where on the circuit arc-length s is: point, unit tangent."""
    s %= LEN; i = int(np.searchsorted(ARC, s, "right") - 1); k = (s - ARC[i]) / _seg[i]; j = (i + 1) % N
    p = PTS[i] * (1 - k) + PTS[j] * k; t = TAN[i] * (1 - k) + TAN[j] * k
    return p, t / np.linalg.norm(t)

def direct(reading):
    show = nes.direct(reading)
    secs = reading["sections"]; bar = (secs[-1]["at"] - secs[0]["at"]) / (secs[-1]["bar"] - secs[0]["bar"])
    show["cones"] = []; k = 0; at = secs[0]["at"] + 2 * bar
    while at < secs[-1]["at"]:
        if all(abs(at - la) > 1.5 for la, _ in show["laser"]): show["cones"].append((at, 1 if k % 2 else -1)); k += 1
        at += 2 * bar
    return show

_X, _Y = np.meshgrid(np.arange(LW), np.arange(LH))
_U, _W = (_X - 100) / KX, (_Y - 82) / KY
def ground(cam, scene, lines):
    wx = cam[0] + (_U + _W) / 2; wy = cam[1] + (_W - _U) / 2
    near = np.where(((PTS - cam) ** 2).sum(1) < 340 ** 2)[0]; P = PTS[near]
    d2 = (wx[..., None] - P[:, 0]) ** 2 + (wy[..., None] - P[:, 1]) ** 2
    j = d2.argmin(2); dist = np.sqrt(np.take_along_axis(d2, j[..., None], 2)[..., 0]); idx = near[j]; arc = ARC[idx]
    lat = dist * np.sign(TAN[idx, 0] * (wy - PTS[idx, 1]) - TAN[idx, 1] * (wx - PTS[idx, 0]))
    g1, g2, gd = GROUNDS[scene]
    out = np.empty((LH, LW, 3), np.uint8); out[:] = C[g1]
    out[(np.floor(wx / 20) + np.floor(wy / 20)) % 2 == 0] = C[g2]
    out[(np.floor(wx / 4) * 7 + np.floor(wy / 4) * 13) % 31 == 0] = C[gd]
    road = dist < HALF; out[road] = C["I"]
    out[road & ((np.floor(wx / 3) * 5 + np.floor(wy / 3) * 11) % 37 == 0)] = C["Y"]
    kerb = (dist >= HALF) & (dist < HALF + 4); stripe = np.floor(arc / 10) % 2 == 0
    out[kerb & stripe] = C["R"]; out[kerb & ~stripe] = C["W"]
    out[(dist < 1.3) & (np.floor(arc / 12) % 3 == 0)] = C["T"]
    for sl in lines:                                  # a chequered line across the road
        rel = (arc - sl) % LEN; m = road & (rel < 9); chk = (np.floor(rel / 4.5) + np.floor((lat + HALF) / 4.4)) % 2 == 0
        out[m & chk] = C["W"]; out[m & ~chk] = C["N"]
    return out

_cache = {}
def snarl_small(a, jaw, charge, head_w, body_w, flip):
    """Snarlemange whole, at half the chase's size: the same body and the same model head, wounds and all."""
    key = (a % 4, jaw, charge, len(head_w), len(body_w), flip)
    if key not in _cache:
        if len(_cache) > 64: _cache.clear()
        KEYC = (1, 2, 3); im = Image.new("RGB", (LW, LH), KEYC); d = ImageDraw.Draw(im)
        hx, hy = 80 + [0, 1, 2, 1][a % 4], 40 + [0, -1, -2, -1][a % 4]
        nes.wolf_body(d, a, hx, hy, body_w)
        f = np.asarray(im).copy(); blit(f, nes.snarl_head(jaw, a, charge, head_w), hx, hy)
        small = f[::2, ::2]; mask = (small != np.array(KEYC, np.uint8)).any(2)
        if flip: small, mask = small[:, ::-1], mask[:, ::-1]
        _cache[key] = (small.copy(), mask.copy())
    return _cache[key]
SN_FOOT = (42, 67)                                    # his feet in that sprite, unflipped
def sn_point(part, tx, ty, flip):                     # a chase target, in the small sprite
    x, y = ((80 + tx) / 2, (40 + ty) / 2) if part == "head" else ((tx + 50) / 2, (ty + 18) / 2)
    return (99 - x if flip else x), y

def low(t, show=None):
    a = int(t * 12); tt = a / 12
    scene = "city"; charge, fire, k_fire, jump, rocket, boom, landed, shed, lines, lap = 0, False, 0.0, 0, None, None, [], None, [], 1
    lat, gap, cones = 0.0, 78.0, []
    if show:
        for at, name in show["scenes"]:
            if at <= t: scene = name
        for at, dur in show["laser"]:
            if at - 0.5 <= t < at - 0.08: charge = 3
            if at - 0.08 <= t < at + dur: fire, k_fire = True, (t - at + 0.08) / (dur + 0.08)
            if at - 0.1 <= t < at + 0.55: jump = int(9 * np.sin((t - at + 0.1) / 0.65 * np.pi))
            if at - 0.8 <= t < at + dur: gap -= 22 * min(1.0, (t - at + 0.8) / 0.6)
        for i, (at, dur) in enumerate(show["rocket"]):
            if at - 0.6 <= t < at: rocket = ((t - (at - 0.6)) / 0.6, i)
            if at <= t < at + 0.45: boom = ((t - at) / 0.45, i)
            if at <= t: landed.append(i)
            if at <= t < at + 0.8: shed = (t - at, i)
            if at <= t < at + 2.5: gap += 30 * (1 - (t - at) / 2.5) ** 2          # it knocks him back
        for at in show["stairs"]:                     # chorus starts: a line on the road, right where the car will be
            lines.append((V * at) % LEN); lap += at <= t
        for at, side in show.get("cones", []):
            if abs(at - t) < 2.5: cones.append((at, side))
            k = min(1.0, max(0.0, (1.1 - abs(t - at)) / 0.6)); lat += -side * 11 * k * k * (3 - 2 * k)
    s = V * tt
    pc, tc = at_arc(s); pc = pc + np.array([-tc[1], tc[0]]) * lat
    ps, ts = at_arc(s - gap)
    cam = pc * 0.62 + ps * 0.38
    scr = lambda w: (100 + ((w[0] - cam[0]) - (w[1] - cam[1])) * KX, 82 + ((w[0] - cam[0]) + (w[1] - cam[1])) * KY)
    f = ground(cam, scene, lines)
    im = Image.fromarray(f); d = ImageDraw.Draw(im)
    for k in range(-6, 7):                            # marker posts along the outside
        sp = (round(s / 60) + k) * 60; p, tn = at_arc(sp); x, y = scr(p + np.array([-tn[1], tn[0]]) * (HALF + 12))
        d.line([x, y - 9, x, y], fill=C["Y"]); d.rectangle([x - 1, y - 11, x + 1, y - 9], fill=C["O" if (sp // 60 + a // 6) % 2 else "R"])
    smashed = []
    for at, side in cones:                            # cones: he does not go round them
        gone = t - (at + gap / V)
        for j, off in enumerate((4, 11, 18)):
            p, tn = at_arc(V * at); x, y = scr(p + np.array([-tn[1], tn[0]]) * side * off)
            if gone < 0: d.polygon([(x - 2, y), (x + 2, y), (x, y - 6)], fill=C["O"]); d.line([x - 1, y - 3, x + 1, y - 3], fill=C["W"]); d.line([x - 3, y, x + 3, y], fill=C["O"])
            elif gone < 0.6: smashed.append((x + (j * 17 - 14) * gone * 2, y - 40 * gone + 110 * gone * gone - 4, j))
    # Snarlemange
    sx, sy = scr(ps); flip = (ts[0] - ts[1]) < 0
    jaw = 13 if (fire or charge) else 0 if boom is not None else [1, 4, 8, 4][(a // 2) % 4]
    head_w = [nes.TARGETS[i % 10][1:] for i in landed if nes.TARGETS[i % 10][0] == "head"]
    body_w = [nes.TARGETS[i % 10][1:] for i in landed if nes.TARGETS[i % 10][0] == "body"]
    spr = snarl_small(a, jaw, charge, head_w, body_w, flip)
    ox = sx - (99 - SN_FOOT[0] if flip else SN_FOOT[0]); oy = sy - SN_FOOT[1] - (3 if boom is not None else 0)
    d.ellipse([sx - 22, sy - 3, sx + 22, sy + 4], fill=C["N"])
    # the car: Jax driving, Dead Air beside him
    hq = round(math.atan2(tc[1], tc[0]) / (math.pi / 8)) * (math.pi / 8); fw = np.array([math.cos(hq), math.sin(hq)]); rt = np.array([-fw[1], fw[0]])
    box = lambda l0, l1, w: [scr(pc + fw * l + rt * ww) for l, ww in ((l1, w), (l1, -w), (l0, -w), (l0, w))]
    up = lambda pts, h: [(x, y - h - jump) for x, y in pts]
    cx, cy = scr(pc)
    def car(d):
        d.polygon(box(-9, 9, 6), fill=C["N"])                                       # the shadow stays down when it hops
        for l in (-6, 6):
            for w in (-6, 6): x, y = scr(pc + fw * l + rt * w); d.rectangle([x - 1, y - 2 - jump, x + 1, y - jump], fill=C["Y"])
        for h in range(1, 4): d.polygon(up(box(-9, 9, 5), h), fill=C["R"])
        d.polygon(up(box(-9, 9, 5), 4), fill=C["P"]); d.polygon(up(box(-6, 1, 4), 4), fill=C["I"])      # the body, and the open cockpit
        for w in (-3.5, 3.5):
            x, y = scr(pc + fw * 9 + rt * w); d.point((x, y - 3 - jump), C["W"])
            x, y = scr(pc - fw * 9 + rt * w); d.point((x, y - 3 - jump), C["O"])
        x, y = scr(pc - fw * 2 - rt * 2.2); d.rectangle([x - 1, y - 8 - jump, x, y - 6 - jump], fill=C["T"]); d.line([x - 1, y - 9 - jump, x + 1, y - 9 - jump], fill=C["Y"])   # Jax, in the cap
        x, y = scr(pc - fw * 2 + rt * 2.2); d.rectangle([x - 2, y - 10 - jump, x + 2, y - 7 - jump], fill=C["B"]); d.point((x + 1, y - 9 - jump), C["W"])         # Dead Air
        d.line([x - 1, y - 11 - jump, x - 3, y - 14 - jump], fill=C["Y"]); d.line([x + 1, y - 11 - jump, x + 3, y - 14 - jump], fill=C["Y"])
        for k in range(1, 5):                         # dust
            x, y = scr(pc - fw * (10 + k * 5) + rt * ((k * 7 + a * 3) % 7 - 3))
            if (k + a) % 2: d.point((x, y - 1), C["Y"])
    if sy <= cy: f = np.asarray(im).copy(); blit(f, spr, ox, oy); im = Image.fromarray(f); d = ImageDraw.Draw(im); car(d)
    else: car(d); f = np.asarray(im).copy(); blit(f, spr, ox, oy); im = Image.fromarray(f); d = ImageDraw.Draw(im)
    ex, ey = sn_point("head", *nes.EYE, flip); ex += ox; ey += oy
    where = lambda i: tuple(np.add(sn_point(*nes.TARGETS[i % 10], flip), (ox, oy)))
    if fire:                                          # the beams walk up the road to where the car was
        tx, ty = scr(at_arc(s - 46 * (1 - k_fire))[0])
        for off in (0, 2):
            d.line([(ex, ey + off), (tx + off, ty)], fill=C["P"], width=3); d.line([(ex, ey + off), (tx + off, ty)], fill=C["W"] if a % 2 else C["P"], width=1)
        for i in range(12): d.point((tx + ((i * 37 + a * 11) % 17) - 8, ty - ((i * 23 + a * 7) % 9)), C["O"] if i % 3 else C["W"])
        d.ellipse([tx - 3, ty - 2, tx + 5, ty + 1], fill=C["W"])
    if rocket is not None:
        k, i = rocket; x0, y0 = cx, cy - 12; x1, y1 = where(i)
        arc = [22, 6, 34, 12, 40, 8, 28, 16][i % 8]; wob = [0, 4, 0, 3, 0, 5, 2, 0][i % 8]
        rx = x0 + (x1 - x0) * k; ry = y0 + (y1 - y0) * k - arc * math.sin(k * math.pi) + wob * math.sin(k * 19)
        d.rectangle([rx - 2, ry - 1, rx + 2, ry + 1], fill=C["W"]); d.point((rx, ry), C["R"])
        for j in range(1, 6):
            kk = max(0.0, k - j * 0.04)
            if (j + a) % 2: d.point((x0 + (x1 - x0) * kk, y0 + (y1 - y0) * kk - arc * math.sin(kk * math.pi) + wob * math.sin(kk * 19)), C["Y"])
    if boom is not None:
        k, i = boom; bx, by = where(i); r = int(3 + k * 9)
        for rr, c in ((r, "O"), (max(1, r - 3), "W" if k < 0.4 else "O"), (max(1, r - 6), "P")):
            if k < 0.75 or rr == r: d.ellipse([bx - rr, by - rr, bx + rr, by + rr], outline=C[c] if k > 0.5 else None, fill=None if k > 0.5 else C[c])
    for x, y, j in smashed: d.rectangle([x, y, x + 2, y + 2], fill=C["OWO"[j]])
    f = np.asarray(im).copy()
    if shed:
        age, i = shed; bx, by = where(i)
        for k in range(6):
            x_ = bx + (k * 5) % 7 - 3 + (k * 5 - 12) * age; y_ = by - 20 * age + 110 * age * age
            if 12 <= y_ < LH - 2 and 0 <= x_ < LW - 2: f[int(y_):int(y_) + 2, int(x_):int(x_) + 1 + k % 2] = C["YIG"[k % 3]]
    f[0:11] = C["N"]; f[11] = C["Y"]
    text(f, "JAX", 6, 3, "P"); text(f, f"LAP {lap}", 30, 3, "W")
    f[3:8, 70:132] = C["Y"]; f[4:7, 71:71 + int(60 * min(1.0, max(0.05, (gap - 40) / 80)))] = C["S"]      # how far ahead they are
    text(f, f"{int(tt * 137) % 100000:05d}", 170, 3, "W")
    return f
