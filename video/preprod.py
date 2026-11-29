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
