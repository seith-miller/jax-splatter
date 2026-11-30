"""Cut a hand out of a locked-off webcam clip as a mask: clean-plate difference AND skin colour."""
import sys, cv2, numpy as np
from pathlib import Path
src, out, t_plate0, t_plate1, t0, t1 = sys.argv[1], Path(sys.argv[2]), *map(float, sys.argv[3:7])
out.mkdir(parents=True, exist_ok=True)
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
def grab(t):
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * fps))); ok, f = cap.read(); return f if ok else None
plate = np.median(np.stack([grab(t) for t in np.arange(t_plate0, t_plate1, 0.15)]), axis=0).astype(np.uint8)
plate_lab = cv2.cvtColor(cv2.GaussianBlur(plate, (5, 5), 0), cv2.COLOR_BGR2LAB).astype(np.float32)
cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t0 * fps)))
n = int(round((t1 - t0) * fps)); stats = []
k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)); k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
for i in range(n):
    ok, f = cap.read()
    if not ok: break
    lab = cv2.cvtColor(cv2.GaussianBlur(f, (5, 5), 0), cv2.COLOR_BGR2LAB).astype(np.float32)
    d = lab - plate_lab
    chroma = np.hypot(d[..., 1], d[..., 2])                # colour change (a hand is redder than a wall; a shadow is not)
    redder = d[..., 1] > 4.0                                # toward red/magenta in a*
    mask = ((chroma > 7.0) & redder) | ((np.abs(d[..., 0]) > 28) & redder)
    m = (mask * 255).astype(np.uint8)
    m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, k_open), cv2.MORPH_CLOSE, k_close)
    num, lbl, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros_like(m)
    if num > 1:
        big = st[1:, cv2.CC_STAT_AREA].max()
        for c in range(1, num):                             # the hand and anything nearly its size (a wrist split off)
            if st[c, cv2.CC_STAT_AREA] >= max(1500, 0.25 * big): keep[lbl == c] = 255
    cnts, _ = cv2.findContours(keep, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filled = np.zeros_like(keep); cv2.drawContours(filled, cnts, -1, 255, cv2.FILLED)   # no holes inside a silhouette
    filled = cv2.GaussianBlur(filled, (5, 5), 0)
    cv2.imwrite(str(out / f"m_{i:05d}.png"), filled)
    ys, xs = np.nonzero(filled > 127)
    stats.append((i / fps + t0, len(xs), xs.min() if len(xs) else -1, xs.max() if len(xs) else -1, ys.min() if len(ys) else -1))
import json; json.dump(stats, open(out / "stats.json", "w"), default=int)
print(len(stats), "frames;", "x range", min(s[2] for s in stats if s[1]), max(s[3] for s in stats if s[1]))
