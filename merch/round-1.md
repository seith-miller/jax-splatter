# Merch round 1 — the plan

Drafted 2026-09-10; **the round was decided by Jax the same day** (see "The
round"). The first round of Jax Splatter merchandise, made mostly at the
Lexington Public Library makerspaces ([makerspace.md](makerspace.md)), sized
to be on a table at **DILDOZER, Oct 24** and restocked for **Louisville,
Nov 6**. Per D13, merch is the act's first revenue and it reinvests: this
round's net is earmarked for Phase 1 of the debut build (crew percussion
crate first).

## Ground rules for anything that goes to print

1. **A JAX-A### behind every print file.** The released marks (A002
   wordmark, A005 key art, A006 avatar) are the only source art. Each
   production file (sticker sheet, button face, HTV cut file, marking
   file…) becomes a candidate and gets signed before the machine runs —
   proposed IDs below. That ID is the item's **release number**, printed
   small on the back or edge where it fits; each production run is a
   **batch** of it, logged in `merch/inventory.md`. Unit numbers on the dog
   tags (open series) and the Zippos (edition of 12) in this round.
2. **Neon by cut, photo by print.** Slime #39ff14 sits at 99% of sRGB's
   green chroma and Splatter Pink is near the edge — no CMYK, eco-solvent
   or dye-sub process can hit them; they print dull. The neons are
   achievable in **cut vinyl** (fluorescent HTV / adhesive stocks),
   **thread** (neon polyester), **acrylic** (fluorescent cast sheet),
   **anodized metal**, **filament** and **fluorescent plastisol** (screen
   print). So: the wordmark on garments is cut or screened, not CMYK; the
   key-art splat is printed and reads as photo-green, which is fine — it
   is a photo.
3. **Garment colorway per the swatch notes** as the starting point: blanks
   in Static Gray or Night; shirt-art ink Bone; the X always Splatter Pink.
   Light goods (can coolers, white stickers) use the sanctioned
   light-ground wordmark — Night letters, pink X. The tee design pass may
   revise the garment rule; it revises it in the registry, not on the press.
4. **No faces on merch.** Mark and key art only. The wordmark is never
   stacked, outlined or distressed; splatter lives around it.
5. **The splat is ours.** A005/A006 are built on four keyed paintball
   images that Jax made (Jax, 2026-11-04), so goods carrying the
   splat clear to sell. The wordmark's font, Pathway Gothic One, is SIL OFL.

## Committed for Oct 24 (2026-09-29)

Twenty-five days out, nothing ordered. What the table **will** have, and
what it has only if a test passes:

| Commit | Why it's safe |
|---|---|
| Stickers — the wordmark kiss-cut (the splat die-cut optional) | one Roland job, no blanks to wait on |
| Buttons 2.25" — JAX-crop wordmark face (the A006 face optional) | same visit, parts bought at the branch |
| Wrapped lighters | same Roland job; Bic Maxis arrive in days |
| Can coolers | one sublimation session; blanks cheap and fast |
| Price card | paper |

| Stretch — promised only once its gate passes (by Oct 9) | Gate |
|---|---|
| Dog tag pairs 021–044 | one blank marks clean; laser slot booked |
| Totes | sample picked (HTV vs stencil); press session booked |
| Zippo proof, one unit | a laser slot |

Conditions on the commit: blanks ordered by **Oct 1**; the Marksbury Roland
reserved for the week of **Oct 5**. Miss those and the committed set is
stickers and buttons.

## The round (Jax, 2026-09-10)

Stickers · buttons · dog tags · tote bags · lighters (two kinds) · can coolers.

**Two lighters (Jax, 2026-09-28):** vinyl-wrapped Bic-style plastic at $3, and
a laser-engraved Zippo — one proof unit first. At $22 a blank a $40 Zippo
runs 45% gross against 65–90% on everything else; the proof tests $50 and
the engraving before any edition.

