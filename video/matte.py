"""The matte numbers' screen video: black-and-white film as a matte over crushed, colour-swirling psychedelia.

One renderer for every number in this look. Each number has a folder, video/<number>/, holding a link to this file
(matte.py -> ../matte.py), its picks.yaml (the shot picker writes it) and out/. The number is the folder's name
(lust-for-life -> markers lust_for_life.yaml). First made for Lust for Life, to Jax's direction (2026-11-25):
"psychedelic meets high-contrast glitch effects" - "black and white footage used as a mask (matte) over color-swirling,
bit-crushed psychedelia". Nice 'n' Sleazy is the second (2026-12-02).

Three things make the picture:
  the FILL   colour washes: swatch colours blending into each other, folded and drifting like oil on water, with no
             black in them. They evolve with the bars - each downbeat folds them a little harder and they ease back over
             the bar, and the colours slide along one step every two bars - never faster than that (Jax, 2026-12-01:
             timed to measures, not 16ths; nothing seizure-inducing).
  the MATTE  old film, pushed hard in contrast and DITHERED: where the film is bright the fill shows, where it is dark
             Night, and the greys in between become film grain - dense or sparse - not a hard edge.
  the CRUSH  the Snarlemagne promo's finish over the whole frame (jax-splatter-promo video/xxxmas/glitch.py): a little
             posterizing, JPEG grit, an RGB split and grain. On chosen beats the matte also tears into sideways strips.

Everything is read from the number's markers file (sections, bars, tempo, where the first bar lands in the bounce;
optional `title`, `video_version`, and per section `pal` to override its kind's colours), so moving a marker and
re-running moves the picture. Which film plays in each section is picks.yaml (the shot picker); for Lust for Life,
sections without a pick fall back to the SHOTS table below.

    uv run --with numpy --with pyyaml --with pillow python matte.py [--audio mix.wav] [--labels] [--start 60 --seconds 20] [--out out/x.mp4]
    ... matte.py --stills          one PNG per section instead of video

Picture: 1440 x 1080 (4:3, the projector - lights/xxxmas/README.md), 30 fps.
Colours: the washes run between JAX-A001 swatch colours (never Night or Smog Indigo); the blends between two swatch
colours, the crush and the grain are the only other values.
Film: public-domain Edison films of the 1890s, kept outside the repo - see SOURCES.md.
"""
import argparse, hashlib, json, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))      # the number's folder (this file is linked into it)
NUMBER = os.path.basename(HERE).replace("-", "_")      # lust-for-life -> lust_for_life
SHOW = os.path.join(HERE, "..", "..", "lights", "xxxmas", "show")
MEDIA = os.path.expanduser("~/Movies/jax-splatter/lust-for-life")
W, H, FPS = 1440, 1080, 30
CW, CH, CFPS = 480, 360, 24                           # the film is kept small and grey in a cache; the matte is cut from that
CROP43 = "crop='min(iw,ih*4/3)':'min(ih,iw*3/4)'"     # the centre 4:3 of a wider film (and no pillarbox bars)
NIGHT = np.array([5, 6, 10], np.float32) / 255
sys.path.insert(0, os.path.join(HERE, ".."))
import preprod  # noqa: E402  (the standard pre-production overlay, ../preprod.py)
VERSION, DATE = "v1", "2026-12-02"                    # stamped on the pre-production band, unless the markers set video_version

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
#   pal     the swatch letters the washes blend between, in order (no N or S: no black in the colour, Jax 2026-12-01)
#   scale   how big the wash shapes are: higher is smaller and busier
#   warp    how hard the washes fold into each other
#   flow    how far they drift in a bar
#   swell   how much harder each downbeat folds them, easing back over the bar (0 = not at all)
#   glitch  tear the matte on the last half beat of every Nth bar (0 = never). Section changes always tear.
#   invert  the film cuts Night OUT of a full field of colour, instead of colour out of Night
KIND = {
    "intro":  dict(pal="AG",   scale=1.1, warp=0.7, flow=0.06, swell=0.35, glitch=0),
    "riff":   dict(pal="CBA",  scale=1.5, warp=1.0, flow=0.12, swell=0.5,  glitch=2),
    "verse":  dict(pal="FGA",  scale=1.3, warp=0.9, flow=0.09, swell=0.35, glitch=4),
    "pre":    dict(pal="CABF", scale=1.7, warp=1.2, flow=0.14, swell=0.5,  glitch=2),
    "chorus": dict(pal="ADFC", scale=1.9, warp=1.5, flow=0.16, swell=0.6,  glitch=1),
    "bd":     dict(pal="EDG",  scale=1.0, warp=0.8, flow=0.05, swell=0.25, glitch=0),
    "ht":     dict(pal="AGF",  scale=1.2, warp=1.1, flow=0.07, swell=0.4,  glitch=4, invert=True),
    "brk":    dict(pal="AB",   scale=1.4, warp=1.3, flow=0.04, swell=0.7,  glitch=1),
    "outro":  dict(pal="GF",   scale=1.0, warp=0.7, flow=0.05, swell=0.25, glitch=0),
}
# The matte's grain: GRAIN_W is how wide a band of grey around the white level is dithered (0..1; wider = more grain,
# softer figure); GRAIN_PX roughly the size of a grain on the 1440 x 1080 frame (the projector shows it at 800 x 600).
GRAIN_W, GRAIN_PX = 0.45, 3
# The crush (the Snarlemagne promo's, lighter): posterize levels per channel, JPEG quality, RGB split in pixels, grain.
CRUSH = dict(levels=8, jpeg=48, split=3, grain=0.045, chroma=0.02)
FW, FH = 360, 270                                     # the washes are drawn at this size and scaled up smooth
# The SEA LINE (Nice 'n' Sleazy, Seith 2026-12-02: "find ways to incorporate the bass line into the composition"). A
# number with lights/xxxmas/show/markers/<number>_bass.json (tools/midi_line.py) gets its bass line drawn as a
# horizon right across the frame: high notes lift it, low notes drop it, and it scrolls past, `window` bars across the
# screen with now in the middle. Below it the washes run in the other half of their colours, a faint sea shows over
# the Night (`sea`, kept low so the line moving never flashes the screen), and its crest is drawn `crest` px thick.
# When the bass rests the line sinks to `rest`. Only the line's shape follows the notes, never the brightness.
SEA = dict(window=2.0, top=0.30, bottom=0.80, rest=0.90, smooth=0.06, sea=0.15, crest=5)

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
LABELS, NOTE, QUALITY = False, "", "show"
# How the video is encoded. The grain changes every frame and barely compresses, so the show file is large; the
# picker's preview is smaller and quicker to load. (v3 at CRF 18 came to 3.3 GB for the number.)
ENCODE = {"show": dict(size=None, crf=20, preset="medium"), "preview": dict(size="960:720", crf=30, preset="veryfast")}
M, LAB, FILM = {}, {}, {}


