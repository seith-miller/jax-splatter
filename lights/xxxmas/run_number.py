"""Run one number: the video on the screen, and the lights following it through the console.

    python3 run_number.py rickys_hand                      # play the video fullscreen, lights follow
    python3 run_number.py rickys_hand --from 60            # start a minute in
    python3 run_number.py rickys_hand --no-video           # lights only, on this script's own clock
    python3 run_number.py rickys_hand --window             # video in a window, not fullscreen

    python3 run_number.py rickys_hand --follow bitwig      # Bitwig is the master: it plays the sound (and
                                                           # runs the live vocal effects); the picture and
                                                           # the lights chase its transport
    python3 run_number.py rickys_hand --follow bitwig --bitwig-bar 97   # this number starts at bar 97 of the session

run.sh is the way to call it: it makes sure a console is up, on the cable if there is one.

Following Bitwig: the runner asks the Bitwig Bridge where the transport is ten times a second and runs its
own clock between answers. Lights follow that clock directly. The picture is a silent mpv that stays open
for the whole number: paused on its frame while Bitwig is stopped, seeked exactly when Bitwig starts or
jumps, and then held on the transport by nudging its speed a few percent - so the screen never drops to
the desktop and never restarts. (Without mpv it falls back to restarting ffplay, which is rough.)

How it stays in time: the video is played by ffplay, which reports where it is in the file several times a
second. Every look change and fog hit in show/markers/<track>_lights.yaml fires when the video gets there -
so pausing (space), or seeking (arrow keys) in the player takes the lights with it. LATENCY nudges the lights
earlier to cover the cable and the fixtures; set it by eye in the room.

On the way out - end of the number, q in the player, or Ctrl-C here - the lights go dark and the fog stops.
"""
import argparse, json, os, re, shlex, shutil, socket, subprocess, sys, tempfile, threading, time, urllib.request
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
SHOW = HERE / "show"
CONSOLE = os.environ.get("CONSOLE", "http://127.0.0.1:8730")
LATENCY = float(os.environ.get("LATENCY", "0.05"))     # seconds the lights are sent ahead of the picture
VIDEO_LEAD = float(os.environ.get("VIDEO_LEAD", "0.35"))   # following Bitwig: how far ahead the player is started
RESYNC = float(os.environ.get("RESYNC", "0.25"))           # ...and how far it may drift before it is restarted
BRIDGE_REPO = Path(os.environ.get("BITWIG_BRIDGE", "~/Code/bitwig-bridge")).expanduser()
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


class Report:
    """Tell the console where the number is, so the pre-visualization's screen plays the same frame.
    The console counts on by itself between reports: one on every start, stop or jump, and one a second."""
    def __init__(self, fps=30):
        self.fps, self.last, self.at = fps, None, 0.0

    def __call__(self, t, playing, force=False):
        now = time.monotonic()
        if force or playing != self.last or now - self.at > 1.0:
            call("PUT", "/api/transport", {"track_id": 1, "frame": int(max(0.0, t) * self.fps), "fps": self.fps, "playing": bool(playing)})
            self.last, self.at = playing, now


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


class BitwigClock:
    """Where Bitwig's transport is, in this number's seconds. Polled, and free-running between polls.

    `start_bar` is the bar of the Bitwig session where this number's bar 1 sits, so one session can hold
    the whole set. Time before the number is negative; the runner treats that as "not on yet".
    """
    def __init__(self, bpm, start_bar=1, poll=0.1, fetch=None):
        self.bpm, self.offset_beats, self.poll = float(bpm), (start_bar - 1) * 4.0, poll
        self.pos, self.stamp, self.playing, self.ready, self.done, self.error = 0.0, time.monotonic(), False, False, False, None
        self.jumped = 0                                   # counts transport jumps, so the picture can re-seek
        self._fetch = fetch or self._bridge()
        threading.Thread(target=self._run, daemon=True).start()

    def _bridge(self):
        sys.path.insert(0, str(BRIDGE_REPO))
        from bitwig_bridge import Bridge                  # the Bitwig Bridge's own client
        bridge = Bridge(timeout=1.0)
        return lambda: bridge.call("transport")

    def now(self):
        return self.pos + (time.monotonic() - self.stamp if self.playing else 0.0)

    def _run(self):
        while not self.done:
            a = time.monotonic()
            try:
                info = self._fetch()
            except Exception as err:                      # Bitwig closed, bridge off: hold still and say so
                self.error, self.playing = str(err) or type(err).__name__, False
                time.sleep(0.5); continue
            b = time.monotonic()
            pos = (float(info["position_beats"]) - self.offset_beats) * 60.0 / self.bpm
            playing = bool(info["playing"])
            mid = (a + b) / 2                             # the answer describes the middle of the round trip
            expected = self.pos + (mid - self.stamp if self.playing else 0.0)
            if self.ready and (playing != self.playing or abs(pos - expected) > 0.15):
                self.jumped += 1
            self.pos, self.stamp, self.playing, self.ready, self.error = pos, mid, playing, True, None
            time.sleep(max(0.0, self.poll - (time.monotonic() - a)))


