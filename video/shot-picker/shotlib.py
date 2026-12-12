"""The shot library: every source film cut into single shots, each scored for how well it works as a matte.

    uv run --with numpy python shotlib.py            index every film not yet indexed (safe to re-run as films arrive)
    uv run --with numpy python shotlib.py --redo     index everything again

Sources are the gather project `silent-film` (~/gather/silent-film) and the films a number already uses
(~/Movies/jax-splatter/*/source). Titles and bundles come from gather's own records. The library - index.json and a
thumbnail per shot - lives in ~/Movies/shot-library/, outside the repo: it is media.

How a film is cut: it is decoded small (192 x 144, 6 frames a second, cropped to 4:3 from the centre, the screen's
shape) and a cut is called wherever the picture changes at once - the brightness histogram jumps and the frames
differ - and not where it only drifts (a fade, flicker, a pan). Shots shorter than 1 s are dropped.

How a shot is scored, from its middle frame:
  thr     the grey level that splits it best into black and white (Otsu), 0..1 - the matte's starting threshold
  white   how much of the frame is white at that threshold
  sep     how cleanly it splits: 1 means the picture is already two flat tones, 0 means it is all mid-grey
  border  how much of the frame's edge is white (a light subject on a dark ground keeps the edge dark)
  score   sep x (white near a quarter of the frame) x (dark edge): high = a figure that cuts out cleanly
  title   looks like an intertitle or credit: still, and the white is thin strokes (text)
"""
import argparse, glob, json, os, sqlite3, subprocess, sys
from multiprocessing import Pool
import numpy as np

LIB = os.path.expanduser("~/Movies/shot-library")
SOURCES = [os.path.expanduser("~/gather/silent-film/*"), os.path.expanduser("~/Movies/jax-splatter/*/source/*/*")]
GATHER_DB = os.path.expanduser("~/.config/gather/gather.db")
TW, TH, FPS = 192, 144, 6
VIDEO = (".mp4", ".mkv", ".mov", ".m4v", ".webm", ".avi", ".mpg", ".mpeg", ".ogv")
CROP43 = "crop='min(iw,ih*4/3)':'min(ih,iw*3/4)'"     # the centre 4:3 of any frame; also drops pillarbox bars


def film_id(path):
    return os.path.splitext(os.path.basename(path))[0].replace(" ", "_").replace(".", "_").strip("_")


def gather_info():
    """filename -> (title, bundle, source url) for every silent-film asset gather has on disk."""
    try:
        c = sqlite3.connect(f"file:{GATHER_DB}?mode=ro", uri=True)
        rows = c.execute("select filename, description, bundle, url from assets where project='silent-film' and status='fetched'")
        return {f: (d.split(" US public domain")[0] if d else f, b, u) for f, d, b, u in rows if f}
    except sqlite3.Error:
        return {}


def otsu(g):
    h = np.bincount(g.ravel(), minlength=256).astype(np.float64); h /= h.sum()
    w = np.cumsum(h); mu = np.cumsum(h * np.arange(256)); mt = mu[-1]
    var = (mt * w - mu) ** 2 / (w * (1 - w) + 1e-12)
    t = int(np.argmax(var)); total = (h * (np.arange(256) - mt) ** 2).sum()
    return t, float(var[t] / (total + 1e-9))


def score(rgb, motion):
    g = (rgb @ np.array([0.299, 0.587, 0.114])).astype(np.uint8)
    if g.mean() < 8 or g.std() < 6:
        return dict(thr=0.5, white=0.0, sep=0.0, border=0.0, score=0.0, title=False, blank=True)
    t, sep = otsu(g); m = g > t; white = float(m.mean())
    b = np.concatenate([m[:12].ravel(), m[-12:].ravel(), m[:, :16].ravel(), m[:, -16:].ravel()]); border = float(b.mean())
    inner = m[1:-1, 1:-1]
    edge = inner & ~(m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:])
    strokes = float(edge.sum() / (inner.sum() + 1))  # thin white strokes (text) are nearly all edge
    title = bool(motion < 2.5 and white < 0.25 and strokes > 0.45)
    fit = np.exp(-((white - 0.25) / 0.17) ** 2)
    s = 0.0 if title else sep * fit * (1 - border) ** 2
    return dict(thr=round((t + 0.5) / 255, 3), white=round(white, 3), sep=round(sep, 3), border=round(border, 3),
                score=round(float(s), 3), title=title, blank=False)


