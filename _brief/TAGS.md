# Tags and layers: what every asset must say about itself

The library feeds a game where a player types a word, gets the closest asset, and can burn, melt, carve or blow it up. So an asset needs to say what it is and what each layer is made of. This file wins over a `type.json` brief or another guide that names layers differently.

**The rule: store only what you know and the shape cannot tell.** Size, weight, centre of mass and mirror symmetry are computed from the shape. Flammable, conducts, melts, density come from the material's entry in `vocab.json`. A chair being a seat, or a buttress being architecture, follows from the noun. Never tag any of these.

## 0. One asset, or several?
**If a player would type its name, it is an asset of its own. If it only makes sense as a piece of the bigger thing, it is a part.** An apple, a basket, a shoe or a candlestick is an asset. The lid of this chest is a part. When in doubt: a part.

- **Never build the goods into the furniture.** A market stall is the bare stall. Its fruit and baskets are assets, and a **set** (section 7) puts them on it. The same goes for a laid table, a filled shelf or rack, a weapon stand and a cart with a load, also when the `type.json` brief names the contents: then build the bare thing and report which contents the set needs.
- **Pairs are built once.** One shoe, one snowshoe, one drumstick; the set places it twice, mirrored if need be.
- **What stays built in:** what does not come off in real life (books carved in a relief, a nailed sign), and heaps of small stuff: grain, coins, gravel or peppers are one solid mound, and the set lays a few loose ones on top.
- A vehicle keeps its wheels as `spin` parts for now. Wheels as assets of their own come with the wheel sockets.

## 1. Layers (geometry: expensive to change later, so get it right first)
1. **One material per layer.** Paper, rope and gilt are three layers, not one "Accent". Glowing coals (`embers`) and lit bulbs, tubes and panels (`lamp`) have their own layers.
   Exception: bits too small to act on their own (a wick, stitches, a painted mark) may stay with what they sit on.
2. **A part that opens, turns, slides or comes off has its own layers**: door and hatch leaves, lids, corks, drawers, wheels, buckets on a rope. Two parts never share a layer, also not when they are of the same material: the game takes them apart by layer. Not handles, buttons or clock hands. So a chest is `Wood`, `Metal`, `Wood_lid`, `Metal_lid`. Its hinge straps move with it, so they are in `Metal_lid`.
3. **Names:** `<Material>` or `<Material>_<part>`, each used once per asset. No `Accent`, `Trim` or `Ground` in new work: name the material. The kitbash names `Hull` and `Frame` stay, for one metal each.
4. Blends and cuts act within one layer only. Whatever is one piece of material stays one layer, and a cut through two layers is repeated in both. A moving part still has to touch or overlap its neighbour by a few mm, or the build calls it floating. The game knows that parts of one asset overlap and does not push them apart.
5. **Modelled solid but really hollow** (barrel, chest, house, bottle, engine casing, steel door, lamp post, metal trim that is really a slab through the body): do not carve the inside for this, put `"hollow": true` on the layer.
6. **No liquids, flames or gases in the shape.** No water, potion, stew, fire, sparks, smoke, steam, plasma or magic glow: the game draws those, moving. Build the thing empty and unlit (the bowl, the wick, the chimney) and put a **socket** where the effect goes. Leave real room for it: a basin or a pot is hollowed out, a brazier has its coals. Solid stays solid: coals, ice, wax, crystal, a flame carved in stone.

## 2. The `tags` block
In the candidate file `candidates/cNN.json`, beside `about` and `layers`:

    {"about": "...",
     "tags": {
      "schema": 1,
      "is": "chest",
      "aka": ["treasure chest", "loot"],
      "setting": ["dungeon"],
      "mount": "ground",
      "layers": {
       "Wood":      {"material": "oak", "hollow": true},
       "Metal":     {"material": "iron", "condition": ["rusted"]},
       "Wood_lid":  {"material": "oak"},
       "Metal_lid": {"material": "iron"}
      },
      "parts": {
       "lid": {"layers": ["Wood_lid", "Metal_lid"], "joint": "hinge", "pivot": [0, 0.5, -0.35], "axis": [1, 0, 0]}
      }
     },
     "layers": [ ... ]}

