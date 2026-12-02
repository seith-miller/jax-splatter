"""The shot picker: a local page for choosing one shot per section of a number.

    python3 server.py                    then open http://localhost:8642
    python3 server.py --port 8650

Left: the number's sections (from its markers file), each with the shot picked for it. Right: every shot in the
library (shotlib.py), filterable, with the matte previewed live. Click a section, click a shot. SAVE writes
video/<number>/picks.yaml, which the number's renderer reads. RENDER renders one section with the picks and plays it.

Needs PyYAML (the markers files); the "describe a shot" search also needs torch and open_clip, and uses the CLIP
embeddings tags.py made. Nothing leaves the machine.
"""
import argparse, json, os, re, subprocess, sys, threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
MARKERS = os.path.join(REPO, "lights", "xxxmas", "show", "markers")
LIB = os.path.expanduser("~/Movies/shot-library")
PREV = os.path.join(LIB, "previews")
CROP43 = "crop='min(iw,ih*4/3)':'min(ih,iw*3/4)'"
LOCK = threading.Lock()
CLIP = {}

try:
    import yaml
except ImportError:
    sys.exit("needs PyYAML: run it as  uv run --with pyyaml python server.py")


def number_dir(name):
    return os.path.join(REPO, "video", name.replace("_", "-"))


def numbers():
    out = []
    for f in sorted(os.listdir(MARKERS)):
        if f.endswith(".yaml") and not f.endswith("_lights.yaml"):
            n = f[:-5]; out.append(dict(name=n, renders=os.path.exists(os.path.join(number_dir(n), "matte.py"))))
    return out


def sections(name):
    m = yaml.safe_load(open(os.path.join(MARKERS, name + ".yaml")))
    bar = 240.0 / float(m["bpm"])
    if "first_bar_at" in m:
        at = lambda s: float(m["first_bar_at"]) + (s["bar"] - int(m["first_bar"])) * bar
        end = at(m["end"]) if "end" in m else float(m["duration"])
    else:
        at = lambda s: float(s["at"]); end = float(m["duration"])
    secs = [dict(name=s["name"], kind=s.get("kind", ""), bar=s.get("bar"), at=round(at(s), 3)) for s in m["sections"]]
    for i, s in enumerate(secs):
        nxt = secs[i + 1]["at"] if i + 1 < len(secs) else end
        s["dur"] = round(nxt - s["at"], 3); s["bars"] = round(s["dur"] / bar, 2)
    return dict(name=name, bpm=m["bpm"], sections=secs)


def picks_path(name):
    return os.path.join(number_dir(name), "picks.yaml")


def load_picks(name):
    p = picks_path(name)
    return (yaml.safe_load(open(p)) or {}).get("picks", {}) if os.path.exists(p) else {}


def save_picks(name, picks):
    lib = json.load(open(os.path.join(LIB, "index.json")))
    films = lib["films"]; shots = {s["id"]: s for s in lib["shots"]}
    out = {}
    for sec, p in picks.items():
        s = shots.get(p.get("shot"))
        if not s:
            continue
        f = films[s["film"]]
        out[sec] = dict(shot=s["id"], file=f["path"].replace(os.path.expanduser("~"), "~"), start=float(p.get("start", s["start"])),
                        end=float(p.get("end", s["end"])), thr=round(float(p.get("thr", s["thr"])), 3), speed=float(p.get("speed", 1.0)),
                        mirror=bool(p.get("mirror", False)), title=f["title"])
        for k in ("floor", "edge", "smooth", "note"):         # extras a pick can carry (see matte.py)
            if k in p:
                out[sec][k] = p[k]
    os.makedirs(number_dir(name), exist_ok=True)
    head = (f"# {name}: the shot picked for each section, written by video/shot-picker (server.py). Edit there, or here.\n"
            "# file/start/end: the shot in its film (seconds); thr: the grey level that counts as white (0..1);\n"
            "# speed: playback speed (a shot shorter than its section plays forward and back to fill it); mirror: flipped.\n")
    with open(picks_path(name), "w") as fh:
        fh.write(head); yaml.safe_dump({"picks": out}, fh, sort_keys=False, allow_unicode=True, width=200)
    return out


def preview(shot_id, matte, thr):
    """A short clip of the shot, 320 x 240: as filmed, or cut to black and white at `thr`. Cached."""
    lib = json.load(open(os.path.join(LIB, "index.json")))
    s = next(x for x in lib["shots"] if x["id"] == shot_id); f = lib["films"][s["film"]]
    key = shot_id.replace("/", "__") + (f"-m{int(thr * 255)}" if matte else "") + ".mp4"
    out = os.path.join(PREV, key)
    if not os.path.exists(out):
        os.makedirs(PREV, exist_ok=True)
        vf = f"{CROP43},scale=320:240"
        if matte:
            vf += f",format=gray,lut=y='if(gt(val\\,{int(thr * 255)})\\,255\\,0)'"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(s["start"]), "-t", str(min(s["dur"], 8.0)), "-i", f["path"],
                        "-an", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", out + ".part.mp4"], check=True)
        os.replace(out + ".part.mp4", out)
    return out


