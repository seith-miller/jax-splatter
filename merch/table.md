# The merch table

Designed 2026-12-11 at Jax's ask: a whole line, a table that looks like a
shop, and SOLD OUT on everything we don't have. First use: XXXmas at the
Green Lantern, Dec 19. **Nothing here is signed or printed yet.**

## The idea

The table lists a full catalogue. A few things on it are real. The rest
never existed, and every one of them is sold out. The character is a
two-bit carny who is always selling something, so the table is his pitch:
a big shop with almost nothing in it, and a sign for every excuse.

It also covers a true gap. Any real item that isn't made by show night gets
the same SOLD OUT sticker, so a thin table reads as a joke and not as a
thin table.

## The line

One source: [line.json](line.json). Readable copy: [catalogue.md](catalogue.md)
(generated).

| Part | Count | What |
|---|---|---|
| The goods | 8 | Real items from [round-1.md](round-1.md) and [tiers.md](tiers.md), each with a dark price card. |
| The ghost line | 28 | Items that will never exist, each with a pale card printed SOLD OUT. |
| House signs | 16 | Shop rules and excuses, 12 for the wall and 4 standing on the table. |

Rules for the ghost line:

- It lives at the table only. Never on the site, the Splatter Ops board,
  `inventory.md` or `register.md`. Those record what is.
- No ghost gets a `JAX-A###`. Lot numbers are decoration.
- Nobody can pay for a ghost, so nobody is misled out of money.
- The copy leaks lore and never explains it (brand/lore.md).

## The table

![The table, front and top view](../brand/reference/merch/table/table-layout.svg)

A 6 ft table against a wall, black cloth to the floor. **This is assumed:
the Green Lantern's merch spot has not been checked.** With no wall, the
price board goes on an easel behind the seller and the wall signs are cut
to the four best.

Left to right: sign up, look, buy, pay.

| Zone | What is there |
|---|---|
| Front of the cloth | The 72 x 24 in banner. The wordmark leads. |
| Wall, centre | The 24 x 36 in price board: every item with its price, the ghost rows stamped SOLD OUT. Goods rows have a blank space where a sticker goes. |
| Wall, both sides | Twelve house signs, six a side. |
| Left end | The waitlist on a clipboard, pen on a string, the WAITLIST sign behind it. |
| Back, on a two-step riser | The ghost shelf: up to 18 SOLD OUT cards, each behind an empty stand. |
| Front centre | The goods, under the one clip light, a dark price card behind each. |
| Right end | Payment sign, cash box, the free stickers. The seller stands here. |

The light matters: the goods are lit and the ghost shelf sits in the
half-dark behind them, so the eye lands on what can be bought.

The riser is two boards on boxes under the cloth. Empty stands are whatever
is free: a bare hanger for the tee, an empty jar for the goo, a plate stand
with no plate, a box with nothing in it.

## The waitlist is real

The sheet says "for everything we are out of" and asks for a name, an email
and what the person wanted. The footer states what happens with the email:
shows, and merch that exists. That makes it the act's mailing list, and the
third column is a free count of what people would buy if it existed.

## The kit

All from `tools/table-signs.py`, in
[brand/reference/merch/table/](../brand/reference/merch/table/).

| Piece | Size | Pages | Printed on |
|---|---|---|---|
| Ghost cards | 5 x 3.75 in, 4 to a letter sheet | 7 | any printer; heavy paper if there is any |
| Goods cards | 5 x 3.75 in, 4 to a letter sheet | 2 | any printer; these are solid black, so a laser printer or a copy shop |
| House signs | 8.5 x 11 in | 16 | any printer |
| Waitlist | 8.5 x 11 in | 1, plus spares | any printer |
| SOLD OUT stickers | 2.6 x 0.85 in, 30 to a sheet | 1 | sticker paper; the Marksbury Roland cuts the `CutContour`, or scissors |
| Price board | 24 x 36 in | 1 | Eastside HP 24 in: 3 ft of plain paper is $1.50, photo paper $6 |
| Banner (candidate A014) | 72 x 24 in | 1 | Eastside HP 24 in: 6 ft of medium vinyl is $27, plain paper $3 |

The big prints need a weekday reservation at Eastside
([makerspace.md](makerspace.md)). Everything else can come off a home or
library printer the day before.

## On the night

- Before doors: for each goods card whose item isn't on the table, put a
  SOLD OUT sticker on the card and on its price-board row.
- When a real item sells through, same thing. It is the only time the
  sticker tells the truth.
- THE PROPRIETOR IS ON STAGE goes up when the table is unattended.
- After: the waitlist sheet goes home. Emails go into the list.

## Open for Jax

- Which ghosts and signs stay. Pick sheet: see the PR.
- How filthy the copy gets. This draft is mild next to the set list.
- The banner as release A014: sign it, or change it first.
- Whether the Green Lantern table has a wall behind it.
- Who sells while Jax and Bailey are on stage.
