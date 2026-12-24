# Handoff of the culture run (24 Dec 2026, 15:15 local)

Written when the run was going to move to another machine; the user then let it go on at the first one (24 Dec, 17:40). Do not run it on two machines at once. The table and batches below are as of 15:15. Read this first, then `RUN.md` (how the manager works), `CULTURES.md` (the builders' brief), `REFERENCE_PACKS.md` and `TAGS.md`.

## Set up a new machine
1. Clone this repo and `https://github.com/simenstroek/Geode` next to it, then `cargo build --release` in Geode (the run used commit 50d5c5a). Or set `GEODE_EXE` to a build. If the user works in Geode on the same machine, use a copy of the exe, so a rebuild does not get in the way. **Never start geode.exe without arguments or with `--version`: it opens the app.**
2. `pip install pillow`. The scripts in `tools/run/` need bash (Git Bash on Windows).
3. References stay on Google Drive and never go in git: `GeodeLibrary/Reference/Cultures` (`G:\My Drive\...` on the old machine). Cut them with `python tools/refs.py "<that folder>"`: 30 sheets to 1920 cells in `_scratch/refs/`, a few seconds. Every `cells` entry in the ten cultures has its picture there. Look in that folder for new sheets at the start of every round.
4. `python tools/culture_types.py left` and `python tools/tags.py test` should both run.
5. Images in `img/` are not in git. `python tools/lib.py build <type dir>` makes them again.

## Where it stands
953 of 1363 types done in the eight started cultures. Chinese and Indian: lists ready, nothing built.

| culture | done | open |
|---|---|---|
| Korean | 171 | 0 |
| Norse | 147 | 22 |
| Celtic | 142 | 34 |
| Native American | 103 | 63 |
| Maori | 103 | 56 |
| First Nations | 102 | 64 |
| Latin American | 93 | 85 |
| African | 92 | 86 |
| Chinese | 0 | 156 |
| Indian | 0 | 157 |

## Next batches
**Opus (heroes, 5 or 6 a batch)**
- he31: norse column_dragon_head, column_serpent_coiled, church_small_round, gatehouse_church, fort_ring, gate_tower_palisade.
- he32: norse hall_mead, boathouse_naust, statue_odin_throne, statue_thor_goats, then the Celtic heroes, with the redo of lintel_beast.

**Sonnet (about 20 a batch)**
- sh09: the redos below, norse bridge_log and house_storage_stabbur, the Celtic post for ramparts, then the rest of Celtic.
- After that the sheet types (`cells` starting with e. or l.) of Latin American, African, Maori, First Nations, Native American.
- Then Chinese and Indian: `python tools/reference_types.py chinese indian` makes the folders, `... left chinese` lists what is open.
- Last the types without a picture (round 2 in `tools/expansion_types.py`). Their briefs were written before the rule of one thing per asset: strip the goods from them first.
- When all of that is done: keep expanding these ten cultures by own judgement (user).

**Redo** (weak candidates are in git, not promoted; use the next free number)
- celtic/architecture/doors/lintel_beast (Opus): the beasts read as snails. Two long S-curved beasts biting each other, ref e.1.6.
- celtic/architecture/roofs/roof_thatch_slope: reads as split shingles. Thick shaggy straw in 3 or 4 soft overlapping tiers, ragged hairy eave, one rope or pole.
- celtic/architecture/garden/spring_niche: the back wall stops short, so there is a see-through gap under the top of the arch. Back of coursed stone; the spout a carved head or block, not an egg.

**To add**
- A Celtic corner post for the ramparts (1.0 m thick, 2.6 m high: wall_rampart, wall_rampart_stairs, gate_stone_tower, gate_drawbridge). The post of the .5 m house kit is too narrow for them.

## Rules from the user that are easy to miss
- Only the ten cultures. Another agent reworks the older packs.
- No living people or animals, only statues. The 11 people and 11 animals already here stay.
- One thing per asset (`TAGS.md`, section 0); sets come later. Older landed pieces that break this are only reworked if the user asks.
- At most 2 Sonnet builders and 1 Opus. Start no batch above 80% of the 5-hour window, stop builders at 90%; the weekly limit does not matter. A full window gave 130 to 190 pieces.
- The user is often away: do not ask, note problems here and go on.

## The loop, as it worked
1. Start a builder with: the briefs to read, "never run geode.exe without arguments", batch id with its script `tools/designs/<batch>.py` and folder `_scratch/<batch>/`, the type list in two parts of ten, which design scripts have useful helpers, and a report of at most 24 lines. Builders do not promote or commit.
2. `python tools/gates.py <dir>:cNN ...` yourself: builders have reported passes that were not.
3. `python tools/review.py _scratch/r_<batch>.png <dir>:cNN ...` and look at every piece beside its reference. `tools/run/look.py [--big]` is for types without a picture, or a closer look. For walls, gates, posts, doors and windows also look at `python tools/joint.py <dir> cNN --wall <dir>`.
4. Approve, or put it on the redo list with a clear note and add it to a later batch.
5. `tools/run/land.sh "message" <dir>:cNN ...` promotes, tests the tags, redraws contact sheets, commits, merges main and pushes. One at a time, in the background. It adds everything in `tools/` and `_brief/`, so half-written design scripts of running builders come along; that is harmless.
6. A new culture's corner post: land it first, then `tools/run/post.sh <culture> <post dir>`.
7. Update this file at the end of a round.

## Helpers in the design scripts (`tools/designs/`)
he29 tiled roofs (`slope`, `hipped`, `gabled`); he30 interlace (`ribbons`, `chain`); he16 `fine`, `up`, `knot`; he15 `double` spirals, `carve`; he28 dragon head, `volute`, `plates`; ar01 Korean, ar02 Norse, ar03 Celtic, ar04 African and pueblo, ar05 Latin and First Nations, ar06 Maori kits; he17 longhouse sod and stave church; sh07 turf; he27, he18 Maori figures; people.py, beasts.py anatomy for statues.

## Known loose ends
- Slow to build (35 to 50 s, the aim is 30): norse cabin_sod, byre, rampart_earth; celtic steps_rough.
- The `hollow` tags on clothes, bow, sword, kite, cloak and bonnet were set in the candidate files, not in the scripts: running he21, he24, ex03 or ex04 again would lose them.
- Korean fortress walls (1.6 m thick) have no corner post; bastion_square is the corner.
- The joint of norse corner_log was not checked (`joint.py` cannot draw it). Norse doors and windows of the early batches were only checked in the fantasy stone wall.
