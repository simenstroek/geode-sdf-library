# Instructions for agents adding assets

Goal: a large library of static, solid SDF assets covering anything a player might type into a game, with a thumbnail for browsing, small enough for GitHub.

## Before you start
1. Build Geode (https://github.com/simenstroek/Geode, `cargo build --release`) and set `GEODE_EXE`, or clone it next to this repo.
2. `pip install pillow`. The judge also needs the `claude` command line, signed in.
3. Read `_brief/GUIDE.md`, `_brief/CONSTRUCTION.md` (how to build with cuts, seams, repeats and mirrors instead of loose boxes) and `_brief/JUDGING.md`. They are the bar. Then `_brief/TAGS.md`: how to split layers, and the `tags` block every new asset must have. `tools/sdfkit.py` has the shape helpers.
   Use Geode 0.44 or later (`seam`, group mirror and repeat).
4. Claim work: one agent owns a type folder at a time, on its own branch, and opens a pull request. Do not edit other type folders.

## Scope
- Cultures: Roman, Medieval European, Japanese first; then Sci-fi as six packs of their own (cyberpunk, space opera, classic futurism, art deco, post-apocalypse, space ships as hull and interior pieces) and scifi kitbash (hull panels, machine parts and greebles); then open-world fantasy, Middle Eastern, Indian, Chinese, Korean, Native American, Maori, First Nations, African, Latin American, Norse, Celtic, Greek, Mesopotamian, Southeast Asian (Khmer, Thai, Balinese), Steppe.
- Anything goes: modern-day and everyday objects, food, plants, whole vehicles and whole buildings, weapons and armour, as well as kit pieces and parts.
- An asset that belongs to no culture goes in a themed pack of its own (such as `everyday`, `food`, `vehicles`, `nature`). The pack name is what goes in `culture` in `types.json`.
- No living people or animals. Only statues, carvings, masks, toys and models of them, clearly made of stone, wood, metal, clay or the like (user, 24 Dec 2026). The few living ones already in the library stay for now.
  Exception (user, 24 Dec 2026, evening): the pets, farm and zoo animals of `everyday/` are lifelike standing or sitting figures in their natural coat and colours, or toys. Never call them taxidermy. See `_brief/EVERYDAY.md`.
- Thin things (leaves, flags, cables) are fine as subjects, but build them chunky: nothing thinner than about 2% of the longest side.
- No reskins: an asset is not a recoloured copy of another.
- Native peoples (Native American, Maori, First Nations): carved figures, masks and crest-style designs are fine, after the reference sheets (user, 23 Dec 2026). Do not copy one particular real work. Ancient cultures and major religions: symbols are fine.
- No liquids, flames, smoke or other gases: the game draws them. Build the thing empty and unlit, and mark the place with a socket (`_brief/TAGS.md`).
- Every model is made after Gemini reference pictures. One made fast to try something may go without, but gets a `redo` line in its `type.json` and a place in `_brief/WANTED.md`, "To make again" (user, 26 Dec 2026).
- Reference sheets and cells made from them never go in git: they stay on the shared Google Drive (user, 24 Dec 2026; `tools/refs.py` cuts them).
- Life size: everything new is built at its real size, no enlarged small things (user, 25 Dec 2026). Enlarged ones already here stay.
- Few shapes: aim below 1,000 points, and splines only for what bends. `_brief/GUIDE.md`, "How many shapes, and when a spline" (user, 28 Dec 2026).
- No textures: one material per layer, and moving parts in layers of their own (`_brief/TAGS.md`).

## The loop for one type
1. New pack: write `<culture>/types.json` (see `roman/types.json`), then `python tools/lib.py init <culture>/types.json`.
2. Write about 10 candidates, `candidates/c01.json` upward, using the next free numbers. Cheap models can do this from the brief. Each has a `tags` block (`_brief/TAGS.md`).
3. `python tools/lib.py build <type dir>` (gates: builds, validates, one piece, size, tags) then `python tools/lib.py contact <type dir>`.
4. **Look at the sheet.** If every candidate is weak, which is common for anything with structure, design one yourself in code (see `tools/hand_*.py`) and add it as a candidate.
5. `python tools/lib.py promote <type dir> cNN`. Look at `thumb.png`.
6. Add any missing words the builders reported to `vocab.json`, then `python tools/tags.py test`. Run `python tools/index.py` (needs a Geode with `--measure`) and look for absurd weights.
7. Judge: `python tools/elo.py run --type <id> --pairs 20`.

`"redo": "<why>"` in a `type.json` means the promoted asset is a placeholder to be made again, see `_brief/REDO.md` (user, 25 Dec 2026: all of `everyday`, `food` and `vehicles` so far). List them with `git grep -l '"redo"' -- "*/type.json"`. Take the line out when the new one is promoted.

## Judging and ratings
- `tools/elo.py` rates candidates against each other **within one type** (Haiku, blind, sides randomised). Ratings are in `elo.json`. It does not rank one type against another.
- Haiku matched the human on 21 of 26 pairs: good enough to screen over many rounds, not to overrule the human.
- `python tools/elo.py report` lists types where another candidate has overtaken the promoted one. Nothing is promoted automatically: look first.
- The human's votes (`votes/`) count double; a candidate they marked redo cannot lead. Never edit votes or ratings by hand.
- Run one judge process at a time.

## Status
- Roman: 66 of 66 types have a promoted asset.
- Medieval European: 56 of 56 types have a promoted asset.
- Japanese: being redone with 45 new types (101 in all), see `_brief/JAPANESE2.md`.
- Cyberpunk: 56 of 56 types have a promoted asset.
- Space Opera: 60 types listed, 60 done. Classic Futurism: 60 types listed, 60 done. Art Deco: 60 types listed, 60 done. Post-apocalypse: 3 of 60. Fantasy: 255 types listed, 255 done. Scifi kitbash: next after Japanese. Space ships and the later cultures: not started.
- `everyday`, `food` and `vehicles`: the redo, `_brief/WANTED.md` and sheets 13 to 18 are done (30 Dec 2026). Open: four without a picture and 57 figures of people, see `_brief/WANTED.md`.
- **Next: `_brief/GROW.md`, 2624 new things in 41 sheets of 64, each sheet to be claimed by one agent (30 Dec 2026).**
  Done: 1 to 5, 13 to 34, 36 to 38. Open: 6 to 12 (6, 7 and 10 partly done, see their claim lines) and 35, 39, 40, 41. The library's machine stopped on 31 Dec 2026; what is left of 35, 39, 40 and 41, and how to go on: `_brief/GROW_HANDOFF.md`.
- **The culture run (the eight below, Chinese and Indian) is finished (26 Dec 2026): all 1680 types of the ten cultures have a promoted asset. No new types there unless the user asks.**
- Korean, Native American, Maori, First Nations, African, Latin American, Norse, Celtic: started 23 Dec 2026 from reference sheets, see `_brief/CULTURES.md`; `python tools/culture_types.py left` lists what is open. Order: sheet items (nearly all done), a house kit and buildings per culture (`tools/architecture_types.py`), then more types each: statues, vehicles, food, furniture, plants (`tools/expansion_types.py`). New reference sheets (24 Dec 2026): elements and large architecture for these eight, and full sets for Chinese and Indian: they come before any type without a picture. This run owns these ten cultures only; the older packs (Roman, Art Deco and so on) are being reworked by another agent.
