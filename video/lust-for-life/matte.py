"""Lust for Life, the screen video: black-and-white film as a matte over bit-crushed, colour-swirling psychedelia.

Jax's direction (2026-11-25): "psychedelic meets high-contrast glitch effects" - "black and white footage used as a
mask (matte) over color-swirling, bit-crushed psychedelia".

Three things make the picture:
  the FILL   a swirl of solid colour bands, drawn in big square cells (the bit crush). It turns in time with the bars.
  the MATTE  old film, pushed to pure black and white. Where the film is white the fill shows; where it is black, Night.
  the GLITCH on chosen beats the matte tears into strips that jump sideways, and its edge drops to the cell grid.

Everything is read from the markers file (sections, bars, tempo, where bar 9 lands in the bounce), so moving a marker
and re-running moves the picture. Which film plays in which section is the SHOTS table below.

    uv run --with numpy --with pyyaml --with pillow python matte.py [--audio mix.wav] [--labels] [--start 60 --seconds 20] [--out out/x.mp4]
    ... matte.py --stills          one PNG per section instead of video

Picture: 1440 x 1080 (4:3, the projector - lights/xxxmas/README.md), 30 fps.
Colours: JAX-A001 only. Every cell of the fill is one swatch colour exactly; the only in-between values are the matte's
edge and the fades at the very top and tail.
Film: public-domain Edison films of the 1890s, kept outside the repo - see SOURCES.md.
"""
import argparse, hashlib, json, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SHOW = os.path.join(HERE, "..", "..", "lights", "xxxmas", "show")
MEDIA = os.path.expanduser("~/Movies/jax-splatter/lust-for-life")
W, H, FPS = 1440, 1080, 30
CW, CH, CFPS = 480, 360, 24                           # the film is kept small and grey in a cache; the matte is cut from that
CROP43 = "crop='min(iw,ih*4/3)':'min(ih,iw*3/4)'"     # the centre 4:3 of a wider film (and no pillarbox bars)
NIGHT = np.array([5, 6, 10], np.float32) / 255
sys.path.insert(0, os.path.join(HERE, ".."))
import preprod  # noqa: E402  (the standard pre-production overlay, ../preprod.py)
VERSION, DATE = "v2", "2026-12-01"                    # stamped on the pre-production band

# The film. `span` is the part of the file that is cached (seconds); `thr` is the grey level that counts as white
# (0..1, a shot can override it); `edge` darkens the left and right sides before the cut, for a print with a glow
# there (Sandow's has one around 0:31); `smooth` averages that many frames either side, because the Sandow print's
# exposure flickers and, cut to black and white, that flicker became flashing on the screen (it failed the flash
# check at two places in v1 without it).
SRC = {
    "sandow":    dict(file="source/sandow/sandow-1894.mp4", span=(5.5, 44.2), thr=0.55, edge=0.35, smooth=2),
    "annabelle": dict(file="source/annabelle/annabelle-dances-1894-1897.mp4", span=(30.0, 172.0), thr=0.45, edge=0.0),
}

