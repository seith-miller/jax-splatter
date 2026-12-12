from pathlib import Path
"""PREVIEW 2, not a take: the chase on the Sludgeway, drawn like a late NES game and played off a worn VHS.
200 x 150 drawn (x4 = the projector's 800 x 600), shown here x8. Snarlemange's head is made from the smart-part model
(snarl-look80, by spriteize.py); Dead Air is drawn to the model's proportions and the Jax colourway. Swatch colours only
until the tape pass."""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
PAL = {"P": "EA3E86", "R": "C70F38", "O": "FF6A1F", "S": "39FF14", "K": "1F9E06", "B": "46B3FF", "G": "1668D6",
       "N": "05060A", "I": "11141F", "W": "F2EFE9", "T": "D2CAB6", "Y": "454C5C"}
C = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) for k, v in PAL.items()}
LW, LH, S, FPS = 200, 150, 8, 30
GROUND = 112

def sprite(rows):
    h, w = len(rows), max(len(r) for r in rows)
    img = np.zeros((h, w, 3), np.uint8); mask = np.zeros((h, w), bool)
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != ".": img[y, x] = C[c]; mask[y, x] = True
    return img, mask

def blit(dst, spr, x, y):
    img, mask = spr; h, w = mask.shape; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(LW, x + w), min(LH, y + h)
    if x0 >= x1 or y0 >= y1: return
    m = mask[y0 - y:y1 - y, x0 - x:x1 - x]
    dst[y0:y1, x0:x1][m] = img[y0 - y:y1 - y, x0 - x:x1 - x][m]

JAX_TOP = ["......PPPP......", ".....PPPPPP.....", "....PPPPPPPP....", "....PWWWWWBP....", "....PWWWWWWP....", "....RPPPPPPR....",
           ".....RPPPPR.....", "......WWWW......", "....PPPPPPPP....", "...PPPPPPPPPP...", "..PPRPPPPPPRPP.."]
JAX = [JAX_TOP + ["..PP.PPPPPP.PP..", ".PP..PPPPPP..PP.", ".PP..RPPPPR..WW.", ".WW..RPPPPR.....", ".....PPPPPP.....", ".....PPPPPP.....",
                  "....PPPRPPPP....", "....PPP..PPP....", "...PPP....PPP...", "...PPR.....PPR..", "..PPR.......PP..", "..PP........PP..",
                  ".WWW........WWW.", ".WWWW.......WWWW"],
       JAX_TOP + ["...PP.PPPPPP.PP.", "...PP.PPPPPP.PP.", "...WW.RPPPPR.PP.", "......RPPPPR.WW.", ".....PPPPPP.....", ".....PPPPPP.....",
                  ".....PPRPPP.....", ".....PPRPP......", ".....PPPP.......", ".....PPRP.......", ".....PPPP.......", "....PPPPP.......",
                  "....WWWWW.......", "....WWWWWW......"]]
TV = ["....Y................Y....", ".....Y..............Y.....", "......Y............Y......", ".......Y..........Y.......",
      "........Y........Y........", ".........Y.GGGG.Y.........", "..........GOOOOG..........", "..BBBBBBBBBBBBBBBBBBBBBB..",
      ".BGGGGGGGGGGGGGGGGGGGGGGB.", ".GGOOOOOOOOOOOOOOOOOOOOGG.", ".GGOWWWWWWWWWWWWWWWWWWOGG.", ".GGOWNNWWWWNNNNWWWWNNWOGG.",
      ".GGOWWWNNNWWWWWNNNWWWWOGG.", ".GGOWNNWWWPPWWWWWWNNNWOGG.", ".GGOWWWNNWWPPWWNNNWWWWOGG.", ".GGOWNNWWWWWWNNWWWWNNWOGG.",
      ".GGOWWWWWWWWWWWWWWWWWWOGG.", ".GGOOOOOOOOOOOOOOOOOOOOGG.", ".GGGGGGGGGGGGGGGGGGGGGGGG.", ".GOOGGYYYYYYYYYYYYYYGGOOG.",
      ".GOOGGGGGGGGGGGGGGGGGGOOG.", "..IGGGGGGGGGGGGGGGGGGGGI..",
      ".........YYYYYYYY.........", ".......YYYYYYYYYYYY.......", ".....YYYTYYYYYYYYYYYY.....", "....YYY.YTYYYYYYYY.YYY....",
      "....YY..YTYYYYYYYY..YY....", "....YY..YYYYYYYYYY..YY....", "....YY...YYYYYYYY...YY....", "....TT...YYYYYYYY...TT...."]
TV_LEGS = [[".........YYY..YYY.........", ".........YYY..YYY.........", ".........YYY..YYY.........", ".........YYY..YYY.........",
            ".........YYY..YYY.........", "........TTTT..TTTT........"],
           [".........YYY..YYY.........", "........YYY....YYY........", ".......YYY......YYY.......", "......YYY........YYY......",
            "......YYY........YYY......", ".....TTTT........TTTT....."]]
JAX_HEAD = [".YYYYY...", "YYYYYYY..", "IIIIIIIYW", ".TTTTTT..", ".TTTTNT..", ".TTTTTTT.", ".TTTTTT..", "..TTTT..."]
TV_SIDE = ["..Y..........Y....", "...Y........Y.....", "....Y......Y......", ".....Y....Y.......", "......Y.OOY.......",
           ".BBBBBBBBBBBBBBB..", "BGGGGGGGGGGGGGOOW.", "BGIIIIIIIGGGGGOWW.", "BGGGGGGGGGGGGGOWWW", "BGIIIIIIIGGGGGOWPW",
           "BGGGGGGGGGGGGGOWWW", "BGIIIIIIIGGGGGOWW.", "BGGGGGGGGGGGGGOOW.", "BGGGGGGGGGGGOOGG..", ".GGGGGGGGGGGGGG..."]
