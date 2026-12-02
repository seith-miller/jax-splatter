# Shot picker

Pick one shot of old film for each section of a number. The number's renderer cuts that shot into its matte.

    ./pick.sh

That indexes any newly downloaded films and opens the picker at http://localhost:8642.

## Using it

1. Choose the number at the top. Its sections come from its markers file (`lights/xxxmas/show/markers/<number>.yaml`).
2. Click a section on the left, then click a shot on the right. The next section without a shot is selected for you.
3. Under a picked section: **white** sets how bright a part has to be to count as white in the matte, **speed** slows
   or speeds the shot, **mirror** flips it, and **render** renders just that section with the song and plays it.
4. **▶ PLAY THE NUMBER** (top left) saves, renders the whole song with your picks and the section labels, and plays
   it. The first time takes about a minute; after that only the sections you changed are rendered again (a few
   seconds each). Click a section to jump the video to it; the section playing is highlighted.
5. Every change saves itself a moment later (SAVE forces it now) to `video/<number>/picks.yaml`. `./build.sh` in the number's folder then renders the whole number with
   the picks. A section with no pick keeps the shot set in the renderer.

A shot shorter than its section plays forward, then back, to fill it; the section card says so when it would repeat
more than about twice.

The library pane shows the shots as filmed, best-cutting first. Hover a shot to play it; tick **matte view** to see
what the screen will show. Title cards and intertitles are hidden.

**Finding shots without knowing the films:** click a category (female body, male body, bare skin, undressing, legs,
couples & kisses, chorus lines, dancing, flowing fabric, fans & feathers, devils & monsters, witches, machines...).
The shots that most clearly show it come first; click two and a shot needs both. Or type in **describe a shot**
("a woman with a fan", "a skeleton dancing", "a crowd running"): the shots that best match the words come first.
Categories and search come from [tags.py](tags.py), which runs CLIP (an image-and-text model) on this Mac. They rank;
they do not judge: the first rows are reliable, far down the list less so.

## The shot library

[shotlib.py](shotlib.py) cuts every film into shots and scores each one for how cleanly it cuts to black and white
(a light figure on a dark ground scores high). It reads the films in the gather project `silent-film`
(`~/gather/silent-film`) and the ones a number already uses (`~/Movies/jax-splatter/*/source`). The library itself,
`index.json` plus a thumbnail per shot and cached hover previews, is media and lives outside the repo in
`~/Movies/shot-library/`.

The films are all US public domain (published 1930 or earlier); each one's source is recorded in gather
(`gather list --project silent-film`).

## Which numbers it renders

Only numbers whose folder has a `matte.py` read the picks: Lust for Life so far. Others appear in the list so their
picks can be made ahead of their renderer.
