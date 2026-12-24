"""Types from the architecture reference sheets of 24 Dec 2026 for the eight culture packs (e = building elements, l = large architecture).
  python tools/sheet_types.py    add them to <culture>/types.json and create the type folders (types already there only get their cells)
One line per type: cells | id | category (architecture/ is added unless it starts with props/) | name | real size in metres (largest side) | note. * = hero.
Cells left out are repeats, or pieces the pack already has. Dressed pictures (goods, fires, people, plants) are built bare: one thing per asset."""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from architecture_types import KIT

HAVE = {  # pieces in the lists that now have a picture
"korean": "gate_palace:l.1.2 pagoda_stone:l.2.1 pavilion:l.2.4 stone_lantern:l.2.6 bridge_arch_stone:l.7.1 chimney_tiled:l.8.4 steps_stone:e.5.4",
"native_american": "cliff_dwelling:l.1.4 house_earth_lodge:l.2.7 pueblo_house:l.1.1 tipi:l.3.1 wigwam:l.4.1 longhouse_bark:l.5.1 oven_horno:l.8.1 tower_grain_chickee:l.6.8",
"maori": "house_meeting:l.1.2 storehouse_pataka:l.2.2 gateway_carved:l.3.3 platform_lookout:l.4.2 storage_pit_kumara:l.6.7 cooking_house:l.6.4 bridge_carved:l.7.5 window_surround:e.7.1",
"first_nations": "house_plank:l.1.4 house_longhouse_painted_big:l.2.1 house_pit_interior:l.2.5 platform_drying:l.4.1 smokehouse:l.5.5 post_welcome:e.1.7 door_oval_painted:e.3.3",
"african": "great_wall_zimbabwe:l.3.1 mosque_tower:l.1.1 granary_dogon:l.2.1 shelter_togu:l.2.7 hut_round:l.5.1",
"latin_american": "ballcourt_ring:l.1.5 church_colonial:l.4.1 house_colourful:l.5.1 pyramid_step:l.1.6 bell_gable:l.4.1 fountain_courtyard:l.7.7 temple_step:l.1.2",
"norse": "hall_mead:l.2.2 boathouse_naust:l.4.2 house_storage_stabbur:l.3.2 church_stave:l.1.1 longhouse:l.2.1 bridge_log:l.7.3",
"celtic": "castle_tower_house:l.1.3 clochan_beehive:l.3.1 passage_tomb:l.3.6 roundhouse:l.2.1 broch:l.1.1 hearth_firestones:l.7.8",
}
T = {
"korean": """
e.1.3|bracket_painted|brackets|Painted bracket arm|1.2|dancheong: green with red, blue and white bands, carved lotus underside
e.1.4,e.4.3|beam_painted|beams|Painted beam|2.4|patterned ends, green middle, a flower on the end face; repeats
e.1.5|*dragon_head_beam|carvings|Carved dragon beam head|1.0|open jaw, horns, mane, scaled neck
e.1.6|bracket_carved|brackets|Carved wooden bracket|1.1|bare timber, scrolled leaf brackets both ways
e.2.3|tile_end_lotus|roofs|Round lotus end tile|.35|grey tile with a lotus disc
e.2.4|tile_end_dragon|roofs|Curved eave tile|.4|crescent face with a relief
e.2.5|tile_ridge_dragon|roofs|Dragon ridge plaque|.5|arched grey plaque with a dragon in relief
e.2.7|*statue_roof_guardian|props/statues|Roof guardian beast|.7|horned grey clay beast sitting on a tile base
e.3.2|window_lattice_flower|windows|Flower lattice window|1.4|star and flower lattice in a frame; cut
e.3.3|transom_lattice|windows|Lattice transom|1.6|low wide panel, stepped lattice round a paper field; cut
e.3.4|transom_carved|windows|Carved transom|1.6|pierced vines and one flower; cut
e.3.5|door_lattice_double|doors|Double lattice doors|2.1|two leaves with solid lower panels; cut
e.3.6|window_round_lattice|windows|Round lattice window|1.2|round frame, stepped lattice, paper; cut circle
e.3.7|door_sliding_paper|doors|Sliding paper door|2.0|one paper leaf in front of a lattice leaf; cut, leaf slides
e.4.2|post_square_plain|posts|Square timber pillar|3.0|chamfered, long cracks
e.4.4|beam_curved|beams|Curved tie beam|2.6|naturally bowed timber, tenon ends
e.4.7|railing_wood|fences|Wooden veranda railing|2.0|low panels with cloud cut-outs, round top rail; repeats
e.4.8|gable_painted|roofs|Tiled gable end|3.0|bowed tile verge over red boards, carved pendant
e.5.1|plinth_square|columns|Square pillar stone|.6|dressed top on a rough block
e.5.2|plinth_round|columns|Round pillar stone|.7|drum on a square slab
e.5.3|balustrade_stair_stone|stairs|Stone stair balustrade|1.8|sloped rail, ball-topped post, spiral on the end stone
e.5.5|wall_fieldstone|walls|Fieldstone wall|3.0|fitted rounded stones; wall sockets
e.5.7|balustrade_stone|fences|Stone balustrade|2.2|posts with ball tops, vase-shaped supports; repeats
e.6.3|bolt_iron|props/hardware|Iron door bolt|.4|bar sliding through three plates; the bar slides
e.6.4|corner_iron|props/hardware|Iron corner strap|.4|L-shaped, leaf tips, pierced corner
e.6.6|boss_iron|props/hardware|Domed door boss|.25|big dome in a ring of rivets
e.6.7|lantern_bracket|props/lighting|Lantern on a wall bracket|.8|six-sided iron lantern with paper panes; flame socket
e.7.2|wall_brick_flower|walls|Grey brick wall with flowers|3.0|flower blocks in the middle courses; wall sockets
e.7.3|wall_brick_stone|walls|Brick and granite wall|3.0|granite blocks below, brick above, flat tile cap; wall sockets
e.7.5|gate_picket|fences|Picket fence|2.0|pointed pales between posts; repeats
e.7.6|fence_bamboo|fences|Woven bamboo fence|2.0|bamboo frame; repeats
e.8.1|*statue_phoenix_wood|props/statues|Carved phoenix|.9|spread wings, long crest, on a small block
e.8.3|finial_lotus|carvings|Lotus bud post cap|.5|
e.8.4|*statue_lion_stone|props/statues|Stone lion|1.0|sitting on a square plinth, curly mane
e.8.5|bell_wind|props/decor|Wind bell|.3|small bronze bell with a fish-shaped plate; hangs
e.8.6|lantern_housing_stone|garden|Stone lantern head|.8|octagonal light chamber on a lotus base; flame socket
e.8.8|ornament_gable_clay|carvings|Clay gable ornament|.7|terracotta cloud scrolls
l.1.1|*gate_three_bay|gates|Three-bay shrine gate|7.0|four red pillars, high middle roof, two lower sides
l.1.3|gate_red_arrow|gates|Red spiked gate (hongsalmun)|6.0|two round posts, two rails with upright spikes, emblem in the middle
l.1.4|*pavilion_two_storey|buildings|Two-storey pavilion|7.0|open upper floor with railings on pillars, hip roof
l.1.5|*tower_watch|buildings|Fortress watchtower|7.0|battered stone base with a door, two-tier wooden pavilion
l.2.3|pavilion_hexagonal|buildings|Six-sided pavilion on stilts|5.0|
l.2.5|hall_shrine|buildings|Shrine hall|7.0|gabled roof, red pillars, open middle door, stone platform
l.3.1|*house_hanok_l|buildings|L-shaped hanok|8.0|plaster and timber, veranda, tiled roof with a valley
l.3.2|house_courtyard|buildings|Courtyard house|9.0|four wings round a yard, small gate
l.3.5|house_two_storey|buildings|Two-storey hall|7.0|balcony all round
l.4.1|*hall_throne|buildings|Palace throne hall|10.0|double roof on a two-step stone terrace with balustrades
l.4.5|corridor_covered|buildings|Covered corridor|7.0|curved in plan, tiled roof on pillars
l.4.7|*bridge_covered|bridges|Covered bridge|8.0|red railings, three-part tiled roof, stone piers
l.5.1|wall_fortress|walls|Fortress wall|5.0|granite blocks, crenels; wall sockets
l.5.5|wall_fortress_stairs|walls|Fortress wall with stairs|5.0|stairs up the inner side; wall sockets
l.5.4|bastion_square|buildings|Square bastion|6.0|crenellated top, battered sides
l.5.7|bastion_round|buildings|Half-round bastion|7.0|
l.4.6,l.6.1|terrace_stone|buildings|Stone terrace with balustrade|7.0|stairs on two sides
l.6.3|terrace_flower|garden|Stepped flower terrace|5.0|empty stone beds, middle stairs
l.7.4|pond_square|garden|Square lotus pond|5.0|stone rim with balustrade; water socket
l.7.8|bridge_beam_stone|bridges|Stone beam bridge|6.0|slab deck on square piers, balustrade
l.8.5|storehouse_hanok|buildings|Timber storehouse|5.0|plaster upper wall, plank doors, tiled roof
l.8.6|granary_plank|buildings|Raised plank granary|5.0|
l.8.7|kitchen_house|buildings|Kitchen house with chimney|5.0|stone chimney at the gable; smoke socket
""",
"norse": """
e.1.2|finial_spiral|roofs|Spiral serpent gable finial|1.6|slim coiled head on crossed bargeboards
e.1.3|finial_cross|roofs|Ringed cross gable finial|1.6|
e.1.4|*cresting_dragons|roofs|Dragon ridge cresting|2.4|two beasts biting an interlace, on a strip of shingles; repeats
e.1.5|bargeboard_stepped|roofs|Stepped bargeboard|2.4|zigzag carving
e.1.6|bargeboard_interlace|roofs|Interlace bargeboard|2.4|
e.1.7|beam_head_dragon|carvings|Dragon beam end|1.2|
e.2.1|shingles_diamond|roofs|Diamond shingle panel|1.2|repeats
e.2.2|shingles_round|roofs|Round-tailed shingle panel|1.2|repeats
e.2.5|hatch_smoke|roofs|Roof hatch|1.4|propped plank flap on a piece of roof; smoke socket, flap hinges
e.2.6|louvre_roof|roofs|Smoke louvre|1.8|slatted turret with its own little roof; smoke socket
e.2.7|roof_boards|roofs|Board roof section|2.4|over- and underlapping boards on poles
e.2.8|roof_thatch_ridge|roofs|Thatched roof section|2.6|crossed ridge poles
e.3.2|lintel_interlace|doors|Carved lintel|1.8|
e.3.3|door_plank_strap|doors|Plank door with iron straps|2.0|studs, ring; cut
e.3.4|*door_arched_carved|doors|Arched carved door|2.2|interlace leaf in a round-topped frame; cut arch
e.3.5|shutters_plank|windows|Pair of plank shutters|1.0|strap hinges; cut
e.3.6|window_louvred|windows|Louvred window|1.1|cut
e.3.7|step_carved_stone|doors|Carved doorstep|1.4|
e.3.8|*portal_carved|doors|Carved arched portal|2.8|interlace on both posts and round the arch, open; cut arch
e.4.1|column_cushion|columns|Column with a cushion capital|2.8|interlace capital, ringed base
e.4.2|*column_dragon_head|columns|Column with a dragon head|2.8|
e.4.5|*column_serpent_coiled|columns|Column with a coiled dragon|2.8|
e.4.8|pilaster_interlace|columns|Interlace pilaster|2.4|
e.5.1|corner_log|walls|Log corner joint|1.4|crossed notched logs
e.5.2,e.5.7|brace_post|brackets|Post with a curved brace|1.6|
e.5.4|truss_king_post|roofs|King post truss joint|2.0|
e.6.1|wall_plank|walls|Plank wall|3.0|upright boards; wall sockets
e.6.3|wall_log|walls|Log wall|3.0|wall sockets
e.6.4|wall_clapboard|walls|Clapboard wall|3.0|overlapping level boards; wall sockets
e.6.5|fence_wattle|fences|Wattle fence|2.0|repeats
e.6.6|wall_stone_mossy|walls|Mossy stone wall|3.0|wall sockets
e.7.3|bolt_door|props/hardware|Door bolt on plates|.4|the bar slides
e.7.5|strap_corner|props/hardware|Iron corner strap|.4|
e.8.1|steps_wood|stairs|Wooden steps|1.6|
e.8.2|railing_interlace|fences|Interlace railing|1.8|repeats
e.8.4|platform_low|floors|Low plank platform|1.8|
e.8.6|gutter_log|roofs|Hollowed log gutter|1.6|
l.1.3|*church_small_round|buildings|Small stave chapel|6.0|rounded apse, one spire
l.1.4|belfry_wood|buildings|Free-standing belfry|6.0|open timber frame on a stone foot, shingled roof
l.1.5|*gatehouse_church|gates|Carved lychgate|5.0|two small side houses, high arched passage
l.1.6|arcade_covered|buildings|Covered arcade|6.0|carved posts, shingled roof
l.2.5|house_gable_cross|buildings|House with crossed gable beasts|6.0|
l.2.6|hall_trelleborg|buildings|Bow-sided hall|8.0|curved shingled roof, slanting side posts
l.3.1|storehouse_stilts|buildings|Storehouse on posts|4.5|stairs, log walls
l.3.3|loft_balcony|buildings|Loft house with gallery|6.0|open ground floor
l.3.4|root_cellar|buildings|Turf root cellar|3.6|stone front, plank door
l.3.8|shed_wood|buildings|Open woodshed|4.0|bare, no logs
l.4.4|crane_dock|docks|Jetty with a crane|5.0|swinging beam with a rope
l.4.8|steps_harbour|docks|Harbour steps|3.6|
l.5.1|*fort_ring|buildings|Ring palisade|8.0|log ring on a stone bank, plank gate
l.5.2|*gate_tower_palisade|gates|Timber gate tower|6.0|crenellated platform over an arch; wall sockets both sides
l.5.3|tower_watch_stone|buildings|Watchtower on a stone base|6.5|
l.5.4|rampart_earth|fences|Earth rampart with stakes|4.0|wall sockets
l.6.2|smithy_open|buildings|Open smithy|5.0|stone chimney, plank roof; bare; smoke socket
l.6.3|house_thatched|buildings|Wattle and daub cottage|5.0|
l.6.4|oven_shelter|buildings|Bake oven under a roof|3.6|clay dome on stones; fire and smoke sockets
l.6.5|cabin_sod|buildings|Log cabin with a sod roof|5.0|
l.6.6|byre|buildings|Byre|5.0|wide open doorway, sod roof
l.7.1|tower_watch_thatch|buildings|Thatched lookout|6.0|
l.7.2|bridge_covered_norse|bridges|Covered bridge|6.0|humped, shingled roof
l.7.7|gate_yard|gates|Farmyard gate|4.0|carved beam, plank leaves; wall sockets both sides
""",
"celtic": """
e.1.1|frieze_spiral|carvings|Spiral frieze stone|1.6|triple spirals, wavy top; repeats
e.1.2|frieze_interlace|carvings|Interlace frieze stone|1.6|repeats
e.1.3|*corbel_horse|brackets|Horse head corbel|.9|
e.1.4|bracket_scroll|brackets|Scrolled stone bracket|.9|spirals down the front
e.1.5|panel_triskele|carvings|Triple spiral panel|1.0|
e.1.6|lintel_beast|doors|Beast interlace lintel|1.8|two short stone feet
e.1.7|cornice_scroll|carvings|Scroll cornice|1.6|repeats
e.1.8,e.8.4|gable_stone|roofs|Stone gable with a finial|1.8|
e.2.4|quoin_interlace|walls|Carved corner stones|1.2|
e.2.5|battlement|walls|Stone battlement|3.0|wall sockets
e.2.7|roof_slab|roofs|Stone slab roof section|2.4|
e.2.8|corbel_stepped|brackets|Stepped corbel|.9|
e.3.1|column_interlace|columns|Interlace column|2.4|
e.3.2|pillar_spiral|columns|Square spiral pillar|1.8|
e.3.4|plinth_knot|columns|Battered plinth with knots|1.2|
e.3.6|pilaster_scroll|columns|Scroll-topped half column|2.4|
e.3.7|post_brace_t|posts|Carved T post|2.6|
e.3.8|post_carved_spiral|posts|Carved wooden post|2.4|
e.4.1|doorframe_timber|doors|Timber doorway with iron straps|2.3|open; cut
e.4.2|door_round_top|doors|Round-topped plank door|2.1|cut arch
e.4.3|step_spiral|doors|Spiral doorstep|1.4|
e.4.4|window_lancet|windows|Lancet window|1.6|cut pointed
e.4.6|arch_stone_door|doors|Round stone doorway|2.6|open; cut arch
e.4.8|gate_plank_small|doors|Plank gate leaf with a bolt|1.4|cut
e.5.1|fence_wattle_c|fences|Woven hurdle|1.8|repeats
e.5.3|roof_thatch_slope|roofs|Thatched roof slope|2.6|layered, ragged eave; repeats
e.5.7|truss_queen|roofs|Roof truss|3.4|
e.5.8|*gable_boards_spiral|roofs|Carved gable boards|2.6|spirals at the feet, round finial
e.6.2|arch_ring|arches|Round stone arch|2.0|
e.6.4|steps_rough|stairs|Rough stone steps|2.0|
e.6.5|paving_cobble|floors|Mossy cobbles|1.6|repeats
e.6.7|gutter_stone|floors|Stone gutter|1.0|repeats
e.7.1|latch_ring|props/hardware|Ring latch plate|.4|
e.7.3|*knocker_bronze_knot|props/hardware|Bronze knot door ring|.35|
e.7.6|torch_holder|props/lighting|Iron torch bracket|.6|empty cage; flame socket
e.8.1|*font_stone|props/religious|Carved stone basin|1.0|spiral roundels; water socket
e.8.3|slab_cross|props/monuments|Cross slab|1.6|
e.8.7|spout_stone|roofs|Stone water spout|.9|water socket
l.1.5|broch_ruin|buildings|Low broken broch|6.0|heavy lintel door
l.1.6|tower_round_battlement|buildings|Round tower with battlements|7.0|
l.2.2|*roundhouse_double|buildings|Two-tiered roundhouse|8.0|
l.2.4|cottage_thatch|buildings|Thatched stone cottage|6.0|two chimneys; smoke sockets
l.2.8|longhouse_celtic|buildings|Timber longhouse|7.0|wattle walls, rounded thatch
l.3.2|clochan_double|buildings|Double beehive hut|6.0|
l.3.4|oratory|buildings|Stone oratory|4.5|pyramid slab roof with a finial
l.3.5|*chapel_stone|buildings|Stone chapel|6.5|steep stone roof, small windows
l.4.1|ringfort|buildings|Stone ringfort|9.0|round wall with inner steps and a gate
l.4.2|gate_stone_tower|gates|Gate with a timber tower|6.0|wall sockets both sides
l.4.3|wall_rampart|walls|Rampart with a timber breastwork|5.0|wall sockets
l.4.5|*gate_castle|gates|Twin-towered gatehouse|8.0|wall sockets both sides
l.4.6|wall_rampart_stairs|walls|Rampart with stairs|5.0|wall sockets
l.4.8|gate_drawbridge|gates|Drawbridge gate|5.0|the bridge hinges
l.5.1|*crannog|buildings|Lake house on piles|8.0|round thatched house, railed deck
l.5.2|platform_piles|docks|Railed pile platform|5.0|
l.5.5|walkway_defended|docks|Defended pile walkway|6.0|spiked breastwork, small thatched hut
l.6.1|bridge_arch_celtic|bridges|Humped stone bridge|6.0|
l.6.3|bridge_two_arch|bridges|Two-arched bridge|7.0|
l.6.5|sluice|docks|Stone sluice gate|4.0|plank gate slides; water socket
l.6.6|clapper_bridge|bridges|Clapper bridge|4.5|great slabs on rough piers
l.7.2|cross_terrace|props/monuments|Cross on a stepped terrace|5.0|
l.7.3|*stone_circle|props/monuments|Stone circle|8.0|seven stones, flagged middle
l.7.5|spring_niche|garden|Spring in a stone niche|3.0|water socket
l.7.6|graveyard_walled|props/monuments|Walled graveyard|5.0|
l.7.7|shrine_gabled|buildings|Gabled wayside shrine|3.6|cross on the gable
l.7.8|cairn_kerbed|props/monuments|Kerbed cairn|4.0|
l.8.1|souterrain|buildings|Underground passage entrance|4.0|stairs under a turf roof
l.8.3|tower_lookout_c|buildings|Thatched lookout tower|6.0|
l.8.4|gate_palisade_thatch|gates|Palisade gate with a thatched tower|6.0|wall sockets both sides
l.8.5|sheepfold|buildings|Stone sheepfold|5.0|
""",
"maori": """
e.1.3|bargeboard_single|roofs|Carved bargeboard|2.6|one sloping board, spirals
e.1.5|*bargeboard_fingers|roofs|Bargeboard end with fingers (raparapa)|1.6|four pierced curling fingers
e.1.6|*post_ancestor_slim|posts|Slim ancestor post|2.4|red, one standing figure
e.2.1|*doorway_carved_grand|doors|Grand carved doorway|2.8|figure in the middle of the lintel, paua eyes, carved posts; cut
e.2.3|*post_ancestor_double|posts|Post with two figures|2.6|
e.2.5|sill_heads|doors|Sill with two heads|2.0|
e.2.8|door_sliding_figure|doors|Sliding door with a carved figure|1.8|cut, the leaf slides
e.3.1|*panel_ancestor|walls|Ancestor wall panel|2.2|red, standing figure in deep relief
e.3.3|*panel_face|walls|Wall panel with a great face|2.2|spirals below a staring face
e.3.4|panel_plain_border|walls|Plain panel with a notched border|2.2|
e.3.5|panel_tukutuku_steps|walls|Lattice panel with steps|1.6|stairway pattern
e.3.6|panel_tukutuku_zigzag|walls|Lattice panel with zigzags|1.6|
e.3.8|panel_tukutuku_diamond|walls|Lattice panel with flounder diamonds|1.6|
e.4.1|ridge_beam_carved|roofs|Carved ridge log|2.6|
e.4.4|rafter_foot|roofs|Curved rafter foot|1.4|
e.4.6,e.4.7|frieze_scroll|carvings|Painted scroll frieze|2.0|red, black and white kowhaiwhai; repeats
e.5.3|post_figure_capital|posts|Figure post with a bracket top|2.4|
e.5.4|post_t_carved|posts|Carved T post|2.4|
e.5.6|post_bundle|posts|Bundled pole post|2.2|lashed
e.5.7|bracket_carved_m|brackets|Carved wall bracket|.9|
e.5.8|*post_base_face|posts|Post foot with faces|1.2|
e.6.1|*post_head_tattooed|props/statues|Carved head post with moko|1.4|bare weathered timber
e.6.3|stake_carved|fences|Carved palisade stake|2.4|
e.6.5|*gate_lintel_face|gates|Gate frame with a face|2.8|wall sockets both sides
e.6.6|fence_rail_lashed|fences|Lashed rail fence|2.0|repeats
e.7.2|door_plank_paua|doors|Plank door with a paua inlay|1.9|cut
e.7.4|roof_thatch_loose|roofs|Loose reed thatch|2.4|
e.7.5|roof_mat_woven|roofs|Woven mat roof|2.4|
e.7.6|roof_thatch_poles|roofs|Thatch held by crossed poles|2.6|
e.7.7|railing_carved|fences|Carved railing|2.0|pierced spiral panels; repeats
e.8.1|joint_lashed|posts|Lashed pole joint|.8|three poles
l.1.3|*house_long_veranda|buildings|House with a long veranda|7.0|carved posts and railings
l.1.4|gable_wall_reed|walls|Reed gable wall|5.0|
l.1.7|house_cutaway_frame|buildings|Open meeting hall|6.0|one side open, centre post, rafters
l.2.1|*storehouse_carved_high|buildings|High carved storehouse|4.5|carved boards all round
l.2.6|storehouse_plain|buildings|Plain storehouse on legs|4.0|
l.2.4|platform_plain|buildings|Plain timber platform|3.6|
l.3.1|*gate_gable_figures|gates|Gabled gate with three figures|4.0|
l.3.2|gate_arched_palisade|gates|Arched gate in a palisade|4.0|wall sockets both sides
l.3.6|gate_thatched|gates|Thatched gateway|3.6|
l.4.1|tower_carved_figure|buildings|Watchtower with a carved figure|5.5|
l.4.4|palisade_corner_figure|fences|Palisade corner with a carved post|3.6|wall sockets
l.4.7|rampart_palisade|fences|Earth bank with a palisade|4.0|wall sockets
l.4.8|fighting_stage|buildings|Fighting stage behind a palisade|4.5|
l.5.1|terrace_defended|buildings|Defended terrace|5.0|three earth steps, stakes on top
l.5.5|bridge_ditch|bridges|Plank bridge over a ditch|4.0|
l.5.6|retaining_logs|fences|Log retaining wall|4.0|
l.5.7|steps_earth_log|stairs|Log steps in an earth slope|3.6|
l.6.1|house_sleeping|buildings|Low sleeping house|4.5|thatch, stone kerb
l.6.3|house_reed|buildings|Reed house|4.5|
l.7.1|rack_drying|buildings|Drying platform|3.6|bare
l.7.4|steps_deck|stairs|Deck stairs with rails|3.0|
l.8.6|*marae_terrace|buildings|Stone courtyard with carved railings|6.0|
l.8.8|memorial_carved|props/monuments|Fenced memorial stone|3.6|
""",
"first_nations": """
e.1.1|*post_bear|posts|Bear house post|3.0|holding a small figure
e.1.2|*post_eagle|posts|Eagle house post|3.0|painted
e.1.3|*post_orca|posts|Whale house post|3.0|relief on a flat post
e.1.6|*post_raven_painted|posts|Painted raven post|3.0|
e.1.4|post_notched|posts|Notched cedar post|3.0|
e.2.2|*beam_eyes|beams|Beam with painted ends|3.0|crest eyes
e.2.4|roof_frame|roofs|Lashed roof frame|2.4|
e.2.6|bracket_formline|brackets|Carved wall bracket|1.2|
e.3.1|door_ring_carved|doors|Carved oval door ring|2.0|bare wood; cut circle
e.3.2|lintel_formline|doors|Carved lintel on posts|2.4|open; cut
e.3.4|*portal_formline|doors|Carved portal|2.6|figures on both sides; cut arch
e.3.5|door_plank_bar|doors|Plank door with a wooden bar|1.9|cut, the bar slides
e.3.6|window_round_carved|windows|Round carved window|1.2|cut circle
e.3.8|frieze_eyes|carvings|Painted crest board|2.2|
e.4.1|wall_adzed_level|walls|Adzed level planks|3.0|wall sockets
e.4.2|wall_board_silver|walls|Weathered upright boards|3.0|grey; wall sockets
e.4.4|wall_mat_cedar|walls|Cedar mat wall|3.0|wall sockets
e.4.7|wall_sewn_planks|walls|Sewn plank wall|3.0|withe stitches; wall sockets
e.5.1|roof_shakes|roofs|Cedar shake roof section|2.4|
e.5.3|shutter_propped|windows|Propped plank shutter|1.4|cut
e.5.4|hatch_roof|roofs|Roof hatch|1.6|flap hinges; smoke socket
e.5.5|*finial_thunderbird|roofs|Thunderbird gable finial|2.4|spread wings on crossed boards
e.5.6|bargeboard_painted|roofs|Painted bargeboards|3.0|
e.6.1|*screen_whale|interior|Standing whale screen|2.0|painted board on feet
e.6.2|partition_slatted|interior|Slatted partition|2.0|
e.6.3|partition_carved|interior|Carved partition|2.0|
e.6.5|floor_logs|floors|Half-log floor|1.8|repeats
e.6.6|platform_bed|interior|Sleeping platform|2.0|
e.7.1|ladder_notched|stairs|Notched log ladder|2.6|
e.7.4|railing_lashed|fences|Lashed pole railing|1.8|repeats
e.8.1|stone_carved_beast|carvings|Carved foundation stone|1.2|
e.8.4|post_foot_stone|posts|Post on a boulder|1.4|
l.1.1|*house_painted_face|buildings|Low house with a painted front|8.0|
l.1.5|house_shed_side|buildings|Plank house with a lean-to|6.5|stove pipe; smoke socket
l.1.6|house_log_low|buildings|Low log house|6.0|
l.1.8|gable_posts_front|gates|House front with two carved posts|6.0|
l.2.3|*gate_poles|gates|Gate of two carved poles|5.0|
l.2.6|*house_two_poles|buildings|House with two figure poles|7.0|
l.2.7|arch_red_carved|gates|Red carved gate|4.0|
l.2.8|house_small_porch|buildings|Small house with a porch|4.0|
l.3.1|shelter_canoe|buildings|Canoe shed|6.0|bare
l.3.3|shed_drying_open|buildings|Open drying shed|5.0|bare
l.3.4|lean_to|buildings|Lean-to shelter|3.0|
l.3.8|house_sod|buildings|Sod-covered house|5.0|
l.4.2|*cache_carved_legs|buildings|Cache on carved legs|4.0|
l.5.3|rack_shelves_thatch|buildings|Thatched shelf rack|4.0|bare
l.5.6|table_shelter|buildings|Work shelter with a table|3.6|bare
l.6.1|dock_low|docks|Low landing stage|4.0|
l.6.2|dock_square|docks|Square pile dock|3.6|
l.6.3|ramp_canoe|docks|Canoe ramp|4.0|
l.6.5|pavilion_railing|buildings|Railed pavilion|5.0|
l.6.6|bridge_wood_fn|bridges|Arched timber bridge|6.0|
l.7.1|house_tall_pole|buildings|Tall house with a pole|6.0|
l.7.2|corner_logs|walls|Log corner|3.0|wall sockets
l.7.6|gable_painted_face|walls|Painted gable wall|5.0|
l.7.8|wall_retaining_fn|walls|Log and earth wall|4.0|wall sockets
l.8.2|palisade_figures|fences|Palisade with two carved posts|4.0|wall sockets
l.8.3|gate_palisade_carved|gates|Carved palisade gate|4.5|wall sockets both sides
l.8.5|tower_frame|buildings|Lookout frame|5.0|
l.8.8|stage_open|buildings|Open stage|5.0|steps in front
""",
"native_american": """
e.1.1|beam_viga|beams|Peeled log beam|2.6|
e.1.2|ceiling_latillas|roofs|Pole ceiling panel|2.0|repeats
e.1.3|parapet_stepped|walls|Stepped adobe parapet|2.0|
e.1.6|lintel_adobe_carved|doors|Carved adobe lintel|1.8|
e.1.8|corner_sandstone|walls|Sandstone corner|2.0|wall sockets
e.2.1,e.8.5|spout_log|roofs|Log water spout|1.2|water socket
e.2.2|chimney_pot_clay|roofs|Clay chimney|1.0|smoke socket
e.2.4|doorframe_carved|doors|Carved timber doorway|2.2|open; cut
e.2.5|banco|interior|Adobe bench (banco)|1.8|
e.2.6|*fireplace_corner|interior|Beehive corner fireplace|1.5|fire and smoke sockets
e.2.7|hatch_kiva|roofs|Kiva roof hatch|1.4|
e.2.8|flagstones|floors|Sandstone flags|1.6|repeats
e.3.1|post_corbel_log|posts|Forked log post with a corbel|2.6|
e.3.2|fire_pit_deflector|interior|Fire pit with a deflector stone|1.4|fire socket
e.3.5|niche_adobe|interior|Adobe wall niche|1.0|
e.3.6|floor_stone_spiral|floors|Flagstone with a spiral|1.0|
e.3.8,e.4.3|fence_wattle_na|fences|Woven willow fence|1.8|repeats
e.4.1|frame_wigwam|buildings|Wigwam frame|3.6|bent saplings, no cover
e.4.2|bark_sheet|props/materials|Sewn birchbark sheet|1.6|
e.4.4|door_bark|doors|Bark door flap|1.8|cut
e.4.6|wall_bark|walls|Elm bark wall|3.0|wall sockets
e.4.7|window_bark_flap|windows|Window with a bark flap|1.2|cut, flap hinges
e.6.1|post_forked|posts|Forked post|2.2|
e.6.3|brace_lashed|brackets|Lashed corner brace|1.4|
e.6.7|mat_reed|props/household|Reed mat|1.6|
e.7.2|arbour_flat|buildings|Pole arbour|3.6|open lattice roof
e.7.3|arbour_arched|buildings|Arched brush arbour|3.6|
e.7.4|fence_rails|fences|Rail fence|2.0|repeats
e.7.5|doorway_stone_low|doors|Low stone doorway|1.8|open; cut
e.8.3|wall_sandstone|walls|Coursed sandstone wall|3.0|thin and thick courses; wall sockets
e.8.4|steps_adobe|stairs|Adobe steps|1.8|
e.8.6|corbel_capital_wood|columns|Carved corbel capital (zapata)|1.4|
e.8.8|buttress_adobe|walls|Adobe buttress|2.0|
l.1.5|house_adobe_flat|buildings|Flat-roofed adobe house|6.0|
l.1.6|house_adobe_l|buildings|L-shaped adobe house|7.0|low bench along the front
l.1.7|*tower_round_stone|buildings|Round stone tower|6.0|
l.2.1|*kiva_roofed|buildings|Round kiva with a roof|6.0|hatch and ladder; smoke socket
l.2.3|kiva_square|buildings|Square kiva|5.0|open, ladder
l.2.6|earth_house_grass|buildings|Grass-covered pit house|5.0|
l.3.4|tipi_bark|buildings|Bark tipi|4.5|
l.3.5|tipi_frame|buildings|Tipi pole frame|5.5|
l.3.7|tipi_white|buildings|Plain white tipi|5.5|smoke flaps laced shut
l.4.3|lodge_conical_poles|buildings|Conical pole lodge|4.5|
l.4.4|*house_grass|buildings|Grass house|5.0|ribbed beehive of bundled grass
l.4.7|lodge_hide_dome|buildings|Domed hide lodge|4.0|
l.4.8|shelter_ramada|buildings|Lean-to shade|3.0|
l.5.2|frame_longhouse|buildings|Longhouse frame|7.0|
l.5.3|house_bark_gabled|buildings|Gabled bark house|6.0|
l.5.7|gate_palisade_na|gates|Palisade gate|4.0|wall sockets both sides
l.5.8|cabin_log|buildings|Log cabin|5.0|
l.6.1|cache_raised|buildings|Raised log cache|3.6|
l.6.3|granary_thatched|buildings|Thatched granary on posts|4.0|
l.6.5|house_adobe_cube|buildings|One-room adobe house|4.0|
l.6.6|house_stone_small|buildings|Small stone house|4.0|bark roof
l.7.1|*courtyard_adobe|buildings|Adobe forecourt|5.0|gateway and benches
l.7.4|gate_adobe|gates|Adobe gateway|3.6|wall sockets both sides
l.7.6|ruin_corner|buildings|Ruined room corner|3.6|
l.8.3|hearth_camp_frame|interior|Hearth ring with a pot frame|2.0|bare; fire socket
l.8.5|well_adobe|garden|Adobe well|2.2|water socket
l.8.7|seat_terrace_adobe|stairs|Stepped adobe seats|3.0|
""",
"african": """
e.1.1|pinnacle_beams|roofs|Earth pinnacle with beam ends|1.2|
e.1.3|parapet_stepped_af|walls|Stepped earth parapet|2.4|toothed band; repeats
e.1.5|*pinnacle_egg|roofs|Pinnacle with an ostrich egg|1.4|
e.1.6|buttress_ribbed|walls|Ribbed earth buttress|2.0|
e.1.8|parapet_merlons|walls|Rounded earth merlons|2.4|repeats
e.2.1|*arch_lobed|arches|Lobed coral-stone arch|2.6|carved leaf border; cut arch
e.2.2|*doorframe_swahili|doors|Carved Swahili door frame|2.6|open; cut
e.2.3|*door_swahili|doors|Studded Swahili double door|2.6|brass bosses, carved centre post; cut
e.2.4|arch_ogee|arches|Pointed carved arch|2.8|cut pointed
e.2.5|screen_stone_flower|windows|Pierced stone flower window|1.0|cut
e.2.6|niche_coral|interior|Coral-stone niche|1.0|
e.2.7|capital_scroll_af|columns|Scrolled stone capital|.9|
e.3.1|door_carved_figures|doors|Door panel with geometric carving|1.9|cut
e.3.2|window_pierced_wood|windows|Pierced wooden shutters|1.3|four lattice panels; cut
e.3.3|door_bolt_carved|doors|Carved door with a wooden lock|2.0|cut, the bolt slides
e.3.5|doorway_earth_relief|doors|Earth doorway with relief|2.6|open; cut
e.3.8|door_z_brace|doors|Plank door with a Z brace|2.0|cut
e.4.1|wall_mudbrick|walls|Mud brick wall|3.0|beam ends; wall sockets
e.4.2|wall_relief_diamond|walls|Earth wall with diamond relief|3.0|unpainted; wall sockets
e.4.3,e.4.4|wall_chevron_stone|walls|Dry stone wall with a chevron band|3.0|wall sockets
e.4.5|wall_red_clay|walls|Cracked red clay wall|3.0|wall sockets
e.4.6|screen_clay|windows|Pierced clay screen|1.0|repeats
e.5.1|post_carved_bands|posts|Carved square post|2.4|
e.5.4|column_fluted_earth|columns|Fluted earth column|2.4|
e.5.6|post_turned_t|posts|Turned post with a cross beam|2.6|
e.6.1|roof_thatch_gable|roofs|Thatched gable roof section|3.0|
e.6.4|roof_grass_fresh|roofs|Grass fringe roof edge|2.0|
e.6.5|spout_wood_af|roofs|Wooden water spout|1.2|water socket
e.6.8|thatch_cap|roofs|Thatch peak cap|1.2|
e.7.3|bench_curved_stone|garden|Curved stone bench|2.0|
e.7.7|stove_clay|props/kitchen|Three-point clay stove|.8|fire socket
e.7.8|seat_earth|interior|Earth bench with arms|1.6|
e.8.2|pipe_vent_clay|roofs|Pierced clay vent|.6|
e.8.3|lock_wood_brass|props/hardware|Wooden bolt with brass bands|.5|the bolt slides
e.8.4|tile_painted_star|walls|Painted star panel|1.0|
e.8.5|ring_door_brass|props/hardware|Brass door ring|.25|
e.8.7|chimney_clay_cap|roofs|Clay chimney cap|.8|smoke socket
l.1.2|*palace_earth_tower|buildings|Earth palace with a tower|9.0|
l.1.4|*gate_earth_towers|gates|Twin-towered earth gate|8.0|wall sockets both sides
l.1.6|granary_tall|buildings|Tall round granary|5.0|
l.1.7|*mosque_front|buildings|Earth mosque front|9.0|arched bays, pinnacles
l.1.8|tower_cone_eggs|buildings|Conical tower with eggs|7.0|
l.2.2|*house_tower_batammariba|buildings|Two-storey tower house|7.0|round corner turrets with thatch
l.2.4|granary_basket|buildings|Bamboo granary on posts|4.0|
l.2.6|granary_pair|buildings|Pair of round granaries|5.0|
l.3.2|tower_conical_stone|buildings|Conical stone tower|6.0|
l.3.4|enclosure_round|buildings|Round stone enclosure|7.0|
l.3.6|terrace_stone_af|buildings|Stepped stone terrace|5.0|
l.4.1|*house_swahili_front|buildings|Two-storey coral house|7.0|arched galleries
l.4.2|*mosque_porch_white|buildings|White domed porch|7.0|
l.4.5|house_balcony_swahili|buildings|Town house with a wooden balcony|7.0|
l.4.6|wall_plaster_merlons|walls|White plaster wall with merlons|3.0|wall sockets
l.4.7|arcade_white|buildings|White arcade|6.0|
l.4.8|*tomb_domed|buildings|Domed tomb pavilion|6.0|
l.5.2|hut_beehive_grass|buildings|Grass beehive hut|4.5|
l.5.3|hut_veranda|buildings|Round house with a veranda|6.0|
l.5.4|house_oval_painted|buildings|Oval house with a relief band|6.0|
l.5.6|hut_stilts|buildings|Reed hut on stilts|5.0|
l.5.8|*house_shell_earth|buildings|Ribbed shell house|6.0|tall pointed earth dome
l.6.1|*fort_kasbah|buildings|Earth fortress|10.0|four corner towers, pierced patterns
l.6.2|house_stacked|buildings|Stacked earth houses|8.0|
l.6.3|wall_kasbah|walls|High earth wall with towers|6.0|wall sockets
l.6.6|arcade_earth|buildings|Earth colonnade|6.0|
l.6.7|tower_earth_square|buildings|Square earth tower|6.0|
l.7.5|well_roofed|garden|Well under a thatched roof|4.0|water socket
l.7.6|arcade_earth_arches|buildings|Earth arcade|6.0|
l.7.8|oven_double|buildings|Double domed oven|3.6|fire and smoke sockets
l.8.1|*gate_ornate_earth|gates|Ornate earth gate|7.0|wall sockets both sides
l.8.3|palisade_braced|fences|Braced palisade|3.0|wall sockets
l.8.4|shelter_raised_thatch|buildings|Raised thatched shelter|5.0|
l.8.5|courtyard_round|buildings|Round walled court|6.0|relief diamonds
l.8.8|house_courtyard_af|buildings|Courtyard house|9.0|
""",
"latin_american": """
e.1.2|*head_serpent_feathered|carvings|Feathered serpent head|1.4|juts from a wall
e.1.3|talud_tablero|walls|Sloping base with a panel|2.4|repeats
e.1.4|frieze_stepped_fret|carvings|Stepped fret panel|1.6|repeats
e.1.5|*mask_rain_god|carvings|Goggle-eyed god mask|1.2|
e.1.6|*relief_jaguar|carvings|Jaguar relief|1.4|
e.1.7|corbel_inverted_steps|brackets|Stepped capital block|1.0|
e.1.8|*balustrade_serpent|stairs|Serpent stair end|2.0|scaled body, head at the foot
e.2.3|wall_ashlar_inca|walls|Coursed Inca wall|3.0|pillowed blocks; wall sockets
e.2.4|niche_trapezoid|walls|Wall with a trapezoid niche|3.0|wall sockets
e.2.5|relief_puma|carvings|Puma relief|1.2|
e.2.6|channel_stone|floors|Stone water channel|1.2|water socket; repeats
e.2.7|*stone_sun_hitching|props/monuments|Sun stone post (intihuatana)|1.8|
e.3.1|wall_plaster_brick|walls|Worn plaster over brick|3.0|wall sockets
e.3.2|wall_adobe_brick|walls|Adobe brick wall|3.0|wall sockets
e.3.4|*arch_baroque|arches|Baroque arch|3.6|leaf carving, keystone with a scroll
e.3.5|doorframe_vine|doors|Carved stone doorway|2.8|vine border; open; cut
e.3.6|window_stone_moulded|windows|Moulded stone window|1.6|open; cut
e.3.8|pedestal_scroll|columns|Tall pedestal with a scroll capital|1.6|
e.4.2|*capital_twisted|columns|Twisted column top|1.4|
e.4.3|column_fluted_short|columns|Fluted column|3.0|
e.4.4|bracket_wood_scroll|brackets|Carved wooden bracket|1.2|
e.4.5|capital_wood|columns|Carved wooden capital|.9|
e.4.7|pedestal_flower|columns|Pedestal with a flower|1.2|
e.5.1|doorframe_wood_carved|doors|Carved wooden doorway|2.6|open; cut
e.5.3|window_turned_bars|windows|Window with turned bars|1.5|cut
e.5.4|shutters_louvred|windows|Louvred shutters|1.5|cut
e.5.5|pediment_wood|doors|Carved door crown|1.8|
e.5.6|window_double_carved|windows|Carved window with a baluster top|1.8|cut
e.6.1|railing_scroll_iron|fences|Scrolled iron railing|2.0|repeats
e.6.2|*gate_iron_scroll|gates|Scrolled iron gate|2.4|two leaves
e.6.3|grille_iron_flowers|windows|Iron window grille with flowers|1.6|
e.6.6|lantern_street_bracket|props/lighting|Street lantern on a bracket|1.2|flame socket
e.6.7|handle_iron_plate|props/hardware|Iron door handle and plate|.4|
e.7.2|tile_border_blue|floors|Blue border tiles|.8|repeats
e.7.3|block_pierced_clay|walls|Pierced clay block screen|1.0|repeats
e.7.5|finial_clay_ridge|roofs|Clay ridge finial|1.0|
e.7.6|medallion_tile|carvings|Tiled quatrefoil medallion|.8|
e.7.8,e.8.6|niche_shell|carvings|Shell niche|1.2|stone, scalloped hood
e.8.5|balustrade_stone_la|fences|Stone balustrade|2.0|repeats
e.8.7|window_quatrefoil|carvings|Quatrefoil flower rosette|1.0|
e.8.8|parapet_curved|walls|Curved mission parapet|2.6|
l.1.3|*arch_corbelled|gates|Corbelled Maya arch|6.0|
l.1.4|*pyramid_serpents|buildings|Pyramid with corner serpents|9.0|
l.1.7|*palace_columns|buildings|Columned temple palace|8.0|frieze of frets
l.2.1|temple_warriors_porch|buildings|Porch with serpent columns|6.0|
l.2.2|court_benches|buildings|Sunken court corner|5.0|carved benches
l.2.5|*pyramid_talud_dark|buildings|Panelled dark stone pyramid|8.0|
l.2.7|shrine_stela|buildings|Pillared shrine with a stela|5.0|
l.3.2|gate_inca|gates|Inca gateway|5.0|double jamb
l.3.3|*tower_sun_curved|buildings|Curved Inca tower|7.0|
l.3.5|house_inca_thatch|buildings|Inca house|5.0|steep thatch
l.3.7|terraces_andean|farming|Andean terraces|5.0|
l.3.8|fountain_inca|garden|Inca stone fountain|3.0|water sockets
l.4.2|*church_baroque_front|buildings|Baroque church front|9.0|
l.4.3|tower_bell_domed|buildings|Domed bell tower|8.0|
l.4.4|*cloister_corner|buildings|Two-storey cloister corner|8.0|
l.4.5|arcade_tiled|buildings|Tiled arcade|6.0|
l.4.6|chapel_octagonal|buildings|Eight-sided domed chapel|7.0|
l.5.3|*house_corner_balcony|buildings|Corner house with a round balcony|8.0|
l.5.7|house_adobe_small|buildings|Small adobe house|5.0|
l.5.8|gate_hacienda|gates|Hacienda gate|5.0|tiled top, plank leaves; wall sockets both sides
l.6.2|*town_hall|buildings|Town hall with arcade|9.0|
l.6.5|hall_barrel_vault|buildings|Barrel-vaulted hall|7.0|
l.6.8|fountain_roofed|garden|Fountain under a tiled roof|4.5|water socket
l.7.1|*fort_corner_sentry|buildings|Fort bastion with a sentry box|7.0|
l.7.3|gate_fort|gates|Fort gatehouse|7.0|wall sockets both sides
l.7.4|bridge_stone_colonial|bridges|Stone bridge|7.0|
l.7.5|aqueduct|buildings|Aqueduct|7.0|four tall arches; repeats
l.7.6|gate_mission_curved|gates|Curved mission gate|5.0|
l.7.8|stairs_grand_stone|stairs|Grand stone stairs|5.0|balustrades
l.8.6|well_stone_la|garden|Stone well with a beam|2.6|bucket on a rope; water socket
l.8.7|stable_tiled|buildings|Tiled stable|5.0|two plank doors
""",
}


