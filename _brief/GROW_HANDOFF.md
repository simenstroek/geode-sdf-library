# Handover of the Grow run (31 Dec 2026)

For whoever continues `_brief/GROW.md`. The library's machine stopped here at the user's word; nothing is running. Claims are in `GROW.md`: claim there first.

## What is left
- **Sheet 35:** `chrysanthemum`.
- **Sheet 39:** `peach_cobbler rice_pudding escargot cereal_bowl bok_choy potato_wedges cheese_fries`.
- **Sheet 40:** `crayfish`, and rows 3 to 8 (48 things), not started.
- **Sheet 41:** all 64, not started.
- **Weights** of sheets 35, 39 and 40 are not checked yet (see below).
- **Sheets 6 to 12:** the game's machine had these; they are open too on 31 Dec. 6, 7 and 10 are partly done, their claim lines name what is left.
- On hold until the user says so: figures of people. Not wanted now: biome assets. Nothing may look harvestable that is not (crystals, ore).

`python tools/run/claim.sh 40` claims a sheet and makes its type folders; the last commits of a sheet that was handed back are in the git log as "Grow 39", "Grow 40".

## To make again
Every one has a first version in its script: `python tools/designs/<script> <id>` builds it.

- `peach_cobbler`: peaches look like bananas, topping like mushrooms. Make: the ribbed dish filled with a lumpy golden-brown baked crust with irregular cracks, and five fat peach wedges (crescents, broad and round-backed, deep orange, red where the stone sat) half sunk in it, a little thick syrup between them at the rim. Start: tools/designs/gr_39a.py.
- `rice_pudding`: grains look like pebbles. Make: the glass filled with smooth cream-white pudding whose top is a soft low mound with gentle lumps, about 40 small slim rice grains lying flat and three quarters sunk in, all the same cream white, and one soft patch of cinnamon in the middle. Start: gr_39a.py.
- `escargot`: shells look like coiled buns. Make: six round snail shells lying with the open mouth up and to the side: a globe with one clear spiral groove of two and a half turns running to a point, brown with a darker band, the wide round mouth filled with green herb butter; creamy sauce and the clay dish as now. Start: gr_39a.py.
- `cereal_bowl`: the strawberries are flat pink blobs. Make: three halved strawberries lying cut side up, red rim, pale heart, pointed tip; more, thinner, curved flakes. The rest is good. Start: gr_39b.py.
- `bok_choy`: leaves are loose flat paddles, one hangs under the plant. Make: 5 or 6 white spoon-shaped stems wrapped tight round each other at the base, each running on into one cupped dark leaf with a white midrib, together one closed plant lying at a slant. Start: gr_39c.py.
- `potato_wedges`: shapeless lumps. Make: one wedge form (a third of a long potato: two flat cut faces meeting in a sharp edge, curved skin on the back, pointed ends), 9 or 10 of them in a loose heap, golden cut faces, brown skin. Start: gr_39d.py.
- `cheese_fries`: stacked like planks, the cheese is a ball on top. Make: about 30 slim fries lying at all angles in a low heap, melted cheese poured over them that runs down between the fries in tongues. Start: gr_39d.py.
- `crayfish`: looks right, but fails the gate: floating parts. Join the loose legs or feelers to the body. Start: gr_40a.py.
- `chrysanthemum`: fails the gate (floating parts), and the heads look like thin dandelions: the petals are too few and too thin. Make them broader and in 4 full layers so that a head is a dense ball-topped cushion 9 to 10 cm wide, 7 heads close together over a leafy bush. Start: gr_40a.py (its fourth try).