| Key | | What goes in it |
|---|---|---|
| `schema` | must | `1` |
| `is` | must | One plain noun, `lower_snake_case`, any word: what a player would call the thing. `door`, not `door_single_arch` |
| `mount` | must | From `vocab.json`: `ground`, `surface`, `wall`, `ceiling`, `opening`, `roof`, `water`, `flange`, `held` |
| `layers` | must | Every layer of the spec, by its exact name (see below) |
| `depicts` | if so | What a statue, skull, mask or model shows. A fox statue `is` a `statue` and `depicts` a `fox` |
| `aka` | should | 2 to 6 other things a player might type to get this, in plain English |
| `style`, `setting` | if clear | From `vocab.json`. Not the culture or category again: those are in `type.json` |
| `contents` | if hidden | Material inside a closed thing that cannot be seen: `gunpowder` in a powder keg, `helium` in a balloon, `oil` in a lamp. A liquid you would see (an open pot, a glass bottle) is a socket instead, never both. Unknown or empty: leave it out |
| `sockets` | if it has any | Where a flame, liquid or gas goes, where walls and corner posts meet, and where a hat goes: every animal, person and hat has a `head` one (see below) |
| `cut` | with mount `opening` | The hole a door or window makes in the wall it is placed in (see below) |
| `scale` | if not life size | How many times life size it is modelled. A 12 cm oil lamp built 60 cm long: `5`. The game shrinks it by this number, so keep it on the older enlarged pieces; new ones are built at real size, without it (25 Dec 2026) |
| `parts` | if it moves | Per moving part: its `layers`, the `joint` (`hinge`, `spin`, `slide`, `ball`, `loose`), and unless `loose` a `pivot` point and `axis` direction in the asset's own metres (`ball` turns every way: a pivot, no axis). A part carried by another moving part says so with `on`: the wheel on a safe's door is `"on": "door"`, a crane's hook is on its arm and the arm on its turning base, each panel of a folding screen is on the one before. Without `on` it sits on the body. `loose` is what lifts off and belongs to this one thing: a lid, a cork (see section 0) |

Per layer:
- `material` (must): one id from `vocab.json`, **the most specific one you are sure of**. `oak` if the design says oak, else `lumber`, else `wood`. A made-up detail is worse than a general word.
- `finish`: what was done to the surface (`painted`, `gilded`, `lacquered`). A red torii is `lumber` + `painted`.
- `condition`: its state (`chipped`, `rusted`, `mossy`).
- `hollow`: `true`, or leave it out.

The layer name is for people, `material` is what counts: a `Tile` layer of wooden shingles has material `lumber`.

Leave out every key that does not apply. No empty lists.

**Sockets.** A named place on the asset where something else goes. Four kinds so far: effects (flames, liquids, gases), wall joints, what is worn or held, and leaves. Others (wheels, pipes, mounts) are still being designed, so do not invent them.

    "sockets": {
     "flame": {"for": "fire", "at": [0, 0.62, 0], "size": 0.05},
     "stew":  {"for": "stew", "at": [0, 0.40, 0], "size": 0.50},
     "spout": {"for": "water", "at": [0, 0.90, 0.30], "dir": [0, 0, 1], "size": 0.06}
    }

- `for`: a liquid, gas or energy from `vocab.json` (`fire`, `water`, `potion`, `smoke`, `steam`, `plasma`, `magic`, ...).
- `at`: a point in the asset's own metres. Flame: its foot, on the wick or the coals. Standing liquid: the middle of its surface when normally full. Gas or running liquid: the middle of the opening it comes out of.
- `dir`: which way it goes, out of the asset. Leave it out for straight up, which also means a standing liquid.
- `size`: how wide it is there, in metres: the flame's foot, the liquid's surface, the opening.

One socket per flame: a candelabra with five candles has `flame_1` to `flame_5`. A lamp with a glass chimney gets its socket on the wick, inside the glass. Only place one where the real thing would have it: a chimney smokes, a chair does not burn.

**Walls and corner posts.** Walls meet at a **point**: the end of the wall, on its centre line, at the level of its own foot. A wall piece has one socket per end, a corner post one without `dir`:

    "sockets": {
     "left":  {"joins": "wall", "at": [-1.5, 0, 0], "dir": [-1, 0, 0]},
     "right": {"joins": "wall", "at": [ 1.5, 0, 0], "dir": [ 1, 0, 0]}
    }
    "sockets": {"post": {"joins": "wall", "at": [0, 0, 0]}}

- `dir` points out of the wall, along it. Any number of ends can share a point, at any angle, whatever kit they are from. Only the points have to match: every kit keeps its own length, height and thickness.
- End a wall flush and square at that point, over its full thickness. Never mitre it: it also has to work in a straight row.
- Two square ends leave a notch on the outside of a corner. **The game puts a post there by itself**: the piece named under `corner_posts` for that pack in `vocab.json`. The player can swap or remove it. So a pack with walls needs at least one post: as high as the walls or a little higher, and wide enough to hide the notch (for walls .5 thick, about .85 square). The manager enters it in `vocab.json`; a pack without one uses fantasy's.
- A wall that ends against the side of another needs nothing. Fences, roofs and floors have no sockets yet.

