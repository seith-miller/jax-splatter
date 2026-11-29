"""Run one number: the video on the screen, and the lights following it through the console.

    python3 run_number.py rickys_hand                      # play the video fullscreen, lights follow
    python3 run_number.py rickys_hand --from 60            # start a minute in
    python3 run_number.py rickys_hand --no-video           # lights only, on this script's own clock
    python3 run_number.py rickys_hand --window             # video in a window, not fullscreen

run.sh is the way to call it: it makes sure a console is up, on the cable if there is one.

How it stays in time: the video is played by ffplay, which reports where it is in the file several times a
second. Every look change and fog hit in show/markers/<track>_lights.yaml fires when the video gets there -
so pausing (space), or seeking (arrow keys) in the player takes the lights with it. LATENCY nudges the lights
earlier to cover the cable and the fixtures; set it by eye in the room.

On the way out - end of the number, q in the player, or Ctrl-C here - the lights go dark and the fog stops.
"""
import argparse, json, os, re, subprocess, sys, threading, time, urllib.request
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
SHOW = HERE / "show"
CONSOLE = os.environ.get("CONSOLE", "http://127.0.0.1:8730")
LATENCY = float(os.environ.get("LATENCY", "0.05"))     # seconds the lights are sent ahead of the picture
AUDIO = os.environ.get("AUDIO", "DDJ-FLX4")            # the sound card the music goes to, if it is plugged in


def sound_card():
    """The controller, if it is plugged in. Its master out is channels 1-2 and its headphones are 3-4,
    so the stereo mix is sent to both pairs; otherwise the Mac's own output gets plain stereo."""
    try:
        names = subprocess.run(["SwitchAudioSource", "-a", "-t", "output"], capture_output=True, text=True, timeout=3).stdout.splitlines()
    except Exception:
        names = []
    return AUDIO if AUDIO in names else None


def call(method, path, body):
    req = urllib.request.Request(CONSOLE + path, data=json.dumps(body).encode(), method=method,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=2) as r:
            return json.load(r)
    except Exception as err:                            # never let a dropped call stop the number
        print(f"\n  console: {method} {path} failed: {err}")
        return None


class Clock:
    """Where we are in the number. Fed by ffplay's status line, or free-running with --no-video."""
    def __init__(self, start):
        self.pos, self.stamp, self.playing, self.done, self.ready = start, time.monotonic(), True, False, True

    def now(self):
        return self.pos + (time.monotonic() - self.stamp if self.playing else 0.0)

    def feed(self, pos):
        moved = abs(pos - self.pos) > 1e-3
        self.ready = True
        if moved:
            self.pos, self.stamp = pos, time.monotonic()
        self.playing = moved or (time.monotonic() - self.stamp) < 0.5      # a stalled report means paused


def watch(proc, clock):
    buf = b""
    while True:
        chunk = proc.stderr.read(256)
        if not chunk:
            break
        buf += chunk
        parts = re.split(rb"[\r\n]", buf); buf = parts[-1]
        for line in parts[:-1]:
            m = re.match(rb"\s*(-?\d+\.\d+)\s+[AM]-?V", line)   # "  12.34 A-V: -0.012 ..."
            if m:
                clock.feed(float(m.group(1)))
    clock.done = True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("track"); ap.add_argument("--video"); ap.add_argument("--from", dest="start", type=float, default=0.0)
    ap.add_argument("--no-video", action="store_true"); ap.add_argument("--window", action="store_true")
    ap.add_argument("--mute", action="store_true", help="play the video silent (the sound is coming from somewhere else)")
    ap.add_argument("--seconds", type=float, default=0.0, help="stop after this long (testing)")
    a = ap.parse_args()

    doc = yaml.safe_load((SHOW / "markers" / f"{a.track}_lights.yaml").read_text())
    track = doc["track"]
    events = [(float(s["at"]), "look", s["look"], s["name"]) for s in doc["sections"]]
    for c in doc.get("cues") or []:
        if c["name"] == "fog":
            events += [(float(c["at"]), "fog", 1.0, "fog on"), (float(c["at"]) + float(c["dur"]), "fog", 0.0, "fog off")]
    events.sort(key=lambda e: e[0])
    health = None
    try:
        with urllib.request.urlopen(CONSOLE + "/api/health", timeout=2) as r:
            health = json.load(r)
    except Exception:
        sys.exit(f"no console on {CONSOLE} - start one with run.sh")
    print(f"console: {health.get('driver')}" + ("   <-- NO HARDWARE: nothing will light" if "dummy" in str(health.get("driver")) else ""))

    clock = Clock(a.start); proc = None
    if not a.no_video:
        video = Path(a.video) if a.video else sorted((HERE / ".." / ".." / "video" / a.track.replace("_", "-") / "out").glob("*PREPROD-v*.mp4"))[-1]
        print(f"video:   {video.name}")
        card, env = sound_card(), dict(os.environ)
        print(f"sound:   {card + ' (master out + headphones)' if card else 'the Mac default output - ' + AUDIO + ' is not plugged in'}")
        route = []
        if card:
            env["SDL_AUDIO_DEVICE_NAME"] = card
            route = ["-af", "pan=4c|c0=c0|c1=c1|c2=c0|c3=c1"]
        cmd = ["ffplay", "-hide_banner", "-autoexit", "-stats", "-ss", str(a.start)] + ([] if a.window else ["-fs"]) + (["-volume", "0"] if a.mute else []) + route + [str(video)]
        proc = subprocess.Popen(cmd, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, env=env)
        clock.playing = clock.ready = False             # nothing fires until the player reports in
        threading.Thread(target=watch, args=(proc, clock), daemon=True).start()

    def state_at(t):
        look, fog = "dark", 0.0
        for at, kind, val, _ in events:
            if at <= t:
                if kind == "look":
                    look = val
                else:
                    fog = val
        return look, fog

    sent, began, last_print = (None, None), time.monotonic(), 0.0
    try:
        while not clock.done and (proc is None or proc.poll() is None):
            if not clock.ready:
                time.sleep(0.01); continue
            t = clock.now() + LATENCY
            if t >= float(doc["duration"]) or (a.seconds and time.monotonic() - began > a.seconds):
                break
            want = state_at(t)                          # computed from the position, so a seek or a pause just works
            if want[0] != sent[0]:
                call("POST", "/api/look", {"look": want[0], "track": track, "fade": 0})
            if want[1] != sent[1]:
                call("PUT", "/api/params", {"fog": want[1]})
            if want != sent or time.monotonic() - last_print > 0.5:
                beat = t * float(doc["bpm"]) / 60
                print(f"\r  {int(t // 60)}:{t % 60:05.2f}  bar {int(beat // 4) + 1}.{int(beat % 4) + 1}  {want[0]:<20} {'FOG' if want[1] else '   '}", end="", flush=True)
                last_print = time.monotonic()
            sent = want
            time.sleep(0.01)
    except KeyboardInterrupt:
        pass
    finally:
        call("PUT", "/api/params", {"fog": 0.0})
        call("POST", "/api/look", {"look": "dark", "track": track, "fade": 0})
        if proc and proc.poll() is None:
            proc.terminate()
        print("\nout: lights dark, fog off")


if __name__ == "__main__":
    main()
