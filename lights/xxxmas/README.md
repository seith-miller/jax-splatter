# XXXmas — the rig, the picture, the light

**Sat 2026-12-19, the Green Lantern.** What every video and lighting asset
for this show has to respect, and the pre-visualization that checks it.
Captured 2026-11-28 from Jax's description. Nothing here is built or
measured yet; guesses are marked.

## 1. Colour: the signed swatch only

Every colour on the screen and out of a light is on
[JAX-A001](../../brand/releases/JAX-A001_swatch_v1.png). No others.

| Letter | Name | Hex | | Letter | Name | Hex |
|---|---|---|---|---|---|---|
| A | Splatter Pink | `#EA3E86` | | F | Electric Blue | `#46B3FF` |
| B | Blood Red | `#C70F38` | | G | Deep Blue | `#1668D6` |
| C | Leeloo Orange | `#FF6A1F` | | N | Night | `#05060A` |
| D | Slime | `#39FF14` | | S | Smog Indigo | `#11141F` |
| E | Slime Ink | `#1F9E06` | | W | One-Sheet | `#F2EFE9` |

The letters are the lighting palette ([show/palettes/jax.json](show/palettes/jax.json));
looks name letters, never hexes. Static Gray and Bone are on the swatch
but are not light colours. The wordmark (JAX-A002) is never outlined,
distressed or glitched: effects go around it.

## 2. The picture: 4:3

