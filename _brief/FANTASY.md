# Fantasy set: how to build a piece

A library of weathered gothic high-fantasy pieces (towns, castles, taverns, graveyards, docks, dungeons) after four reference sheets. Each type's `type.json` names its `cells`; look at `_scratch/fantasy_refs/cells/<cell>.jpg` (for example `1.18.jpg`). Take its shape, proportions and construction. When several cells are merged, take the best of them.

Read once: `_brief/CONSTRUCTION.md`, `_brief/GUIDE.md`, `tools/sdfkit.py`, `tools/fantasy_kit.py` (use its palette, stone_wall, tiled_slope, wheel, chain, candle, studs: they are what ties the set together). Level to beat: `contact_sheets/medieval.png`, and for economy `contact_sheets/fantasy.png`.

## Form rules
1. **One strong silhouette first**, with the reference's real proportions, then real joints and trim at edges, then a few small accents. Broad faces calm, never empty.
2. **Model like CSG:** a few masses, cuts, one repeat instead of N copies, one side and a mirror. Budget 30 to 90 primitives (`python tools/construct_check.py spec.json`), up to 130 for a building, wagon or big furniture; 15 to 50 for hand-sized props.
3. **Blend where the real thing is one piece** (cast iron, clay, carved stone, leather, turned wood, bodies, roots, bone) with a real, visible blend or fillet; **crisp edges** where parts are sawn, bolted or laid. Not soap, not a pile of boxes.
4. **Age by shape, not colour:** chipped corners, a slipped slate, uneven boards, worn step noses, a sagging ridge. A few deliberate ones. **No texturing, no moss, no noise, no decals** (a sign is blank; a map or relief is really raised or cut).
5. **Joints follow the shape** they sit on: parallel to its edges or square to them; they run round corners and on all faces, the back and top too.
6. Carving is a few clear raised or sunk forms (a scroll is a cut ring, a leaf is a blended lathe or almond), never thin squiggles.
7. Figures and beasts: a few big smooth masses with real anatomy, blended only within the body, then crisp cuts for folds, eyes, mouth. Hoods hide faces. Robes: a lathe or tapered mass with long cut folds that differ in depth.
8. Trees, roots: tapered splines blended at the forks, thick at the base, ends bare and broken; never a bundle of equal tubes. Rocks: big blocks cut by tilted planes.
9. Cloth: a sheet with real folds and thickness (a sagging arc from cut cylinders, or overlapping tapered folds), hem and ties. Leather pleats: repeated wedges.
10. Everything stands on y = 0 (wall pieces: back flat on z = 0, hung at a sensible height above it is fine if y = 0 is the lowest point). All pieces of one asset touch: loose coins, dice, chips or oars rest into something. Chunky, never thinner than 2% of the longest side.
11. **No liquids, flames or gases**: build it empty and unlit, with a socket where they go (`_brief/TAGS.md`, layer rule 6 and Sockets). Finished pieces with a "Flame", "Stew" or "Water" layer are older than this rule: do not copy that. Glass is one layer, "Glass". Solid parts that glow (coals, lamps): a layer of their own.
12. Lettering is only simple even lines; runes come from sdfkit `rune`, never real symbols. No real religious figure or emblem beyond a plain cross.

## Modules (so pieces fit)
- Wall 3.0 wide, 3.0 high, .5 thick, centred on z = 0, ends flush. Battlement pieces: 3.0 wide, .5 thick wall part. Floors 2.0 x 2.0 x .15 (top at y = .15). Fences 3.0 post centre to post centre. Docks 2.0 long, deck top at y = 1.0.
- How walls, corner posts, doors and windows meet, and their `sockets` and `cut`: `_brief/TAGS.md`, section 2. A door does not have to fill a 3.0 wall: it cuts its own hole. Check with `python tools/joint.py <dir> cNN`.
- Roof sections: 3.0 along x (the ridge), eave at z = +-1.6, rise 1.9 (`tiled_slope(n, 3, 1.6, 1.9)`), eave line at y = 0.
- Doors clear 1.1 x 2.1 (single), 1.8 x 2.4 (double); steps rise .15 to .18; tables .75 high, seats .45, desks .78; a person is 1.8 m.

## Still to build (39 pieces, free to start since 23 Dec 2026)
- FA29: props/workshop/anvil_stump props/workshop/bellows_forge props/workshop/spinning_wheel props/workshop/loom props/workshop/tongs_smith props/workshop/hammer_smith props/workshop/bellows_hand
- FA30: props/writing/book_closed props/writing/book_open props/writing/scrolls_tied props/writing/map_scroll props/writing/quill_inkwell props/writing/letter_sealed props/decor/armillary props/treasure/key_ring
- FA31: props/tableware/tankard props/tableware/plate_carved props/tableware/jug_glazed props/tableware/goblet_pewter props/tableware/bowl_spoon props/treasure/chalice_jewelled props/containers/amphora props/containers/crock_lidded
- FA32: props/food/ham_platter props/food/bread_loaf props/food/cheese_board props/food/garlic_string props/food/herb_bundle props/food/sausage_links
- FA33: props/travel/backpack_leather props/travel/rope_coil props/travel/waterskin props/travel/bedroll props/household/watering_can props/decor/hand_bell
- FA34: props/treasure/coin_stacks props/treasure/coin_purse props/decor/dice_cup props/treasure/scales_balance

On a fresh clone run `python tools/lib.py init fantasy/types.json` first: it makes the folders and `type.json` files of these. The reference pictures (`_scratch/fantasy_refs/`) are not in git: ask the user for them, or work from the `brief` in `type.json` and match the finished pieces in `contact_sheets/fantasy.png`.

## Working
- One script per batch, `tools/designs/fa_NN.py`: one function per type, writing `{"about", "tags", "layers"}` to `candidates/cNN.json` (first free number). Layers and tags: `_brief/TAGS.md`, which wins. Layers one per material, moving parts apart (Stone, Wood, Metal, Tile, Plaster, Cloth, Leather, Glass ...); faces of two layers never coincide (1 cm proud).
- `export GEODE_EXE=<your Geode>/target/release/geode.exe` (build it from the latest main); `python tools/lib.py build <dir> cNN` (at most 3 at a time; gates must pass). LOOK at `img/cNN_color.png` (iso, front, side, back). At most 3 looks a piece per round; join several pieces in one picture to look at once.
- Not inside a `sub` group: `repeat`ed **shapes** (a known bug risk: put the repeat on a group, and look at the hole). No `"mirror": null`.
- Never run geode.exe without arguments. Do not promote, commit, push, delete others' files, start agents, call advisor, or change shared tools. Own temp folder `_scratch/<batch>/`.
- Report in at most 10 lines: type, candidate, primitive count, what you are unsure of.
- Splines never get thinner than radius .01 m (a Geode limit). For thinner cords and stems on small props use arcs (ring sectors, `horn`), lathes, or cylinders with `from`/`to`, `round` 1 and a small blend at each bend, enough of them that no kink shows.
- Radial folds on cloth and leather: raised rounded ribs that fade out plus shallow soft cuts (blend about half their width), of uneven length and spacing; never equal dark slots.
- A `seam` or `sub` that comes first in its group is added as a solid: put it after the body, as its sibling.
- Cutters that only abut inside a `sub` group leave a thin skin across the hole: overlap them by 1 cm.
- Glyphs and magic signs: never real runes or letters (no arrow, R, fork, diamond, S or lightning, hooked cross); build them from arcs, dots and bars. No moss ovals.