## How it was run
1. Pictures: the sheets are on the shared Google Drive, `GeodeLibrary/Reference/Everyday`, never in git. `python tools/grow.py refs` cuts them into `_scratch/refs/`.
2. `tools/run/claim.sh N`. Builders are Sonnet, at most four at once, each two rows (16 things) and a script of its own, `tools/designs/gr_<sheet><a to d>.py`, plus any open repairs.
3. The manager looks at every thing beside its picture in the builder's `all.png`. About one in ten is refused: write down what is wrong and how to make it, and give it to the next builder.
4. `bash tools/run/grow_land.sh "message" id ...` promotes, tests, commits and pushes; it must end with "ON GITHUB: n of n". One landing or git action at a time.
5. Sheet finished: `python tools/run/sheet_done.py N`, commit, push. Then weights: `python tools/index.py`, `python tools/run/weigh_sheet.py N`, and `python tools/run/weights.py` (its first lines say how) for what is absurd: mostly metal, glass or bodies that must be `hollow`. End with `python tools/tags.py test`.

What a builder was told:

> Work in <repo folder>. Your complete instructions are in `_brief/GROW_BUILDER.md`: read it first and follow it, with the files it names. Your script: `tools/designs/gr_40b.py`. Your things: sheet 40, rows 3 to 4 (`python tools/grow.py ids 40 3 4`); the pictures are `_scratch/refs/<pack>/<id>.jpg` and appear in your look.png. When all are done, draw one last judging sheet: `python tools/grow.py look _scratch/gr_40b/all.png <all ids>`. Never run geode.exe yourself, not even for its version or help. Do not promote, commit or push. If you import helpers from another gr_ or ev script, put `OUT.clear()` right after the imports. Do not edit or import the scripts other builders are writing now: <names>. Runs over 3 minutes: in the background, and never a second copy. The picture's main side faces +z and the iso view shows it well. <notes on these things: which finished ones to look at first and differ from, true proportions, what to leave out>

## Learned
- **Never start geode.exe without arguments or with `--version`:** it opens the app on the user's screen. Use a copy of the exe (`GEODE_EXE`) if the user works in Geode.
- Do not write notes that contradict the picture; look at the picture first.
- A Geode step has a limit of 90 s: few evaluated shapes when four builders run.
- A repeat along a from/to rod comes out shifted (repeat a group instead); a lathe cannot repeat; a layer `scale` that differs per axis gives wrong bounds.
- `fine(n, shapes, 10)` takes shapes at their real size. The head spot goes under `tags["sockets"]`.
- Clear glass is drawn opaque in previews; that is not a fault.
- Animals: start from the skeleton, own head shape for each; feathers and fur only as colour areas and a few broad grooves. Helpers: `gr_38a.py` to `gr_38d.py` (birds, fish), `gr_40a.py` (sea life), `gr_26*.py`, `gr_27*.py`, `ev2_b36.py` (mammals).
- Food: rounded, uneven, sagging; heaps of 15 to 60 pieces of one or two forms over a body that does not show. Helpers: `gr_32b.py`, `gr_32d.py`, `gr_34a.py` to `gr_34d.py`, `gr_39*.py`.

## Known weak spots in what is landed
- Likeness: osprey, falcon, alligator, komodo_dragon, yorkshire_terrier.
- Too heavy: tennis_net 470 kg, pedal_car 46, inflatable_castle 55, corn_stalk 22, folding_chair 14.5, tikka_masala 3.7, popcorn_bucket 1.5, field_mouse 0.19. Too light: upholstered sofas and the mattress (5 to 13 kg; hollow is too light and solid far too heavy).
- Made different from the picture on purpose: chocolate_fountain and pools are dry with sockets, action_figure is an own hero, toilet_seat has no bowl, baby_bird sits in a nest, park_table is six-sided, dove is white, macaroon is coconut.
- Words builders missed in `vocab.json`, not added. Settings: city, winter, outdoors, christmas, halloween, water, vehicle, sport, gym, stadium, fair, park, beach, station, airport, circus, music, lake, swamp, jungle, zoo, arctic. Materials: chitin, clear_plastic, nut, egg, cream, gelatin. Contents: seed, fertilizer.
