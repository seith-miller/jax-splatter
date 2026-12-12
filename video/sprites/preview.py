"""A stretch of the sprite chase, driven by a number's MARKS reading, through the tape pass and the glitch filter.

    uv run --with numpy --with pillow --with pyyaml python video/sprites/preview.py \\
        lights/xxxmas/show/marks/rickys_hand.yaml 30 46 out.mp4 [--world chase|track|highway] [--swap night|blood|toxic|ice|pink]
        [--audio mix.wav [--audio-offset 0]]

A PREVIEW, not a take. --audio-offset is where bar 1 falls in the audio file, in seconds."""
import argparse, subprocess
import yaml
import nes, glitch, track, highway, palette
ap = argparse.ArgumentParser(); ap.add_argument("reading"); ap.add_argument("start", type=float); ap.add_argument("dur", type=float); ap.add_argument("out")
ap.add_argument("--world", default="chase", choices=["chase", "track", "highway"]); ap.add_argument("--swap", default="night", choices=list(palette.SWAPS))
ap.add_argument("--audio"); ap.add_argument("--audio-offset", type=float, default=0.0); a = ap.parse_args()
reading = yaml.safe_load(open(a.reading)); events = glitch.from_marks(reading); world = {"chase": nes, "track": track, "highway": highway}[a.world]; show = world.direct(reading)
S, W, H = nes.S, nes.LW * nes.S, nes.LH * nes.S
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-"]
if a.audio: cmd += ["-ss", f"{a.start + a.audio_offset:.3f}", "-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac"]
p = subprocess.Popen(cmd + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", "-t", f"{a.dur}", a.out], stdin=subprocess.PIPE)
for n in range(int(a.dur * 30)):
    t = a.start + n / 30
    lo = glitch.glitch_low(palette.swap(world.low(t, show), a.swap), t, events)
    p.stdin.write(glitch.glitch_big(nes.tape(lo.repeat(S, 0).repeat(S, 1), n), t, n, events).tobytes())
p.stdin.close(); p.wait(); print("wrote", a.out)