def load():
    if M:
        return M
    global VERSION, SHOTS
    m = yaml.safe_load(open(os.path.join(SHOW, "markers", f"{NUMBER}.yaml")))
    VERSION = str(m.get("video_version", VERSION)); M["title"] = str(m.get("title", NUMBER.replace("_", " "))).upper()
    if NUMBER != "lust_for_life":
        SHOTS = {}                                    # the built-in shots are Lust for Life's; other numbers use their picks
    pal = json.load(open(os.path.join(SHOW, "palettes", "jax.json")))["colors"]
    hexof = lambda c: c if isinstance(c, str) else c["hex"]
    M["rgb"] = {k: np.array([int(hexof(v)[i:i + 2], 16) for i in (1, 3, 5)], np.uint8) for k, v in pal.items()}
    bar = 240.0 / float(m["bpm"]); at = lambda b: float(m["first_bar_at"]) + (b - int(m["first_bar"])) * bar
    M.update(bpm=float(m["bpm"]), bar=bar, dur=float(m["duration"]), end=at(m["end"]["bar"]), bar0=at(1),
             sections=[dict(s, at=at(s["bar"])) for s in m["sections"]])
    bass = os.path.join(SHOW, "markers", f"{NUMBER}_bass.json")             # tools/midi_line.py: the sea line
    if os.path.exists(bass):
        notes = json.load(open(bass))["notes"]; dt = 0.01
        lo, hi = min(n[2] for n in notes), max(n[2] for n in notes)
        tl = np.full(int((float(m["duration"]) + 2 * SEA["window"] * bar) / dt), np.nan, np.float32)
        for a, z, p in notes:                         # the note that started last wins where two sound at once
            tl[int(a / dt):int(z / dt)] = p
        y = np.where(np.isnan(tl), SEA["rest"], SEA["top"] + (1 - (tl - lo) / max(1, hi - lo)) * (SEA["bottom"] - SEA["top"]))
        k = np.exp(-0.5 * (np.arange(-60, 61) * dt / SEA["smooth"]) ** 2); k /= k.sum()
        M["sea_y"] = np.convolve(y, k, mode="same").astype(np.float32); M["sea_dt"] = dt
    lights = os.path.join(SHOW, "markers", f"{NUMBER}_lights.yaml")         # generated by lights/xxxmas/light_cues.py
    if os.path.exists(lights):
        pal = json.load(open(os.path.join(SHOW, "palettes", "jax.json")))["colors"]
        show = yaml.safe_load(open(os.path.join(SHOW, "looks.yaml")))
        doc = yaml.safe_load(open(lights))
        M["lights"] = sorted(doc["sections"], key=lambda x: x["at"]); M["cues"] = doc.get("cues") or []
        M["looks"] = {n: {role: (tuple(int(hexof(pal[v["color"]])[i:i + 2], 16) for i in (1, 3, 5)) if v["level"] > 0 else None)
                          for role, v in look.items() if isinstance(v, dict)} for n, look in show["looks"].items()}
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


