"""Masks -> silhouette frames: Night-black hand with a One-Sheet edge, on a transparent 1440x1080 canvas,
the clip's full width kept and its bottom edge on the canvas's bottom edge (the arm comes up from below)."""
import sys, cv2, numpy as np
from pathlib import Path
mask_dir, out_dir, t_src0, a, b = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
out_dir.mkdir(parents=True, exist_ok=True)
NIGHT, SHEET = (0x0A, 0x06, 0x05), (0xE9, 0xEF, 0xF2)      # BGR of #05060A and #F2EFE9
W, H, h = 1440, 1080, 810
edge = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)); tidy = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
for k, i in enumerate(range(int(round((a - t_src0) * 30)), int(round((b - t_src0) * 30)))):
    m = cv2.imread(str(mask_dir / f"m_{i:05d}.png"), cv2.IMREAD_GRAYSCALE)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, tidy)                      # shave stray spurs
    m = cv2.resize(m, (W, h), interpolation=cv2.INTER_CUBIC)
    full = np.zeros((H, W), np.uint8); full[H - h:] = m
    full = cv2.GaussianBlur(full, (7, 7), 0)
    rim = cv2.GaussianBlur(cv2.dilate(full, edge), (5, 5), 0)
    fill = full.astype(np.float32)[..., None] / 255
    alpha = np.maximum(rim, full)
    rgb = np.array(SHEET, np.float32) * (1 - fill) + np.array(NIGHT, np.float32) * fill
    cv2.imwrite(str(out_dir / f"s_{k:05d}.png"), np.dstack([rgb.astype(np.uint8), alpha]))
print(k + 1, "frames")
