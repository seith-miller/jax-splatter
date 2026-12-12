"""The standard pre-production overlay for show video. Every working copy of a number carries it.

A Night band along the bottom of the frame that says, at a glance and in any still pulled from the file, that this is
NOT the show file: a Splatter Pink PREPRODUCTION tag, the number, its version and date, what the audio is, and a
running clock in time and in bars. Colours and type are the signed system (JAX-A001, JAX-A003).

    from preprod import slate
    slate(img, t, title="RICKY'S HAND", version="v2", date="2026-11-28", note="SCRATCH AUDIO", bpm=90)

`img` is a float RGB array (0..1), H x W x 3, changed in place. The band takes the bottom BAND of the frame; keep
working labels above `band_top(H)`. The show file is rendered without it.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools", "BebasNeue-Regular.ttf")
NIGHT, PINK, ONE_SHEET = (5, 6, 10), (234, 62, 134), (242, 239, 233)
BAND = 0.075                                          # of the frame height
_static = {}


def band_top(H):
    return H - int(H * BAND)


def slate(img, t, title, version, date, note, bpm, beats_per_bar=4):
    H, W = img.shape[:2]; h = int(H * BAND); size = int(h * 0.62); pad = int(h * 0.22)
    f = ImageFont.truetype(FONT, size)
    key = (W, H, title, version, date, note)
    if key not in _static:                            # everything but the clock is drawn once
        im = Image.new("RGB", (W, h), NIGHT); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W, 2], fill=PINK)
        tag = "PREPRODUCTION"; tw = int(d.textlength(tag, font=f))
        d.rectangle([pad, pad, pad + tw + 2 * pad, h - pad], fill=PINK)
        d.text((2 * pad, pad + (h - 2 * pad - size) / 2 - size * 0.06), tag, font=f, fill=NIGHT)
        d.text((4 * pad + tw, pad + (h - 2 * pad - size) / 2 - size * 0.06),
               "  ·  ".join(x for x in (title, f"{version} {date}", note) if x), font=f, fill=ONE_SHEET)
        _static[key] = np.asarray(im).astype(np.float32) / 255
    band = _static[key].copy()
    beat = t * bpm / 60.0
    clock = f"{int(t // 60)}:{t % 60:05.2f}   BAR {int(beat // beats_per_bar) + 1}.{int(beat % beats_per_bar) + 1}"
    cw = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength("0:00.00   BAR 00.0", font=f)) + 2 * pad
    c = Image.new("RGB", (cw, h - 3), NIGHT)
    ImageDraw.Draw(c).text((pad, pad + (h - 2 * pad - size) / 2 - size * 0.06 - 3), clock, font=f, fill=ONE_SHEET)
    band[3:, W - cw:] = np.asarray(c).astype(np.float32) / 255
    img[H - h:] = band


def rig_panel(img, state, key):
    """The lights, top right: a little plan of the XXXmas rig as the audience sees it. `state` maps upSR, upSL, back
    (the T-bar pair) and fog (the fog machine's built-in light) to an RGB tuple 0..255 when lit, or None when out;
    `fogging: True` while the machine is actually making fog. `key` names the state, for the cache."""
    H, W = img.shape[:2]; pw, ph = int(W * 0.21), int(H * 0.20); m = int(H * 0.05)
    k = ("rig", W, H, key)
    if k not in _static:
        im = Image.new("RGB", (pw, ph), NIGHT); d = ImageDraw.Draw(im)
        f = ImageFont.truetype(FONT, int(ph * 0.17)); small = ImageFont.truetype(FONT, int(ph * 0.13))
        d.rectangle([0, 0, pw - 1, ph - 1], outline=ONE_SHEET, width=2)
        d.text((10, 4), "LIGHTS", font=f, fill=ONE_SHEET)
        r = int(ph * 0.11)
        # audience view: stage right is on the left. The fog machine sits in the stage right box and is TWO things:
        # its own built-in light (a dot, like the others) and the fog itself (the FOG ON flag, only while it runs).
        spots = {"back": [(pw * 0.36, ph * 0.40), (pw * 0.64, ph * 0.40)], "upSR": [(pw * 0.12, ph * 0.74)],
                 "fog": [(pw * 0.36, ph * 0.74)], "upSL": [(pw * 0.88, ph * 0.74)]}
        for role, pts in spots.items():
            for x, y in pts:
                c = state.get(role)
                d.ellipse([x - r, y - r, x + r, y + r], fill=c if c else NIGHT, outline=ONE_SHEET if c else (69, 76, 92), width=2)
        d.text((pw * 0.5, ph * 0.13), "T-BAR", font=small, fill=ONE_SHEET, anchor="ma")
        d.text((pw * 0.12, ph * 0.87), "UP SR", font=small, fill=ONE_SHEET, anchor="ma")
        d.text((pw * 0.36, ph * 0.87), "FOG LT", font=small, fill=ONE_SHEET, anchor="ma")
        d.text((pw * 0.88, ph * 0.87), "UP SL", font=small, fill=ONE_SHEET, anchor="ma")
        if state.get("fogging"):                       # the machine is making fog right now
            x0, x1 = pw * 0.47, pw * 0.76
            d.rectangle([x0, ph * 0.63, x1, ph * 0.86], fill=ONE_SHEET)
            d.text(((x0 + x1) / 2, ph * 0.64), "FOG ON", font=f, fill=NIGHT, anchor="ma")
        _static[k] = np.asarray(im).astype(np.float32) / 255
    img[m:m + ph, W - m - pw:W - m] = _static[k]
    # The merch table's two lights, in a box of their own: they are in the room, not on the stage. They follow the
    # stage (looks.yaml roles): the wash ON the table is with the stage-left up light, the par UNDER it with stage right.
    k2 = ("merch", W, H, state.get("upSL"), state.get("upSR")); mh = int(ph * 0.62); gap = int(H * 0.012)
    if k2 not in _static:
        im = Image.new("RGB", (pw, mh), NIGHT); d = ImageDraw.Draw(im)
        f = ImageFont.truetype(FONT, int(ph * 0.17)); small = ImageFont.truetype(FONT, int(ph * 0.13)); r = int(ph * 0.11)
        d.rectangle([0, 0, pw - 1, mh - 1], outline=ONE_SHEET, width=2); d.text((10, 4), "MERCH TABLE", font=f, fill=ONE_SHEET)
        for x, role, name in ((pw * 0.30, "upSL", "ON TABLE"), (pw * 0.70, "upSR", "UNDER")):
            c = state.get(role); y = mh * 0.50
            d.ellipse([x - r, y - r, x + r, y + r], fill=c if c else NIGHT, outline=ONE_SHEET if c else (69, 76, 92), width=2)
            d.text((x, mh * 0.74), name, font=small, fill=ONE_SHEET, anchor="ma")
        _static[k2] = np.asarray(im).astype(np.float32) / 255
    img[m + ph + gap:m + ph + gap + mh, W - m - pw:W - m] = _static[k2]
