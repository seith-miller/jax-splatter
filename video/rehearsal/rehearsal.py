"""The rehearsal video for a number: what to play on the screen while it is rehearsed, before its own video exists.

    uv run --with numpy --with pyyaml --with pillow python rehearsal.py rickys_hand --project JS_rickys-hand
    ... --start 60 --seconds 20     a piece of it, quickly
    ... --no-audio                  picture only
    ... --master rickys-hand        the audio is JS_set-player/masters/"rickys-hand REHEARSAL v<n>.wav" (newest);
                                    --audio-offset says how long after bar 1 its first sample is (0 = bounced from bar 1)
    ... --world track --swap ice    THE PICTURE under the words: a sprite world (video/sprites), driven by the reading
    ... --under clean.mp4 --under-offset 0     ...or a video that already exists (its first frame that long after bar 1)
    ... --world highway --world-in verse,outro --under matte.mp4    both: the world in those kinds of section, the film elsewhere
    ... --audio x.wav --audio-offset 5.72   some other audio, its first sample that many seconds after bar 1.
                                    A stand-in: the band on the video says so.

THE AUDIO IS THE NUMBER'S OFFICIAL REHEARSAL MIX (Jax, 2026-12-12): the newest
`<project>/aligned/REHEARSAL MIX v<n>.wav`, exported from bar 1, so it needs no offset. With no such file the
video is not made - a rehearsal video does not go out over a sketch bounce by accident.

It is drawn from the number's MARKS reading and nothing else, so every number can have one the day its track is
exported (lights/xxxmas/from_marks.py first). Frame 0 is bar 1, the same as the show video will be, so the lights
and Bitwig follow it the same way.

What is on it: the section's colour as a field (down over the section's last two beats, up over the next one's
first - nothing pulses), the section's name, which bar of it this is, what comes next and in how many bars, a flag
for every MARKS note sounding now, the lights as light_cues.py has them, and the standard pre-production band.
Picture: 1440 x 1080, 4:3, 30 fps. Colours and type: JAX-A001, JAX-A003.
"""
import argparse, datetime, json, os, subprocess, sys
import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SHOW = os.path.join(HERE, "..", "..", "lights", "xxxmas", "show")
sys.path.insert(0, os.path.join(HERE, ".."))
import preprod  # noqa: E402

W, H, FPS = 1440, 1080, 30
NIGHT = np.array([5, 6, 10], np.float32) / 255
ONE_SHEET = (242, 239, 233)
FADE_DOWN, FADE_UP = 2.0, 1.0          # beats, as the show video
MOMENT = 0.6                           # seconds a moment note (HIT, PEAK) stays on the screen
_lab = {}


def label(text, size, box=False):
    """(alpha, rgb) for a line of Bebas Neue: One-Sheet with a Night edge, or One-Sheet on a Night box."""
    key = (text, size, box)
    if key not in _lab:
        f = ImageFont.truetype(preprod.FONT, size); st = max(3, size // 14); pad = size // 3 if box else 2 * st
        w = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f)) + 2 * pad; h = int(size * 1.15) + 2 * st
        im = Image.new("RGBA", (w, h), (5, 6, 10, 255 if box else 0))
        ImageDraw.Draw(im).text((pad, st), text, font=f, fill=ONE_SHEET + (255,), stroke_width=0 if box else st, stroke_fill=(5, 6, 10, 255))
        a = np.asarray(im).astype(np.float32) / 255
        _lab[key] = (a[..., 3:], a[..., :3])
    return _lab[key]


def put(img, lab, cx, y):
    a, rgb = lab; h, w = a.shape[:2]; x = int(cx - w / 2)
    x0, x1 = max(0, x), min(W, x + w)
    img[y:y + h, x0:x1] = img[y:y + h, x0:x1] * (1 - a[:, x0 - x:x1 - x]) + rgb[:, x0 - x:x1 - x] * a[:, x0 - x:x1 - x]


def load(track):
    pal = json.load(open(os.path.join(SHOW, "palettes", "jax.json")))["colors"]
    hexof = lambda c: c if isinstance(c, str) else c["hex"]
    rgb = lambda letter: tuple(int(hexof(pal[letter])[i:i + 2], 16) for i in (1, 3, 5))
    reading = yaml.safe_load(open(os.path.join(SHOW, "marks", f"{track}.yaml")))
    markers = yaml.safe_load(open(os.path.join(SHOW, "markers", f"{track}.yaml")))
    colour = {s["name"]: s["color"] for s in markers["sections"]}
    m = dict(bpm=float(reading["bpm"]), dur=float(reading["duration"]), bpb=int(reading["beats_per_bar"]),
             sections=[dict(s, rgb=np.array(rgb(colour[s["name"]]), np.float32) / 255) for s in reading["sections"]],
             notes=reading.get("notes") or {}, lights=None)
    lights = os.path.join(SHOW, "markers", f"{track}_lights.yaml")
    if os.path.exists(lights):
        show = yaml.safe_load(open(os.path.join(SHOW, "looks.yaml")))
        m["lights"] = sorted(yaml.safe_load(open(lights))["sections"], key=lambda s: s["at"])
        m["cues"] = markers.get("cues") or []
        m["looks"] = {n: {role: (rgb(v["color"]) if v["level"] > 0 else None) for role, v in look.items() if isinstance(v, dict)}
                      for n, look in show["looks"].items()}
    return m


