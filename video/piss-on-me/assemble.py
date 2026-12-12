"""Piss On Me, a ROUGH ASSEMBLY: the source films cut to the number's sections, straight, in black and white.
Played as the educational film it is. Every two bars it cuts; each kind of section has its own two reels.
Nobody has reviewed these picks: the in-points come from contact-sheet notes in the sources' SOURCES.md.

    uv run --with pyyaml python assemble.py [--out out/piss-on-me-rough.mp4]

Frame 0 is bar 1. Media is outside the repo: ~/Movies/jax-splatter/piss-on-me/source/."""
import argparse, os, subprocess, tempfile
import yaml
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.expanduser("~/Movies/jax-splatter/piss-on-me/source")
R = {  # reel: (file, where to start in it, seconds)
    "dive":   ("olympics-amsterdam-1928/olympics-amsterdam-1928.mp4", 3665),
    "swim":   ("olympics-amsterdam-1928/olympics-amsterdam-1928.mp4", 3965),
    "polo":   ("olympics-amsterdam-1928/olympics-amsterdam-1928.mp4", 4690),
    "shower": ("personal-hygiene-1950/Personal1950.mp4", 592),
    "barracks": ("personal-hygiene-1950/Personal1950.mp4", 402),
    "care":   ("body-care-1948/BodyCare1948.mp4", 291),
    "pool":   ("swimming-pool-palm-beach-1905/swimming-pool-palm-beach-1905.mp4", 4),
    "boys":   ("boys-diving-honolulu-1901/boys-diving-honolulu-1901.mp4", 1),
    "wand":   ("athlete-with-wand-1894/athlete-with-wand-1894.mp4", 1),
}
LEN = {"care": 28, "boys": 36, "wand": 30, "pool": 180, "shower": 78, "barracks": 170, "dive": 230, "swim": 600, "polo": 110}
PLAN = {"intro": ("boys", "wand"), "inst": ("swim", "pool"), "verse": ("dive", "barracks"), "chorus": ("shower", "care"),
        "break": ("pool", "polo"), "outro": ("wand", "swim")}

ap = argparse.ArgumentParser(); ap.add_argument("--out", default=os.path.join(HERE, "out", "piss-on-me-rough.mp4")); a = ap.parse_args()
m = yaml.safe_load(open(os.path.join(HERE, "..", "..", "lights", "xxxmas", "show", "markers", "piss_on_me.yaml")))
bar = 240.0 / float(m["bpm"]); secs = m["sections"]; used = {k: 0.0 for k in R}; cuts = []
if secs[0]["at"] > 0: cuts.append((None, 0, secs[0]["at"]))
for i, s in enumerate(secs):
    end = secs[i + 1]["at"] if i + 1 < len(secs) else float(m["duration"]); t = s["at"]; k = 0
    while t < end - 1e-6:
        d = min(2 * bar, end - t); reel = PLAN.get(s.get("family", s["kind"]), PLAN["inst"])[k % 2]
        if used[reel] + d > LEN[reel]: used[reel] = 0.0
        cuts.append((reel, R[reel][1] + used[reel], d)); used[reel] += d; t += d; k += 1
os.makedirs(os.path.dirname(a.out), exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    names = []
    for n, (reel, at, d) in enumerate(cuts):
        f = os.path.join(tmp, f"{n:03d}.mp4"); names.append(f)
        src = ["-f", "lavfi", "-i", f"color=c=black:s=1440x1080:r=30:d={d:.3f}"] if reel is None else ["-ss", f"{at:.3f}", "-t", f"{d:.3f}", "-i", os.path.join(SRC, R[reel][0])]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *src, "-t", f"{d:.3f}", "-an", "-vf",
                        "fps=30,scale=1440:1080:force_original_aspect_ratio=increase,crop=1440:1080,hue=s=0,eq=contrast=1.25", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", f], check=True)
    lst = os.path.join(tmp, "l.txt"); open(lst, "w").write("".join(f"file '{f}'\n" for f in names))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", a.out], check=True)
print("wrote", a.out, len(cuts), "cuts")
