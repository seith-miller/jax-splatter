"""Piss On Me, a ROUGH ASSEMBLY: men being athletic, from the source films, cut to the number's sections, straight,
in black and white. Every two bars it cuts; each kind of section leans on its own kind of shot - the showers
(Jax's favourite, 2026-12-12: the Army hygiene film, with close-ups of faces and bodies) carry the choruses and verses.

    uv run --with pyyaml --with numpy python assemble.py [--out out/piss-on-me-rough.mp4]
    ... --test 3,40,79,100 --out sheet.png     one frame of those shots (by number in shots.yaml) through THE LOOK, side by side

THE LOOK (Jax, 2026-12-12): everything is made to look as if it came from one source, and that source is the 1894
wand-drill film (athlete-with-wand-1894): blacks crushed, whites hot, soft, with heavy clumped grain. Each shot's own
levels are measured (LEVELS) and bent onto the reference's, then it is softened, grained and crushed again (GRAIN,
SOFT). The wand film's own shots pass through untouched.

THE SHOTS are shots.yaml (Jax, 2026-12-12: no text from the films, no crowds, zoom in on the men): each is a span of
a source film and a 4:3 crop on the athlete, picked from stills. To drop a shot, delete its line and run this again.
A shot shorter than its two bars is slowed to fill them; a longer one is used again later from further in.
Frame 0 is bar 1. Media is outside the repo: ~/Movies/jax-splatter/piss-on-me/source/."""
import argparse, os, subprocess, tempfile
import numpy as np
import yaml
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.expanduser("~/Movies/jax-splatter/piss-on-me/source")
PLAN = {"intro": ("gym", "other"), "inst": ("other", "gym"), "verse": ("wash", "gym"), "chorus": ("wash", "wash"),
        "break": ("swim", "dive"), "outro": ("wash", "polo")}     # the two kinds a section alternates between

REFERENCE = "athlete-with-wand-1894"
LEVELS = ((6, 0.0), (50, 0.30), (97, 0.97))     # this percentile of a shot's grey lands on this level: the reference's contrast
GRAIN, SOFT = 34, 1.3                          # how much grain (ffmpeg noise strength), how soft (blur sigma at 720 x 540)


def look(s):
    """The ffmpeg filters that make shot `s` look like the reference film."""
    if REFERENCE in s["file"]:
        return "hue=s=0,scale=1440:1080:flags=bicubic"
    x, y, w, h = s["crop"]; mid = (s["in"] + s["out"]) / 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s['in']:.2f}", "-t", f"{s['out'] - s['in']:.2f}", "-i", os.path.join(SRC, s["file"]), "-vf",
                          f"fps=2,crop={w}:{h}:{x}:{y},scale=160:120,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    g = np.frombuffer(raw, np.uint8) / 255.0; pts = [(0.0, 0.0)]
    for pc, to in ((55, 0.0), (88, 1.0)) if s.get("crush") else LEVELS:      # `crush: true`: straight to black and white
        v = float(np.percentile(g, pc)) if len(g) else to
        pts.append((max(v, pts[-1][0] + 0.01), to))
    pts = [q for q in pts if q[0] < 0.99] + [(1.0, 1.0)]
    curve = " ".join(f"{u:.3f}/{v:.3f}" for u, v in pts)
    return (f"scale=720:540:flags=bicubic,hue=s=0,curves=all='{curve}',gblur=sigma={SOFT},noise=alls={GRAIN}:allf=t,"
            f"curves=all='0/0 0.2/0.04 0.5/0.5 0.8/0.96 1/1',scale=1440:1080:flags=bicubic")


ap = argparse.ArgumentParser(); ap.add_argument("--out", default=os.path.join(HERE, "out", "piss-on-me-rough.mp4")); ap.add_argument("--test"); a = ap.parse_args()
m = yaml.safe_load(open(os.path.join(HERE, "..", "..", "lights", "xxxmas", "show", "markers", "piss_on_me.yaml")))
shots = yaml.safe_load(open(os.path.join(HERE, "shots.yaml")))["shots"]
for s in shots: s["used"], s["n"] = 0.0, 0
if a.test:
    with tempfile.TemporaryDirectory() as tmp:
        ins = []
        for k, n in enumerate(int(v) for v in a.test.split(",")):
            s = shots[n - 1]; x, y, w, h = s["crop"]; f = os.path.join(tmp, f"{k}.png"); ins += ["-i", f]
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{(s['in'] + s['out']) / 2:.2f}", "-i", os.path.join(SRC, s["file"]), "-frames:v", "1",
                            "-vf", f"crop={w}:{h}:{x}:{y},{look(s)},scale=480:360", f], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", f"hstack=inputs={len(ins) // 2}", a.out], check=True)
    raise SystemExit
bar = 240.0 / float(m["bpm"]); secs = m["sections"]; cuts = []


def take(kind, d):
    """The least-used shot of this kind (any kind when there is none): (shot, where in it, how much of it)."""
    pool = [s for s in shots if s["kind"] == kind] or shots
    s = min(pool, key=lambda s: (s["n"], shots.index(s))); length = s["out"] - s["in"]; s["n"] += 1
    if s["used"] + d > length: s["used"] = 0.0
    span = min(d, length); at = s["in"] + s["used"]; s["used"] += span
    return s, at, span


if secs[0]["at"] > 0: cuts.append((None, 0, secs[0]["at"], secs[0]["at"]))
for i, sec in enumerate(secs):
    end = secs[i + 1]["at"] if i + 1 < len(secs) else float(m["duration"]); t = sec["at"]; k = 0
    while t < end - 1e-6:
        d = min(2 * bar, end - t); s, at, span = take(PLAN.get(sec.get("family", sec["kind"]), PLAN["inst"])[k % 2], d)
        cuts.append((s, at, span, d)); t += d; k += 1
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    names = []
    for n, (s, at, span, d) in enumerate(cuts):
        f = os.path.join(tmp, f"{n:03d}.mp4"); names.append(f)
        if s is None:
            src, vf = ["-f", "lavfi", "-i", f"color=c=black:s=1440x1080:r=30:d={d:.3f}"], "fps=30"
        else:
            x, y, w, h = s["crop"]
            src = ["-ss", f"{at:.3f}", "-t", f"{span:.3f}", "-i", os.path.join(SRC, s["file"])]
            vf = f"crop={w}:{h}:{x}:{y},setpts={d / span:.4f}*(PTS-STARTPTS),fps=30,{look(s)}"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *src, "-an", "-vf", vf, "-t", f"{d:.3f}", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", f], check=True)
    lst = os.path.join(tmp, "l.txt"); open(lst, "w").write("".join(f"file '{f}'\n" for f in names))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", a.out], check=True)
print("wrote", a.out, len(cuts), "cuts from", len({id(c[0]) for c in cuts if c[0]}), "shots")
