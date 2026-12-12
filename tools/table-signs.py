#!/usr/bin/env python3
"""The merch table kit: item cards, house signs, the price board, the banner,
the mailing list sheet, SOLD OUT stickers, the table layout drawing, and the
HAVE YOU SEEN THIS MAN? pieces (poster, sighting report, investigator card),
and the disloyalty card with its JAXED stickers.

Reads merch/line.json (the one source for the line) and writes print-ready SVGs
in real inches to brand/reference/merch/table/, plus merch/catalogue.md. Text is
outlined (Bebas Neue; Pathway Gothic One for the wordmark), so nothing depends
on an installed font. Colours are the signed swatch (JAX-A001) only.

  .venv/bin/python tools/table-signs.py        # needs fonttools, uharfbuzz, qrcode
  ... --units DIR                              # also write each card alone, for a review page

Table kit, not releases, except the banner (candidate A014). Nothing here is
signed; the directory README says so.
"""
import importlib.util, json, pathlib, sys
from fontTools.pens.svgPathPen import SVGPathPen

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
_spec = importlib.util.spec_from_file_location('merch_files', HERE / 'merch-files.py')
mf = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(mf)

OUT = ROOT / 'brand/reference/merch/table'
LINE = json.loads((ROOT / 'merch/line.json').read_text())
NIGHT, WHITE, BONE, PINK, SHEET, STATIC = mf.NIGHT, mf.BONE_WHITE, mf.BONE, mf.PINK, mf.SHEET, mf.STATIC
BLOOD = '#c70f38'
BEBAS = mf.BEBAS
TRACK = 0.04
UNITS = pathlib.Path(sys.argv[sys.argv.index('--units') + 1]) if '--units' in sys.argv else None

# ------------------------------------------------------------------ text
_glyphs = {}
def _d(name):
    if name not in _glyphs:
        pen = SVGPathPen(BEBAS.gs); BEBAS.gs[name].draw(pen); _glyphs[name] = pen.getCommands()
    return _glyphs[name]

def _shape(s, track):
    """[(glyph name, x in font units)], total width in font units."""
    out, x = [], 0.0
    for name, pos in BEBAS.shape(s):
        if name == '.notdef': raise ValueError('no glyph in Bebas Neue for something in %r' % s)
        out.append((name, x + pos.x_offset)); x += pos.x_advance + track * BEBAS.upem
    return out, x - track * BEBAS.upem

def measure(s, cap, track=TRACK):
    return _shape(s, track)[1] * cap / BEBAS.cap()

def text(s, x, y, cap, fill, anchor='l', track=TRACK):
    """Outlined text, cap height `cap` inches, top of the caps at y. anchor l/c/r."""
    glyphs, w = _shape(s, track); k = cap / BEBAS.cap()
    x0 = x - (w * k if anchor == 'r' else w * k / 2 if anchor == 'c' else 0)
    body = ''.join('<path transform="translate(%d 0)" d="%s"/>' % (round(gx), _d(n)) for n, gx in glyphs if _d(n))
    return '<g fill="%s" transform="translate(%.4f %.4f) scale(%.6f %.6f)">%s</g>' % (fill, x0, y + cap, k, -k, body)

def fit_cap(s, maxw, maxcap, track=TRACK):
    return min(maxcap, maxcap * maxw / measure(s, maxcap, track))

def wrap(s, cap, maxw, track=TRACK):
    lines, cur = [], ''
    for word in s.split():
        t = (cur + ' ' + word).strip()
        if cur and measure(t, cap, track) > maxw: lines.append(cur); cur = word
        else: cur = t
    return lines + [cur]

def best_two(s, maxw, maxcap):
    """One or two lines, whichever sets the name larger."""
    words = s.split(); one = ([s], fit_cap(s, maxw, maxcap)); two = None
    for i in range(1, len(words)):
        a, b = ' '.join(words[:i]), ' '.join(words[i:]); cap = min(fit_cap(a, maxw, maxcap), fit_cap(b, maxw, maxcap))
        even = -abs(measure(a, 1) - measure(b, 1))           # at equal size, the more even split
        if two is None or (round(cap, 3), even) > (round(two[1], 3), two[2]): two = ([a, b], cap, even)
    return (two[0], two[1]) if two and two[1] > one[1] * 1.25 else one

def rect(x, y, w, h, fill, extra=''):
    return '<rect x="%.4f" y="%.4f" width="%.4f" height="%.4f" fill="%s"%s/>' % (x, y, w, h, fill, extra)

def line(x1, y1, x2, y2, stroke, sw):
    return '<line x1="%.4f" y1="%.4f" x2="%.4f" y2="%.4f" stroke="%s" stroke-width="%.4f"/>' % (x1, y1, x2, y2, stroke, sw)

