> **Finished 26 Dec 2026:** all 1680 types of the ten cultures are done and pushed. Nothing is running. What follows is history; the table and batches below are those of 25 Dec.

# Handoff of the culture run (24 Dec 2026, 15:15 local)

Written when the run was going to move to another machine; the user then let it go on at the first one (24 Dec, 17:40). Do not run it on two machines at once. The table and batches are updated at the end of a round. Read this first, then `RUN.md` (how the manager works), `CULTURES.md` (the builders' brief), `REFERENCE_PACKS.md` and `TAGS.md`.

## Set up a new machine
1. Clone this repo and `https://github.com/simenstroek/Geode` next to it, then `cargo build --release` in Geode (the run used commit 50d5c5a). Or set `GEODE_EXE` to a build. If the user works in Geode on the same machine, use a copy of the exe, so a rebuild does not get in the way. **Never start geode.exe without arguments or with `--version`: it opens the app.**
2. `pip install pillow`. The scripts in `tools/run/` need bash (Git Bash on Windows).
3. References stay on Google Drive and never go in git: `GeodeLibrary/Reference/Cultures` (`G:\My Drive\...` on the old machine). Cut them with `python tools/refs.py "<that folder>"`: 30 sheets to 1920 cells in `_scratch/refs/`, a few seconds. Every `cells` entry in the ten cultures has its picture there. Look in that folder for new sheets at the start of every round.
4. `python tools/culture_types.py left` and `python tools/tags.py test` should both run.
5. Images in `img/` are not in git. `python tools/lib.py build <type dir>` makes them again.

## Where it stands (25 Dec 2026, about 01:00 local)
1550 of 1677 types done in the ten cultures. What is open is nearly all hero work.

| culture | done | open | open types |
|---|---|---|---|
| Korean | 171 | 0 |  |
| Norse | 169 | 0 |  |
| Celtic | 174 | 4 | statue_warrior_stone cauldron_gundestrup cup_hoard_gold tree_yew_ancient |
| Native American | 158 | 8 | totem_serpent_mound house_earth_lodge cliff_dwelling fireplace_corner tower_round_stone kiva_roofed house_grass courtyard_adobe |
| Maori | 154 | 5 | pa_terraced_hill bridge_carved house_long_veranda storehouse_carved_high marae_terrace |
| First Nations | 162 | 4 | pole_mortuary statue_bear_mother canoe_grave_house cache_carved_legs |
| Latin American | 157 | 21 | church_colonial ballcourt_ring churros_chocolate head_serpent_feathered mask_rain_god relief_jaguar balustrade_serpent stone_sun_hitching arch_baroque capital_twisted gate_iron_scroll arch_corbelled pyramid_serpents palace_columns pyramid_talud_dark tower_sun_curved church_baroque_front cloister_corner house_corner_balcony town_hall fort_corner_sentry |
| African | 160 | 17 | obelisk_aksum church_rock_hewn great_wall_zimbabwe pinnacle_egg arch_lobed doorframe_swahili door_swahili palace_earth_tower gate_earth_towers mosque_front house_tower_batammariba house_swahili_front mosque_porch_white tomb_domed house_shell_earth fort_kasbah gate_ornate_earth |
| Chinese | 127 | 29 | lantern_palace vase_dragon ding_bronze rock_scholar pipa bells_bianzhong armchair_horseshoe screen_lacquer guandao shield_tiger armour_lamellar junk statue_crane statue_buddha_chinese warrior_terracotta horse_tang screen_wall pagoda_seven bell_tower gate_tower_city tower_great_wall paifang_wood paifang_stone hall_palace teahouse tulou pavilion_six pavilion_lake bridge_covered |
| Indian | 118 | 39 | lamp_tiers lantern_pierced tabla sitar parasol_royal throne_lion_indian jhoola statue_elephant nandi statue_ganesha statue_nataraja statue_buddha_indian statue_apsara talwar gada howdah rath_chariot column_ashoka doorway_cusped_red door_panelled_indian jharokha chhatri dome_marble roof_temple_tiers panel_peacock spout_makara knocker_elephant knocker_lion_indian gate_fort gate_iwan gate_chhatris gopuram temple_nagara taj stupa palace_pavilion haveli stepwell_corner ghat_pavilion |

## Next batches
- **Opus:** Chinese gates, pagoda, halls (he45: screen_wall, paifang_wood, paifang_stone, pagoda_seven, bell_tower, gate_tower_city), Indian doors, domes, statues and temples, the last First Nations, Maori and Native American heroes, Latin and African carving.
- **Sonnet:** the redos below, then the plainer hero buildings of the African and Latin American packs. Sonnet built such buildings well in sh12, sh15 and sh34.
- **After that:** write new type lists for the ten cultures by own judgement (user), bare things only, no people or animals but statues.

**Redo:** latin churros_chocolate (ridged sticks, sugar crust), celtic cup_hoard_gold (few big clear pieces), celtic tree_yew_ancient (one massive trunk with a hollow).

**To add:** an Indian corner piece for temple/frieze_elephants (its picture is a corner).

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
he29 tiled roofs (`slope`, `hipped`, `gabled`); he30 interlace (`ribbons`, `chain`); he16 `fine`, `up`, `knot`; he15 `double` spirals, `carve`; he28 dragon head, `volute`, `plates`; ar01 Korean, ar02 Norse, ar03 Celtic, ar04 African and pueblo, ar05 Latin and First Nations, ar06 Maori kits; he17 longhouse sod and stave church; sh07 turf; he27, he18 Maori figures; people.py, beasts.py anatomy for statues; he35, he36 Maori faces and ancestors; he37 to he40 Northwest Coast formline and crest poles; sh23, sh24, sh27 Chinese kit; he41 to he43 Chinese brackets, dragons, lion; sh29, sh32 Indian kit; he44 elephants; sh09, sh14 shaggy thatch.

## Known loose ends
- Slow to build (35 to 50 s, the aim is 30): norse cabin_sod, byre, rampart_earth; celtic steps_rough.
- The `hollow` tags on clothes, bow, sword, kite, cloak and bonnet were set in the candidate files, not in the scripts: running he21, he24, ex03 or ex04 again would lose them.
- Korean fortress walls (1.6 m thick) have no corner post; bastion_square is the corner.
- The joint of norse corner_log was not checked (`joint.py` cannot draw it). Norse doors and windows of the early batches were only checked in the fantasy stone wall.
