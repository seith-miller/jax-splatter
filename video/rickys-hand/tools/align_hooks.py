"""Find every "Ricky's hand" by lining the lyric sheet up against the isolated vocal (forced alignment).

The words and their order come from record-producer-hq's chart (which line is sung where) and lyric slots; the
audio is the vocal stem on the project's grid. Each section is aligned on its own stretch of audio, so a part
with no written words (the outro shouting) cannot drag the others off. Prints every hook with its time, bar and
the aligner's confidence, and writes hooks.json. It does NOT touch the markers: Jax's ear decides.

    uv run --with torch --with torchaudio --with pyyaml --with soundfile python align_hooks.py
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np, torch, torchaudio, yaml

HQ = Path("~/Code/record-producer-hq/sessions/rickys-hand").expanduser()
VOX = Path("~/Documents/Bitwig Studio/Projects/JS_rickys-hand/aligned/01 Vocals.wav").expanduser()
MARKERS = Path(__file__).resolve().parents[3] / "lights" / "xxxmas" / "show" / "markers" / "rickys_hand.yaml"

slots = {int(m.group(1)): m.group(2) for m in (re.match(r"\s*(\d+)\.\s+(.*)", l) for l in (HQ / "lyrics-src.txt").read_text().splitlines()) if m}
sections, cur = {}, None
for line in (HQ / "chart.md").read_text().split("## Lyrics", 1)[1].splitlines():
    h = re.match(r"\[(\w+) ·", line)
    if h:
        cur = h.group(1); sections[cur] = []
    elif cur and line.startswith("VOX"):
        body = line.split(":", 1)[1].strip()
        n = re.match(r"(\d+)\.", body)
        sections[cur].append(("line", slots.get(int(n.group(1)), "")) if n else ("hook", body))

m = yaml.safe_load(MARKERS.read_text()); secs = m["sections"]; bar = 240.0 / m["bpm"]
sr = 16000
audio = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(VOX), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
bundle = torchaudio.pipelines.MMS_FA
model, tok, aligner = bundle.get_model(), bundle.get_tokenizer(), bundle.get_aligner()
norm = lambda w: re.sub(r"[^a-z']", "", w.lower().replace("’", "'"))
out = []
for i, s in enumerate(secs):
    items = sections.get(s["name"]) or []
    words, tags = [], []
    for kind, text in items:
        for k, w in enumerate(w for w in map(norm, text.split()) if w):
            words.append(w); tags.append("hook" if kind == "hook" and k == 0 else "")
    if not words:
        continue
    t0 = s["at"] - 0.5; t1 = (secs[i + 1]["at"] if i + 1 < len(secs) else m["duration"])
    wav = torch.from_numpy(audio[int(t0 * sr):int(t1 * sr)].copy())[None]
    with torch.inference_mode():
        em, _ = model(wav)
        spans = aligner(em[0], tok(words))
    ratio = wav.shape[1] / em.shape[1] / sr
    for w, tag, sp in zip(words, tags, spans):
        if tag:
            t = t0 + sp[0].start * ratio; beats = t / (bar / 4)
            out.append({"section": s["name"], "at": round(t, 3), "bar": int(beats // 4) + 1, "beat": round(beats % 4 + 1, 2),
                        "score": round(float(np.mean([x.score for x in sp])), 2)})
json.dump(out, open(Path(__file__).with_name("hooks.json"), "w"), indent=1)
for h in out:
    print(f"{h['section']:6} {h['at']:8.2f}s  bar {h['bar']:>2}.{h['beat']:<5} score {h['score']}")
print(len(out), "hooks")