import math
def runner(f, x, gy, ph, who, a=0):
    """A figure running to the right, in profile, drawn limb by limb so the cycle is as long as it likes.
    jax: a white man in a black leather cadet cap, chest harness, shorts and boots (Jax, 2026-12-12).
    deadair: the TV head, a blue sports bra and blue athletic shorts; she is a girl."""
    im = Image.fromarray(f); d = ImageDraw.Draw(im)
    jax = who == "jax"; phi = 2 * math.pi * ph
    hipy = gy - 13 - (1 if math.sin(2 * phi) > 0.3 else 0); lean = 2
    skin, skin_far = "T", "Y"
    def leg(p, far):
        a1 = math.radians(40 * math.sin(p)); knee = (x + 6 * math.sin(a1), hipy + 6 * math.cos(a1))
        a2 = a1 - math.radians(8 + 70 * max(0.0, math.sin(p - 2.2)))
        ank = (knee[0] + 6 * math.sin(a2), min(gy - 1, knee[1] + 6 * math.cos(a2)))
        d.line([(x, hipy), knee], fill=C[skin_far if far else skin], width=3 if jax else 2)
        boot = ("I" if far else "Y") if jax else (skin_far if far else skin)
        d.line([knee, ank], fill=C[boot], width=3 if jax else 2)
        d.line([ank, (ank[0] + 3, ank[1])], fill=C[boot if jax else "W"], width=2)
        if jax and not far: d.point((knee[0], knee[1] + 1), C["W"])               # a shine on the boot top
    def arm(p, far):
        sh = (x + 1 + lean, hipy - 8); a1 = math.radians(50 * math.sin(p)); el = (sh[0] + 4 * math.sin(a1), sh[1] + 4 * math.cos(a1))
        a2 = a1 + math.radians(85); ha = (el[0] + 4 * math.sin(a2), el[1] + 4 * math.cos(a2))
        d.line([sh, el], fill=C[skin_far if far else skin], width=2); d.line([el, ha], fill=C[skin_far if far else skin], width=2)
        if jax and not far: d.point(ha, C["I"]); d.point((ha[0], ha[1] - 1), C["Y"])        # a leather cuff
    arm(phi, True); leg(phi + math.pi, True)
    d.polygon([(x - 3, hipy), (x + 3, hipy), (x + 4 + lean, hipy - 9), (x - 2 + lean, hipy - 9)], fill=C[skin])
    if jax:                                           # the harness: a chest strap, a shoulder strap, a ring where they meet
        d.line([(x - 2 + lean, hipy - 6), (x + 4 + lean, hipy - 6)], fill=C["I"]); d.line([(x + lean, hipy - 9), (x + 1 + lean, hipy - 6)], fill=C["I"])
        d.line([(x + 1, hipy - 5), (x + 1, hipy - 1)], fill=C["I"]); d.point((x + 1 + lean, hipy - 6), C["W"])
    else:
        d.polygon([(x - 2 + lean, hipy - 9), (x + 4 + lean, hipy - 9), (x + 4 + lean - 1, hipy - 5), (x - 3 + lean, hipy - 5)], fill=C["B"])     # a sports bra (Jax, 2026-12-12)
        d.line([(x - 3 + lean, hipy - 5), (x + 3 + lean, hipy - 5)], fill=C["G"]); d.point((x + 1 + lean, hipy - 10), C["B"])
        pass
    leg(phi, False)
    if jax:
        d.rectangle([x - 3, hipy - 1, x + 3, hipy + 3], fill=C["Y"]); d.line([(x - 3, hipy + 3), (x + 3, hipy + 3)], fill=C["I"])
        d.line([(x - 3, hipy - 1), (x + 3, hipy - 1)], fill=C["I"]); d.point((x + 2, hipy - 1), C["W"]); d.point((x + 1, hipy + 1), C["W"])
    else:
        d.rectangle([x - 3, hipy - 1, x + 3, hipy + 3], fill=C["G"]); d.line([(x - 3, hipy - 1), (x + 3, hipy - 1)], fill=C["W"]); d.line([(x + 3, hipy), (x + 3, hipy + 3)], fill=C["W"])
    arm(phi + math.pi, False)
    out = np.asarray(im).copy()
    if jax:
        blit(out, sprite(JAX_HEAD), x - 2 + lean, hipy - 17)
    else:
        rows = list(TV_SIDE)
        if a % 6 < 2: rows[7:12] = rows[9:12] + rows[7:9]
        blit(out, sprite(rows), x - 9 + lean, hipy - 24)
    f[:] = out

def dead_air(f, a):
    rows = list(TV)
    if a % 6 < 2:                                    # the picture rolls now and then
        rows[11:16] = rows[13:16] + rows[11:13]
    return sprite(rows + TV_LEGS[f])

HEADS = Path(__file__).parent / "heads"
HEAD = (HEADS / "head-right-whole.txt").read_text().split("\n")     # as he starts: the hide whole, only the teeth showing
FLAYED = (HEADS / "head-right.txt").read_text().split("\n")         # the model as built: what is under the hide
HW = len(HEAD[0]); MOUTH = 41                         # the row where the jaws part
EYE = (30, 27)
# Where a rocket can land, in the order they land. ("head", x, y) is on the head sprite; ("body", x, y) is in the
# body's own space (see wolf_body). Each one is a different shot, and that is the place that stays hurt.
TARGETS = [("head", 46, 26), ("body", 12, 46), ("head", 22, 31), ("body", 42, 74), ("head", 36, 17), ("body", 34, 90),
           ("head", 52, 33), ("body", -2, 62), ("head", 14, 20), ("head", 30, 36)]