# How each KIND of section looks.
#   cell    the size of the fill's squares, in pixels (must divide 1440 and 1080: 15 20 30 36 40 45 60 72 90 120)
#   pal     the swatch letters the bands cycle through, in order. N (Night) in the list leaves gaps in the swirl
#   arms    how many spiral arms; wind: how tightly they wind; turn: turns per bar; reps: how many times the palette
#           repeats across one arm; warp: how much the bands wobble
#   glitch  tear the matte on the last half beat of every Nth bar (0 = never). Section changes always tear.
#   invert  the film cuts Night OUT of a full field of colour, instead of colour out of Night
KIND = {
    "intro":  dict(cell=60, pal="A",      arms=2, wind=3.0, turn=0.0,   reps=1, warp=0.0,  glitch=0),
    "riff":   dict(cell=45, pal="CBN",    arms=3, wind=4.0, turn=0.25,  reps=1, warp=0.25, glitch=2),
    "verse":  dict(cell=30, pal="FGNA",   arms=2, wind=5.0, turn=0.125, reps=1, warp=0.35, glitch=4),
    "pre":    dict(cell=20, pal="CABN",   arms=4, wind=6.0, turn=0.25,  reps=1, warp=0.30, glitch=2),
    "chorus": dict(cell=15, pal="ADFCN",  arms=3, wind=7.0, turn=0.25,  reps=2, warp=0.45, glitch=1),
    "bd":     dict(cell=60, pal="EDN",    arms=2, wind=2.5, turn=0.125, reps=1, warp=0.20, glitch=0),
    "ht":     dict(cell=60, pal="AGF",    arms=3, wind=3.5, turn=0.125, reps=1, warp=0.30, glitch=4, invert=True),
}

# Which film plays in each section: source, where in the file it starts (seconds), speed, mirrored or not.
# `thr` overrides the source's white level for a dim reel; `floor` cuts everything below that fraction of the frame
# height, for the reels where the stage floor is as bright as the dancer.
# INT is different: eight still poses, one per bar, each lit by the orchestra hit and fading over its bar.
# The Annabelle file is a compilation; the reels used are 0:40-0:58 and 1:11-1:23 (butterfly dance, dim),
# 1:23-1:44 (serpentine, patterned floor) and 2:34.3-2:51.4 (serpentine on black, the cleanest; 17 s, so the
# long sections that use it run slow to stay inside it). The tinted reels and
# the ones on a white stage do not cut cleanly and are not used.
SHOTS = {
    "INT":   dict(src="sandow", stills=[6.6, 9.4, 12.6, 15.6, 21.0, 26.5, 35.0, 39.0]),
    "RIFF":  dict(src="sandow", at=18.6, speed=1.0),
    "V1":    dict(src="sandow", at=5.6, speed=1.0),                   # the whole reel is one verse long, near enough
    "PRE1":  dict(src="annabelle", at=40.2, speed=1.0, thr=0.30, floor=0.86),
    "CH1":   dict(src="annabelle", at=154.4, speed=1.0),
    "BD":    dict(src="sandow", at=20.0, speed=0.5, mirror=True),
    "RIFF2": dict(src="sandow", at=30.0, speed=1.0, mirror=True),
    "V2":    dict(src="sandow", at=5.6, speed=1.0, mirror=True),
    "PRE2":  dict(src="annabelle", at=71.5, speed=1.0, thr=0.35, floor=0.84),
    "CH2":   dict(src="annabelle", at=83.2, speed=1.0, thr=0.50, floor=0.80),
    "BD2":   dict(src="annabelle", at=158.0, speed=0.42),
    "CH3":   dict(src="annabelle", at=154.4, speed=0.85, mirror=True),
    "PRE4":  dict(src="annabelle", at=47.5, speed=1.0, thr=0.30, floor=0.86, mirror=True),
    "CH4":   dict(src="annabelle", at=83.2, speed=1.0, thr=0.50, floor=0.80, mirror=True),
    "HT":    dict(src="annabelle", at=154.4, speed=0.42),
}
# picks.yaml, written by the shot picker (video/shot-picker), overrides SHOTS section by section: each pick is one
# span of film (a shot from the shot library, or any start/end), played from its start; one shorter than its section
# plays forward and back to fill it. A pick may also set floor, edge and smooth, as SRC and SHOTS do.
# PICK_SMOOTH: frames averaged either side by default, as for Sandow, because old prints flicker (see SRC).
PICK_SMOOTH = 1
HIT_HOLD, TAIL = 0.75, 2.0                            # INT: beats a pose holds at full; the number's last bars fade (bars)
TEAR = 0.5                                            # beats a tear lasts
LABELS, NOTE = False, ""
M, LAB, FILM = {}, {}, {}