def wordmark(x, y, width, dark, anchor='c'):
    """The A002 wordmark at `width` inches, top at y. Returns (svg, height)."""
    paths, w, h = mf.wordmark(1.0, dark=dark); k = width / w
    x0 = x - (width / 2 if anchor == 'c' else 0)
    body = ''.join('<path d="%s" fill="%s"/>' % (d, f) for d, f in paths)
    return '<g transform="translate(%.4f %.4f) scale(%.6f)">%s</g>' % (x0, y, k, body), h * k

def stamp(cx, cy, w, color, label='SOLD OUT', angle=-9, back=None):
    """A rubber-stamp box: double rule, the label inside, tilted."""
    cap = fit_cap(label, w * 0.80, w, track=0.06); h = cap * 1.72; r = cap * 0.14
    inner = ''
    if back: inner += '<rect x="%.4f" y="%.4f" width="%.4f" height="%.4f" rx="%.4f" fill="%s"/>' % (-w / 2, -h / 2, w, h, r, back)
    inner += '<rect x="%.4f" y="%.4f" width="%.4f" height="%.4f" rx="%.4f" fill="none" stroke="%s" stroke-width="%.4f"/>' % (-w / 2, -h / 2, w, h, r, color, cap * 0.13)
    g2 = cap * 0.17
    inner += '<rect x="%.4f" y="%.4f" width="%.4f" height="%.4f" rx="%.4f" fill="none" stroke="%s" stroke-width="%.4f"/>' % (-w / 2 + g2, -h / 2 + g2, w - 2 * g2, h - 2 * g2, r * 0.5, color, cap * 0.035)
    inner += text(label, 0, -cap / 2, cap, color, 'c', track=0.06)
    return '<g transform="translate(%.4f %.4f) rotate(%.1f)">%s</g>' % (cx, cy, angle, inner)

def svg(w, h, body, cut=None):
    return mf.svg(w, h, body, cut)

def write(name, content):
    OUT.mkdir(parents=True, exist_ok=True); (OUT / name).write_text(content); return name

# ------------------------------------------------------------------ item cards, 5 x 3.75 in
CW, CH, PAD = 5.0, 3.75, 0.3

def ghost_card(it):
    b = rect(0, 0, CW, CH, SHEET, ' stroke="%s" stroke-width="0.008"' % STATIC)
    b += text('LOT ' + it['lot'], PAD, PAD, 0.11, STATIC, track=0.14)
    pc = 0.40; b += text(it['price'], CW - PAD, PAD, pc, NIGHT, 'r')
    lines, cap = best_two(it['name'], CW - 2 * PAD, 0.58)
    y = 0.92
    for ln in lines: b += text(ln, PAD, y, cap, NIGHT); y += cap * 1.16
    fl = wrap(it['line'], 0.15, CW - 2 * PAD, 0.06); fy = CH - PAD - len(fl) * 0.15 * 1.5 + 0.075
    for ln in fl: b += text(ln, PAD, fy, 0.15, STATIC, track=0.06); fy += 0.15 * 1.5
    b += stamp(CW - 1.45, CH - 1.02, 2.3, BLOOD)
    return b

def good_card(it):
    b = rect(0, 0, CW, CH, NIGHT)
    lines, cap = best_two(it['name'], CW - 2 * PAD, 0.72)
    y = PAD + 0.05
    for ln in lines: b += text(ln, PAD, y, cap, WHITE); y += cap * 1.16
    pc = 1.05; b += text(it['price'], CW - PAD, CH - PAD - pc, pc, PINK, 'r', track=0.02)
    fl = wrap(it['line'], 0.15, 2.3, 0.06); fy = CH - PAD - len(fl) * 0.15 * 1.5 + 0.075
    for ln in fl: b += text(ln, PAD, fy, 0.15, BONE, track=0.06); fy += 0.15 * 1.5
    return b