**Leaves (26 Dec 2026).** Leaves are no good as an SDF. Model only the trunk, limbs and branches of a tree, and say where its twigs go. The game puts small meshes of triangles there; they fall, burn and are cut with the tree.

    "sockets": {"leaves": {"leafy": "oaktwig", "land": "forest", "places": [[1.2, 3.4, 0.3, 0.8, 0.5, 0.3, 1.1], ...]}}

- `leafy`: which twig: `oaktwig`, `mapletwig`, `birchtwig` (a spray of leaves, about 1 m long), `bough` (of a spruce), `pinepad`, `acaciapad`, `tuft`, `blossom` (flat or round clouds; the direction is only how they are turned, so keep it level), `frond` (of a palm, 2.1 m), `curtain` (hangs 1.9 m down, direction level).
- `land`: whose colors: `snow`, `tundra`, `forest`, `meadow`, `savanna`, `desert`, `badlands`, `swamp`, `isles`, `caverns`.
- `places`: for each twig the point on the end of a branch, the direction it grows and its size, all as seven numbers in the asset's own metres. A place must lie on wood: the game drops the twig when the wood there is cut away.
- One socket per kind of twig. See `tools/designs/trees01.py`, which makes ten trees.

**Worn and held.** Every animal, person, statue of one and hat, helmet or crown gets its `head` spot from whoever builds or redoes it, except what has no head to put a hat on (jellyfish, starfish, clam). The other spots are written down but not tried in the game yet: leave them out for now. The body has a socket that `takes`, the hat or tool one that `fits` the same spot. The game lays one on the other, so a goose with a helmet needs no model of its own.

    "head": {"takes": "head", "at": [0, 0.775, 0.178], "size": 0.11}          the goose
    "worn": {"fits":  "head", "at": [0, 0.235, 0],     "size": 0.20}          the helmet

- Spots: `head`, `face`, `neck`, `back`, `mouth`, `hand` (`vocab.json` says where each is). A person has `hand_left` and `hand_right`, both `"takes": "hand"`. Animals get no `hand` unless they hold things, like a monkey.
- `at`: on the body the place itself; on a hat the middle of its opening, at the height that sits above the eyes; on a tool the middle of the grip; on a saddle or bag where it touches.
- `size`: how wide the body is there from left to right, without ears; on a hat or collar the width of the opening; on a tool the thickness of the grip. What is worn is made to fit by these two numbers, what is held in a mouth or hand keeps its real size.
- `up` and `front`: leave them out when they are +Y and +Z, else directions square to each other: the head of a dog that looks down, a fist that holds a staff at a slant (`up` runs along the staff).
- Shirts, trousers, dresses and shoes have none: they would have to follow the body. An animal in a suit is a model of its own.
- `python tools/spot.py <type folder> .6 1` prints how wide the model is at each height, from its pictures. The pictures are not in git: build the candidate first if they are missing.
- A redone model has another shape: measure its spots again, and never leave them out if the old one had them. Added to a piece that exists, they go in `meta.json` and in the promoted candidate's own tags, or the next promote drops them.

**Doors and windows** bring their own hole. `mount` is `opening`, and `cut` is what the game takes out of the wall, right through, however thick it is:

    "cut": {"shape": "arch", "at": [0, 0, 0], "size": [1.6, 2.58]}

- `shape`: `rect`, `arch` (round top), `pointed` or `circle`. `at`: the bottom middle of the hole. `size`: width and full height. `pointed` also needs `rise`, the height of its curved part.
- The edge of the hole runs **behind the frame** all the way round, about the middle of the frame's width, so that the cut never shows. A door's hole starts at y = 0, and the game carries it on through the foot of the wall.
- Build the door or window with its frame and nothing else: no piece of wall around it. Centre it on z = 0, about as deep as the kit's walls.
- A door may be taller than a wall, or stand across the joint of two.

Look at it before you hand it in: `python tools/joint.py <dir> [cNN]` writes `<dir>/img/joint.png` with the wall in a row and round a corner, the post on a corner, or the door cut into a wall. `--wall <dir>` uses another wall as the neighbour.

## 3. Checking
`python tools/lib.py build` says what is missing or wrong in a candidate's tags, and `promote` refuses it until that is fixed. `promote` then copies the block into `meta.json` and leaves it out of `spec.json`, because Geode refuses unknown keys. For the same reason, build a tagged candidate through `lib.py`, not with `geode --build` directly. That includes `run()` in `tools/med_lib.py` and the old `tools/hand_*.py` scripts: they call Geode themselves and only take specs without tags.