class Mpv:
    """A silent mpv the runner steers over its control socket: pause, exact seek, speed.

    It opens paused on the first frame and stays open, so there is always a picture on the projector.
    MPV_ARGS adds arguments (e.g. --vo=null to test with no window, --screen=1 to pick the projector).
    """
    def __init__(self, video, window=False):
        self.sock_path = os.path.join(tempfile.mkdtemp(prefix="xxxmas-mpv-"), "ctl")
        cmd = ["mpv", "--no-audio", "--pause", "--keep-open=always", "--hr-seek=yes", "--no-osc", "--no-terminal",
               "--really-quiet", "--force-window=immediate", "--cursor-autohide=always", "--no-input-default-bindings",
               f"--input-ipc-server={self.sock_path}"] + ([] if window else ["--fs"]) \
              + shlex.split(os.environ.get("MPV_ARGS", "")) + [str(video)]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.sock, self.buf, self.rid = None, b"", 0
        for _ in range(100):                               # the socket appears once mpv is up
            if os.path.exists(self.sock_path):
                try:
                    self.sock = socket.socket(socket.AF_UNIX); self.sock.connect(self.sock_path); break
                except OSError:
                    self.sock = None
            time.sleep(0.05)
        if self.sock is None:
            raise SystemExit("mpv did not open its control socket")
        self.sock.settimeout(0.5)
        self.paused, self.speed = True, 1.0
        for _ in range(100):                               # ...and the file is loaded once it has a position
            if self.pos() is not None:
                break
            time.sleep(0.05)

    def alive(self):
        return self.proc.poll() is None

    def cmd(self, *args):
        """Send one command and wait for ITS reply (mpv also volunteers events on the same socket)."""
        self.rid += 1
        try:
            self.sock.sendall(json.dumps({"command": list(args), "request_id": self.rid}).encode() + b"\n")
            deadline = time.monotonic() + 0.5
            while time.monotonic() < deadline:
                while b"\n" in self.buf:
                    line, self.buf = self.buf.split(b"\n", 1)
                    msg = json.loads(line)
                    if msg.get("request_id") == self.rid:
                        return msg.get("data") if msg.get("error") == "success" else None
                self.buf += self.sock.recv(65536)
        except (OSError, ValueError):
            pass
        return None

    def pos(self):
        return self.cmd("get_property", "time-pos")

    def seek(self, t):
        self.cmd("seek", max(0.0, t), "absolute+exact")

    def pause(self, on):
        if on != self.paused:
            self.cmd("set_property", "pause", bool(on)); self.paused = on

    def set_speed(self, v):
        v = round(v, 3)
        if v != self.speed:
            self.cmd("set_property", "speed", v); self.speed = v

    def close(self):
        try:
            self.cmd("quit")
        except Exception:
            pass
        if self.proc.poll() is None:
            self.proc.terminate()


