"""Palette swaps: the same cartoon in other colours, the way a cartridge reuses a sprite. Every swap maps swatch
colours to swatch colours (JAX-A001), so nothing off the signed palette can appear. Applied to the low-res frame,
before the tape pass."""
import numpy as np
from nes import C
SWAPS = {
    "night": {},                                                        # as drawn
    "blood": {"B": "O", "G": "R", "S": "P", "K": "R"},                  # the blues go to fire
    "toxic": {"B": "S", "G": "K", "P": "O", "R": "O"},                  # sludge light
    "ice":   {"R": "G", "P": "B", "O": "W", "S": "B", "K": "G"},        # cold
    "pink":  {"B": "P", "G": "R", "S": "O", "K": "R", "O": "W"},
}
def swap(f, name):
    m = SWAPS[name]
    if not m: return f
    out = f.copy()
    for a, b in m.items(): out[(f == np.array(C[a], np.uint8)).all(2)] = C[b]
    return out