def snarl_head(open_px, a, charge=0, wounds=()):
    rows = [list(r) for r in HEAD]
    for k, (cx, cy) in enumerate(wounds):             # every hit stays: the hide gone, and the model's own muscle and bone under it
        rad = 6 + (k % 3)
        for y in range(cy - rad, cy + rad + 1):
            for x in range(cx - rad, cx + rad + 1):
                q = (x - cx) ** 2 + (y - cy) ** 2 + ((x * 7 + y * 13 + k * 5) % 9) + ((x * 3 + y * 5 + k) % 4) * rad
                if 0 <= y < len(rows) and 0 <= x < HW and rows[y][x] in "IYGB" and q <= rad * rad:
                    under = FLAYED[y][x]
                    rows[y][x] = under if under in "RTWN" else "T" if q < (rad - 4) ** 2 else "N" if (x + 2 * y + k) % 5 == 0 else "R"
    r = 2 + charge + (a % 2)                          # the eye: Splatter Pink, white-hot in the middle; it swells before it fires
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            x, y = EYE[0] + dx, EYE[1] + dy
            if abs(dx) + abs(dy) <= r and 0 <= y < len(rows) and 0 <= x < HW:
                rows[y][x] = "W" if abs(dx) + abs(dy) <= max(0, r - 2) else "P" if abs(dx) + abs(dy) < r else "R"
    top, low = rows[:MOUTH], rows[MOUTH:]
    gap = []
    for i in range(open_px):                          # the open mouth: a black throat, a red gullet, fangs top and bottom
        row = ["."] * HW
        for x in range(24, HW - 5 - (i if i < 3 else 0)):
            row[x] = "N" if x < 30 or (x + i) % 7 == 0 else "R"
        gap.append(row)
    if open_px:
        for x in range(27, HW - 8, 3):
            n = 4 if x > HW - 18 else 2               # canines at the front
            for k in range(min(n, open_px)): gap[k][x] = "W" if k < n - 1 else "T"
            for k in range(min(n - 1, open_px)): gap[-1 - k][x + 1] = "W"
        for x in range(30, HW - 14): 
            if open_px > 6: gap[open_px // 2][x] = "P" if (x // 2) % 2 else "R"      # the tongue
    return sprite(["".join(r) for r in top + gap + low])

def wolf_body(d, a, hx, hy, wounds=()):
    """Everything behind the head: a werewolf's back, chest, long heavy arms with hands like rakes, and dog-kneed legs."""
    lope = [0, -1, -2, -1][a % 4]; sw = [7, 2, -5, 0][a % 4]; st = [-7, 0, 7, 0][a % 4]
    o = lambda pts: [(x + hx - 30, y + hy - 22 + lope) for x, y in pts]
    g = lambda pts: [(x + hx - 30, y + hy - 22) for x, y in pts]
    # the far arm and far leg first, in shadow
    fsh, fel, fha = (44, 62), (60 - sw, 84), (80 - sw * 2, 80)
    d.line(o([fsh, fel]), fill=C["G"], width=7); d.line(o([fel, fha]), fill=C["G"], width=5)      # dark blue, not black: black limbs vanish on a dark road
    for k in (-4, -1, 2, 5): d.line(o([fha, (fha[0] + 9, fha[1] + k)]), fill=C["Y"])
    hip = (14, 94); kn = (30 - st, 104); hk = (18 - st, 110); toe = (32 - st, 116)
    d.line(g([hip, kn]), fill=C["G"], width=8); d.line(g([kn, hk]), fill=C["G"], width=5); d.line(g([hk, toe]), fill=C["G"], width=4)
    for k in (0, 3, 6): d.line(g([(toe[0] + k - 2, toe[1] - 1), (toe[0] + k + 2, toe[1] + 1)]), fill=C["Y"])
    # the back: a hump of shoulder behind the head, ragged with fur
    back = [(-12, 42), (-2, 32), (12, 26), (28, 26), (42, 34), (50, 52), (46, 72), (30, 86), (8, 90), (-12, 88)]
    d.polygon(o(back), fill=C["Y"])
    d.ellipse(o([(-28, 40), (4, 90)]), fill=C["Y"]); d.arc(o([(-28, 40), (4, 90)]), 180, 285, fill=C["B"])      # the rump and a rag of tail:
    d.polygon(o([(-24, 58), (-46, 44 + st // 2), (-40, 62 + st // 2), (-26, 72)]), fill=C["Y"])                       # off the screen's edge in the chase,
    d.line(o([(-24, 58), (-46, 44 + st // 2)]), fill=C["B"])                                                          # seen whole on the track
    for i, (x, y) in enumerate([(-8, 38), (0, 31), (8, 27), (16, 25), (24, 25), (32, 28), (38, 32)]):
        d.polygon(o([(x - 3, y + 3), (x + (i % 2) * 2 - 2, y - 5 - (i % 3)), (x + 3, y + 3)]), fill=C["Y"])
        d.line(o([(x - 3, y + 2), (x + (i % 2) * 2 - 2, y - 5 - (i % 3))]), fill=C["B"])
    d.line(o([(-12, 42), (-2, 32), (12, 26), (28, 26), (42, 34)]), fill=C["B"])
    for y in range(34, 66):                                                                          # moonlight on the shoulder, dithered
        for x in range(-6, 34):
            k = 1 - ((x - 12) / 20) ** 2 - ((y - 44) / 18) ** 2
            if k > 0 and (x + y) % 2 == 0 and ((x * 5 + y * 3) % 8) / 8 < k: d.point(o([(x, y)])[0], C["G"])
    # chest and a waist drawn in
    d.polygon(o([(30, 60), (54, 62), (58, 76), (48, 92), (28, 94), (20, 78)]), fill=C["Y"])
    d.polygon(o([(26, 86), (50, 84), (48, 92), (28, 94)]), fill=C["I"])
    for i in range(4): d.line(o([(34 + i, 68 + i * 5), (52 - i, 66 + i * 5)]), fill=C["I"])       # ribs under the hide
    d.polygon(g([(4, 88), (30, 90), (34, 100), (16, 106), (0, 100)]), fill=C["I"])
    for k, (cx, cy) in enumerate(wounds):                                                           # where he has been hit
        rad = 5 + k % 2
        for y in range(cy - rad, cy + rad + 1):
            for x in range(cx - rad, cx + rad + 1):
                q = (x - cx) ** 2 + (y - cy) ** 2 + ((x * 5 + y * 11 + k * 3) % 8) + ((x * 3 + y * 5 + k) % 4) * rad
                if q <= rad * rad: d.point(o([(x, y)])[0], C["T"] if q < (rad - 3) ** 2 and (x + y) % 3 else C["N"] if (x + 2 * y + k) % 5 == 0 else C["R"])
    # the near leg: thigh, hock, a foot of claws
    hip = (16, 96); kn = (32 + st, 104); hk = (20 + st, 111); toe = (34 + st, 116)
    d.line(g([hip, kn]), fill=C["Y"], width=9); d.line(g([kn, hk]), fill=C["Y"], width=6); d.line(g([hk, toe]), fill=C["Y"], width=4)
    d.line(g([(hip[0], hip[1] - 4), (kn[0], kn[1] - 4)]), fill=C["B"])
    for k in (0, 3, 6): d.line(g([(toe[0] + k - 2, toe[1] - 1), (toe[0] + k + 2, toe[1] + 1)]), fill=C["T"])
    # the near arm: shoulder, elbow, a hand like a rake
    sh, el, ha = (30, 58), (30 + sw, 86), (48 + sw * 2, 100)
    d.line(o([sh, el]), fill=C["Y"], width=9); d.line(o([el, ha]), fill=C["Y"], width=7)
    d.line(o([(sh[0] - 4, sh[1]), (el[0] - 4, el[1])]), fill=C["B"])
    d.ellipse(o([(ha[0] - 4, ha[1] - 4), (ha[0] + 5, ha[1] + 4)]), fill=C["Y"])
    for k in (-5, -2, 1, 4):
        tip = (ha[0] + 12, ha[1] + k + 3); d.line(o([(ha[0] + 3, ha[1] + k), tip]), fill=C["T"]); d.point(o([tip])[0], C["W"])

rng = np.random.default_rng(11)
stars = [(int(rng.integers(0, LW)), int(rng.integers(12, 70)), rng.choice(["W", "B", "G", "Y"])) for _ in range(40)]
towers = [(i * 26 + int(rng.integers(0, 10)), int(rng.integers(22, 60)), int(rng.integers(12, 22)), int(rng.integers(0, 3))) for i in range(24)]
FONT = {"J": ["..#", "..#", "..#", "#.#", "###"], "A": ["###", "#.#", "###", "#.#", "#.#"], "X": ["#.#", "#.#", ".#.", "#.#", "#.#"],
        "0": ["###", "#.#", "#.#", "#.#", "###"], "1": [".#.", "##.", ".#.", ".#.", "###"], "2": ["###", "..#", "###", "#..", "###"],
        "3": ["###", "..#", "###", "..#", "###"], "4": ["#.#", "#.#", "###", "..#", "..#"], "5": ["###", "#..", "###", "..#", "###"],
        "6": ["###", "#..", "###", "#.#", "###"], "7": ["###", "..#", "..#", "..#", "..#"], "8": ["###", "#.#", "###", "#.#", "###"],
        "9": ["###", "#.#", "###", "..#", "###"]}
def text(f, s, x, y, c):
    for ch in s:
        for dy, r in enumerate(FONT.get(ch, ["...."] * 5)):
            for dx, p in enumerate(r):
                if p == "#": f[y + dy, x + dx] = C[c]
        x += 4

# ---- the floor is a belt-scroller's: it has depth. z = 0 is upstage (the kerb), z = 1 is downstage (the lip over the Sludgeway).
FAR, NEAR = 100, 136
def lane(z): return FAR + z * (NEAR - FAR)
def quad(xc, z0, z1, L):                              # a footprint on the floor, leaning the way the paving leans
    yb, yf = lane(z0), lane(z1); sb = (yf - yb) * 0.5
    return xc - L - sb / 2, yb, yf, sb
def pit(d, xc, ob, a):
    xl, yb, yf, sb = quad(xc, ob["z0"], ob["z1"], ob["L"]); w = 2 * ob["L"]
    d.polygon([(xl, yf), (xl + w, yf), (xl + w + sb, yb), (xl + sb, yb)], fill=C["K"])
    d.polygon([(xl + sb, yb), (xl + w + sb, yb), (xl + w + sb - 3, yb + 6), (xl + sb - 3, yb + 6)], fill=C["N"])     # the far wall of the hole
    d.line([(xl + sb - 3, yb + 6), (xl + w + sb - 3, yb + 6)], fill=C["S"])
    d.line([(xl, yf), (xl + sb, yb)], fill=C["Y"]); d.line([(xl + w, yf), (xl + w + sb, yb)], fill=C["Y"])
    for k in range(4):
        y = yb + 9 + k * 6
        if y < yf - 1: d.point((xl + (yf - y) * 0.5 + 3 + (k * 7 + a) % max(1, w - 6), y), C["S"])
def crate(d, xc, ob):
    xl, yb, yf, sb = quad(xc, ob["z0"], ob["z1"], ob["L"]); w = 2 * ob["L"]; H = 18 if ob.get("tall") else 9
    d.polygon([(xl + w, yf), (xl + w + sb, yb), (xl + w + sb, yb - H), (xl + w, yf - H)], fill=C["R"])
    d.polygon([(xl, yf - H), (xl + w, yf - H), (xl + w + sb, yb - H), (xl + sb, yb - H)], fill=C["T"])
    for y0 in range(int(yf - H), int(yf), 9):
        d.rectangle([xl, y0, xl + w, y0 + 9], fill=C["O"], outline=C["R"]); d.line([(xl + 1, y0 + 8), (xl + w - 1, y0 + 1)], fill=C["R"])
JAX_X, DA_X, JAX_Z, DA_Z = 146, 180, 0.3, 0.75
# What comes down the road, in turn. Each is met by the one it names: "jump" clears it, a number is how far they step
# across the floor (+ downstage, - upstage) to go round it.
COURSE = [dict(kind="crate", z0=0.18, z1=0.42, L=7, x=JAX_X, jax="jump"),
          dict(kind="pit", z0=0.0, z1=1.0, L=8, x=JAX_X, jax="jump", deadair="jump"),
          dict(kind="crate", z0=0.6, z1=0.92, L=7, tall=True, x=DA_X, deadair=-0.42),
          dict(kind="pit", z0=0.08, z1=0.56, L=9, x=JAX_X, jax=0.42),
          dict(kind="crate", z0=0.62, z1=0.88, L=7, x=DA_X, deadair="jump"),
          dict(kind="crate", z0=0.06, z1=0.5, L=7, tall=True, x=JAX_X, jax=0.45)]

def direct(reading):
    """A number's MARKS reading -> what HAPPENS in the cartoon, and when. The lighting/video side's reading of the notes:
         a new section     the scene changes (city -> works -> falls, by the kind of section)
         a chorus starts   the stairs: Jax and Dead Air run up and over, Snarlemange goes straight through them
         TITLE             odd ones: Snarlemange fires his eyes, and Jax jumps it. Even ones: Dead Air puts a rocket in his face.
       Every action is timed so the thing you would clap on - the beam landing, the rocket going off, the first step
       splintering - falls exactly ON the note."""
    scene_for = {"verse": "works", "chorus": "falls"}
    show = {"scenes": [(s["at"], scene_for.get(s["family"], "city")) for s in reading["sections"]],
            "stairs": [s["at"] for s in reading["sections"] if s["family"] == "chorus"], "laser": [], "rocket": []}
    for i, r in enumerate((reading.get("notes") or {}).get("TITLE", [])):
        show["laser" if i % 2 == 0 else "rocket"].append((r["at"], r.get("dur", 1.0)))
    # the course: something in the road every other bar, timed so a jump LANDS on the downbeat and a step round it
    # passes on the downbeat. Nothing while the stairs are about.
    secs = reading["sections"]; bar = (secs[-1]["at"] - secs[0]["at"]) / (secs[-1]["bar"] - secs[0]["bar"])
    show["obstacles"] = []; k = 0; at = secs[0]["at"] + 2 * bar
    while at < secs[-1]["at"]:
        if all(abs(at - st) > 6 for st in show["stairs"]) and all(abs(at - la) > 1.5 for la, _ in show["laser"]):
            ob = dict(COURSE[k % len(COURSE)]); k += 1
            ob["at"] = at - (0.3 if "jump" in (ob.get("jax"), ob.get("deadair")) else 0.0); show["obstacles"].append(ob)
        at += 2 * bar
    return show

STEP, RISE, NSTEP, FLAT = 8, 4, 8, 48
def stair_h(xr):
    if xr < 0: return 0
    if xr < STEP * NSTEP: return (xr // STEP + 1) * RISE
    if xr < STEP * NSTEP + FLAT: return NSTEP * RISE
    xr -= STEP * NSTEP + FLAT
    return max(0, NSTEP * RISE - (xr // STEP + 1) * RISE)

def low(t, show=None):
    a = int(t * 12); tt = a / 12                      # the cartoon moves on twelves
    scene = "city"
    if show:
        for at, name in show["scenes"]:
            if at <= t: scene = name
    glow = {"city": "G", "works": "R", "falls": "K"}[scene]
    im = Image.new("RGB", (LW, LH), C["N"]); d = ImageDraw.Draw(im)
    # sky: a dithered glow low on the horizon, the moon
    for y in range(58, 98):
        k = (y - 58) / 40
        for x in range(LW):
            if (x + y) % 2 == 0 and ((x * 3 + y * 5) % 7) / 7 < k * 0.9: d.point((x, y), C["I"] if k < 0.55 else C[glow] if (x + 2 * y) % 4 == 0 else C["I"])
    d.ellipse([146, 18, 172, 44], fill=C["T"]); d.ellipse([151, 16, 177, 42], fill=C["N"])       # a thin moon
    d.point([(160, 40), (163, 42), (157, 37)], C["W"])
    f = np.asarray(im).copy()
    for x, y, c in stars:
        if (x + y + a // 3) % 9: f[y, (x - int(tt * 2)) % LW] = C[c]
    im = Image.fromarray(f); d = ImageDraw.Draw(im)
    for x, h, w, kind in towers:                      # the far layer: city towers, the works' stacks, or the falls' pipes
        bx = int(x - tt * 10) % (24 * 26) - 30
        if bx > LW or bx + w < 0: continue
        if scene == "works":
            sw_ = 5 + kind * 2; d.rectangle([bx, 98 - h - 16, bx + sw_, 98], fill=C["I"]); d.line([bx, 98 - h - 16, bx, 98], fill=C["Y"])
            d.rectangle([bx - 1, 98 - h - 18, bx + sw_ + 1, 98 - h - 16], fill=C["R"] if (a // 3 + x) % 2 else C["O"])
            for k in range(4):                        # smoke, drifting back
                sx, sy = bx + sw_ // 2 - k * 5 - (a % 4), 98 - h - 22 - k * 6
                for dx in range(-3 - k, 4 + k):
                    for dy in range(-2, 3):
                        if (dx + dy + a // 2) % 2 == 0 and 12 < sy + dy < 98: d.point((sx + dx, sy + dy), C["Y"])
            continue
        if scene == "falls":
            d.rectangle([bx, 98 - h, bx + w, 98 - h + 7], fill=C["Y"]); d.line([bx, 98 - h, bx + w, 98 - h], fill=C["T"])
            d.rectangle([bx + w - 5, 98 - h + 7, bx + w, 98], fill=C["K"])
            for yy in range(98 - h + 7, 98):
                if (yy - a * 2) % 5 < 2: d.point((bx + w - 3 - (yy % 2), yy), C["S"])
            d.point((bx + w - 4, 98 - h + 7), C["W"])
            continue
        d.rectangle([bx, 98 - h, bx + w, 98], fill=C["I"]); d.line([bx, 98 - h, bx, 98], fill=C["Y"]); d.line([bx, 98 - h, bx + w, 98 - h], fill=C["Y"])
        if kind == 0: d.rectangle([bx + 3, 93 - h, bx + 8, 98 - h], fill=C["I"]); d.line([bx + 3, 93 - h, bx + 8, 93 - h], fill=C["Y"])
        if kind == 1: d.line([bx + w // 2, 88 - h, bx + w // 2, 98 - h], fill=C["Y"]); d.point((bx + w // 2, 88 - h), C["R"] if a % 12 < 6 else C["I"])
        for wy in range(102 - h, 94, 5):
            for wx in range(bx + 3, bx + w - 2, 4):
                if (wx * 13 + wy * 7 + x) % 5 == 0: d.rectangle([wx, wy, wx + 1, wy + 1], fill=C["O"] if (wx + wy) % 3 else C["B"])
    px = int(tt * 34)                                 # nearer and quicker: power poles and wires, or the works' girders
    for i in range(-1, 5):
        x = i * 70 - px % 70
        if scene == "falls": continue
        if scene == "works":
            d.line([x, 60, x, 98], fill=C["Y"]); d.line([x, 60, x + 70, 60], fill=C["Y"]); d.line([x, 60, x + 35, 98], fill=C["I"]); d.line([x + 35, 98, x + 70, 60], fill=C["I"])
            continue
        d.line([x, 52, x, 98], fill=C["Y"]); d.line([x - 7, 56, x + 7, 56], fill=C["Y"]); d.line([x - 5, 61, x + 5, 61], fill=C["Y"])
        for k in range(70):
            sag = int(7 * (1 - ((k - 35) / 35) ** 2))
            if 0 <= x + k < LW: d.point((x + k, 56 + sag), C["Y"]); d.point((x + k, 61 + sag), C["I"])
    f = np.asarray(im).copy()
    # the floor: a kerb, then paving with depth - seams leaning away upstage, lane dashes, wear
    gx = int(tt * 64)
    f[98:100] = C["Y"]; f[FAR:NEAR] = C["I"]
    for y in range(FAR, NEAR):
        sh = (NEAR - y) * 0.5
        for x in range(LW):
            wx = int(x + gx - sh)
            if wx % 24 == 0: f[y, x] = C["N"]
            elif (y - FAR) % 12 == 0 and y > FAR and (wx // 3) % 4 == 0: f[y, x] = C["Y"]
            elif (wx * 7 + y * 13) % 97 == 0: f[y, x] = C["Y"]
    f[NEAR:NEAR + 2] = C["T"]; f[NEAR + 2:NEAR + 4] = C["Y"]
    for x in range(LW):                               # the Sludgeway below the lip
        top = int(144 + 1.5 * np.sin((x + tt * 50) / 11.0) + 1 * np.sin((x - tt * 30) / 4.0))
        f[NEAR + 4:top, x] = C["N"]
        f[top:, x] = C["K"]; f[top:top + 1, x] = C["W"] if (x + a) % 13 == 0 else C["S"]
        if (x + int(tt * 26)) % 6 < 3: f[top + 3:top + 4, x] = C["S"]
    # ---- what happens: on a clock when nothing drives it, on the music when a show does
    charge, fire, k_fire, jump, rocket, boom, crash, landed, shed = 0, False, 0.0, 0, None, None, None, [], None
    zj, zd, jump_d, obs = JAX_Z, DA_Z, 0, []
    if show is None:
        ph = tt % 5.0; charge = 3 if 3.0 <= ph < 3.4 else 0; fire = 3.4 <= ph < 4.6; k_fire = (ph - 3.4) / 1.2
        if fire: jump = int(12 * np.sin(min(1.0, max(0.0, (k_fire - 0.45) / 0.5)) * np.pi))
    else:
        for at, dur in show["laser"]:                 # the eye swells for half a second, and the beam LANDS on the note
            if at - 0.5 <= t < at - 0.08: charge = 3
            if at - 0.08 <= t < at + dur: fire, k_fire = True, (t - at + 0.08) / (dur + 0.08)
            if at - 0.1 <= t < at + 0.55: jump = int(13 * np.sin((t - at + 0.1) / 0.65 * np.pi))
        for i, (at, dur) in enumerate(show["rocket"]):      # each leaves Dead Air 0.6 s early, flies its own way, and GOES OFF on the note
            if at - 0.6 <= t < at: rocket = ((t - (at - 0.6)) / 0.6, i)
            if at <= t < at + 0.45: boom = ((t - at) / 0.45, i)
            if at <= t: landed.append(i)
            if at <= t < at + 0.8: shed = (t - at, i)
        for at in show["stairs"]:
            if at - 3.2 <= t < at + 3.4: crash = at
        for ob in show.get("obstacles", []):
            xc = ob["x"] + 64 * (ob["at"] - t)
            if -40 < xc < LW + 40: obs.append((xc, ob))
            for who, X in (("jax", JAX_X), ("deadair", DA_X)):
                act = ob.get(who)
                if act is None: continue
                u = t - (ob["at"] - (X - ob["x"]) / 64)           # seconds since it passed under them
                if act == "jump":
                    if -0.3 <= u < 0.3:
                        j = int(15 * np.sin((u + 0.3) / 0.6 * np.pi))
                        if who == "jax": jump = max(jump, j)
                        else: jump_d = max(jump_d, j)
                else:
                    k = min(1.0, max(0.0, (1.1 - abs(u)) / 0.6)); k = k * k * (3 - 2 * k)
                    if who == "jax": zj += act * k
                    else: zd += act * k
    hx, hy = 30 + [0, 1, 2, 1][a % 4] - (3 if boom is not None else 0), 22 + [0, -1, -2, -1][a % 4]
    lope_ = [0, -1, -2, -1][a % 4]
    def where(i):                                     # a target, in screen pixels
        part, tx_, ty_ = TARGETS[i % len(TARGETS)]
        return (hx + tx_, hy + ty_) if part == "head" else (tx_ + hx - 30, ty_ + hy - 22 + lope_)
    head_w = [TARGETS[i % len(TARGETS)][1:] for i in landed if TARGETS[i % len(TARGETS)][0] == "head"]
    body_w = [TARGETS[i % len(TARGETS)][1:] for i in landed if TARGETS[i % len(TARGETS)][0] == "body"]
    smashing = crash is not None and t >= crash
    jaw = 13 if (fire or charge) else 0 if boom is not None else [2, 9, 13, 6][a % 4] if smashing else [1, 4, 8, 4][(a // 2) % 4]
    im = Image.fromarray(f); d = ImageDraw.Draw(im)
    front = None
    for xc, ob in obs:                                # pits first: holes in the floor
        if ob["kind"] == "pit": pit(d, xc, ob, a)
    if crash is not None:                             # the stairs, the whole depth of the floor: their first step meets his snout on the note
        front = 100 + 64 * (crash - t)
        for x in range(LW):
            h = stair_h(int(x - front))
            if h and (x >= 100 or not smashing):
                d.line([x, FAR - h, x, NEAR - 1 - h], fill=C["Y"]); d.line([x, NEAR - h, x, NEAR - 1], fill=C["I"]); d.point((x, NEAR - h), C["T"])
                if int(x - front) % STEP == 0: d.line([x, FAR - h, x, NEAR - 1], fill=C["N"])
    lift = lambda x: stair_h(int(x - front)) if front is not None and (x >= 100 or not smashing) else 0
    jl, dl = lane(zj) - lift(JAX_X), lane(zd) - lift(DA_X)          # where their feet would be on the floor
    jy, dy_ = jl - jump, dl - jump_d
    for x_, y_ in ((JAX_X, jl), (DA_X, dl)): d.ellipse([x_ - 5, y_ - 1, x_ + 6, y_ + 1], fill=C["N"])     # shadows stay down when they jump
    d.ellipse([10, 114, 98, 120], fill=C["N"])
    wolf_body(d, a, hx, hy, body_w)
    if smashing:                                      # what is left of them
        for k in range(40):
            tb = crash + k * 0.07; age = t - tb
            if 0 <= age < 0.9 and front + STEP * NSTEP * 2 + FLAT > 96:
                vx, vy = -10 + (k * 37) % 90, -70 - (k * 53) % 60
                x_, y_ = 100 + vx * age, GROUND - 6 - (k * 7) % 26 + vy * age + 170 * age * age
                d.rectangle([x_, y_, x_ + 1 + k % 3, y_ + 1 + (k // 2) % 2], fill=C["TYI"[k % 3]])
    f = np.asarray(im).copy()
    blit(f, snarl_head(jaw, a, charge, head_w), hx, hy)
    if shed:                                          # the hide that just came off, falling
        age, i = shed; cx, cy = where(i)
        for k in range(7):
            x_ = cx + (k * 5) % 9 - 4 + (10 + k * 6) * age; y_ = cy + (k * 3) % 7 - 3 - 30 * age + 150 * age * age
            if 0 <= y_ < LH - 3 and 0 <= x_ < LW - 3: f[int(y_):int(y_) + 2 + k % 2, int(x_):int(x_) + 2 + (k // 2) % 2] = C["YIG"[k % 3]]
    ex, ey = hx + EYE[0], hy + EYE[1]
    im = Image.fromarray(f); d = ImageDraw.Draw(im)
    if fire:                                          # two beams from the eye to the road, walking toward Jax
        tx, ty = int(112 + 30 * k_fire), int(jl) - 1
        for off in (0, 3):
            d.line([(ex + 2, ey + off - 1), (tx + off * 2, ty)], fill=C["P"], width=3)
            d.line([(ex + 2, ey + off - 1), (tx + off * 2, ty)], fill=C["W"] if a % 2 else C["P"], width=1)
        for i in range(14):
            d.point((tx + ((i * 37 + a * 11) % 19) - 8, ty - ((i * 23 + a * 7) % 11)), C["O"] if i % 3 else C["W"])
        d.ellipse([tx - 3, ty - 2, tx + 7, ty + 1], fill=C["W"])
    if rocket is not None:                            # off Dead Air's shoulder; no two fly alike
        k, i = rocket; x0, y0 = 176, dy_ - 24; x1, y1 = where(i)
        arc = [26, -4, 40, 10, 54, 2, 32, 18][i % 8]; wob = [0, 5, 0, 3, 0, 7, 2, 0][i % 8]      # high lob, flat, corkscrew...
        rx = x0 + (x1 - x0) * k; ry = y0 + (y1 - y0) * k - arc * math.sin(k * math.pi) + wob * math.sin(k * 19)
        d.rectangle([rx, ry, rx + 6, ry + 2], fill=C["W"]); d.rectangle([rx - 2, ry, rx, ry + 2], fill=C["R"])
        d.line([rx + 7, ry + 1, rx + 10 + (a % 2) * 3, ry + 1], fill=C["O"])
        for j in range(1, 7):
            kk = max(0.0, k - j * 0.035); px_ = x0 + (x1 - x0) * kk; py_ = y0 + (y1 - y0) * kk - arc * math.sin(kk * math.pi) + wob * math.sin(kk * 19)
            if (j + a) % 2: d.point((px_ + 8, py_ + 1), C["Y"])
    if boom is not None:                              # three frames of blast where it landed, never the whole screen
        k, i = boom; cx, cy = where(i); r = int(5 + k * 14)
        for rr, c in ((r, "O"), (max(1, r - 4), "W" if k < 0.4 else "O"), (max(1, r - 9), "P")):
            if k < 0.75 or rr == r: d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=C[c] if k > 0.5 else None, fill=None if k > 0.5 else C[c])
        for j in range(10): d.point((cx + int(math.cos(j * 0.63) * (r + 4)), cy + int(math.sin(j * 0.63) * (r + 4))), C["W"])
    f = np.asarray(im).copy()
    def paint(f, xc, ob):
        im = Image.fromarray(f); crate(ImageDraw.Draw(im), xc, ob); f[:] = np.asarray(im)
    things = [(dl, lambda f: runner(f, DA_X, int(dy_), tt * 2.6 + 0.3, "deadair", a)), (jl, lambda f: runner(f, JAX_X, int(jy), tt * 2.6, "jax", a))]
    for xc, ob in obs:
        if ob["kind"] != "crate": continue
        if xc >= 96: things.append((lane(ob["z1"]), lambda f, xc=xc, ob=ob: paint(f, xc, ob)))
        else:                                         # he does not go round anything
            age = (96 - xc) / 64
            for k in range(14 if age < 0.6 else 0):
                x_ = 96 + (-20 + (k * 37) % 70) * age; y_ = lane(ob["z1"]) - 4 - (k * 5) % 14 + (-60 - (k * 29) % 50) * age + 170 * age * age
                if 0 <= y_ < LH - 3 and 0 <= x_ < LW - 3: f[int(y_):int(y_) + 2 + k % 2, int(x_):int(x_) + 2 + (k // 2) % 2] = C["ORT"[k % 3]]
    for _, fn in sorted(things, key=lambda i: i[0]): fn(f)          # upstage first
    # the status bar a cartridge would have
    f[0:11] = C["N"]; f[11] = C["Y"]
    text(f, "JAX", 6, 3, "P")
    for i in range(3): f[3:8, 22 + i * 6:26 + i * 6] = C["P"]; f[4:7, 23 + i * 6:25 + i * 6] = C["W"]
    f[3:8, 70:132] = C["Y"]; f[4:7, 71:71 + int(60 * (0.35 + 0.3 * np.sin(tt * 0.9) ** 2))] = C["S"]
    text(f, f"{int(tt * 137) % 100000:05d}", 170, 3, "W")
    return f

def tape(big, n):
    """The worn tape the whole picture sits on: line jitter, colour smear, fine scan lines, noise, head-switching hash along the
    bottom. Steady - nothing in here happens on a clock. Everything that HAPPENS is glitch.py, fired by the music."""
    H, W = big.shape[:2]; r = np.random.default_rng(n)
    out = big.astype(np.float32)
    shift = r.normal(0, 0.9, H).astype(int)
    shift[H - 34:] += r.integers(-46, 46, 34)
    idx = (np.arange(W)[None, :] - shift[:, None]) % W
    out = np.take_along_axis(out, idx[:, :, None].repeat(3, 2), 1)
    out[:, :, 0] = np.roll(out[:, :, 0], 6, 1); out[:, :, 2] = np.roll(out[:, :, 2], -6, 1)
    out[3::8] *= 0.7; out[4::8] *= 0.7
    out += r.normal(0, 7, (H, W, 1))
    return np.clip(out, 0, 255).astype(np.uint8)
vhs = tape

if __name__ == "__main__":
    out, dur = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 12.0
    if out.endswith(".png"):
        Image.fromarray(low(dur).repeat(S, 0).repeat(S, 1)).save(out); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{LW*S}x{LH*S}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(int(dur * FPS)):
        p.stdin.write(vhs(low(n / FPS).repeat(S, 0).repeat(S, 1), n).tobytes())
    p.stdin.close(); p.wait(); print("wrote", out)