def card_sheets(items, draw, stem):
    """4-up on letter landscape, with corner ticks for the trimmer."""
    SW, SH, GAP = 11.0, 8.5, 0.25
    ox, oy = (SW - 2 * CW - GAP) / 2, (SH - 2 * CH - GAP) / 2
    names = []
    for p in range(0, len(items), 4):
        body = rect(0, 0, SW, SH, '#ffffff')
        for i, it in enumerate(items[p:p + 4]):
            x, y = ox + (i % 2) * (CW + GAP), oy + (i // 2) * (CH + GAP)
            body += '<g transform="translate(%.4f %.4f)">%s</g>' % (x, y, draw(it))
        names.append(write('%s_11x8.5_p%d.svg' % (stem, p // 4 + 1), svg(SW, SH, body)))
    if UNITS:                                              # single cards, for review pages only
        UNITS.mkdir(parents=True, exist_ok=True)
        for it in items: (UNITS / ('%s-%s.svg' % (stem.split('-')[0], it['id']))).write_text(svg(CW, CH, draw(it)))
    return names

# ------------------------------------------------------------------ house signs, 8.5 x 11 in
def house_sign(s):
    W, H, M = 8.5, 11.0, 0.6
    b = rect(0, 0, W, H, SHEET)
    wm, wh = wordmark(W / 2, 0.55, 3.0, dark=False); b += wm
    top = 0.55 + wh + 0.3; b += line(M, top, W - M, top, NIGHT, 0.012)
    foot = H - M - 0.13; b += text('JAXSPLATTER.COM', W / 2, foot, 0.13, STATIC, 'c', track=0.2)
    y0, y1, maxw = top + 0.45, foot - 0.45, W - 2 * M
    caps = [fit_cap(t, maxw, 2.1) for t, _ in s['lines']]
    gap = 0.2; total = sum(caps) + gap * (len(caps) - 1)
    k = min(1.0, (y1 - y0) / total); caps = [c * k for c in caps]; gap *= k; total *= k
    y = y0 + ((y1 - y0) - total) / 2
    for (t, flag), cap in zip(s['lines'], caps):
        b += text(t, W / 2, y, cap, PINK if flag == 1 else NIGHT, 'c')
        if flag == 2:
            w = measure(t, cap); b += line(W / 2 - w / 2 - 0.1, y + cap * 0.52, W / 2 + w / 2 + 0.1, y + cap * 0.52, PINK, cap * 0.09)
        y += cap + gap
    return svg(W, H, b)

# ------------------------------------------------------------------ price board, 24 x 36 in
def price_board():
    W, H, M = 24.0, 36.0, 1.5
    b = rect(0, 0, W, H, NIGHT)
    wm, wh = wordmark(W / 2, 1.3, 17.0, dark=True); b += wm
    y = 1.3 + wh + 0.55; b += text('MERCH', W / 2, y, 0.62, BONE, 'c', track=0.5); y += 0.62 + 0.55
    b += line(M, y, W - M, y, STATIC, 0.03); y += 0.5
    foot = H - 1.2 - 0.9
    rows = [(g, 0) for g in LINE['goods']] + [(g, 1) for g in LINE['ghosts']]
    SEP = 0.5                                              # the rule between what is real and what never was
    rh = (foot - y - SEP) / len(rows); cap = min(0.50, rh * 0.60); seen_ghost = False
    for it, ghost in rows:
        if ghost and not seen_ghost:
            seen_ghost = True; b += line(M, y + SEP / 2 - 0.05, W - M, y + SEP / 2 - 0.05, STATIC, 0.02); y += SEP
        name = it['name']; nc = fit_cap(name, W - 2 * M - 6.6, cap)
        b += text(name, M, y + (rh - nc) / 2, nc, BONE if ghost else WHITE)
        b += text(it['price'], W - M - 3.1, y + (rh - cap) / 2, cap, BONE if ghost else PINK, 'r', track=0.02)
        if ghost: b += stamp(W - M - 1.3, y + rh / 2, 2.2, PINK, angle=-2)   # goods rows leave this space for a sticker
        y += rh
    b += line(M, foot + 0.1, W - M, foot + 0.1, STATIC, 0.03)
    b += text('ANY TWO SMALL THINGS $5', M, foot + 0.55, 0.42, BONE, track=0.06)
    b += text('CASH. TAP. VENMO.', W - M, foot + 0.55, 0.42, WHITE, 'r', track=0.06)
    b += text('NO REFUNDS. NO EXCHANGES. NO EXPLANATIONS.', W / 2, H - 1.0, 0.22, STATIC, 'c', track=0.2)
    return svg(W, H, b)

# ------------------------------------------------------------------ banner, 72 x 24 in (candidate A014)
def banner():
    W, H = 72.0, 24.0
    b = rect(0, 0, W, H, NIGHT)
    wm, wh = wordmark(W / 2, 3.2, 62.0, dark=True); b += wm
    y = 3.2 + wh + 2.2; qs = 4.4
    b += text('GET SPLATTERED!', 5.0, y + 0.9, 2.6, BONE, track=0.08)
    qx = W - 5.0 - qs
    b += '<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" rx="0.2" fill="%s"/>' % (qx - 0.4, y - 0.4, qs + 0.8, qs + 0.8, SHEET)
    b += '<g transform="translate(%.4f %.4f)" fill="%s">%s</g>' % (qx, y, NIGHT, mf.qr_paths('https://jaxsplatter.com', qs))
    b += text('JAXSPLATTER.COM', qx - 1.2, y + 1.4, 1.5, WHITE, 'r', track=0.1)
    return svg(W, H, b)

# ------------------------------------------------------------------ mailing list sheet, 8.5 x 11 in
def mailing_list():
    W, H, M = 8.5, 11.0, 0.6
    b = rect(0, 0, W, H, SHEET)
    wm, wh = wordmark(W / 2, 0.55, 3.0, dark=False); b += wm
    y = 0.55 + wh + 0.4
    b += text('THE MAILING LIST', W / 2, y, 0.95, NIGHT, 'c'); y += 0.95 + 0.2
    b += text('SHOWS. NEW MUSIC. MERCH THAT EXISTS.', W / 2, y, 0.2, PINK, 'c', track=0.2); y += 0.2 + 0.5
    cols = [('NAME', M, 2.9), ('EMAIL', M + 3.1, W - M - (M + 3.1))]
    for label, x, w in cols: b += text(label, x, y, 0.13, STATIC, track=0.18)
    y += 0.3; foot = H - M - 0.13; rows = 13; rh = (foot - 0.45 - y) / rows
    for r in range(rows):
        yy = y + (r + 1) * rh
        for label, x, w in cols: b += line(x, yy, x + w, yy, NIGHT, 0.008)
    b += text('WE WILL EMAIL YOU ABOUT THOSE THREE THINGS. NOTHING ELSE.', W / 2, foot, 0.13, STATIC, 'c', track=0.1)
    return svg(W, H, b)

# ------------------------------------------------------------------ HAVE YOU SEEN THIS MAN? (the watchers; see brand/lore.md)
CLUB = 'HAVE YOU SEEN THIS MAN?'

def withheld(x, y, w, h, inv=False):
    """The photo: there never is one. A block with a bar where a face would be."""
    block, bar, ink = (SHEET, NIGHT, STATIC) if inv else (NIGHT, SHEET, BONE)
    b = rect(x, y, w, h, block) + rect(x + w * 0.16, y + h * 0.36, w * 0.68, h * 0.13, bar)
    return b + text('PHOTO WITHHELD', x + w / 2, y + h * 0.80, min(h * 0.055, 0.2), ink, 'c', track=0.22)

def sighting_poster():
    """Inverted (Jax, 2026-12-11): Night ground, light type, a pale photo block."""
    W, H, M = 8.5, 11.0, 0.6
    b = rect(0, 0, W, H, NIGHT)
    wm, wh = wordmark(W / 2, 0.55, 3.0, dark=True); b += wm
    y = 0.55 + wh + 0.3; b += line(M, y, W - M, y, STATIC, 0.012); y += 0.4
    for ln in ('HAVE YOU SEEN', 'THIS MAN?'):
        cap = fit_cap(ln, W - 2 * M, 1.6); b += text(ln, W / 2, y, cap, WHITE, 'c'); y += cap + 0.18
    y += 0.12; ph = 4.1; b += withheld(W / 2 - 1.85, y, 3.7, ph, inv=True); y += ph + 0.35
    b += text('HE DOES NOT ALWAYS LOOK LIKE THIS.', W / 2, y, 0.3, BONE, 'c', track=0.08); y += 0.3 + 0.3
    cap = fit_cap('REPORT ALL SIGHTINGS AT THIS TABLE.', W - 2 * M, 0.62); b += text('REPORT ALL SIGHTINGS AT THIS TABLE.', W / 2, y, cap, PINK, 'c')
    b += text('DO NOT LEND HIM MONEY.', W / 2, H - M - 0.13, 0.13, BONE, 'c', track=0.2)
    return svg(W, H, b)

def report_form():
    """One form, 5.5 x 8.5 in; origin at its top-left."""
    W, H, M = 5.5, 8.5, 0.4
    b = rect(0, 0, W, H, SHEET)
    wm, wh = wordmark(W / 2, 0.38, 2.1, dark=False); b += wm
    y = 0.38 + wh + 0.28
    cap = fit_cap(CLUB, W - 2 * M, 0.6); b += text(CLUB, W / 2, y, cap, NIGHT, 'c'); y += cap + 0.14
    b += text('SIGHTING REPORT', W / 2, y, 0.17, PINK, 'c', track=0.3); y += 0.17 + 0.2
    b += text('CASE NO.', W - M - 1.25, y + 0.03, 0.1, STATIC, track=0.18) + line(W - M - 0.62, y + 0.15, W - M, y + 0.15, NIGHT, 0.008); y += 0.38
    def field(label, yy, x0=M, x1=W - M, rows=1):
        out = text(label, x0, yy, 0.1, STATIC, track=0.18)
        for r in range(rows): out += line(x0, yy + 0.47 + r * 0.36, x1, yy + 0.47 + r * 0.36, NIGHT, 0.008)
        return out, yy + 0.47 + (rows - 1) * 0.36 + 0.2
    f, _ = field('DATE', y, M, M + 1.5); b += f
    f, y = field('WHERE', y, M + 1.7); b += f
    f, y = field('WHAT HE LOOKED LIKE THIS TIME', y, rows=2); b += f
    f, y = field('WHAT HE WAS SELLING', y); b += f
    b += text('DOES HE OWE YOU MONEY?', M, y, 0.1, STATIC, track=0.18); x = M; yy = y + 0.25
    for opt in ('YES', 'NO', 'NOT YET'):
        b += rect(x, yy, 0.17, 0.17, 'none', ' stroke="%s" stroke-width="0.012"' % NIGHT) + text(opt, x + 0.26, yy + 0.02, 0.13, NIGHT, track=0.1)
        x += 0.26 + measure(opt, 0.13, 0.1) + 0.4
    y = yy + 0.17 + 0.3
    f, y = field('WHAT YOU THINK HE IS', y, rows=3); b += f
    y += 0.08; b += line(M, y, W - M, y, STATIC, 0.008); y += 0.2
    f, _ = field('WITNESS', y, M, M + 2.0); b += f
    f, y = field('EMAIL, FOR THE BULLETIN', y, M + 2.2); b += f
    b += text('THE BULLETIN IS SHOWS, NEW MUSIC AND MERCH THAT EXISTS. NOTHING ELSE.', W / 2, H - M - 0.26, 0.09, STATIC, 'c', track=0.1)
    b += text('LEAVE THIS FORM AT THE TABLE. TELL NO ONE.', W / 2, H - M - 0.09, 0.09, NIGHT, 'c', track=0.1)
    return b

def report_sheet():
    b = rect(0, 0, 11.0, 8.5, '#ffffff') + report_form() + '<g transform="translate(5.5 0)">%s</g>' % report_form()
    return svg(11.0, 8.5, b + line(5.5, 0, 5.5, 8.5, STATIC, 0.006))

def investigator_card():
    """Credentials, 3.5 x 2 in."""
    W, H, P = 3.5, 2.0, 0.16
    b = rect(0, 0, W, H, SHEET, ' stroke="%s" stroke-width="0.006"' % STATIC)
    wm, wh = wordmark(P, P, 1.15, dark=False, anchor='l'); b += wm
    b += text('CASE NO.', W - P - 0.95, P + 0.02, 0.075, STATIC, track=0.18) + line(W - P - 0.5, P + 0.12, W - P, P + 0.12, NIGHT, 0.006)
    b += withheld(P, 0.52, 0.86, 1.02)
    x = P + 0.86 + 0.16; cap = fit_cap(CLUB, W - P - x, 0.3); b += text(CLUB, x, 0.52, cap, NIGHT)
    b += text('FIELD INVESTIGATOR', x, 0.52 + cap + 0.1, 0.13, PINK, track=0.16)
    b += line(x, 1.4, W - P, 1.4, NIGHT, 0.006) + text('NAME', x, 1.45, 0.07, STATIC, track=0.18)
    b += text('THIS CARD GRANTS NO AUTHORITY ANYWHERE.', W / 2, H - P - 0.07, 0.07, STATIC, 'c', track=0.14)
    return b

def card_sheet_small():
    SW, SH = 8.5, 11.0; ox, oy = (SW - 7.0) / 2, (SH - 10.0) / 2
    b = rect(0, 0, SW, SH, '#ffffff')
    for r in range(5):
        for c in range(2): b += '<g transform="translate(%.4f %.4f)">%s</g>' % (ox + c * 3.5, oy + r * 2.0, investigator_card())
    return svg(SW, SH, b)

# ------------------------------------------------------------------ the disloyalty card and its JAXED stickers
SPOT = 0.44                                                # sticker and card spot diameter, inches

def jaxed(cx, y, cap, ink):
    """JAXED, centred on cx, the X pink as in the mark."""
    runs = [('JA', ink), ('X', PINK), ('ED', ink)]; gap = TRACK * cap / BEBAS.cap() * BEBAS.upem
    w = sum(measure(t, cap) for t, _ in runs) + gap * 2; x = cx - w / 2; out = ''
    for t, f in runs: out += text(t, x, y, cap, f); x += measure(t, cap) + gap
    return out

def disloyalty_card():
    """3.5 x 2 in. Nine spots to fill, the tenth is the free one."""
    W, H, P = 3.5, 2.0, 0.16
    b = rect(0, 0, W, H, SHEET, ' stroke="%s" stroke-width="0.006"' % STATIC)
    wm, wh = wordmark(P, P, 1.15, dark=False, anchor='l'); b += wm
    b += text('DISLOYALTY CARD', W - P, P + 0.01, 0.15, PINK, 'r', track=0.14)
    gap = 0.15; x0 = (W - 5 * SPOT - 4 * gap) / 2
    for i in range(10):
        cx, cy = x0 + (i % 5) * (SPOT + gap) + SPOT / 2, 0.56 + (i // 5) * (SPOT + 0.1) + SPOT / 2
        last = i == 9
        b += '<circle cx="%.4f" cy="%.4f" r="%.4f" fill="none" stroke="%s" stroke-width="%.4f"%s/>' % (cx, cy, SPOT / 2, PINK if last else NIGHT, 0.02 if last else 0.008, '' if last else ' stroke-dasharray="0.03 0.03"')
        b += text('FREE', cx, cy - 0.055, 0.11, PINK, 'c') if last else text(str(i + 1), cx, cy - 0.04, 0.08, STATIC, 'c')
    b += text('BUY A THING, GET JAXED. NINE TIMES AND THE NEXT SMALL THING IS FREE.', W / 2, 1.66, 0.07, NIGHT, 'c', track=0.1)
    b += text('NOT VALID IN THE GALACTIC CORE. LOYALTY NOT REQUIRED.', W / 2, 1.79, 0.06, STATIC, 'c', track=0.14)
    return b

def disloyalty_sheet():
    SW, SH = 8.5, 11.0; ox, oy = (SW - 7.0) / 2, (SH - 10.0) / 2
    b = rect(0, 0, SW, SH, '#ffffff')
    for r in range(5):
        for c in range(2): b += '<g transform="translate(%.4f %.4f)">%s</g>' % (ox + c * 3.5, oy + r * 2.0, disloyalty_card())
    return svg(SW, SH, b)

def jaxed_sticker(cx, cy):
    return '<circle cx="%.4f" cy="%.4f" r="%.4f" fill="%s"/>' % (cx, cy, SPOT / 2 + 0.03, NIGHT) + jaxed(cx, cy - 0.06, 0.12, WHITE)

def jaxed_stickers():
    W, H, pitch = 8.5, 11.0, 0.62; cols, rows = 12, 16
    ox, oy = (W - (cols - 1) * pitch) / 2, (H - (rows - 1) * pitch) / 2
    b, cut = rect(0, 0, W, H, '#ffffff'), ''
    for r in range(rows):
        for c in range(cols):
            cx, cy = ox + c * pitch, oy + r * pitch
            b += jaxed_sticker(cx, cy); cut += '<circle cx="%.4f" cy="%.4f" r="%.4f"/>' % (cx, cy, SPOT / 2)
    return svg(W, H, b, cut)

# ------------------------------------------------------------------ SOLD OUT stickers, 30-up letter
def sold_out_stickers():
    W, H = 8.5, 11.0; sw, sh, cols, rows, gx, gy = 2.6, 0.85, 3, 10, 0.2, 0.12
    ox, oy = (W - cols * sw - (cols - 1) * gx) / 2, (H - rows * sh - (rows - 1) * gy) / 2
    b, cut = rect(0, 0, W, H, '#ffffff'), ''
    for r in range(rows):
        for c in range(cols):
            x, y = ox + c * (sw + gx), oy + r * (sh + gy)
            b += '<rect x="%.4f" y="%.4f" width="%.4f" height="%.4f" rx="0.1" fill="%s"/>' % (x - 0.05, y - 0.05, sw + 0.1, sh + 0.1, SHEET)
            b += stamp(x + sw / 2, y + sh / 2, sw - 0.3, BLOOD, angle=0)
            cut += mf.rrect_cut(x, y, sw, sh, 0.1)
    return svg(W, H, b, cut)

# ------------------------------------------------------------------ the table, drawn (1 unit = 1 inch of room)
def layout():
    signs = LINE['signs']; wall = [s for s in signs if s['where'] == 'wall']; tab = [s for s in signs if s['where'] == 'table']
    W, H = 132.0, 190.0; X0 = 30.0                       # table's left edge
    FLOOR, TOP = 104.0, 104.0 - 29.0                      # elevation: floor line, table top
    INK, DIM = BONE, STATIC
    def box(x, y, w, h, stroke=INK, fill='none', sw=0.35, dash=''):
        return '<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" fill="%s" stroke="%s" stroke-width="%.2f"%s/>' % (x, y, w, h, fill, stroke, sw, ' stroke-dasharray="%s"' % dash if dash else '')
    def label(s, x, y, cap=1.5, fill=INK, anchor='c'): return text(s, x, y, cap, fill, anchor, track=0.1)
    b = rect(0, 0, W, H, NIGHT)
    b += label('THE MERCH TABLE', 6, 5, 3.4, WHITE, 'l') + label('FRONT VIEW', 6, 10.6, 1.5, PINK, 'l')
    b += label('6 FT TABLE AGAINST A WALL. NOT YET CHECKED AGAINST THE ROOM.', W - 6, 10.6, 1.3, DIM, 'r')
    # wall: price board centre, twelve house signs in two blocks
    bx, by = X0 + 24, TOP - 16 - 36
    b += box(bx, by, 24, 36, PINK, '#0b0d16', 0.5) + label('PRICE BOARD', bx + 12, by + 14, 2.0, WHITE) + label('24 X 36', bx + 12, by + 18, 1.3, DIM)
    n = 0
    for side in (0, 1):
        for r in range(3):
            for c in range(2):
                if n >= len(wall): break
                x = (X0 + 1.75 if side == 0 else X0 + 48 + 3.75) + c * 10.0; y = by + r * 12.3
                b += box(x, y, 8.5, 11, INK, SHEET, 0.3)
                for i, (t, f) in enumerate(wall[n]['lines'][:3]):
                    cap = min(1.05, fit_cap(t, 7.3, 1.05)); b += text(t, x + 4.25, y + 2.2 + i * 2.2, cap, PINK if f == 1 else NIGHT, 'c')
                n += 1
    # table, cloth, banner
    b += box(X0, TOP, 72, 29, INK, '#0b0d16', 0.5) + box(X0, TOP + 2.5, 72, 24, PINK, 'none', 0.4)
    wm, wh = wordmark(X0 + 36, TOP + 7.5, 58, dark=True); b += wm + label('BANNER 72 X 24, PINNED TO THE CLOTH', X0 + 36, TOP + 20.5, 1.3, DIM)
    b += line(8, FLOOR, W - 8, FLOOR, DIM, 0.3)
    # on the table, front view: riser steps and standing signs
    b += box(X0 + 12, TOP - 5, 48, 5, INK, '#0b0d16', 0.3) + box(X0 + 12, TOP - 9.5, 48, 4.5, INK, '#0b0d16', 0.3)
    for i in range(9):
        b += box(X0 + 12.6 + i * 5.3, TOP - 9.5 - 3.75, 5, 3.75, DIM, SHEET, 0.2) + box(X0 + 12.6 + i * 5.3, TOP - 5 + 0.6, 5, 3.75, DIM, SHEET, 0.2)
    b += box(X0 + 1.5, TOP - 11, 8.5, 11, INK, SHEET, 0.3) + box(X0 + 62, TOP - 11, 8.5, 11, INK, SHEET, 0.3)
    b += label('MAILING', X0 + 5.75, TOP - 7.3, 1.1, NIGHT) + label('LIST', X0 + 5.75, TOP - 5.3, 1.1, NIGHT) + label('PAYMENT', X0 + 66.25, TOP - 6.5, 1.1, NIGHT)
    b += line(X0, FLOOR + 4, X0 + 72, FLOOR + 4, DIM, 0.2) + label('72 IN', X0 + 36, FLOOR + 5.2, 1.3, DIM)
    # plan view
    PY = 122.0
    b += label('TOP VIEW', 6, PY - 8, 1.5, PINK, 'l') + label('WALL', X0 + 36, PY - 4.6, 1.2, DIM) + line(X0 - 8, PY - 2, X0 + 80, PY - 2, DIM, 0.6)
    b += box(X0, PY, 72, 30, INK, '#0b0d16', 0.5)
    # back: two-step riser of ghost cards
    b += box(X0 + 12, PY + 1, 48, 6, INK, 'none', 0.3) + box(X0 + 12, PY + 7, 48, 6, INK, 'none', 0.3)
    for i in range(9):
        b += box(X0 + 12.6 + i * 5.3, PY + 1.8, 5, 3.75, DIM, SHEET, 0.2) + box(X0 + 12.6 + i * 5.3, PY + 8, 5, 3.75, DIM, SHEET, 0.2)
    b += label('THE GHOST SHELF: 18 SOLD OUT CARDS ON TWO STEPS, EACH BEHIND AN EMPTY STAND', X0 + 36, PY + 13.8, 1.0, DIM)
    # left: mailing list
    b += box(X0 + 1.5, PY + 6, 9, 12.5, INK, SHEET, 0.3) + label('MAILING', X0 + 6, PY + 9.2, 1.1, NIGHT) + label('LIST', X0 + 6, PY + 11.2, 1.1, NIGHT) + label('CLIPBOARD', X0 + 6, PY + 13.6, 0.9, STATIC)
    b += label('PEN ON', X0 + 5.2, PY + 26, 0.8, DIM) + label('A STRING', X0 + 5.2, PY + 27.5, 0.8, DIM)
    # centre front: the goods
    b += box(X0 + 13, PY + 16.5, 46, 12, PINK, 'none', 0.4, '1.2 0.8')
    goods = ['LIGHTER TRAY', 'STICKERS', 'BUTTONS', 'COOLERS', 'TAGS']
    for i, gname in enumerate(goods):
        x = X0 + 14 + i * 9
        b += box(x, PY + 21.5, 8, 6.5, INK, 'none', 0.3) + label(gname, x + 4, PY + 24.2, 0.85, WHITE)
        b += box(x + 1.5, PY + 17.2, 5, 3.75, DIM, NIGHT, 0.2)
    b += label('THE GOODS: WHAT IS REAL, UNDER THE LIGHT, A DARK PRICE CARD BEHIND EACH', X0 + 36, PY + 31.5, 1.0, PINK)
    # right: money
    b += box(X0 + 62, PY + 3, 8.5, 5, INK, SHEET, 0.3) + label('PAYMENT SIGN', X0 + 66.25, PY + 5, 0.8, NIGHT)
    b += box(X0 + 62, PY + 10, 8.5, 6, INK, 'none', 0.3) + label('CASH BOX', X0 + 66.25, PY + 12.5, 0.9, WHITE)
    b += '<circle cx="%.2f" cy="%.2f" r="3.4" fill="none" stroke="%s" stroke-width="0.3"/>' % (X0 + 66.25, PY + 22.5, INK) + label('FREE', X0 + 66.25, PY + 21.2, 0.8, WHITE) + label('STICKERS', X0 + 66.25, PY + 22.8, 0.8, WHITE)
    # light and seller
    b += '<circle cx="%.2f" cy="%.2f" r="1.3" fill="%s"/>' % (X0 + 11.2, PY + 22.5, PINK) + label('PINK DOT: CLIP LIGHT, AIMED AT THE GOODS', X0 + 36, PY + 35.5, 1.0, DIM)
    b += label('CUSTOMERS', X0 + 36, PY + 41, 1.5, WHITE) + label('SELLER STANDS AT THE RIGHT END, BY THE MONEY', X0 + 36, PY + 44.5, 1.0, DIM)
    b += label('LEFT TO RIGHT: SIGN UP, LOOK, BUY, PAY.', X0 + 36, PY + 52, 1.6, WHITE)
    b += label('%d SIGNS ON THE WALL, %d STANDING ON THE TABLE (TWO SHOWN).' % (len(wall), len(tab)), X0 + 36, PY + 56.5, 1.0, DIM)
    return svg(W, H, b).replace('width="132.000in" height="190.000in"', 'width="792" height="1140"')

# ------------------------------------------------------------------ catalogue.md
def catalogue():
    g = LINE['goods']; gh = LINE['ghosts']; s = LINE['signs']
    o = ['# The catalogue', '',
         '> Generated by `tools/table-signs.py` from [line.json](line.json). Edit the JSON, not this file.', '',
         '## The goods', '', 'Things the act makes or has decided to make. On the night, a card whose item',
         "isn't on the table gets a SOLD OUT sticker.", '',
         '| Item | Price | Card line | Release | State |', '|---|---|---|---|---|']
    o += ['| %s | %s | %s | %s | %s |' % (i['name'], i['price'], i['line'], ('JAX-' + i['release'] + ' (proposed)') if i['release'] else 'none', i['state']) for i in g]
    o += ['', '## The ghost line', '', '**None of these exist and none will be made.** They are a table gag: each has a',
          'card printed SOLD OUT and a row on the price board. They never appear on the site,', 'the board or the inventory.', '',
          '| Lot | Item | Price | Card line |', '|---|---|---|---|']
    o += ['| %s | %s | %s | %s |' % (i['lot'], i['name'], i['price'], i['line']) for i in gh]
    o += ['', '## The house signs', '', '| Sign | Where | Reads |', '|---|---|---|']
    o += ['| `%s` | %s | %s |' % (i['id'], i['where'], ' / '.join(('~~%s~~' % t) if f == 2 else t for t, f in i['lines'])) for i in s]
    (ROOT / 'merch/catalogue.md').write_text('\n'.join(o) + '\n')

if __name__ == '__main__':
    made = card_sheets(LINE['ghosts'], ghost_card, 'ghost-cards') + card_sheets(LINE['goods'], good_card, 'goods-cards')
    for s in LINE['signs']: made.append(write('sign-%s_8.5x11.svg' % s['id'], house_sign(s)))
    made += [write('price-board_24x36.svg', price_board()), write('A014_table-banner_72x24.svg', banner()),
             write('mailing-list_8.5x11.svg', mailing_list()), write('sold-out-stickers_8.5x11.svg', sold_out_stickers()),
             write('table-layout.svg', layout()), write('seen-poster_8.5x11.svg', sighting_poster()),
             write('seen-report_11x8.5.svg', report_sheet()), write('seen-cards_8.5x11.svg', card_sheet_small()),
             write('disloyalty-cards_8.5x11.svg', disloyalty_sheet()), write('jaxed-stickers_8.5x11.svg', jaxed_stickers())]
    if UNITS:
        (UNITS / 'seen-report.svg').write_text(svg(5.5, 8.5, report_form())); (UNITS / 'seen-card.svg').write_text(svg(3.5, 2.0, investigator_card()))
        (UNITS / 'disloyalty-card.svg').write_text(svg(3.5, 2.0, disloyalty_card()))
        (UNITS / 'jaxed-sticker.svg').write_text(svg(0.6, 0.6, jaxed_sticker(0.3, 0.3)))
    catalogue()
    print('wrote %d files to %s and merch/catalogue.md' % (len(made), OUT.relative_to(ROOT)))