class SimClock(BitwigClock):
    """A stand-in transport for testing the follow path with no Bitwig: plays from `start`, and can be
    told to stop, play or jump."""
    def __init__(self, bpm, start=0.0):
        self.t0, self.at, self.on = time.monotonic(), start, True
        super().__init__(bpm, fetch=self._sim)

    def _sim(self):
        t = self.at + (time.monotonic() - self.t0 if self.on else 0.0)
        return {"position_beats": t * self.bpm / 60.0, "playing": self.on}

    def set(self, playing=None, at=None):
        t = self.at + (time.monotonic() - self.t0 if self.on else 0.0)
        self.at, self.t0 = (t if at is None else at), time.monotonic()
        if playing is not None:
            self.on = playing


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
    ap.add_argument("--follow", choices=["bitwig", "sim"], help="chase an outside transport instead of the video player")
    ap.add_argument("--bitwig-bar", type=int, default=1, help="the bar of the Bitwig session where this number starts")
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

    def state_at(t):
        look, fog = "dark", 0.0
        for at, kind, val, _ in events:
            if at <= t:
                if kind == "look":
                    look = val
                else:
                    fog = val
        return look, fog

    def find_video():
        return Path(a.video) if a.video else sorted((HERE / ".." / ".." / "video" / a.track.replace("_", "-") / "out").glob("*PREPROD-v*.mp4"))[-1]

    if a.follow:
        return follow(a, doc, track, state_at, None if a.no_video else find_video())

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

    sent, began, last_print, report = (None, None), time.monotonic(), 0.0, Report()
    try:
        while not clock.done and (proc is None or proc.poll() is None):
            if not clock.ready:
                time.sleep(0.01); continue
            t = clock.now() + LATENCY
            if t >= float(doc["duration"]) or (a.seconds and time.monotonic() - began > a.seconds):
                break
            want = state_at(t)                          # computed from the position, so a seek or a pause just works
            report(clock.now(), clock.playing)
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
        report(0.0, False, force=True)
        call("PUT", "/api/params", {"fog": 0.0})
        call("POST", "/api/look", {"look": "dark", "track": track, "fade": 0})
        if proc and proc.poll() is None:
            proc.terminate()
        print("\nout: lights dark, fog off")