The projector is the **Epson EX3210**: native **800 × 600, 4:3**, throw
1.46–1.98 : 1, digital keystone only
([spec](https://github.com/seith-miller/lighting-console/blob/develop/ex3210-portrait-mount.md)).

- **Author every screen asset 4:3, at 1440 × 1080.** It is the projector's
  shape at the height the rest of the pipeline already uses; the projector
  scales it to 800 × 600.
- **Type survives 800 × 600 or it is too small.** After keystone there are
  fewer pixels still. Nothing important thinner than about 1/40 of the
  frame height.
- **Keep a 5% margin** on every edge: keystone and a hand-hung screen both
  eat the border.
- 16:9 and 9:16 are for phones (Reels, Stories), never for the screen.
- Portrait (3:4, projector rolled on its side) is out of spec for the lamp
  and is **not** this show's format.

## 3. The rig (Jax, 2026-11-28)

```
            back wall
   ┌───────────────────────────┐
   │      [par]═T-BAR═[par]    │   screen hangs from the crossbar;
   │       └── screen ──┘      │   the two pars point DOWNSTAGE
   │                           │
   │            JAX            │
   │                           │
   │ [BOX R]             [BOX L]│
   │ fog + up light  up light + projector
   └───────────────────────────┘
            audience
```

| Where | What | Points |
|---|---|---|
| Stage right box | fog machine, up light | fog straight up; up light across the stage |
| Stage left box | projector, up light | projector at the screen; up light across the stage |
| T-bar, upstage centre | the screen, two pars on the crossbar | pars downstage and down |

Which box is on which side is my choice, not Jax's; swap freely.

### The lighting design

Roles ([show/looks.yaml](show/looks.yaml)); the up lights are two roles, `upSL` and `upSR`, so one side can play alone:

- **ups** — the two up lights. They fire **across** the stage (ten degrees
  upstage of straight across, tilted up 38°) and cross on the downstage
  strip. This is the only light on Jax's face. What passes him lands on
  the far side wall, so **nothing from an up light reaches the screen**.
  In each box the up light sits at the onstage end, or its beam hits the
  fog machine or projector beside it.
- **back** — the two T-bar pars. **Recommendation for the open question
  "pointing where?": downstage and down** (tilt −38°, toed in 12°). They
  sit in front of the screen so they cannot light it; they backlight Jax,
  make beams in the fog, and their centres land on the front edge of the
  stage, below the crowd's eyes.
- **fog** — the machine's own light, straight up its plume.
- **the merch table** (Jax, 2026-12-11) — the wash on the table and the
  par under it **follow the stage**, over the wireless DMX dongle. The
  wash is in the `upSL` role and the par in `upSR`, so the table takes the
  up lights' colour and level, swaps top for underneath as the verses swap
  sides, goes white on `talk`, and goes out whenever both up lights do:
  `dark`, blackout, and the end of a number. Which light is on top and
  where the table stands are starting points. The wireless link is not
  tested.

Two clamp shop lights with a red and a blue bulb also come. They are on
wall power, not DMX, and are not drawn: when the stage is dark they are
the only light on the table.

**The picture comes first:** any look that plays under video keeps `ups`
at or under 0.6.

Eight starting looks — `dark`, `picture`, `pink`, `moody`, `frenetic`,
`slime`, `split`, `talk` — are in the file. None is ratified.

![the eight looks](out/all-looks.png)

### Lighting a number: the rules (Jax, 2026-11-28)

The lighting for a number is **derived from its markers**, not drawn by
hand. [light_cues.py](light_cues.py) applies four rules and writes the
timeline (`show/markers/<track>_lights.yaml`, generated, never edited):

1. **Up lights are the complement of the screen**: the swatch colour
   nearest the complement of what the picture is showing.
2. **Verses alternate sides, stage left first**: verse 1 is the stage left
   up light alone, verse 2 the stage right alone. Other sections use both.
3. **The T-bar pair is out, except on the hook**: while the title line is
   sung it comes on in the screen's own colour.
4. **Nothing pulses with the music.** A section goes dark over its last two
   beats; the next comes up on its bar line.

First number: Ricky's Hand. Second: Lust for Life (2026-12-01) - its screen colour per section is the first colour of
that section's wash, the intro plays dark, and there are no hooks yet, so the T-bar stays out. `./run.sh lust_for_life`.

![Ricky's Hand, six moments](out/rickys-hand-lights.png)

## 4. What the pre-visualization already shows

1. **Jax blocks the middle of the picture.** A 5.5 ft picture with its
   bottom 3 ft over the deck sits directly behind a performer at centre.
   Raise the screen (ceiling permitting), play off-centre, or accept that
   the picture is a backdrop and keep important type in its top third.
2. **A projector in a box on the deck throws low.** Level, its picture
   runs from about 1 ft to 5.5 ft over the deck. Getting the bottom edge
   to 3 ft needs about 13° of upward tilt on top of 35° of sideways angle:
   keystone on two axes, on a projector with pixels to spare on neither.
   Test this at home before anything is built around it.
3. **The projector beam passes about 3 ft stage left of centre at Jax's
   depth.** At centre he is clear of it; upstage left he walks into it and
   shadows the screen.
4. **The up lights stay off the screen** at a 45° beam. That angle is a
   guess; a wider light needs the pan pulled back toward straight across.

## 5. Not known yet

- **The Green Lantern's stage**: width, depth, height, ceiling. All
  guessed in [venues/green-lantern.yaml](venues/green-lantern.yaml).
- The boxes' real size (22 × 14 × 9 in is the September concept).
- The up lights' beam angle; the T-bar's top height; the screen's size.
- Which fixtures are which: handles are the home inventory in
  lighting-console's `rig.yaml` (`parL`, `parR`, `tbarA1`…, `fog`).

## Tech rehearsal: running a number on the real rig

```bash
./lights.sh               # the dashboard: console on the cable, its page in the browser
./run.sh --check          # is the USB-DMX cable seen? is a console already up?
./run.sh                  # Ricky's Hand: video fullscreen, lights following
./run.sh rickys_hand --from 60 --window
./run.sh rickys_hand --follow bitwig              # Bitwig is the master: sound + live vocal effects there,
                                                  # the picture (silent) and the lights chase its transport
./run.sh rickys_hand --follow bitwig --bitwig-bar 97 --video <export.mp4>   # number starts at bar 97 of the set
```

[run_number.py](run_number.py) plays the working video and sends every look
change and fog hit to the console as the video reaches it. Space pauses,
the arrow keys seek, and the lights follow. On the way out the lights go
dark and the fog stops.

**Proven:** the console driving DMX over the cable (Interzone MULTIPASS,
2026-09-19); the runner against the console with no hardware (2026-11-28:
right channels, right beats, locked to the player's position).

**Not proven - do these with the lights plugged in, before the run:**

| | What | How |
|---|---|---|
| 1 | The cable is seen | `./run.sh --check` prints a `/dev/tty.usbserial…` port |
| 2 | Each light answers its address | open http://127.0.0.1:8730 and raise one fixture at a time. The patch is this show's own [rig.yaml](rig.yaml), read off the fixtures 2026-11-29: up light stage left 21, stage right 51 (8-channel RGBW); T-bar stage right 61 (+64), stage left 71 (+74); fog 91. Merch table: wash 11, par 81, neither read off the unit |
| 3 | Which unit is `parR` | never identified: the rig file says "which physical light is this?" It must be the stage LEFT up light |
| 4 | The up lights are in 8-channel RGBW mode, program channel at 0 | on the units' menus; any other mode means wrong colours at the same address |
| 5 | The T-bar pars' pixel addresses | `rig.yaml` has 61/66/71/74; at MULTIPASS the same units answered 61/64/71/74 |
| 6 | The fog machine | address 91 is provisional and its channel map has never been checked; the fog hit may do nothing, or the wrong thing, until it is walked |
| 7 | Colour | no fixture here has a colour correction yet, so swatch colours will be approximate (the pars' red is orange) |
| 8 | `LATENCY` | lights against picture, by eye |

## Run it

```bash
./previz.sh live              # the room in Blender, following the console; recall looks at http://127.0.0.1:8730
./previz.sh still             # one PNG per look into out/
./previz.sh still pink split  # just these
./previz.sh top pink          # looking straight down
WALL=/path/clip.mp4 ./previz.sh still   # a different clip on the screen
```

**A whole number in the room.** The runner reports its position to the
console, so the screen in `previz.sh live` plays the same frame the
projector does. Two terminals:

```bash
WALL=/path/rickys-hand.mp4 ./previz.sh live    # the room, with the number's video on its screen
./run.sh rickys_hand --follow bitwig           # or without --follow; add --no-video to watch only the room
```

Not yet watched end to end; a smaller export (720 × 540) keeps Blender's
viewport quick.

Needs `~/Code/lighting-console` (the console and the room builder) and
Blender. The screen plays the XXXmas event loop from the promo worktree
when it is there. Change a number in a venue, stage or looks file and run
it again.

## Following Bitwig (2026-11-30, first cut)

For live vocal effects the set runs in Bitwig, so Bitwig owns the clock. `--follow bitwig` reads the
transport from the Bitwig Bridge ten times a second.

| Part | State |
|---|---|
| Lights | follow the transport directly; a parked transport holds its look, never the fog. Tested against a simulated transport and a stand-in console: the hook looks land on the bar. |
| Picture | a silent `mpv` the runner steers over its control socket (2026-11-30). It opens paused on the first frame and stays open, so the projector never shows the desktop; on play it seeks exactly and then holds the transport by nudging its speed. Windowless test against a simulated transport: 81 ms off at the start, within about +/-15 ms (half a frame) after four seconds, occasional 35 ms. `MPV_ARGS` passes arguments, e.g. `--screen=1` for the projector. Without mpv it falls back to restarting ffplay (rough). |
| Python | the scripts bring their own PyYAML through `uv run`; they no longer depend on what the Mac's python3 happens to have. |
| Not tested | against Bitwig actually playing, or with real lights and a real screen. |
