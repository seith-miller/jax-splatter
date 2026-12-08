#!/usr/bin/env python3
"""Trace the cut lines for the lighter's front sticker from the signed avatar (JAX-A006).

The front sticker is the avatar cut to a chunky outline round its splat, with JAX cut
through so the lighter's own colour shows in the letters. This script makes the two
things tools/merch-files.py needs for that, and is only re-run if the avatar changes:

  tools/lighter-cut.json                                    the cut lines, in avatar pixels (1024 grid)
  brand/reference/merch/lighter-stickers/splat-print-art.png  the art to print under them

  python3 tools/lighter-cut-trace.py        # needs Pillow, and ImageMagick's `magick` on the PATH

How the lines are found: the splat is everything that is not the avatar's Night ground,
closed up, fattened by 13 px so thin tendrils survive the knife, and reduced to its one
largest piece. The letters are the bone-white and pink pixels inside the wordmark's box,
with the A's inner triangle filled (a cut-out letter cannot keep an island). In the print
art the letters are painted Night, a few pixels wider than the cut, so a knife that lands
slightly off leaves a dark rim rather than a sliver of white or pink.
"""
import json, pathlib, subprocess, sys, tempfile
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
AVATAR = ROOT / 'brand/reference/key-art/jax-avatar-keyart.png'          # 2048 px
OUT_JSON = ROOT / 'tools/lighter-cut.json'
OUT_ART = ROOT / 'brand/reference/merch/lighter-stickers/splat-print-art.png'
N = 1024                                                                 # the grid the masks are made on
GROUND = 'srgb(5,6,10)'
LETTER_BOX = (285, 375, 730, 675)                                        # where JAX sits, in N-grid pixels
ART_MARGIN = 28                                                          # print this far past the cut box
ART_WIDTH = 900                                                          # print art width in px (about 900 dpi at 1 in)

def sh(cmd): subprocess.run(cmd, shell=True, check=True)

def loops(mask):
    """Closed boundary loops of a 1-bit mask, as lists of grid corners, following the pixel edges."""
    w, h = mask.size; px = mask.load()
    def on(x, y): return 0 <= x < w and 0 <= y < h and px[x, y] > 127
    nxt = {}
    for y in range(h):
        for x in range(w):
            if not on(x, y): continue
            if not on(x, y - 1): nxt.setdefault((x, y), []).append((x + 1, y))          # top edge, left to right
            if not on(x + 1, y): nxt.setdefault((x + 1, y), []).append((x + 1, y + 1))  # right edge, downwards
            if not on(x, y + 1): nxt.setdefault((x + 1, y + 1), []).append((x, y + 1))  # bottom edge, right to left
            if not on(x - 1, y): nxt.setdefault((x, y + 1), []).append((x, y))          # left edge, upwards
    out = []
    while nxt:
        start = next(iter(nxt)); loop = [start]; cur = start
        while True:
            ends = nxt[cur]; end = ends.pop()
            if not ends: del nxt[cur]
            if end == start: break
            loop.append(end); cur = end
        out.append(loop)
    return out

def area(loop):
    return abs(sum(loop[i][0] * loop[(i + 1) % len(loop)][1] - loop[(i + 1) % len(loop)][0] * loop[i][1] for i in range(len(loop)))) / 2

def simplify(loop, eps):
    """Ramer-Douglas-Peucker on a closed loop, split at its two most distant corners."""
    def rdp(pts):
        if len(pts) < 3: return pts
        (x1, y1), (x2, y2) = pts[0], pts[-1]; dx, dy = x2 - x1, y2 - y1; d = (dx * dx + dy * dy) ** 0.5 or 1.0
        best, bi = 0.0, 0
        for i in range(1, len(pts) - 1):
            dist = abs(dy * (pts[i][0] - x1) - dx * (pts[i][1] - y1)) / d
            if dist > best: best, bi = dist, i
        if best <= eps: return [pts[0], pts[-1]]
        return rdp(pts[:bi + 1])[:-1] + rdp(pts[bi:])
    sys.setrecursionlimit(100000)
    a = 0; b = max(range(len(loop)), key=lambda i: (loop[i][0] - loop[0][0]) ** 2 + (loop[i][1] - loop[0][1]) ** 2)
    return rdp(loop[a:b + 1])[:-1] + rdp(loop[b:] + [loop[0]])[:-1]

def main():
    tmp = pathlib.Path(tempfile.mkdtemp()); av = tmp / 'av.png'; splat = tmp / 'splat.png'; let = tmp / 'letters.png'; let0 = tmp / 'l0.png'
    sh('magick "%s" -resize %dx%d "%s"' % (AVATAR, N, N, av))
    sh('magick "%s" -fuzz 9%% -transparent "%s" -alpha extract -morphology Close Disk:9 -morphology Open Disk:4 -morphology Dilate Disk:13 '
       '-define connected-components:area-threshold=30000 -define connected-components:mean-color=true -connected-components 8 '
       '-blur 0x5 -threshold 50%% "%s"' % (av, GROUND, splat))
    x0, y0, x1, y1 = LETTER_BOX
    sh('magick "%s" \\( +clone -fuzz 16%% -fill white -opaque "#f2efe8" -fill black +opaque white \\) '
       '\\( -clone 0 -fuzz 17%% -fill white -opaque "#ea3e86" -fill black +opaque white \\) -delete 0 -compose Lighten -composite '
       '\\( -size %dx%d xc:black -fill white -draw "rectangle %d,%d %d,%d" \\) -compose Multiply -composite '
       '-morphology Open Disk:2.5 -morphology Close Disk:3 "%s"' % (av, N, N, x0, y0, x1, y1, let0))
    sh('magick "%s" -bordercolor black -border 1 -fill red -draw "color 0,0 floodfill" -fill white +opaque red -fill black -opaque red '
       '-shave 1x1 -morphology Dilate Disk:1.5 "%s"' % (let0, let))

    outer = max(loops(Image.open(splat).convert('L')), key=area)
    letters = sorted(loops(Image.open(let).convert('L')), key=area, reverse=True)[:3]
    letters.sort(key=lambda l: min(p[0] for p in l))                     # J, A, X left to right
    xs = [p[0] for p in outer]; ys = [p[1] for p in outer]; box = [min(xs), min(ys), max(xs), max(ys)]
    data = {'grid': N, 'box': box, 'splat': simplify(outer, 1.2), 'letters': [simplify(l, 1.1) for l in letters], 'art_margin': ART_MARGIN}
    OUT_JSON.write_text(json.dumps(data, separators=(',', ':')) + '\n')

    # print art: the full-resolution avatar, letters painted Night a little wider than the cut, cropped to the cut box plus a margin
    k = 2048 // N; m = ART_MARGIN; cx, cy = (box[0] - m) * k, (box[1] - m) * k; cw, ch = (box[2] - box[0] + 2 * m) * k, (box[3] - box[1] + 2 * m) * k
    OUT_ART.parent.mkdir(parents=True, exist_ok=True)
    sh('magick "%s" \\( -size 2048x2048 xc:"#05060a" \\) \\( "%s" -morphology Dilate Disk:4 -resize 2048x2048 \\) -compose Over -composite '
       '-crop %dx%d+%d+%d +repage -resize %dx -strip "%s"' % (AVATAR, let, cw, ch, cx, cy, ART_WIDTH, OUT_ART))
    print('cut box %s · splat %d points · letters %s points · art %s' % (box, len(data['splat']), [len(l) for l in data['letters']], OUT_ART.name))

if __name__ == '__main__':
    main()