def follow(a, doc, track, state_at, video):
    """Chase an outside transport: lights from its clock, a silent picture started and re-seeked to match."""
    bpm, duration = float(doc["bpm"]), float(doc["duration"])
    clock = SimClock(bpm, a.start) if a.follow == "sim" else BitwigClock(bpm, a.bitwig_bar)
    print(f"following: {'a simulated transport' if a.follow == 'sim' else 'Bitwig, number starts at bar ' + str(a.bitwig_bar)}")
    print(f"video:   {video.name + ' (silent - the sound is Bitwig)' if video else 'none'}")
    proc = vclock = None
    mpv = Mpv(video, a.window) if video and shutil.which("mpv") and not os.environ.get("NO_MPV") else None
    if video:
        print(f"player:  {'mpv, steered (stays open; paused while the transport is stopped)' if mpv else 'ffplay, restarted to match (rough) - install mpv'}")
    seek_cost, locked_at, last_poll = 0.15, 0.0, 0.0     # mpv: how long an exact seek takes; learned as it goes
    lead, started, settled, tries, seen_jump = VIDEO_LEAD, 0.0, 0.0, 0, 0
    sent, began, last_print, said, shown = (None, None), time.monotonic(), 0.0, None, None
    report, told_jump = Report(), 0

    def stop_video():
        nonlocal proc, vclock
        if proc and proc.poll() is None:
            proc.terminate()
        proc = vclock = None

    def start_video(t):
        nonlocal proc, vclock, started, settled
        stop_video()
        cmd = ["ffplay", "-hide_banner", "-autoexit", "-stats", "-an", "-ss", f"{max(0.0, t + lead):.3f}"] + ([] if a.window else ["-fs"]) + [str(video)]
        proc = subprocess.Popen(cmd, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL)
        vclock = Clock(0.0); vclock.playing = vclock.ready = False
        threading.Thread(target=watch, args=(proc, vclock), daemon=True).start()
        started = settled = time.monotonic()

    try:
        while True:
            if a.seconds and time.monotonic() - began > a.seconds:
                break
            if not clock.ready:
                if clock.error and clock.error != said:
                    said = clock.error; print(f"\n  waiting for the transport: {said}")
                time.sleep(0.05); continue
            pos = clock.now()
            on = clock.playing and 0.0 <= pos < duration
            t = pos + LATENCY
            want = state_at(t) if 0.0 <= pos < duration else ("dark", 0.0)   # parked inside the number: its look holds
            if not clock.playing:
                want = (want[0], 0.0)                     # a parked transport holds its look, but never the fog
            report(min(max(pos, 0.0), duration), on, force=clock.jumped != told_jump); told_jump = clock.jumped
            if want[0] != sent[0]:
                call("POST", "/api/look", {"look": want[0], "track": track, "fade": 0})
            if want[1] != sent[1]:
                call("PUT", "/api/params", {"fog": want[1]})
            drift = None
            if mpv:
                jumped = clock.jumped != seen_jump; seen_jump = clock.jumped
                inside = 0.0 <= pos < duration
                if not on:
                    mpv.pause(True); mpv.set_speed(1.0)
                    if jumped or time.monotonic() - last_poll > 0.5:      # parked: show the frame it is parked on
                        last_poll = time.monotonic()
                        here = mpv.pos()
                        target = min(max(pos, 0.0), duration - 0.05) if inside else 0.0
                        if here is None or abs(here - target) > 0.04:
                            mpv.seek(target)
                elif mpv.paused or jumped:
                    t_seek = time.monotonic()
                    mpv.seek(clock.now() + seek_cost)            # aim where the transport will be when it lands
                    mpv.pause(False)
                    landed = mpv.pos()                           # returns once the seek is done
                    took = time.monotonic() - t_seek
                    seek_cost = min(1.0, 0.5 * seek_cost + 0.5 * took)
                    locked_at = last_poll = time.monotonic()
                elif time.monotonic() - last_poll > 0.1:
                    last_poll = time.monotonic()
                    here = mpv.pos()
                    if here is not None:
                        drift = here - clock.now()
                        if abs(drift) > 0.5:                     # far off: jump, do not crawl
                            mpv.seek(clock.now() + seek_cost); mpv.set_speed(1.0)
                        else:                                    # close: lean on the speed until it sits on the transport
                            mpv.set_speed(max(0.9, min(1.1, 1.0 - 0.6 * drift)) if abs(drift) > 0.008 else 1.0)
                        shown = drift
                if drift is None:
                    drift = shown if on else None
            elif video:
                jumped = clock.jumped != seen_jump; seen_jump = clock.jumped
                if not on:
                    stop_video()
                elif proc is None or proc.poll() is not None or jumped:
                    start_video(pos)
                elif vclock.ready and vclock.playing and time.monotonic() - settled > 0.6:
                    drift = vclock.now() - clock.now()
                    if abs(drift) > (0.05 if tries < 2 else RESYNC):
                        # The player takes seconds to open, and how long is only known by watching it.
                        # Learn its start-up time from the drift and start it again that much further
                        # ahead; twice is enough to land it, after that only a real slip restarts it.
                        lead = max(0.0, min(8.0, lead - drift)); tries += 1; start_video(clock.now())
                elif vclock.ready and not vclock.playing:
                    settled = time.monotonic()
            if want != sent or time.monotonic() - last_print > 0.5:
                beat = max(0.0, t) * bpm / 60
                where = f"{int(max(0, t) // 60)}:{max(0, t) % 60:05.2f}  bar {int(beat // 4) + 1}.{int(beat % 4) + 1}" if pos >= 0 else f"{-pos:6.1f}s before the number"
                print(f"\r  {'PLAY' if clock.playing else 'STOP'}  {where}  {want[0]:<20} {'FOG' if want[1] else '   '}"
                      + (f"  picture {drift * 1000:+5.0f} ms" if drift is not None else " " * 20), end="", flush=True)
                last_print = time.monotonic()
            sent = want
            time.sleep(0.01)
    except KeyboardInterrupt:
        pass
    finally:
        clock.done = True
        stop_video()
        if mpv:
            mpv.close()
        report(0.0, False, force=True)
        call("PUT", "/api/params", {"fog": 0.0})
        call("POST", "/api/look", {"look": "dark", "track": track, "fade": 0})
        print("\nout: lights dark, fog off")


if __name__ == "__main__":
    main()