def search(q, n=2000):
    """Shots ranked by how well they match a free-text description, by CLIP: [[id, score], ...] best first."""
    with LOCK:
        if not CLIP:
            import numpy as np
            sys.path.insert(0, HERE); import tags
            _, _, text, _ = tags.load_model()
            CLIP.update(np=np, text=text, emb=np.load(os.path.join(LIB, f"embeddings-{tags.MODEL}.npy")),
                        ids=json.load(open(os.path.join(LIB, f"embeddings-{tags.MODEL}_ids.json"))))
    np = CLIP["np"]; sim = CLIP["emb"] @ CLIP["text"]([q])[0]
    top = np.argsort(-sim)[:n]
    return [[CLIP["ids"][i], round(float(sim[i]), 4)] for i in top]


PLAY = {}


def bounce(name, d):
    if os.path.exists(os.path.join(d, "out", "MIX.wav")):
        return os.path.join(d, "out", "MIX.wav")
    dp = os.path.expanduser(f"~/Documents/Bitwig Studio/Projects/JS_{name.replace('_', '-')}")
    b = sorted((os.path.join(dp, f) for f in os.listdir(dp) if f.endswith(".wav") and " 20" in f), key=os.path.getmtime) if os.path.isdir(dp) else []
    return b[-1] if b else None


