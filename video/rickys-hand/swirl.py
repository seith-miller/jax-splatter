"""Ricky's Hand, video layer 1: the swirl.

Two spirals turning against each other, one a little off-centre, so they beat
into a moire. Each section is one swatch colour on Night; the colour changes on
the bar line. Everything is read from the markers file - sections, colours,
tempo - so moving a marker and re-running moves the picture.

    uv run --with numpy --with pyyaml --with pillow python swirl.py [--audio mix.wav] [--labels] [--seconds 20] [--out out/x.mp4]

Picture: 1440 x 1080 (4:3, the projector - lights/xxxmas/README.md), 30 fps.
Colours: JAX-A001 only. A lit band is the section's swatch colour exactly, a dark band is Night exactly;
the only in-between values are band edges, the pupil, and the fades between sections.
"""
import argparse, json, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SHOW = os.path.join(HERE, "..", "..", "lights", "xxxmas", "show")
W, H, FPS = 1440, 1080, 30
NIGHT = np.array([5, 6, 10], np.float32) / 255
# how each KIND of section moves: arms, how tightly they wind, turns per bar, how far the second spiral strays
KIND = {
    "intro":  dict(arms=10, wind=9.0,  turn=0.125, stray=0.10),
    "riff":   dict(arms=16, wind=12.0, turn=0.25,  stray=0.14),
    "verse":  dict(arms=14, wind=14.0, turn=0.125, stray=0.12),
    "chorus": dict(arms=24, wind=10.0, turn=0.5,   stray=0.20),
    "chant":  dict(arms=8,  wind=22.0, turn=0.25,  stray=0.16),
    "outro":  dict(arms=20, wind=16.0, turn=0.25,  stray=0.24),
}
sys.path.insert(0, os.path.join(HERE, ".."))
import preprod  # noqa: E402  (the standard pre-production overlay, ../preprod.py)
FONT = preprod.FONT
VERSION, DATE, NOTE = "v2", "2026-11-28", ""          # stamped on the pre-production band; --note says what the audio is
HOOK_LEN = 1.08                                       # seconds a "Ricky's hand" lasts (1.6 beats, measured)
LABELS = False                                        # --labels: burn the cue names in (a working copy, not the show file)
LAB = {}
FADE_DOWN, FADE_UP = 2.0, 1.0                         # beats: down at the tail of a section, up at the head of the next
M = {}


def load():
    if M:
        return M
    m = yaml.safe_load(open(os.path.join(SHOW, "markers", "rickys_hand.yaml")))
    pal = json.load(open(os.path.join(SHOW, "palettes", "jax.json")))["colors"]
    hexof = lambda c: c if isinstance(c, str) else c["hex"]
    rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
    M.update(bpm=float(m["bpm"]), dur=float(m["duration"]), bar=240.0 / float(m["bpm"]),
             sections=[dict(s, rgb=rgb(hexof(pal[s["color"]]))) for s in m["sections"]])
    M["hooks"] = [float(h["at"]) for h in m.get("hooks") or []]
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    M["x"], M["y"] = (x - W / 2) / (H / 2), (y - H / 2) / (H / 2)      # centre origin, half-height = 1
    return M


def label(text, size, key):
    """A line of working text as (alpha, rgb) arrays: One-Sheet letters with a Night edge, Bebas Neue (JAX-A003)."""
    if key not in LAB:
        from PIL import Image, ImageDraw, ImageFont
        f = ImageFont.truetype(FONT, size); st = max(3, size // 14)
        w = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f)) + 4 * st; h = int(size * 1.2) + 4 * st
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((2 * st, 2 * st), text, font=f, fill=(242, 239, 233, 255), stroke_width=st, stroke_fill=(5, 6, 10, 255))
        a = np.asarray(im).astype(np.float32) / 255
        LAB[key] = (a[..., 3:4], a[..., :3])
    return LAB[key]


def stamp(img, lab, x, y):
    al, rgb = lab; h, w = al.shape[:2]
    x = int(min(max(x, 0), W - w)); y = int(min(max(y, 0), H - h))
    img[y:y + h, x:x + w] = img[y:y + h, x:x + w] * (1 - al) + rgb * al


def labels(img, t, cur, started):
    """Working text, burned in on request (--labels): the section's cue name and bar, and every hook as it lands."""
    m = M; mx, my = int(W * 0.05), int(H * 0.05)                       # the 5 % safe margin
    if started:
        stamp(img, label(cur["name"], 150, ("n", cur["name"])), mx, my)
        mm, ss = divmod(int(round(cur["at"])), 60)
        stamp(img, label(f"BAR {cur['bar']}  ·  {mm}:{ss:02d}", 48, ("b", cur["name"])), mx + 6, my + 170)
    if any(0 <= t - h < HOOK_LEN for h in m["hooks"]):
        lab = label("RICKY'S HAND", 130, "hook")
        stamp(img, lab, (W - lab[0].shape[1]) / 2, preprod.band_top(H) - lab[0].shape[0] - 10)
    preprod.slate(img, t, "RICKY'S HAND", VERSION, DATE, NOTE, m["bpm"])


