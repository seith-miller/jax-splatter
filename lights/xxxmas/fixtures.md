# XXXmas fixture record

One row per physical unit: what it is, what its menu says, and what it did under the walk
(`python3 walk.py <address>`: white, black, red, green, blue, one second each). The patch the
console uses is [rig.yaml](rig.yaml); this is the evidence behind it.

Walked 2026-11-29, in the room, by Jax's eye.

| Unit | Job | Display | Start address | Mode | Under the walk | Channels |
|---|---|---|---|---|---|---|
| Up light, stage left | downstage left box | | 21 | 8-ch RGBW (assumed) | not walked yet; showed pink, white, red on command | dimmer, R, G, B, W, strobe, program, speed |
| Up light, stage right | downstage right box | | 51 | 8-ch RGBW (assumed) | not walked yet; showed pink, white, red on command | same |
| T-bar par, stage right | upstage right | | 61 | two RGB halves | not walked yet; pink on both halves at 61 + 64 | R, G, B, R, G, B |
| T-bar par, stage left | upstage left | | 71 | two RGB halves | not walked yet; pink on both halves at 71 + 74 | R, G, B, R, G, B |
| Fog machine | downstage right box | | 91 | 8-ch (unknown map) | not walked yet | fog, R, G, B, ?, ?, ?, ? |
| Backup 1 | **STRUCK** - not in the show | A001 | 1 | 4-channel, no dimmer (as found) | ch 1 red, ch 2 green, ch 3 blue, ch 4 white; ch 5 and ch 6 nothing, alone or over red; 7-8 not answered | R, G, B, W |
| Backup 2 | spare | A011 | 11 | ? | not walked yet | ? |

## Open

- Backup 1 does not match the up lights: sent the 8-channel layout it shows green for red (ch 2) and white for blue (ch 4). Its channel-mode menu item was not found, so it was struck rather than re-moded. To bring it back: find the 8-channel mode, or patch it as a 4-channel RGBW unit.