def load():
    if M:
        return M
    m = yaml.safe_load(open(os.path.join(SHOW, "markers", "lust_for_life.yaml")))
    pal = json.load(open(os.path.join(SHOW, "palettes", "jax.json")))["colors"]
    hexof = lambda c: c if isinstance(c, str) else c["hex"]
    M["rgb"] = {k: np.array([int(hexof(v)[i:i + 2], 16) for i in (1, 3, 5)], np.uint8) for k, v in pal.items()}
    bar = 240.0 / float(m["bpm"]); at = lambda b: float(m["first_bar_at"]) + (b - int(m["first_bar"])) * bar
    M.update(bpm=float(m["bpm"]), bar=bar, dur=float(m["duration"]), end=at(m["end"]["bar"]), bar0=at(1),
             sections=[dict(s, at=at(s["bar"])) for s in m["sections"]])
    picks = os.path.join(HERE, "picks.yaml")
    if os.path.exists(picks):
        for name, p in ((yaml.safe_load(open(picks)) or {}).get("picks") or {}).items():
            f = os.path.expanduser(p["file"]); key = "pick-" + hashlib.md5(f"{f}|{p['start']}|{p['end']}".encode()).hexdigest()[:10]
            SRC[key] = dict(file=f, span=(float(p["start"]), float(p["end"])), thr=float(p["thr"]), edge=float(p.get("edge", 0.0)),
                            smooth=int(p.get("smooth", PICK_SMOOTH)))
            SHOTS[name] = dict(src=key, at=float(p["start"]), speed=float(p.get("speed", 1.0)), mirror=bool(p.get("mirror")), loop=True)
            if "floor" in p:
                SHOTS[name]["floor"] = float(p["floor"])
    return M


def film(name):
    """A source as a memory-mapped stack of small grey frames. Built once, into out/.cache."""
    if name not in FILM:
        s = SRC[name]; t0, t1 = s["span"]; n = max(1, int((t1 - t0) * CFPS))
        path = os.path.join(HERE, "out", ".cache", f"{name}-{t0}-{t1}-{CW}x{CH}-{CFPS}.gray")
        if not os.path.exists(path) or os.path.getsize(path) < n * CW * CH:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", os.path.join(MEDIA, s["file"]),
                            "-vf", f"fps={CFPS},{CROP43},scale={CW}:{CH},format=gray", "-frames:v", str(n), "-f", "rawvideo", path + ".part"], check=True)
            os.replace(path + ".part", path)
        y, x = np.mgrid[0:CH, 0:CW].astype(np.float32)
        side = np.clip((np.abs(x - CW / 2) / (CW / 2) - 0.6) / 0.3, 0, 1)
        FILM[name] = (np.memmap(path, np.uint8, "r").reshape(-1, CH, CW), 1 - s["edge"] * side)
    return FILM[name]