def matte(shot, t_in, seed):
    """The film at `t_in` seconds into the shot as a dithered matte at full size: 1 fill, 0 Night. The grey is pushed
    through a steep contrast curve around the shot's white level, then dithered against fresh noise every frame
    (`seed`), so mid-greys become moving grain instead of a hard edge."""
    from PIL import Image
    s = SRC[shot["src"]]; frames, edge = film(shot["src"])
    u = t_in * shot.get("speed", 1.0)
    if shot.get("loop"):                              # a picked shot: forward, then back, then forward... to fill the section
        span = max(1.0 / CFPS, s["span"][1] - s["span"][0] - 1.0 / CFPS); u %= 2 * span; u = u if u < span else 2 * span - u
    src_t = shot["at"] + u
    i = int(np.clip((src_t - s["span"][0]) * CFPS, 0, len(frames) - 1)); n = s.get("smooth", 0)
    g = frames[max(0, i - n):i + n + 1].mean(axis=0, dtype=np.float32) / 255 * edge   # averaged over 2n+1 frames: see SRC
    if shot.get("mirror"):
        g = g[:, ::-1]
    p = np.clip((g - shot.get("thr", s["thr"])) / GRAIN_W + 0.5, 0, 1)
    p = p * p * (3 - 2 * p)                           # steeper in the middle: bright stays solid, dark stays Night
    gw, gh = W // GRAIN_PX, H // GRAIN_PX
    p = np.asarray(Image.fromarray((p * 255).astype(np.uint8)).resize((gw, gh), Image.BILINEAR), np.float32) / 255
    noise = np.random.default_rng(seed).random((gh, gw), dtype=np.float32)
    dots = ((p > noise) * 255).astype(np.uint8)
    out = np.asarray(Image.fromarray(dots).resize((W, H), Image.BILINEAR), np.float32) / 255
    out = (out > 0.5).astype(np.float32)              # scaled up smooth then cut again: round grains, not squares
    if "floor" in shot:
        out[int(H * shot["floor"]):] = 0
    return out


WAVES = np.random.default_rng(1977).normal(size=(3, 7, 4)).astype(np.float32)   # the washes' fixed shapes: 3 layers x 7 waves


def field(x, y, layer, t):
    """A smooth wandering field, about -1..1: seven sine waves at fixed angles and sizes, drifting with t."""
    v = np.zeros_like(x)
    for dx, dy, ph, w in WAVES[layer]:
        f = 1.0 + abs(ph) * 0.8
        v += np.sin(f * (dx * x + dy * y) + 3 * ph + t * (0.6 + 0.4 * abs(w)))
    return v / np.sqrt(len(WAVES[layer]))


def sea_line(t):
    """The sea line at time t: for each of the W columns, the row its crest is on (float pixels)."""
    u = np.linspace(0, 1, W, dtype=np.float32); tx = t + (u - 0.5) * SEA["window"] * M["bar"]
    i = np.clip((tx / M["sea_dt"]).astype(int), 0, len(M["sea_y"]) - 1)
    return M["sea_y"][i] * H


