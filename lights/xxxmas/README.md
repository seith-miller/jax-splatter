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

First number: Ricky's Hand.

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

## Run it

```bash
./previz.sh live              # the room in Blender, following the console; recall looks at http://127.0.0.1:8730
./previz.sh still             # one PNG per look into out/
./previz.sh still pink split  # just these
./previz.sh top pink          # looking straight down
WALL=/path/clip.mp4 ./previz.sh still   # a different clip on the screen
```

Needs `~/Code/lighting-console` (the console and the room builder) and
Blender. The screen plays the XXXmas event loop from the promo worktree
when it is there. Change a number in a venue, stage or looks file and run
it again.