def matte(shot, t_in):
    """The film at `t_in` seconds into the shot, cut to black and white at full size: 0 Night, 1 fill."""
    from PIL import Image
    s = SRC[shot["src"]]; frames, edge = film(shot["src"])
    u = t_in * shot.get("speed", 1.0)
    if shot.get("loop"):                              # a picked shot: forward, then back, then forward... to fill the section
        span = max(1.0 / CFPS, s["span"][1] - s["span"][0] - 1.0 / CFPS); u %= 2 * span; u = u if u < span else 2 * span - u
    src_t = shot["at"] + u
    i = int(np.clip((src_t - s["span"][0]) * CFPS, 0, len(frames) - 1)); n = s.get("smooth", 0)
    g = frames[max(0, i - n):i + n + 1].mean(axis=0, dtype=np.float32) * edge   # averaged over 2n+1 frames: see SRC
    if shot.get("mirror"):
        g = g[:, ::-1]
    big = np.asarray(Image.fromarray(g.astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255
    out = np.clip((big - shot.get("thr", s["thr"])) / 0.05 + 0.5, 0, 1)
    if "floor" in shot:
        out[int(H * shot["floor"]):] = 0
    return out


def fill(k, bars):
    """The swirl as swatch letters, one per cell, blown up to full size (uint8 RGB). `bars` is time in bars."""
    c = k["cell"]; gw, gh = W // c, H // c
    y, x = np.mgrid[0:gh, 0:gw].astype(np.float32)
    x = (x + 0.5 - gw / 2) / (gh / 2); y = (y + 0.5 - gh / 2) / (gh / 2)
    ph = 2 * np.pi * bars
    wob = k["warp"] * (np.sin(2.3 * x + ph / 8) + np.sin(1.9 * y - ph / 6) + np.sin(1.4 * (x + y) + ph / 16))
    r = np.hypot(x, y) + 0.05
    f = (k["arms"] * np.arctan2(y, x) + k["wind"] * np.log(r)) / (2 * np.pi) + wob - bars * k["turn"] * k["arms"]
    pal = np.stack([M["rgb"][ch] for ch in k["pal"]])
    idx = np.floor(f * k["reps"] * len(pal) / k["arms"]).astype(int) % len(pal)
    return pal[idx].repeat(c, axis=0).repeat(c, axis=1)


def tear_at(t, cur, nxt_at):
    """Is the matte torn at t? On the last TEAR beats before a section change, and of every Nth bar of the section."""
    beat = M["bar"] / 4
    if nxt_at - t < TEAR * beat:
        return nxt_at < M["end"] - 0.01                # not into the final fade
    n = KIND[cur["kind"]]["glitch"]
    if not n:
        return False
    into = (t - cur["at"]) / M["bar"]
    return int(into) % n == n - 1 and into % 1 >= 1 - TEAR / 4


def tear(m, t, cell):
    """Tear the matte: strips of rows jump sideways by whole cells, re-dealt every third frame, and the matte's edge
    drops to the cell grid."""
    m = (m[cell // 2::cell, cell // 2::cell] > 0.5).astype(np.float32).repeat(cell, axis=0).repeat(cell, axis=1)
    rng = np.random.default_rng(int(t * FPS) // 3)
    y = 0
    while y < H:
        h = int(rng.integers(1, 5)) * 45
        if rng.random() < 0.6:
            m[y:y + h] = np.roll(m[y:y + h], int(rng.integers(-6, 7)) * cell, axis=1)
        y += h
    return m


def label(text, size, key):
    """A line of working text as (alpha, rgb) arrays: One-Sheet letters with a Night edge, Bebas Neue (JAX-A003)."""
    if key not in LAB:
        from PIL import Image, ImageDraw, ImageFont
        f = ImageFont.truetype(preprod.FONT, size); st = max(3, size // 14)
        w = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f)) + 4 * st; h = int(size * 1.2) + 4 * st
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((2 * st, 2 * st), text, font=f, fill=(242, 239, 233, 255), stroke_width=st, stroke_fill=(5, 6, 10, 255))
        a = np.asarray(im).astype(np.float32) / 255
        LAB[key] = (a[..., 3:4], a[..., :3])
    return LAB[key]


def stamp(img, lab, x, y):
    al, rgb = lab; h, w = al.shape[:2]
    img[y:y + h, x:x + w] = img[y:y + h, x:x + w] * (1 - al) + rgb * al


def frame(t):
    m = load(); bar = m["bar"]; beat = bar / 4; secs = m["sections"]
    cur, nxt_at = None, m["end"]
    for i, s in enumerate(secs):
        if t >= s["at"]:
            cur, nxt_at = s, (secs[i + 1]["at"] if i + 1 < len(secs) else m["end"])
    img = np.empty((H, W, 3), np.float32); img[:] = NIGHT
    if cur is not None and t < m["end"]:
        k = KIND[cur["kind"]]; shot = SHOTS[cur["name"]]; into = t - cur["at"]; level = 1.0
        if "stills" in shot:                           # INT: a new pose on each bar's hit, held, then fading over the bar
            i = min(int(into / bar), len(shot["stills"]) - 1); b = (into - i * bar) / beat
            mt = matte(dict(shot, at=shot["stills"][i], speed=0.0), 0.0)
            level = 1.0 if b < HIT_HOLD else max(0.0, 1 - (b - HIT_HOLD) / (3.5 - HIT_HOLD))
        else:
            if cur["kind"] == "intro":                 # a picked shot in the intro: a new pose on each bar's hit, like the stills
                i = int(into / bar); b = (into - i * bar) / beat
                mt = matte(shot, i * bar)
                level = 1.0 if b < HIT_HOLD else max(0.0, 1 - (b - HIT_HOLD) / (3.5 - HIT_HOLD))
            else:
                mt = matte(shot, into)
        if tear_at(t, cur, nxt_at):
            mt = tear(mt, t, max(k["cell"], 30))
        if k.get("invert"):
            mt = 1 - mt
        level *= min(1.0, (m["end"] - t) / (TAIL * bar))    # the last TAIL bars of the number fade to Night
        img += (fill(k, (t - m["bar0"]) / bar).astype(np.float32) / 255 - NIGHT) * (mt * level)[..., None]
    if LABELS:
        if cur is not None and t < m["end"]:
            stamp(img, label(cur["name"], 150, ("n", cur["name"])), int(W * 0.05), int(H * 0.05))
            mm, ss = divmod(int(round(cur["at"])), 60)
            stamp(img, label(f"BAR {cur['bar']}  ·  {mm}:{ss:02d}", 48, ("b", cur["name"])), int(W * 0.05) + 6, int(H * 0.05) + 170)
        preprod.slate(img, t, "LUST FOR LIFE", VERSION, DATE, NOTE, m["bpm"], bar1_at=m["bar0"])   # bars are the DAW's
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
    ap.add_argument("--audio"); ap.add_argument("--out", default=os.path.join(HERE, "out", "lust-for-life-matte.mp4"))
    ap.add_argument("--start", type=float, default=0.0); ap.add_argument("--seconds", type=float, default=0.0)
    ap.add_argument("--labels", action="store_true", help="the pre-production copy: section names, bars and the PREPRODUCTION band")
    ap.add_argument("--note", default="", help="what the audio is, for the band (e.g. 'BOUNCE 11-22')")
    ap.add_argument("--stills", action="store_true", help="one PNG per section (and one mid-tear), instead of video")
    ap.add_argument("--frames", help="F0:F1 - render exactly frames F0 up to F1 (at 30 fps), no audio: the picker's Play renders this way, a section at a time")
    a = ap.parse_args()
    a.out = os.path.abspath(a.out)                    # ffmpeg's concat list resolves paths against the list file, so keep them absolute
    m = load(); os.makedirs(os.path.dirname(a.out), exist_ok=True)
    LABELS, NOTE = a.labels, a.note
    for name in SRC:                                  # build the film cache before the workers start
        film(name)
    if a.stills:
        from PIL import Image
        for s in m["sections"]:
            Image.fromarray(frame(s["at"] + m["bar"] * 1.3)).save(os.path.join(os.path.dirname(a.out), f"still-{s['bar']:03d}-{s['name']}.png"))
        ch = next(s for s in m["sections"] if s["kind"] == "chorus")
        Image.fromarray(frame(ch["at"] + m["bar"] * 0.95)).save(os.path.join(os.path.dirname(a.out), "still-tear.png"))
        sys.exit(0)
    f0 = int(a.start * FPS); f1 = int((a.start + a.seconds if a.seconds else m["dur"]) * FPS)
    if a.frames:
        f0, f1 = (int(x) for x in a.frames.split(":")); a.audio = None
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