- A new candidate without a `tags` block takes over the ones in the asset's `meta.json`, if its layers have the same names and those tags have no `parts`, `mixed` or `fused`. Otherwise write a fresh block.
- To change the tags of a finished asset without touching its shape, edit `tags` in its `meta.json`, then run `python tools/tags.py <its folder>`. If its candidate file has a `tags` block, change that too, or the next `promote` puts the old one back.
- `python tools/tags.py` checks the whole library; `python tools/tags.py page` writes `_scratch/tags.html`, every tagged asset with its picture.

## 4. Missing words
Builders do not edit `vocab.json`. Use the nearest more general word and report: `missing word: <word> (material, under <parent>)`. The manager adds it, then runs `python tools/tags.py test`.
- A new material needs a `parent`; it inherits all of that parent's behaviour tags, its `density` (kg per cubic metre) and its `wall` (metres: how thick the shell of a `hollow` layer is). Give it `tags` only for what its parents lack, and its own `density` or `wall` where it clearly differs.
- **Never rename, move out from under its root, or delete an id.** Another word for the same thing goes in that entry's `aka`.

## 5. The index
`python tools/index.py` writes `index.json`: one entry per tagged asset with its words, materials (with all their parents), behaviours, real size, weight, density, centre of mass, mirror planes, how well it rolls as a wheel (never tag that something can be one) and whether it floats. The game searches that file and never has to open an `.sdf` for it. Geode measures each new shape once (`measures.json`, by the hash of the `.sdf`), so after a change to a tag or a density the index takes seconds. `symmetry` (`None`, `X`, `XZ`, ...) is about the planes through the origin and goes straight into the mirror setting of Geode's Remesh and Quad Mesh nodes, which then mesh a half or a quarter. It is lost to one odd rivet, so build one side and `mirror` it wherever the real thing is symmetric.

Both files are generated and not in git: never edit them, run the tool again.

A weight that comes out absurd nearly always means a missing `hollow`, a wrong material or a missing `scale`. `python tools/tags.py page` shows it beside the picture once the index exists.

**Value** (in dollars and in sentiment) is not a builder's tag. It is a comparison between assets, so one agent will rate them all against fixed anchors later, in a file of its own that the index reads. Leave it out; the check refuses it.

## 6. Old assets
Assets made before 23 Dec 2026 may break section 1. In `meta.json` only, two keys own up to that:
- `"mixed": ["paper", "water"]` on a layer: other materials in it besides `material`.
- `"fused": ["lid"]` on the asset: moving parts that share a layer with the rest.

Some also have modelled flames, stew or water, in layers such as `Flame`. All three are refused in new work. When you redo such an asset, split it and write a fresh `tags` block.

Good examples to copy (`tags` in their `meta.json`): `fantasy/architecture/doors/door_single_arch` (a hinged leaf, `cut`), `fantasy/architecture/walls/wall_stone` (wall ends), `fantasy/architecture/columns/pier_clustered` (a post), `fantasy/props/camp/campfire_cauldron` (`sockets`, `embers`, a loose part), `japanese/props/religious/komainu` (`depicts`), `roman/props/lighting/lucerna` (`contents`, `scale`).

## 7. Sets: things that come together but are not one thing
A set is a list of assets and where they stand. The player types "market stall" and gets all of it; from then on every apple is a thing of its own. A set has no shape, so nothing is built or judged: it is one file, `<culture>/sets/<id>.json`.

    {"schema": 1,
     "is": "stall",
     "name": "Market stall with fruit",
     "aka": ["market stall", "fruit stand"],
     "setting": ["market"],
     "items": [
      {"asset": "<path of a bare stall>", "at": [0, 0, 0]},
      {"asset": "<path of a basket>", "at": [-0.6, 0.82, 0.1]},
      {"asset": "<path of an apple>", "at": [-0.55, 0.95, 0.12], "turn": [0, 40, 0]},
      {"asset": "<path of a shoe>", "at": [0.4, 0, 0.9], "mirror": true}
     ]}

- `is`, `aka`, `setting`: as in section 2. `items`: the first is what the others stand on or belong to.
- `asset`: the folder of a finished asset, from any culture. Something missing in the library is reported, not built into something else.
- `at`: where the asset's own origin goes, in **real** metres. An asset that is modelled enlarged (`scale`) is placed at life size.
- `turn`: degrees about x, then y, then z. Leave it out for none. Long things are modelled upright, so a knife on a table needs one.
- `mirror`: `true` for the mirror image, left to right.
- **At most about 30 items.** Everything rests on something, within a few mm, and nothing is pushed into its neighbour.

Sets are new: `tools/tags.py` does not check them yet, and the game does not read them yet. Write none until the first one, a market stall, works.