def fill(k, bars, yline=None):
    """The colour washes at full size, float RGB 0..1. `bars` is time in bars since bar 1. With a sea line, the part
    below it runs in the other half of the colours."""
    from PIL import Image
    if "grid" not in M:
        y, x = np.mgrid[0:FH, 0:FW].astype(np.float32)
        M["grid"] = ((x - FW / 2) / (FH / 2), (y - FH / 2) / (FH / 2))
    X, Y = M["grid"]; i, f = np.floor(bars), bars % 1
    breath = (f / 0.1 if f < 0.1 else 1.0) * (1 - f) ** 2      # each downbeat folds harder, easing back over the bar
    A = k["warp"] * (1 + k["swell"] * breath)
    t = 2 * np.pi * k["flow"] * bars
    x, y = X * k["scale"], Y * k["scale"]
    qx, qy = field(x, y, 0, t), field(x + 5.2, y + 1.3, 0, t)
    rx, ry = field(x + A * qx, y + A * qy, 1, 1.3 * t), field(x + A * qx + 1.7, y + A * qy + 9.2, 1, 1.3 * t)
    v = field(x + A * rx, y + A * ry, 2, 0.7 * t)
    pal = np.stack([M["rgb"][c] for c in k["pal"]]).astype(np.float32) / 255; n = len(pal)
    slide = 0.5 * (i + f * f * (3 - 2 * f))                   # the colours slide one step every two bars, eased within the bar
    pos = np.clip(v * 0.45 + 0.5, 0, 1) * n * 1.5 + slide
    if yline is not None:
        pos = pos + n / 2 * (np.arange(FH, dtype=np.float32)[:, None] * (H / FH) > yline[::W // FW][None, :FW])
    pos = pos % n
    j = np.floor(pos).astype(int); a = pos - j; a = (a * a * (3 - 2 * a))[..., None]
    c = pal[j] * (1 - a) + pal[(j + 1) % n] * a
    return np.asarray(Image.fromarray((c * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255


def crush(img, seed):
    """The Snarlemagne promo's finish, lighter: posterize, JPEG grit, RGB split, grain. Float RGB 0..1 in and out."""
    import io
    from PIL import Image
    n = CRUSH["levels"] - 1; img = np.round(img * n) / n
    b = io.BytesIO(); Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(b, "JPEG", quality=CRUSH["jpeg"]); b.seek(0)
    img = np.asarray(Image.open(b).convert("RGB"), np.float32) / 255
    sp = CRUSH["split"]; img = np.dstack([np.roll(img[..., 0], sp, 1), img[..., 1], np.roll(img[..., 2], -sp, 1)])
    rng = np.random.default_rng(seed + 7)
    img = img + rng.normal(0, CRUSH["grain"], (H, W, 1)).astype(np.float32) + rng.normal(0, CRUSH["chroma"], (H, W, 3)).astype(np.float32)
    return np.clip(img, 0, 1)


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


def tear(m, t, unit=30):
    """Tear the matte: strips of rows jump sideways by whole units, re-dealt every third frame."""
    m = m.copy(); rng = np.random.default_rng(int(t * FPS) // 3)
    y = 0
    while y < H:
        h = int(rng.integers(1, 5)) * 45
        if rng.random() < 0.6:
            m[y:y + h] = np.roll(m[y:y + h], int(rng.integers(-6, 7)) * unit, axis=1)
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
    img = np.empty((H, W, 3), np.float32); img[:] = NIGHT; seed = int(round(t * FPS))
    if cur is not None and t < m["end"]:
        k = dict(KIND[cur["kind"]], **({"pal": cur["pal"]} if cur.get("pal") else {}))
        shot = SHOTS.get(cur["name"]); into = t - cur["at"]; level = 1.0
        if shot is None:                               # no shot picked for this section yet: Night
            mt = np.zeros((H, W), np.float32)
        elif "stills" in shot:                           # INT: a new pose on each bar's hit, held, then fading over the bar
            i = min(int(into / bar), len(shot["stills"]) - 1); b = (into - i * bar) / beat
            mt = matte(dict(shot, at=shot["stills"][i], speed=0.0), 0.0, seed)
            level = 1.0 if b < HIT_HOLD else max(0.0, 1 - (b - HIT_HOLD) / (3.5 - HIT_HOLD))
        else:
            if cur["kind"] == "intro":                 # a picked shot in the intro: a new pose on each bar's hit, like the stills
                i = int(into / bar); b = (into - i * bar) / beat
                mt = matte(shot, i * bar, seed)
                level = 1.0 if b < HIT_HOLD else max(0.0, 1 - (b - HIT_HOLD) / (3.5 - HIT_HOLD))
            else:
                mt = matte(shot, into, seed)
        if tear_at(t, cur, nxt_at):
            mt = tear(mt, t)
        if k.get("invert"):
            mt = 1 - mt
        level *= min(1.0, (m["end"] - t) / (TAIL * bar))    # the last TAIL bars of the number fade to Night
        yline = sea_line(t) if m.get("sea_y") is not None else None
        fl = fill(k, (t - m["bar0"]) / bar, yline)
        if yline is not None:                          # the sea under the line, faint, and its crest
            rows = np.arange(H, dtype=np.float32)[:, None]
            img += (fl - NIGHT) * (SEA["sea"] * level * (rows > yline[None, :]))[..., None]
            crest = (np.abs(rows - yline[None, :]) < SEA["crest"] / 2)[..., None]
            img = np.where(crest, NIGHT + (fl - NIGHT) * level, img)
        a = (mt * level)[..., None]
        img = img * (1 - a) + fl * a
    img = crush(img, seed)
    if LABELS:
        if cur is not None and t < m["end"]:
            stamp(img, label(cur["name"], 150, ("n", cur["name"])), int(W * 0.05), int(H * 0.05))
            mm, ss = divmod(int(round(cur["at"])), 60)
            stamp(img, label(f"BAR {cur['bar']}  ·  {mm}:{ss:02d}", 48, ("b", cur["name"])), int(W * 0.05) + 6, int(H * 0.05) + 170)
        if m.get("lights"):                            # the rig, top right: which lights are on, in what colour
            look = "dark"
            for x in m["lights"]:
                if t >= x["at"]:
                    look = x["look"]
            fog = any(c["name"] == "fog" and 0 <= t - c["at"] < c["dur"] for c in m["cues"])
            preprod.rig_panel(img, dict(m["looks"][look], fogging=fog), (look, fog))
        preprod.slate(img, t, M["title"], VERSION, DATE, NOTE, m["bpm"], bar1_at=m["bar0"])   # bars are the DAW's
    return np.clip(img * 255, 0, 255).astype(np.uint8)


def segment(job):
    global LABELS, NOTE, QUALITY
    i0, i1, path, LABELS, NOTE, QUALITY = job
    load(); e = ENCODE[QUALITY]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-"] + (["-vf", f"scale={e['size']}:flags=area"] if e["size"] else []) +
                         ["-c:v", "libx264", "-crf", str(e["crf"]), "-preset", e["preset"], "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio"); ap.add_argument("--out", default=os.path.join(HERE, "out", f"{os.path.basename(HERE)}-matte.mp4"))
    ap.add_argument("--start", type=float, default=0.0); ap.add_argument("--seconds", type=float, default=0.0)
    ap.add_argument("--labels", action="store_true", help="the pre-production copy: section names, bars and the PREPRODUCTION band")
    ap.add_argument("--note", default="", help="what the audio is, for the band (e.g. 'BOUNCE 11-22')")
    ap.add_argument("--stills", action="store_true", help="one PNG per section (and one mid-tear), instead of video")
    ap.add_argument("--preview", action="store_true", help="encode small (960 x 720) and quick: the picker's renders")
    ap.add_argument("--frames", help="F0:F1 - render exactly frames F0 up to F1 (at 30 fps), no audio: the picker's Play renders this way, a section at a time")
    a = ap.parse_args()
    a.out = os.path.abspath(a.out)                    # ffmpeg's concat list resolves paths against the list file, so keep them absolute
    m = load(); os.makedirs(os.path.dirname(a.out), exist_ok=True)
    LABELS, NOTE, QUALITY = a.labels, a.note, ("preview" if a.preview else "show")
    for name in {v["src"] for v in SHOTS.values()}:  # build the film cache before the workers start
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
    jobs = [(f0 + k * step, min(f1, f0 + (k + 1) * step), os.path.join(tmp, f"{k:03d}.mp4"), a.labels, a.note, QUALITY) for k in range(n) if f0 + k * step < f1]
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