def spiral(cx, cy, arms, wind, phase):
    """One spiral as soft-edged bands, 0..1. Edges are softened by the local band width so nothing aliases."""
    m = M; dx, dy = m["x"] - cx, m["y"] - cy
    r = np.sqrt(dx * dx + dy * dy) + 1e-4
    a = np.cos(arms * np.arctan2(dy, dx) + wind * np.log(r) - phase)
    soft = np.clip(np.hypot(arms, wind) / (r * H / 2) * 1.2, 0.02, 1.0)   # band frequency in radians per pixel
    return np.clip(a / soft * 0.5 + 0.5, 0, 1), r


def frame(t):
    m = load(); bar = m["bar"]; beat = bar / 4
    secs = m["sections"]
    cur, end = None, m["dur"]
    for i, s in enumerate(secs):
        if t >= s["at"]:
            cur, end = s, (secs[i + 1]["at"] if i + 1 < len(secs) else m["dur"])
    if cur is None:                                   # before the first section: Night
        cur, level = secs[0], 0.0
    else:
        # Jax, 2026-11-28: nothing pulses with the music. A section fades DOWN to Night at its tail
        # (FADE_DOWN beats) and the next one comes UP in its own colour (FADE_UP beats).
        up = min(1.0, (t - cur["at"]) / (FADE_UP * beat))
        down = min(1.0, max(0.0, (end - t) / (FADE_DOWN * beat)))
        level = min(up, down)
    k = KIND[cur["kind"]]
    turns = t / bar * k["turn"]                       # the spirals turn in time with the bars
    # the second spiral strays on a slow circle, once every eight bars: the moire crawls
    ang = 2 * np.pi * t / (8 * bar)
    a, r = spiral(0.0, 0.0, k["arms"], k["wind"], 2 * np.pi * turns * k["arms"] / 4)
    b, _ = spiral(k["stray"] * np.cos(ang), k["stray"] * np.sin(ang), k["arms"] + 1, -k["wind"] * 0.92, -2 * np.pi * turns * k["arms"] / 6)
    v = a * b + (1 - a) * (1 - b)                     # where the two agree: the moire
    v *= np.clip((r - 0.05) / 0.12, 0, 1)             # a Night pupil in the middle, where the bands get too fine
    v = (v * level)[..., None]
    img = NIGHT + (cur["rgb"] - NIGHT) * v
    if LABELS:
        labels(img, t, cur, t >= secs[0]["at"])
    return np.clip(img * 255, 0, 255).astype(np.uint8)


def segment(job):
    global LABELS, NOTE
    i0, i1, path, LABELS, NOTE = job
    load()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio"); ap.add_argument("--out", default=os.path.join(HERE, "out", "rickys-hand-swirl.mp4"))
    ap.add_argument("--start", type=float, default=0.0); ap.add_argument("--seconds", type=float, default=0.0)
    ap.add_argument("--labels", action="store_true", help="the pre-production copy: cue names, bars, hooks and the PREPRODUCTION band")
    ap.add_argument("--note", default="", help="what the audio is, for the band (e.g. 'SCRATCH AUDIO')")
    ap.add_argument("--stills", action="store_true", help="one PNG per section, a bar in, instead of video")
    a = ap.parse_args()
    a.out = os.path.abspath(a.out)                    # ffmpeg's concat list resolves paths against the list file, so keep them absolute
    m = load(); os.makedirs(os.path.dirname(a.out), exist_ok=True)
    LABELS, NOTE = a.labels, a.note
    if a.stills:
        from PIL import Image
        for s in m["sections"]:
            Image.fromarray(frame(s["at"] + m["bar"] * 1.3)).save(os.path.join(os.path.dirname(a.out), f"still-{s['name']}.png"))
        sys.exit(0)
    f0 = int(a.start * FPS); f1 = int((a.start + a.seconds if a.seconds else m["dur"]) * FPS)
    n = max(1, os.cpu_count() - 2); step = -(-(f1 - f0) // n)
    tmp = os.path.join(os.path.dirname(a.out), ".parts"); os.makedirs(tmp, exist_ok=True)
    jobs = [(f0 + k * step, min(f1, f0 + (k + 1) * step), os.path.join(tmp, f"{k:03d}.mp4"), a.labels, a.note) for k in range(n) if f0 + k * step < f1]
    with Pool(len(jobs)) as p:
        parts = p.map(segment, jobs)
    lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{x}'\n" for x in parts))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst]
    if a.audio:
        cmd += ["-ss", str(a.start), "-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k", "-shortest"]
    subprocess.run(cmd + ["-c:v", "copy", "-movflags", "+faststart", a.out], check=True)
    for x in parts + [lst]:
        os.remove(x)
    os.rmdir(tmp)
    print("wrote", a.out, f"({(f1 - f0) / FPS:.1f} s)")
