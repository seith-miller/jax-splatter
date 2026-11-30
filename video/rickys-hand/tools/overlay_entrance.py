"""Give a rendered overlay take its entrance: everything fades in together while pushing toward the camera,
keeps drifting in very slightly, and fades out. Deterministic - a transform of finished frames."""
import sys, cv2, numpy as np
from pathlib import Path
src, dst = Path(sys.argv[1]), Path(sys.argv[2]); dst.mkdir(parents=True, exist_ok=True)
FPS, FADE_IN, PUSH, FADE_OUT = 30.0, 0.30, 0.50, 0.25
Z0, Z1, Z2 = 0.84, 1.00, 1.04            # scale at the first frame, at the end of the push, at the last frame
files = sorted(src.glob("f_*.png")); n = len(files)
for k, f in enumerate(files):
    t, T = k / FPS, (n - 1) / FPS
    if t < PUSH:
        u = t / PUSH; z = Z0 + (Z1 - Z0) * (1 - (1 - u) ** 3)          # ease out: fast at first, settling
    else:
        z = Z1 + (Z2 - Z1) * ((t - PUSH) / max(T - PUSH, 1e-6))
    a = min(1.0, t / FADE_IN) * min(1.0, max(0.0, (T - t) / FADE_OUT))
    im = cv2.imread(str(f), cv2.IMREAD_UNCHANGED).astype(np.float32)
    h, w = im.shape[:2]
    im[..., :3] *= im[..., 3:4] / 255.0                                   # premultiply, so scaling leaves no dark fringe
    M = np.array([[z, 0, (1 - z) * w / 2], [0, z, (1 - z) * h / 2]], np.float32)
    im = cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    al = im[..., 3:4]
    im[..., :3] = np.where(al > 0, im[..., :3] * 255.0 / np.maximum(al, 1e-3), 0)
    im[..., 3] *= a
    cv2.imwrite(str(dst / f.name), np.clip(im, 0, 255).astype(np.uint8))
print(n, "frames")
