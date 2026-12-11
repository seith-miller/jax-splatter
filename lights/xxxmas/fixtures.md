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
| Merch table wash (was Backup 2) | on the merch table | A011 | 11 | 8-ch RGBW (assumed) | not walked yet | dimmer, R, G, B, W, strobe, program, speed |
| Merch table par (SlimPAR 56) | under the merch table | | 81 (home address, not read) | 7-ch (assumed) | not walked yet | R, G, B, macro, strobe, program, dimmer |
| Shop light, red bulb | clamp light, wall power, **not DMX** | - | - | - | on all night | - |
| Shop light, blue bulb | clamp light, wall power, **not DMX** | - | - | - | on all night | - |

## Open

- The merch table pair (Jax, 2026-12-11: "one wash and the par light unused"). Taking the wash to be Backup 2 and the par to be the SlimPAR is a reading, not something read off the units. Check both addresses and modes on their menus, then walk them. They follow the up lights (wash with stage left, par with stage right).
- The table gets its DMX over the wireless dongle (Jax, 2026-12-11): transmitter on the end of the stage chain, receiver at the table, one short cable from the wash to the par. Not tried yet: pair it, then walk 11 and 81 through it from where the table will stand, with the room's Wi-Fi and a crowd's phones in mind. Carry a long DMX cable as the fallback.
- The two shop lights are bulbs on a switch: the console cannot dim or black them out. Where they hang is not decided. Hardware-store red and blue bulbs are not swatch colours (nearest: B Blood Red, G Deep Blue).

- Backup 1 does not match the up lights: sent the 8-channel layout it shows green for red (ch 2) and white for blue (ch 4). Its channel-mode menu item was not found, so it was struck rather than re-moded. To bring it back: find the 8-channel mode, or patch it as a 4-channel RGBW unit.