**The lighter design (Jax, 2026-12-08).** Decided on a pick sheet
(<https://claude.ai/artifact/JZSY6xE3X4r3u7DEGVhZMD>, artifact
`8e32e527-8629-4cc7-85f5-ec7148ce2eb4`): two cut stickers in place of the
full wrap, because the tray is assorted colours and the body should show.
On the front JAX is cut through the splat, so on this one item the X is the
lighter's colour, not Splatter Pink. On the back the accent word is pink
with a white border. The seven lines, one per lighter:
JAX STOLE MY LIGHTER! · STOLEN FROM JAX SPLATTER · YOU'RE GOING TO LOSE THIS ·
JAX SPLATTER RUINED MY LUNGS · DO NOT USE NEAR OPEN SLUDGE WAVE ·
CERTIFIED 0% SLUDGE · GOT SPLATTER! The lines live in `LIGHTER_LINES` in
`tools/merch-files.py`. The Zippo proof is out for Dec 19.

**Magnets shelved (Jax, 2026-09-28)** — same press and face as the buttons,
so they're a one-visit add whenever wanted.

**Tees swapped for totes (Jax, 2026-09-10):** one SKU, no sizes, the library
makes the whole run, flat canvas takes the neon and the stencil process
better than a knit. The tee moves to round 2 with the design pass it
deserves.

