# Instructions for agents adding assets

Goal: a large library of static, solid SDF kit pieces and props, one culture per asset, with a thumbnail for browsing, small enough for GitHub.

## Before you start
1. Build Geode (https://github.com/simenstroek/Geode, `cargo build --release`) and set `GEODE_EXE`, or clone it next to this repo.
2. `pip install pillow`. The judge also needs the `claude` command line, signed in.
3. Read `_brief/GUIDE.md`, `_brief/CONSTRUCTION.md` (how to build with cuts, seams, repeats and mirrors instead of loose boxes) and `_brief/JUDGING.md`. They are the bar. `tools/sdfkit.py` has the shape helpers.
   Use Geode 0.44 or later (`seam`, group mirror and repeat).
4. Claim work: one agent owns a type folder at a time, on its own branch, and opens a pull request. Do not edit other type folders.

## Scope
- Cultures: Roman, Medieval European, Japanese first; then Sci-fi as six packs of their own (cyberpunk, space opera, classic futurism, art deco, post-apocalypse, space ships as hull and interior pieces) and scifi kitbash (hull panels, machine parts and greebles); then open-world fantasy, Middle Eastern, Indian, Chinese, Korean, Native American, Maori, First Nations, African, Latin American, Norse, Celtic, Greek, Mesopotamian, Southeast Asian (Khmer, Thai, Balinese), Steppe.
- 40 to 60 asset types per culture or Sci-fi pack. Architecture pieces (not whole buildings), static props, vehicle parts (not vehicles). Nature may be its own category or biomes.
- No culture-neutral assets, no reskins. Nothing modern-day, animated, thin or delicate (plants, flags, banners). No weapons or armour unless decorative.
- Native peoples (Native American, Maori, First Nations): generic forms only, no specific symbols or designs. Ancient cultures and major religions: symbols are fine.
- No textures: material is separated by layer.

## The loop for one type
1. New pack: write `<culture>/types.json` (see `roman/types.json`), then `python tools/lib.py init <culture>/types.json`.
2. Write about 10 candidates, `candidates/c01.json` upward, using the next free numbers. Cheap models can do this from the brief.
3. `python tools/lib.py build <type dir>` (gates: builds, validates, one piece, size) then `python tools/lib.py contact <type dir>`.
4. **Look at the sheet.** If every candidate is weak, which is common for anything with structure, design one yourself in code (see `tools/hand_*.py`) and add it as a candidate.
5. `python tools/lib.py promote <type dir> cNN`. Look at `thumb.png`.
6. Judge: `python tools/elo.py run --type <id> --pairs 20`.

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
- Space Opera: 60 types listed, 60 done. Classic Futurism: 60 types listed, 60 done. Art Deco: 60 types listed, 60 done. Post-apocalypse: 3 of 60. Fantasy: 20 done. Scifi kitbash: next after Japanese. Space ships and the later cultures: not started.