def index_film(path):
    fid = film_id(path); tdir = os.path.join(LIB, "thumbs", fid); os.makedirs(tdir, exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", path, "-an", "-vf",
                          f"fps={FPS},{CROP43},scale={TW}:{TH},format=rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    n = TW * TH * 3; frames, small, cuts, diffs = [], [], [0], []
    prev = None
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        f = np.frombuffer(b, np.uint8).reshape(TH, TW, 3); frames.append(f)
        g = f.mean(axis=2)
        s = g.reshape(36, 4, 48, 4).mean(axis=(1, 3)); h = np.histogram(g, 16, (0, 256))[0] / g.size
        if prev is not None:
            d = float(np.abs(s - prev[0]).mean()); hd = float(np.abs(h - prev[1]).sum()); diffs.append(d)
            if (hd > 0.45 and d > 10) or d > 38:
                cuts.append(len(frames) - 1)
        prev = (s, h)
    p.wait()
    if not frames:
        return fid, []
    cuts.append(len(frames)); shots = []
    for k, (a, z) in enumerate(zip(cuts[:-1], cuts[1:])):
        if (z - a) / FPS < 1.0:
            continue
        mid = (a + z) // 2
        motion = float(np.mean(diffs[a:max(a + 1, z - 1)])) if diffs else 0.0
        sc = score(frames[mid].astype(np.float32), motion)
        if sc.pop("blank"):
            continue
        name = f"{len(shots):04d}.jpg"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{TW}x{TH}", "-i", "-",
                        "-q:v", "4", os.path.join(tdir, name)], input=frames[mid].tobytes(), check=True)
        shots.append(dict(id=f"{fid}/{len(shots):04d}", film=fid, start=round(a / FPS, 2), end=round(z / FPS, 2),
                          dur=round((z - a) / FPS, 2), motion=round(motion, 1), thumb=f"{fid}/{name}", **sc))
    return fid, shots


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--redo", action="store_true"); a = ap.parse_args()
    os.makedirs(LIB, exist_ok=True); ipath = os.path.join(LIB, "index.json")
    idx = {"films": {}, "shots": []} if a.redo or not os.path.exists(ipath) else json.load(open(ipath))
    info = gather_info()
    paths = sorted(p for pat in SOURCES for p in glob.glob(pat) if p.lower().endswith(VIDEO) and not p.endswith(".part"))
    todo = []
    for pth in paths:
        fid = film_id(pth); size = os.path.getsize(pth); base = os.path.basename(pth)
        if pth.startswith(os.path.expanduser("~/gather/")) and base not in info:
            continue                                   # still downloading, or not recorded in gather yet
        known = idx["films"].get(fid)
        if known and known["size"] == size:
            continue
        title, bundle, url = info.get(base, (base, os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(pth)))), ""))
        idx["films"][fid] = dict(path=pth, size=size, title=title, bundle=bundle or "other", url=url)
        idx["shots"] = [s for s in idx["shots"] if s["film"] != fid]
        todo.append(pth)
    print(f"{len(todo)} films to index ({len(idx['films'])} known)", flush=True)
    with Pool(max(1, min(6, os.cpu_count() - 2))) as pool:
        for fid, shots in pool.imap_unordered(index_film, todo):
            idx["shots"].extend(shots)
            idx["films"][fid]["shots"] = len(shots)
            tmp = ipath + ".tmp"; json.dump(idx, open(tmp, "w")); os.replace(tmp, ipath)
            print(f"  {fid}: {len(shots)} shots, {sum(1 for s in shots if s['title'])} titles", flush=True)
    print("index:", ipath, len(idx["shots"]), "shots")


if __name__ == "__main__":
    sys.exit(main())
