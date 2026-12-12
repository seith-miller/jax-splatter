"""Model -> sprite. Two renders of the same view: `flat` (each material a pure key colour) says WHAT every pixel is,
`light` (all one grey, studio lit) says how bright. Each sprite pixel takes the material that matters most in its block
(teeth and muscle beat fur once they fill a fifth of it), then one of that material's swatch tones by brightness."""
import numpy as np
from PIL import Image
KEY = {"bone": (0, 1, 0), "red": (1, 0, 0), "fur": (0, 0, 1), "nose": (1, 0, 1)}
TONES = {"fur": ("I", "Y", "G"), "bone": ("Y", "T", "W"), "red": ("N", "R", "R"), "nose": ("N", "I", "Y")}
CUT = {"fur": (0.40, 0.62), "bone": (0.30, 0.60), "red": (0.25, 0.9), "nose": (0.45, 0.75)}

def spriteize(base, width, flip=False, sub=6, rim="B", heal=False):
    fl = Image.open(base + "-flat.png").convert("RGBA"); li = Image.open(base + "-light.png").convert("RGBA")
    box = fl.getbbox(); fl, li = fl.crop(box), li.crop(box)
    if flip: fl, li = fl.transpose(Image.FLIP_LEFT_RIGHT), li.transpose(Image.FLIP_LEFT_RIGHT)
    h = round(fl.height * width / fl.width)
    F = np.asarray(fl.resize((width * sub, h * sub), Image.NEAREST)).astype(np.float32) / 255
    L = np.asarray(li.resize((width * sub, h * sub), Image.LANCZOS).convert("L")).astype(np.float32) / 255
    g = [["."] * width for _ in range(h)]
    for y in range(h):
        for x in range(width):
            f = F[y * sub:(y + 1) * sub, x * sub:(x + 1) * sub].reshape(-1, 4); l = L[y * sub:(y + 1) * sub, x * sub:(x + 1) * sub].reshape(-1)
            on = f[:, 3] > 0.5
            if on.mean() < 0.5: continue
            share = {k: float((np.abs(f[on, :3] - np.array(c)).sum(1) < 0.6).mean()) for k, c in KEY.items()}
            k = ("nose" if share["nose"] >= 0.4 else "fur") if heal else "bone" if share["bone"] >= 0.2 else "red" if share["red"] >= 0.25 else "nose" if share["nose"] >= 0.4 else "fur"
            v = float(l[on].mean()); lo, hi = CUT[k]
            g[y][x] = TONES[k][0 if v < lo else 1 if v < hi else 2]
    if rim:
        for y in range(h):
            for x in range(width):
                if g[y][x] in TONES["fur"] and (y == 0 or g[y - 1][x] == "."): g[y][x] = rim
    return ["".join(r) for r in g]
