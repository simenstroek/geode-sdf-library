# Redoing the everyday, food and vehicles assets

The user (25 Dec 2026): these are significantly lower in quality than the culture packs. They were made fast: one candidate each, no reference, few shapes, looked at from one side. They work in the game as placeholders. Make each one again properly; quality before number.

**What:** every type with a `"redo"` line in `type.json`. **Order:** `_brief/redo_order.txt`, the words players want most first. Types without a `redo` line are somebody else's; the game's agent still adds new ones and does not touch these.

**The list of 559 is finished (26 Dec 2026, 02:50).**

**Since 26 Dec 2026 the split below no longer holds:** the 559 are done, and anyone may take the 88 types still left. They are listed in
`_brief/WANTED.md`, which also says how to claim a batch.

**Two runs side by side (user, 25 Dec 2026):** the first machine redoes the 559 types of sheets 1 to 9, `_brief/redo_first_559.txt`; another agent does the types of the newer sheets (10 and up). Keep to your own list.

**The bar:** the best culture pieces, such as those in `fantasy`, `norse` and `korean`. Read `_brief/JUDGING.md` and `_brief/GUIDE.md`, then `_brief/EVERYDAY.md`, `_brief/TAGS.md` and `_brief/CONSTRUCTION.md`.

**Two machines (25 Dec 2026, 04:00):** the first machine works down the order from the top and does the 559 types of sheets 1 to 9. The game's machine does the 187 of sheets 10 to 12, the last 187 lines of the order (design scripts `tools/designs/ga_*.py`). Sheets 13 to 18 are new types: nobody starts them yet.

**Who builds (user, 25 Dec 2026):** Opus the animals, clothes, people and statues; Sonnet the simple shapes: vehicles, buildings, furniture, tools, tech, toys and the like.

## One type
1. Look at its picture: `python tools/everyday_refs.py "<that folder>"` cuts the nine sheets into `_scratch/refs/<pack>/<id>.jpg`, one for every type, and `tools/review.py` shows it beside the renders (`_brief/EVERYDAY_SHEETS.md` says which; the sheets are in `GeodeLibrary/Reference/Everyday` on the shared Google Drive), and at real pictures of the thing: what gives it its outline, its proportions, how its parts meet. Only to learn from: copy no single design, brand or photo, and put no picture in git. `*.jpg` is ignored; keep them under `_scratch/`.
2. Look at the present asset and write down what is weak.
3. Write several candidates that really differ, in the next free numbers (`c02` and up). Not a few more shapes on the old one. Design scripts of the old ones: `tools/designs/ev_*.py`, good for helpers, not as the bar.
4. Build (`python tools/lib.py build <dir> cNN`) and look large at all sides in `img/cNN_color.png`, then from far off: still known at a glance?
5. Compare candidates with each other and with the old one, `python tools/elo.py run --type <id> --pairs 20`. Go on until the winner is clearly better than the old one.
6. `python tools/lib.py promote <dir> cNN`, take the `redo` line out of `type.json`, commit, push. A pull request per batch is fine.

Start with about ten of different kinds (an animal, a vehicle, food, furniture, a building) and let the user judge those before going on.

## What must stay, because the game uses it
- The folder and `id`. Recipes, saved worlds and word lists point at them.
- `tags.is` and the words in `aka`; adding true ones is fine.
- **Real size (user, 25 Dec 2026: "the game needs real size").** Never enlarged: no `scale` in the tags. If `max_dim_m` of a type is an enlarged size (acorn, gems, clover, raspberry and a few more), build the true size and say so in the report, so that the type is corrected. Facing +Z, standing on y = 0.
- What each layer is made of. Animals keep their meat layer inside and the coat outside: burning and blowing up depend on it. Wood burns, metal does not, ice melts.
- Loose, hinged and spinning `parts` as they are now, or better.
- No lettering, digits, logos, brands or brand colour pairs, no trademark as the name (off-road car, flying disc, ice pop), nothing unsuitable for children. No liquids or flames, sockets instead.
- Animals, people, statues of them and everything worn on the head get a `head` spot in their tags, so any hat fits any head: see **Worn and held** in `_brief/TAGS.md`. Measure it with `tools/spot.py`. The first machine does this for everything on its list of 559, also the ones it finished before this rule (bear, man, boy, girl, baby); the game's machine for its own 187 and the finished culture packs.

## Known traps
- `"mode": "paint"` does nothing: use separate shapes for colours, `patches()` in `tools/animal_kit.py` for coats.
- Colours are kept per mesh corner in the game, so a colour border on a smooth surface looks ragged. A real edge, groove or step at the border hides that.
- `repeat` around x or z on a cylinder that is itself turned gives wrong places: put it on a `grp` around it.
- A `sub` group with large cutters can inflate the measured bounds and fail the size gate; a single `sub` shape does not.
- Splines never get thinner than radius 1 cm: design small things larger inside a group with `size`.
- Weight: a body, shell, tube, tyre or cabinet that is empty in real life needs `"hollow": true` on its layer, or it counts as solid (a race car came out at 4.4 tonnes, a shopping cart at 172 kg). Think what the thing weighs in real life.