class Under:
    """A video that already exists, read a frame at a time. `offset`: its first frame is that long after bar 1."""
    def __init__(self, path, offset, start):
        self.wait = max(0, int(round((offset - start) * FPS)))                 # frames of black before it begins
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{max(0.0, start - offset):.3f}", "-i", path, "-vf",
                                   f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    def next(self):
        if self.wait > 0:
            self.wait -= 1; return np.zeros((H, W, 3), np.uint8)
        b = self.p.stdout.read(W * H * 3)
        return np.frombuffer(b, np.uint8).reshape(H, W, 3) if len(b) == W * H * 3 else np.zeros((H, W, 3), np.uint8)


class World:
    """A sprite world (video/sprites) drawn from this number's reading, through the tape pass and the glitch filter."""
    def __init__(self, name, swap, reading):
        sys.path.insert(0, os.path.join(HERE, "..", "sprites"))
        import nes, glitch, track, highway, palette
        self.nes, self.glitch, self.palette, self.swap = nes, glitch, palette, swap
        self.mod = {"chase": nes, "track": track, "highway": highway}[name]
        self.show = self.mod.direct(reading); self.events = glitch.from_marks(reading); self.key = None
        self.yi = (np.arange(H) * nes.LH // H)[:, None]; self.xi = (np.arange(W) * nes.LW // W)[None, :]
    def frame(self, t, n):
        k = int(t * 12)
        if k != self.key:
            self.key, self.lo = k, self.palette.swap(self.mod.low(t, self.show), self.swap)
        lo = self.glitch.glitch_low(self.lo, t, self.events)
        return self.glitch.glitch_big(self.nes.tape(lo[self.yi, self.xi], n), t, n, self.events)


def frame(m, t, slate, base=None):
    beat = 60.0 / m["bpm"]; bar = beat * m["bpb"]
    img = np.empty((H, W, 3), np.float32); img[:] = NIGHT
    secs = m["sections"]
    i = max((k for k, s in enumerate(secs) if t >= s["at"] - 1e-6), default=None)
    if i is not None and t < m["dur"]:
        s = secs[i]; end = s["end"]
        k = min(1.0, (t - s["at"]) / (FADE_UP * beat), max(0.0, (end - t) / (FADE_DOWN * beat)))
        if base is None:
            img[:] = NIGHT + (s["rgb"] - NIGHT) * k
        else:                                           # the picture, and the section's colour as a strip down the left
            img[:] = base.astype(np.float32) / 255; img[:, :22] = NIGHT + (s["rgb"] - NIGHT) * k
        put(img, label(s["name"], 280), W * 0.40, int(H * 0.06))
        bars = max(1, int(round((end - s["at"]) / bar))); now = min(bars, int((t - s["at"]) / bar) + 1)
        put(img, label(f"BAR {now} OF {bars}", 96), W * 0.40, int(H * 0.36))
        nxt = secs[i + 1]["name"] if i + 1 < len(secs) else "END"
        left = bars - now + 1
        put(img, label(f"{nxt} IN {left} BAR{'S' if left != 1 else ''}", 96), W * 0.40, int(H * 0.47))
    elif base is not None:
        img[:] = base.astype(np.float32) / 255
    if not (i is not None and t < m["dur"]) and t < m["dur"] and secs:
        left = int((secs[0]["at"] - t) / bar) + 1
        put(img, label(f"{secs[0]['name']} IN {left} BAR{'S' if left != 1 else ''}", 96), W * 0.40, int(H * 0.47))
    live, level = [], None
    for name, rows in m["notes"].items():
        for r in rows:
            if name == "ENERGY":
                if r["at"] <= t:
                    level = r["level"]
            elif r["at"] <= t < r["at"] + r.get("dur", MOMENT):
                live.append(name); break
    x = W * 0.06
    for name in live:                                   # a flag for each MARKS note sounding now
        lab = label(name, 110, box=True); put(img, lab, x + lab[0].shape[1] / 2, int(H * 0.64)); x += lab[0].shape[1] + 24
    if level is not None:
        put(img, label(f"ENERGY {level}", 70), W * 0.14, int(H * 0.80))
    if m["lights"]:
        look = "dark"
        for s in m["lights"]:
            if s["at"] <= t + 1e-6:
                look = s["look"]
        fog = any(c["name"] == "fog" and c["at"] <= t < c["at"] + c["dur"] for c in m["cues"])
        preprod.rig_panel(img, dict(m["looks"][look], fogging=fog), (look, fog))
    preprod.slate(img, t, bpm=m["bpm"], beats_per_bar=m["bpb"], **slate)
    return (np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("track"); ap.add_argument("--title"); ap.add_argument("--audio"); ap.add_argument("--audio-offset", type=float, default=0.0)
    ap.add_argument("--note", default=""); ap.add_argument("--start", type=float, default=0.0); ap.add_argument("--seconds", type=float)
    ap.add_argument("--out"); ap.add_argument("--project"); ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--master"); ap.add_argument("--world", choices=["chase", "track", "highway"]); ap.add_argument("--swap", default="night")
    ap.add_argument("--world-in", default=""); ap.add_argument("--under"); ap.add_argument("--under-offset", type=float, default=0.0)
    a = ap.parse_args()
    if a.master:                                        # the set player's rehearsal masters (Jax's mixes, 2026-12-12)
        import glob, re
        folder = os.path.expanduser("~/Documents/Bitwig Studio/Projects/JS_set-player/masters")
        mixes = sorted(glob.glob(os.path.join(folder, f"{a.master} REHEARSAL v*.wav")), key=lambda f: int(re.search(r"v(\d+)\.wav$", f).group(1)))
        if not mixes:
            sys.exit(f"no rehearsal master: nothing named '{a.master} REHEARSAL v<n>.wav' in {folder}")
        a.audio = mixes[-1]; a.note = a.note or re.search(r"(REHEARSAL v\d+)\.wav$", mixes[-1]).group(1).upper().replace("REHEARSAL", "MIX")
    if a.audio:
        a.note = a.note or "STAND-IN AUDIO"
    elif not a.no_audio:
        if not a.project:
            sys.exit("which project? --project JS_<song> (its aligned/REHEARSAL MIX v<n>.wav is the audio), or --no-audio")
        import glob, re
        folder = os.path.expanduser(os.path.join("~/Documents/Bitwig Studio/Projects", a.project, "aligned"))
        mixes = sorted(glob.glob(os.path.join(folder, "REHEARSAL MIX v*.wav")), key=lambda f: int(re.search(r"v(\d+)", os.path.basename(f)).group(1)))
        if not mixes:
            sys.exit(f"no rehearsal mix: nothing named 'REHEARSAL MIX v<n>.wav' in {folder}. Export one from bar 1, or --no-audio")
        a.audio, a.audio_offset = mixes[-1], 0.0
        a.note = a.note or os.path.splitext(os.path.basename(mixes[-1]))[0]
    m = load(a.track)
    today = datetime.date.today().isoformat()
    slate = dict(title=a.title or a.track.replace("_", " ").upper(), version="REHEARSAL", date=today,
                 note=a.note or ("NO AUDIO" if not a.audio else "BOUNCE"))
    out = os.path.abspath(a.out or os.path.join(HERE, "out", f"{a.track.replace('_', '-')}-REHEARSAL-{today}.mp4"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    dur = min(a.seconds, m["dur"] - a.start) if a.seconds else m["dur"] - a.start
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if a.audio:                                         # the audio's first sample sits audio_offset seconds after bar 1
        lead = a.start - a.audio_offset
        cmd += (["-ss", f"{lead:.3f}", "-i", a.audio] if lead >= 0 else ["-itsoffset", f"{-lead:.3f}", "-i", a.audio])
        cmd += ["-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-t", f"{dur:.3f}", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    reading = yaml.safe_load(open(os.path.join(SHOW, "marks", f"{a.track}.yaml")))
    world = World(a.world, a.swap, reading) if a.world else None
    under = Under(a.under, a.under_offset, a.start) if a.under else None
    kinds = set(filter(None, a.world_in.split(",")))
    def family(t):
        fam = None
        for s in m["sections"]:
            if t >= s["at"] - 1e-6: fam = s["family"]
        return fam
    for n in range(int(dur * FPS)):
        t = a.start + n / FPS
        base = under.next() if under else None
        if world and (not under or family(t) in kinds or (not kinds)):
            base = world.frame(t, int(round(t * FPS)))
        p.stdin.write(frame(m, t, slate, base))
    p.stdin.close(); p.wait()
    print(f"wrote {out} ({dur:.1f} s)")


if __name__ == "__main__":
    main()
