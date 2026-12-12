# Sprites — three NES worlds

A cartoon the house can be inside of: a belt-scroller in the look of a late
NES cartridge played off a worn VHS tape. Snarlemange chases Jax and Dead Air
down a road over the Sludgeway. **Status: a sketch.** Previews only; no take
has been recorded and no number has been assigned to it.

## The worlds

Three ways of telling the same chase, to sprinkle through a set. All three
share the swatch, the tape pass, the glitch filter and the wounds.

| World | File | What it is |
|---|---|---|
| chase | [nes.py](nes.py) | a belt-scroller: Jax and Dead Air on foot down a floor with depth |
| track | [track.py](track.py) | one car on a circuit seen from up and to the side, Snarlemange behind it |
| highway | [highway.py](highway.py) | from the back seat of a convertible: Jax driving one-handed, Dead Air beside him turning round to throw things, Snarlemange in the rear-view mirror |

**Palette swaps** ([palette.py](palette.py)) recolour any world the way a
cartridge reuses a sprite: `night` (as drawn), `blood`, `toxic`, `ice`,
`pink`. Every swap maps swatch colours to swatch colours, so nothing off the
signed palette can appear.

## The look

- **Late NES, never Atari.** 200×150, the signed swatch only (JAX-A001),
  animation on twelves. ×4 is the projector's 800×600.
- **Characters come from the smart-part models.** Snarlemange's head is his
  model rendered in Blender ([render_ref.py](render_ref.py)) and cut down to
  pixels ([spriteize.py](spriteize.py)); the results are in [heads/](heads/).
  He is scary. Dead Air is a girl: TV head, blue sports bra, blue athletic
  shorts. Jax: a white man in a black leather cadet cap, chest harness,
  shorts and boots.
- **The floor has depth.** Upstage is the kerb, downstage the lip over the
  Sludgeway. Jax and Dead Air jump crates and pits or step round them;
  Snarlemange goes through.
- **He starts whole and gets hurt.** Each rocket flies its own way and lands
  somewhere different, and that place stays flayed — the model's own muscle
  and bone under the hide.
- **Tape, then glitch.** `tape()` is the steady VHS pass. [glitch.py](glitch.py)
  is the dynamic one: tears, splits, tiles, rolls and freezes fired by events.
  Neither brightens the picture and nothing pulses on the beat.

## The music drives it

Everything is timed from a number's MARKS reading
([songs/marks/](../../songs/marks/)), so the thing you would clap on lands on
the note. `direct()` in [nes.py](nes.py) is the cue table:

| In the reading | In the cartoon |
|---|---|
| a new section | the scene changes (city / works / falls, by family) and the tape rolls |
| a chorus starts | the stairs: they run up and over, he goes straight through |
| TITLE, odd | Snarlemange fires his eyes; Jax jumps the beam |
| TITLE, even | Dead Air puts a rocket in him; the hide comes off where it lands |
| every other bar | something in the road — a jump lands on the downbeat |

## Preview

    cd video/sprites
    uv run --with numpy --with pillow --with pyyaml python preview.py \
        ../../lights/xxxmas/show/marks/rickys_hand.yaml 30 46 /tmp/out.mp4

`--world chase|track|highway` picks the world, `--swap <name>` the palette,
and `--audio <file> --audio-offset <s>` lays a mix under it.

## Not done

- The track and highway worlds have been checked in stills only.
- On the highway the face in the mirror is small and dark; it reads by its
  eyes and its wounds more than its shape.
- No one has watched a full number of it; only stretches of Ricky's Hand.
- Dead Air has no model-derived sprite yet (her head is drawn by hand).
- The run cycle is procedural and rough; jumps do not tuck.
- Which numbers get this world is not decided.