def play(name):
    """The whole number with the current picks, labelled, with the song. Rendered a section at a time and cached: only a
    section whose pick changed (or the renderer itself) is rendered again, then the parts are joined."""
    import hashlib
    d = number_dir(name); info = sections(name); FPS = 30
    m = yaml.safe_load(open(os.path.join(MARKERS, name + ".yaml")))
    picks = (yaml.safe_load(open(picks_path(name))) or {}).get("picks", {}) if os.path.exists(picks_path(name)) else {}
    code = b"".join(open(os.path.join(d, f), "rb").read() for f in ("matte.py",)) + open(os.path.join(REPO, "video", "preprod.py"), "rb").read() \
        + open(os.path.join(MARKERS, name + ".yaml"), "rb").read() \
        + b"".join(open(f, "rb").read() for f in (os.path.join(MARKERS, name + "_lights.yaml"), os.path.join(MARKERS, "..", "looks.yaml")) if os.path.exists(f))
    secs = info["sections"]; end = secs[-1]["at"] + secs[-1]["dur"]
    cuts = [0] + [round(s["at"] * FPS) for s in secs] + [round(end * FPS), round(float(m["duration"]) * FPS)]
    names = ["head"] + [s["name"] for s in secs] + ["tail"]
    cache = os.path.join(d, "out", ".play"); os.makedirs(cache, exist_ok=True)
    parts, todo = [], []
    for n, f0, f1 in zip(names, cuts[:-1], cuts[1:]):
        if f1 <= f0:
            continue
        key = hashlib.md5(code + json.dumps([n, f0, f1, picks.get(n)], sort_keys=True).encode()).hexdigest()[:12]
        path = os.path.join(cache, f"{n}-{key}.mp4"); parts.append(path)
        if not os.path.exists(path):
            todo.append((n, f0, f1, path))
    PLAY[name] = dict(done=0, total=len(todo), section="")
    for n, f0, f1, path in todo:
        PLAY[name]["section"] = n
        p = subprocess.run(["uv", "run", "--quiet", "--with", "numpy", "--with", "pyyaml", "--with", "pillow", "python", "matte.py", "--labels",
                            "--note", "PICKS", "--preview", "--frames", f"{f0}:{f1}", "--out", path], cwd=d, capture_output=True, text=True)
        if p.returncode:
            PLAY.pop(name, None); raise RuntimeError(p.stderr[-1500:])
        PLAY[name]["done"] += 1
    lst = os.path.join(cache, "list.txt"); open(lst, "w").write("".join(f"file '{x}'\n" for x in parts))
    out = os.path.join(d, "out", "play.mp4"); cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst]
    audio = bounce(name, d)
    if audio:
        cmd += ["-i", audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    subprocess.run(cmd + ["-c:v", "copy", "-movflags", "+faststart", out], check=True)
    for f in os.listdir(cache):                                   # drop parts no longer used
        if f.endswith(".mp4") and os.path.join(cache, f) not in parts:
            os.remove(os.path.join(cache, f))
    PLAY.pop(name, None)
    return out, len(todo)


def render(name, section):
    sec = next(s for s in sections(name)["sections"] if s["name"] == section)
    d = number_dir(name); out = os.path.join(d, "out", f"pick-{section}.mp4")
    audio = None
    bounces = sorted((os.path.join(dp, f) for dp in [os.path.expanduser(f"~/Documents/Bitwig Studio/Projects/JS_{name.replace('_', '-')}")]
                      if os.path.isdir(dp) for f in os.listdir(dp) if f.endswith(".wav") and " 20" in f), key=os.path.getmtime)
    if os.path.exists(os.path.join(d, "out", "MIX.wav")):
        audio = os.path.join(d, "out", "MIX.wav")
    elif bounces:
        audio = bounces[-1]
    cmd = ["uv", "run", "--quiet", "--with", "numpy", "--with", "pyyaml", "--with", "pillow", "python", "matte.py", "--labels", "--preview",
           "--start", str(max(0.0, sec["at"] - 1.0)), "--seconds", str(sec["dur"] + 2.0), "--out", out]
    if audio:
        cmd += ["--audio", audio, "--note", "PICKS"]
    p = subprocess.run(cmd, cwd=d, capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr[-1500:])
    return out


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json"):
        b = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store" if ctype == "application/json" else "max-age=3600"); self.end_headers(); self.wfile.write(b)

    def file(self, path, ctype):
        if not os.path.isfile(path):
            return self.send(404, {"error": "not found"})
        size = os.path.getsize(path); rng = self.headers.get("Range"); CHUNK = 8 << 20
        with open(path, "rb") as fh:
            if rng and (m := re.match(r"bytes=(\d*)-(\d*)", rng)):
                a = int(m[1] or 0); z = min(int(m[2]) if m[2] else size - 1, a + CHUNK - 1, size - 1)   # at most 8 MB a request
                self.send_response(206); self.send_header("Content-Range", f"bytes {a}-{z}/{size}")
            else:
                a, z = 0, size - 1; self.send_response(200)
            self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(z - a + 1))
            self.send_header("Accept-Ranges", "bytes"); self.end_headers()
            fh.seek(a); left = z - a + 1
            try:
                while left > 0:                          # streamed, never the whole file in memory
                    b = fh.read(min(1 << 20, left))
                    if not b:
                        break
                    self.wfile.write(b); left -= len(b)
            except (BrokenPipeError, ConnectionResetError):
                pass                                     # the browser stopped reading (seeked, or moved on): normal

    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query); path = unquote(u.path)
        try:
            if path == "/":
                return self.file(os.path.join(HERE, "index.html"), "text/html; charset=utf-8")
            if path == "/api/search":
                return self.send(200, search(q.get("q", [""])[0]))
            if path == "/api/numbers":
                return self.send(200, numbers())
            if path == "/api/library":
                return self.file(os.path.join(LIB, "index.json"), "application/json")
            if m := re.match(r"/api/number/(\w+)$", path):
                return self.send(200, dict(sections(m[1]), picks=load_picks(m[1])))
            if m := re.match(r"/thumb/(.+\.jpg)$", path):
                return self.file(os.path.join(LIB, "thumbs", m[1]), "image/jpeg")
            if m := re.match(r"/preview/(.+)$", path):
                matte = q.get("matte", ["0"])[0] == "1"; thr = float(q.get("thr", ["0.5"])[0])
                return self.file(preview(m[1], matte, thr), "video/mp4")
            if m := re.match(r"/api/play-status/(\w+)$", path):
                return self.send(200, PLAY.get(m[1], {}))
            if m := re.match(r"/render/(\w+)/((?:pick-\w+|play)\.mp4)$", path):
                return self.file(os.path.join(number_dir(m[1]), "out", m[2]), "video/mp4")
            return self.send(404, {"error": "not found"})
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:
            return self.send(500, {"error": str(e)})

    def do_POST(self):
        path = urlparse(self.path).path
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        try:
            if m := re.match(r"/api/picks/(\w+)$", path):
                with LOCK:
                    return self.send(200, {"saved": save_picks(m[1], body.get("picks", {})), "file": picks_path(m[1])})
            if m := re.match(r"/api/play/(\w+)$", path):
                out, n = play(m[1])
                return self.send(200, {"url": f"/render/{m[1]}/play.mp4?t={int(os.path.getmtime(out))}", "rendered": n})
            if m := re.match(r"/api/render/(\w+)$", path):
                out = render(m[1], body["section"])
                return self.send(200, {"url": f"/render/{m[1]}/{os.path.basename(out)}?t={int(os.path.getmtime(out))}"})
            return self.send(404, {"error": "not found"})
        except Exception as e:
            return self.send(500, {"error": str(e)})


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--port", type=int, default=8642); a = ap.parse_args()
    print(f"shot picker: http://localhost:{a.port}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", a.port), H).serve_forever()