**Button standard (Jax, 2026-09-10): one size, 2.25".** It is the only size
both branches stock, it fits the A006 avatar and the full wordmark legibly,
and one face template (2.633" circle) serves buttons — and magnets, if they come back.

| Item | Make | COGS ea | Sell | Qty | Outlay | Gross at sell-through | Status |
|---|---|---|---|---|---|---|---|
| **Stickers** — two designs (Jax, 2026-09-10): wordmark kiss-cut 4×1.25" with jaxsplatter.com small beneath; JAX splat die-cut 3". QR tile dropped. | Marksbury Roland, sticker paper $2/ft | $0.06–0.13 | $2 · 3/$5 · free in every bag | ~150 (90 + 60) | ~$12 | ~$85 (50 sold) | ready to file |
| **Buttons** — 2.25" only (the one size both branches have); avatar face | either branch, 2.25" button maker | ~$0.36 | $3 · 2/$5 | 50 | ~$18 | ~$125 | ready to file |
| **Dog tags, sold as a pair** — two DogTagBlanks BDT-01-CO powder-coated stainless blanks, each laser-engraved on one side, with silencers, one long neck chain and one short chain; long tag numbered | CO2 laser, if staff allow coated metal; test one tag first | ~$3.50 + short chain (unpriced) | $15 a pair | 25 pairs (50 blanks, the seller's minimum) | ~$48 blanks + ~$33 chains + silencers + short chains | ~$375 | Jax, 2026-11-04; colour black or pink, not yet picked |
| **Tote bag** — heavyweight black canvas (10–12 oz, ~15×16"), wordmark in Bone HTV + pink X, or the wall-splat stencil | Cricut HTV / stencil mask + fabric spray, either branch; BYO blanks | ~$3.50 | $15 | 24 | ~$85 | ~$360 | design pick (HTV vs stencil) then file |
| **Lighters, stickered** — Bic Maxi, assorted body colours (Jax, 2026-12-08: a tray of 50 ordered for Dec 19). Two cut stickers, no wrap, so the lighter's colour shows: the A006 splat on the front with JAX cut through, and a drip-edged label on the back carrying one of seven lines | Marksbury Roland: printed on sticker stock, contour-cut, laminated if the branch has it | ~$1.10 | $3 | 50 | ~$55 | ~$150 | files built, not signed; untested on a lighter |
| **Lighters, Zippo** — genuine matte-black Zippo (218), wordmark laser-engraved on the lid, numbered on the base | either laser; insert out, unfueled, in a jig | ~$22 | $50 | **1 — a proof** (Jax, 2026-09-28) | ~$25 | $50 | one unit to prove the engraving and the price; an edition only if it sells and the blank lands under ~$20 |
| **Can coolers** — light-ground wordmark + "Get Splattered!" on white neoprene | Marksbury sublimation + heat press; BYO blanks | ~$1.70 | $5 | 24 | ~$41 | ~$120 | ready to file |

| | Round 1 |
|---|---|
| Outlay | ~$265 |
| Gross at full sell-through | ~$1,020 |
| Break-even sell-through | ~26% |

**Table kit, not merch (confirm):** 24×72" wordmark banner with URL + QR on
the Eastside HP (~$27) and a price card in the brand type. The table has to
look like the act.

**On hold:** beanies, hats and patches — wait for the embroidery machine
landing later in September (Jax, 2026-09-10). Marksbury already lists one;
the hold stands regardless.

**Out of round 1:** the T-shirt (round 2, after the design pass — see
below), acrylic keychains (dog tags own that slot), key-art print (needs
print-res re-render), mugs, key-art printable-HTV tee,
3D-printed tags, kiln/CNC pieces, **LED wands** (Jax's tier-2 example, 2026-09-29 — blank glow wands with a wrap; a debut item). Bench for round 2.

Same trips, not for sale: **DMX puck enclosures ×2** (~70 g PLA, ~$10.50
each — gate 1 of [dmx-puck.md](dmx-puck.md)), **show flyers** for Oct 24 /
Nov 6 (11×17 on plain paper, ~$0.35 each), the mark engraved into the crew
percussion crate.

## The two open design threads

> **Dropped (Jax, 2026-11-03):** no screen-printed show tee, so the concept
> below is not planned. Kept as a record; see [tiers.md](tiers.md).

**The tee (round 2).** The flagship, not a line item: the surface people wear for
years and the one that carries the brand into rooms Jax isn't in. Great band
tees are an artwork with a name attached, not a logo alone. The library can
cut one or two flat neon colors (HTV) or cut the letters as a **stencil
mask** for fluorescent fabric spray — which is the wall-splat process
(`tools/wall-splat.py`) applied to a shirt: the blank is the wall, a pink
streak, the name as negative space, slime thrown over. Neither branch screen
prints; a production run of two-color fluorescent plastisol is the standard
route at ~$10/shirt. Plan: library = prototype shop (3–4 samples across
directions, worn and photographed), then decide production — after round 1.
Open: wordmark vs artwork front; blank (Static Gray vs black); cut (unisex vs
crop/tank — the scene buys both); back copy ("GET SPLATTERED!" / "NEON GLITCH
SLUT POP", both ratified lines). Next step once Jax answers "wordmark or
artwork": a tee pick sheet, 4–6 directions rendered on the blank. The
tote is the first test of that same question at lower stakes: HTV wordmark
versus the wall-splat stencil on canvas.

**The dog tag.** In, and always **a pair** (Jax, 2026-11-04): the long neck
chain and the short chain are the aesthetic. Each tag is engraved on one side:

| Tag | Chain | Engraved | How it runs |
|---|---|---|---|
| Long | long neck chain | the JAX-A006 mark cut to one colour: bold JAX in black at 45° on the bright splat, which runs off the tag's edge. Locked by Jax 2026-11-04, not yet signed | one design, a whole batch |
| Short | short chain | class No. ###, four lines of that tag's own words, the class's gauge in eight numbered hollow boxes. Draft words: `merch/dogtag/tags.yml` | every tag numbered and unique (Jax, 2026-11-04) |

Clown, not army: a parody of the real tag's form. The short tags go into
their silencers and onto their chains while the next batch is on the laser.

Blank: DogTagBlanks BDT-01-CO, the one Dildozer's rack and library are built
for (`dogtag-library.md`), replacing the 2 mm anodized aluminium so no new
rack is needed. Black is listed; check pink against Splatter Pink. Test one
tag before the run. Draft art: `merch/dogtag/` (not committed until picked).

### Numbering — how it works

Dog tags are an **open series** — unit-numbered, no cap (Jax, 2026-09-28:
most items carry only a release number and a batch; unit numbers are for
limited editions and open series like this one — see
[tiers.md](tiers.md)). One continuous tag series for the life of the act,
every tag unique, never reissued. Three digits with leading zeros
(001–999); the day it passes 999 is a good day. Round 1 = batch 1 of the
series (021–044, 24 pairs: 8 each of red, orange and blue, from 50 blanks, leaving 2 to test on).

| Block | Who | Rule |
|---|---|---|
| 001 | Jax | — |
| 002–020 | the cast — band, dancers, guest vocalists, crew | assigned as people join; a tag is how you know you're in the crew (stage-vision's rotating cast, made physical) |
| 021 → | fans; each number is tied to its colour and words when engraved | round 1 = 021–044 |

- **Register:** `merch/dog-tags.md` — number → cast name, or show + date
  sold (buyer anonymous unless they want in). Updated after every show; it
  is the crew roster and the sales log in one table.
- **Layout:** the number is on the short tag only; the long tag has none.
  See the pair table above.
- **The file:** one signed release (JAX-A010) covering both tags. The short
  tag needs different art in each rack pocket, which smart-part's dog tag
  library doesn't do yet (`dogtag-library.md`). The long tag doesn't.
- **The rack:** smart-part `dogtag-rack`, printed, not an MDF jig. No
  flipping: each tag is one side, one pass.
- **Order of work:** rack test piece → mark one tag (staff OK for coated
  metal first) → sign A010 → long batch → unique short tags 021–044 →
  cast tags 001–020 as the roster fills.

## Proposed sign-off candidates

| Proposed ID | slug | what gets signed |
|---|---|---|
| JAX-A007 | sticker-set | the Roland print+cut sheet: two designs with bleed and CutContour |
| JAX-A008 | button-face | one 2.633" face circle for the 2.25" maker |
| JAX-A009 | tote | the tote art: HTV cut file or stencil mask, placement, blank spec |
| JAX-A010 | dog-tag | the pair: long tag and short tag marking files, numbering scheme |
| JAX-A011 | lighter-stickers | the two-sticker print+cut sheet: splat front with JAX cut through, seven slogan backs |
| JAX-A013 | zippo | lid engraving file + base numbering |
| JAX-A012 | can-cooler | light-ground sublimation wrap |
| JAX-A014 | table-banner | 24×72 layout with URL + QR (if confirmed) |

Rows land in the registry's Candidates table when the files exist; none
of them exist yet. The wordmark needs a vector export first (Pathway Gothic
One → outlined SVG from `brand/reference/wordmark/jax-wordmark.html`) —
that one file feeds the Cricut, the lasers, the Roland and the sublimation
wrap.

## Schedule

Superseded 2026-09-28 by [implementation.md](implementation.md) — the
run sheet across Oct 24, Nov 6 and Dec 19, with orders, visits, gates.

## Selling it

- **At the table:** cash box seeded with ones and fives; Square Tap to Pay
  on the phone (no hardware, ~2.6% + a per-tap fee); Venmo / Cash App QR
  on the table sign. Prices on one card in the brand type.
- **Bundles:** any two small items $5; a sticker in every bag; tote + tag
  $20.
- **Online:** none in round 1. Bandcamp (accounts-inventory row 4, still
  unclaimed) is the round-2 unlock — it is the store and the only platform
  that pays directly.
- **Tax:** Kentucky charges 6% sales tax on tangible goods sold in person;
  registering with the Department of Revenue is a Jax task before Oct 24,
  not something this plan resolves.
- **Books:** `merch/inventory.md` gets created when the run is produced —
  counts in, counts out per show, cash in. Merch income posts to
  `band/instruments/BUDGET.md`'s running total as the reinvestment source.

## Open questions for Jax

- Tote art: HTV wordmark or the wall-splat stencil? (two samples first)
- Dog tag: does the 50-blank minimum apply per colour? Ask DogTagBlanks.
- Dog tag: the X, painted pink or a signed one-colour exception?
- Table banner — confirm as table kit?

## Pick sheet

**Merch Round 1 Selects** — <https://claude.ai/code/artifact/faad70f9-526b-4f28-b3e4-d7f50a37a18e>
(artifact `faad70f9-526b-4f28-b3e4-d7f50a37a18e`). The round was picked in
chat 2026-09-10; the sheet is republished with those picks baked in and
stands as the record of the options considered.