def main():
    for c, text in T.items():
        f = ROOT / c / "types.json"; ts = json.loads(f.read_text(encoding="utf-8")); by = {t["id"]: t for t in ts}; n = 0
        def save(t):
            d = ROOT / c / t["category"] / t["id"]; (d / "candidates").mkdir(parents=True, exist_ok=True)
            (d / "type.json").write_text(json.dumps(t, indent=1), encoding="utf-8")
        for pair in HAVE.get(c, "").split():
            i, cell = pair.split(":")
            if i in by and not by[i]["cells"]: by[i]["cells"] = [cell]; save(by[i])
        for line in text.strip().splitlines():
            cells, i, cat, name, size, note = line.split("|"); hero = i[0] == "*"; i = i.lstrip("*"); size = float(size)
            if i in by: continue
            cat = cat if cat.startswith("props/") else "architecture/"+cat
            scale = next(s for s in (1, 2, 3, 5, 10, 20) if size*s >= .3 or s == 20); L = size*scale
            t = {"id": i, "category": cat, "culture": c, "name": name,
                 "brief": f"{c.replace('_', ' ').title()}: {name[0].lower()+name[1:]}, about {size:g} m at its largest in real life" + (f", modelled {scale} times life size" if scale > 1 else "") + "." + (f" {note[0].upper()+note[1:]}." if note else "") + (f" {KIT[c]}." if cat.startswith("architecture") else ""),
                 "max_dim_m": [round(L*.75, 2), round(L*(1.75 if cat.split("/")[1] in ("buildings", "gates", "bridges") else 1.35), 2)], "scale": scale, "cells": cells.split(","), "hero": hero, "refs": "2026-12-24"}
            ts.append(t); by[i] = t; save(t); n += 1
        f.write_text(json.dumps(ts, indent=1), encoding="utf-8"); print(c, "+", n, "=", len(ts), "| heroes", sum("|*" in l for l in text.splitlines()))


if __name__ == "__main__": main()
