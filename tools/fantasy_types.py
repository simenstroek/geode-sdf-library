"""The fantasy type list from the user's four reference sheets. cells | id | category | min max size (m) | name | brief.
cells: sheet.rowcolumn of _scratch/fantasy_refs/f1..f4.jpg (8x8 each); a piece may merge several cells. Keeps the 20 older fantasy types.
Run: python tools/fantasy_types.py   writes fantasy/types.json and the cell crops; then python tools/lib.py init fantasy/types.json"""
import json, pathlib
ROOT = pathlib.Path(__file__).parent.parent
COVERED = {"2.61": "furn_alchemy_table", "4.23": "street_wishing_well"}
T = """
1.11 | wall_stone | architecture/walls | 2.9 3.4 | Stone wall | coursed uneven stone blocks with a flat coping, 3 x 3 x .5 m, ends flush so it tiles
1.12 | wall_corner_ruin | architecture/ruins | 2.4 3.4 | Ruined wall corner | two brick and stone walls meeting, both stepping down brokenly toward their ends, brick core showing
1.13 | wall_loophole | architecture/walls | 2.9 3.4 | Loophole wall | the stone wall with a splayed arrow slit in dressed blocks, tiles with it
1.14 | wall_arch_blind | architecture/walls | 2.9 3.4 | Blind arch wall | the stone wall with a recessed pointed arch in a moulded frame on small columns, tiles
1.15 | wall_timber_frame | architecture/walls | 2.9 3.4 | Timber-framed wall | plaster panels between thick posts, rails and angled braces, 3 x 3 m, tiles
1.16 | foundation_block | architecture/walls | 1.9 2.4 | Foundation block | low block of big stones on a wider plinth course, 2 x 1 x 1 m
1.17 | wall_ruin_gap | architecture/ruins | 2.9 3.4 | Broken wall | the stone wall broken down in a ragged gap in the middle, loose top stones
1.18 | wall_crenel_buttress | architecture/walls | 2.9 4.4 | Buttressed battlement wall | battlements on a corbel course over a wall with two sloped buttresses, tiles
1.21 | arch_pointed | architecture/arches | 2.9 3.8 | Pointed arch | free-standing moulded pointed arch on clustered shafts with bases and capitals
1.22 | arch_round | architecture/arches | 2.9 3.8 | Round arch | free-standing arch of big wedge stones on block piers with impost mouldings
1.23 | door_double_arch | architecture/doors | 2.7 3.6 | Double arched door | two plank leaves with strap hinges and ring handles in a round arch of rough blocks
1.24 | door_single_arch | architecture/doors | 2.3 3.0 | Arched door | one wide plank leaf with three straps and a ring in a round arch of rough blocks
1.25 | gate_portcullis | architecture/doors | 2.7 3.8 | Portcullis gate | iron grid with spiked feet half sunk in the jambs of a round stone arch
1.26 | door_barred | architecture/doors | 2.2 2.8 | Barred cell door | iron bar door with lock box and hinges in a square frame of toothed blocks
1.27 | window_stained | architecture/windows | 2.2 3.2 | Stained glass window | pointed stone frame, two lights and a trefoil, diamond panes in a few glass colours
1.28 | gateway_ornate | architecture/gateways | 3.6 4.8 | Carved gateway | pointed arch in a square stone front with niches, small blind arcade and heavy cornice
1.31 | roof_slate | architecture/roofs | 2.9 4.4 | Slate roof section | two slopes of uneven overlapping slates over rafters, 3 m along the ridge, open ends tile
1.32 | roof_slate_gable | architecture/roofs | 2.9 4.8 | Slate gable end | the slate roof with a timbered plaster gable, bargeboards and a finial post
1.33 | roof_shingle | architecture/roofs | 2.9 4.4 | Shingle roof section | wooden shingles, a few slipped, timbered gable end, same slope as the slate roof
1.34 | chimney_stone | architecture/roofs | 1.6 2.6 | Stone chimney | rubble stack with a stepped cap and two clay pots, lower end cut to sit in a roof
1.35 | roof_dormer | architecture/roofs | 2.9 4.4 | Dormer roof section | slate slope with a small gabled timber dormer and a paned window
1.36 | parapet_corbelled | architecture/battlements | 2.9 3.6 | Corbelled parapet | wall-top walk with battlements on both long sides on a row of small arches, tiles
1.37 | roof_cone | architecture/roofs | 2.6 4.6 | Cone tower roof | flared cone of slates in rings, thin iron finial, round eave
1.38 | roof_cresting | architecture/roofs | 2.9 4.0 | Iron ridge cresting | slate ridge section with an iron railing of scrolls and spikes along the ridge
1.41 | pier_clustered | architecture/columns | 2.8 3.4 | Clustered pier | square pier of thin shafts with small pointed panels, moulded base and cap
1.42 | column_foliate | architecture/columns | 2.8 3.4 | Leaf-capital column | round drum shaft, capital of curling leaves and small volutes, moulded base
1.43 | buttress_flying | architecture/columns | 2.9 4.4 | Flying buttress | half arch springing from a gabled pier, coping along its sloping top
1.44 | buttress_stepped | architecture/columns | 2.8 3.4 | Stepped buttress | wall buttress in three set-backs with sloped weatherings, toothed edge blocks
1.45 | post_timber_braced | architecture/columns | 2.6 3.2 | Braced timber post | thick post and cross beam with two curved braces, pegs
1.46 | column_twisted | architecture/columns | 2.8 3.4 | Twisted column | spiral-fluted shaft between a moulded base and a leaf capital
1.47 | corbel_gargoyle | architecture/columns | .7 1.3 | Gargoyle corbel | crouching horned beast under a thick stone slab, against a wall plate
1.48 | corbel_scroll | architecture/columns | .6 1.2 | Scroll corbel | S-shaped bracket with two scrolls and a leaf under a moulded slab
1.51 | battlement_corbels | architecture/battlements | 2.9 3.4 | Battlement on corbels | battlement wall with capped merlons on a row of block corbels, tiles
1.52,1.58 | battlement_machicolated | architecture/battlements | 2.9 3.4 | Machicolated battlement | arrow-slit merlons on a row of round arches carried by long corbels, tiles
1.53 | turret_corner | architecture/battlements | 3.4 5.4 | Corner turret | round turret with cone slate roof on a corbelled foot, joined to a piece of battlement
1.54 | balcony_wood | architecture/balconies | 1.9 2.6 | Wooden balcony | turned balusters between posts on a plank floor with carved brackets
1.55 | balcony_iron | architecture/balconies | 1.9 2.6 | Iron balcony | wrought railing with small arches on a stone slab and scroll brackets
1.56 | parapet_quatrefoil | architecture/balconies | 1.9 2.4 | Quatrefoil parapet | stone railing pierced by four-lobed openings between two end posts, tiles
1.57 | hoarding_timber | architecture/battlements | 2.9 3.6 | Timber hoarding | roofed wooden gallery on brackets with cross-braced panels and open arches above
1.61,1.67 | stairs_spiral | architecture/stairs | 2.4 3.4 | Spiral stair | wedge steps around a stone newel with a landing slab on top, open below
1.62 | steps_wide | architecture/stairs | 1.9 2.6 | Wide steps | broad block of six worn stone steps open on three sides
1.63 | stairs_timber | architecture/stairs | 2.4 3.6 | Timber stair | open plank treads between two stringers on a braced trestle
1.64 | stairs_curved | architecture/stairs | 2.4 3.4 | Curved stair | quarter turn of fanned stone steps with a solid curved outer wall
1.65 | stairs_flight | architecture/stairs | 2.4 3.4 | Stone flight | straight flight of ten steps on a solid block-built side, 1.5 m rise
1.66 | platform_steps | architecture/stairs | 1.9 2.8 | Stepped platform | flagged landing with short steps on one corner
1.68 | stairs_arch | architecture/stairs | 3.0 4.4 | Arched stair ramp | flight between sloped side walls rising to a landing over a small arch
1.71 | fireplace_carved | architecture/interior | 1.9 2.6 | Carved fireplace | mantel on scrolled jambs with a relief frieze, arched hearth, iron fire dogs, hearth slab
1.72 | floor_flagstone | architecture/floors | 1.9 2.1 | Flagstone floor | big uneven slabs, 2 x 2 x .15 m, tiles
1.73 | floor_cobble | architecture/floors | 1.9 2.1 | Cobbled floor | rows of small rounded setts, 2 x 2 x .15 m, tiles
1.74 | floor_herringbone | architecture/floors | 1.9 2.1 | Herringbone brick floor | brick zigzag, 2 x 2 x .15 m, tiles
1.75 | floor_rosette | architecture/floors | 1.9 2.6 | Rosette floor | round stone floor with a carved flower and a ring of border blocks
1.76 | trapdoor | architecture/floors | 1.9 2.1 | Trapdoor | two plank leaves with straps and rings in a 2 x 2 m flagged frame
1.77 | drain_grate | architecture/floors | .9 1.4 | Floor grate | iron bars in two rows in a stone frame over a dark shaft
1.78 | well_ring | architecture/floors | 1.4 2.0 | Well ring | thick stone ring with coping blocks and a wider foot, hollow inside
1.81 | spout_gargoyle | architecture/columns | .7 1.4 | Gargoyle spout | horned winged dragon head and shoulders leaning from a wall block, open mouth
1.82,3.32,4.66 | torch_sconce | props/lighting | .5 1.0 | Wall torch | iron back plate and arm holding a torch with a slatted fire basket and flame
1.83 | lantern_bracket | props/lighting | .7 1.3 | Bracket lantern | scrolled wrought wall arm with a paned lantern hanging from its hook
1.84 | winch_chain | props/workshop | .8 1.4 | Chain winch | chain drum between two toothed wheels on wall plates, crank handle, hanging chain
1.85 | shelf_stone_carved | architecture/interior | 1.2 1.9 | Carved stone shelf | thick stone shelf or bench on two scroll brackets, relief scrollwork along the front
1.86 | hoist_beam | props/workshop | 1.8 3.0 | Hoist beam | braced wall post and jib with a pulley block, rope and hook
1.87 | awning_wood | architecture/roofs | 1.4 2.2 | Wooden awning | sloped plank canopy on two curved wall brackets
1.88 | window_barred | architecture/windows | 1.2 2.0 | Barred window | iron grid in a square frame of rough blocks
2.11,2.15 | table_trestle | props/furniture | 1.7 2.4 | Trestle table | thick plank top on two carved trestle feet with a wedged stretcher
2.12 | table_round_map | props/furniture | 1.3 1.9 | Round map table | round top with a rim and raised map lands, on a four-footed carved pedestal
2.13 | desk_pigeonholes | props/furniture | 1.1 1.7 | Desk with pigeonholes | writing desk with drawers and a top row of small compartments
2.14 | table_x_legs | props/furniture | 1.6 2.3 | X-leg table | plank top on two crossed leg pairs with a stretcher
2.16 | desk_slant | props/furniture | 1.0 1.5 | Slant-top desk | hinged sloped writing box on shaped side trestles
2.17 | table_turned_legs | props/furniture | 1.4 2.0 | Turned-leg table | two drawers, bulbous turned legs joined by a low stretcher
2.18 | table_octagon | props/furniture | 1.4 2.0 | Octagonal table | inlaid eight-sided top on a scroll-footed pedestal
2.21 | throne_tufted | props/furniture | 1.3 1.9 | High-back throne | tall carved chair with buttoned leather back, crest and finials, lion-foot legs
2.22 | armchair_carved | props/furniture | 1.0 1.5 | Carved armchair | square oak chair with leather seat, fan crest rail and studded posts
2.23 | armchair_velvet | props/furniture | .9 1.4 | Velvet armchair | rounded buttoned red back and seat in a curved gilt frame, bent legs
2.24,2.25 | stool_round | props/furniture | .4 .8 | Round stool | thick round seat on four splayed legs with rungs
2.26 | settle_gothic | props/furniture | 1.1 1.7 | Gothic settle | high-backed bench with a row of pointed panels and scrolled ends
2.27,2.32 | bench_tufted | props/furniture | 1.0 1.5 | Buttoned bench | padded leather seat with buttons and studs on turned legs
2.28 | stool_saddle | props/furniture | .4 .8 | Saddle stool | dished rectangular seat on two slab legs with a through tenon
2.31,2.75 | pew_kneeler | props/furniture | 1.4 2.1 | Church pew | panelled back, scrolled ends, and a low padded kneeler bench in front
2.33,2.37 | bed_curtained | props/furniture | 2.0 2.7 | Curtained bed | four carved posts, scalloped canopy, tied curtains, carved foot board, pillows and cover
2.34 | bed_plain | props/furniture | 1.8 2.4 | Plain bed | plank head and foot boards between square posts, pillow and rumpled blanket
2.35 | bed_straw | props/furniture | 1.7 2.3 | Straw bed | low slatted pallet with a thick straw heap and a pillow
2.36 | cot_hide | props/furniture | 1.7 2.3 | Camp cot | crossed poles with a laced canvas and an animal hide thrown over
2.38 | daybed | props/furniture | 1.6 2.2 | Daybed | carved couch with one scrolled raised end, cushion and bolster
2.41 | bookcase_carved | props/storage | 1.8 2.5 | Carved bookcase | cornice and pilasters around two bays of shelves over two drawers
2.42 | cabinet_apothecary | props/storage | 1.8 2.4 | Apothecary cabinet | arched shelves with jars above many small drawers and side doors
2.43 | cabinet_glazed | props/storage | 1.8 2.4 | Glazed cabinet | paned upper doors, drawers and panelled lower doors, bracket feet
2.44 | wardrobe | props/storage | 1.8 2.4 | Wardrobe | two tall doors with arched panels, cornice, bracket feet
2.45 | shelf_potions | props/storage | 1.2 1.9 | Potion shelf | scroll-topped shelves with rows of round coloured bottles
2.46 | bookshelf_iron | props/storage | 1.8 2.4 | Iron-bound bookshelf | plank shelves on iron posts, rows of books, some leaning or lying
2.47,2.48 | dresser_crockery | props/storage | 1.7 2.3 | Kitchen dresser | plate shelves with jars over a counter, doors with long strap hinges
2.51,3.16,4.86 | chest_domed_iron | props/storage | .8 1.3 | Iron-bound chest | domed plank lid, studded iron straps, corner plates, big hasp, side rings
2.52 | chest_plank | props/storage | .8 1.3 | Plank chest | shallow-domed plain plank chest with iron end bands and small lock
2.53 | trunk_leather | props/storage | .8 1.3 | Leather trunk | rounded red-brown leather trunk with buckled straps and corner caps
2.54 | chest_brass | props/storage | .7 1.2 | Brass treasure chest | domed chest with pierced brass bands, studs and claw feet
2.55,2.56 | chest_flat_strapped | props/storage | .8 1.3 | Flat travelling chest | flat-lidded plank chest with iron straps, belts and carrying handles
2.57 | casket_carved | props/storage | .5 1.0 | Carved casket | hipped lid and scrollwork relief panels on a moulded foot
2.58 | rack_barrels | props/storage | 1.3 1.9 | Barrel rack | two rows of lying casks with taps in a timber frame, bottle slots between
2.62 | anvil_stump | props/workshop | .8 1.2 | Anvil on a stump | horned anvil with waist and foot on a cracked tree stump
2.63 | bellows_forge | props/workshop | 1.4 2.2 | Forge bellows | big wedge bellows with pleated leather in a timber frame with a pump lever and nozzle
2.64 | desk_scribe | props/furniture | 1.1 1.7 | Scribe's desk | desk with a low back shelf, open book, ink pot and quills
2.65 | spinning_wheel | props/workshop | 1.1 1.7 | Spinning wheel | spoked wheel on a sloped bench with turned legs, treadle and spindle
2.66 | loom | props/workshop | 1.5 2.2 | Floor loom | heavy frame with warp threads, a woven cloth beam, treadles
2.67 | rack_herbs | props/workshop | 1.3 1.9 | Herb drying rack | lashed pole frame with hanging leaf bundles and a wicker shelf
2.68 | washstand | props/furniture | 1.0 1.5 | Washstand | cupboard with a sunk white basin, small pump tap and shaped backboard
2.71 | rack_empty | props/storage | 1.3 1.9 | Standing rack | two braced posts with a notched top rail and a low rail, empty
2.72,2.73 | armour_stand | props/decor | 1.5 2.1 | Armour stand | decorative suit of plate (helm, breastplate, shoulders, skirt) on a cross-foot post with a kite shield beside it
2.74 | lectern_gothic | props/religious | 1.0 1.5 | Gothic lectern | sloped book top on a panelled eight-sided body with pointed niches
2.76 | screen_confessional | props/religious | 1.9 2.7 | Confessional screen | three pointed bays with pierced lattice, panels below, crocketed gables
2.77 | clock_longcase | props/decor | 1.8 2.4 | Longcase clock | arched hood, dial with hands, glazed waist with pendulum, stepped foot
2.78 | mirror_cheval | props/decor | 1.4 2.0 | Standing mirror | arched mirror swinging between turned posts, carved crest, scroll feet
2.81 | stall_counter | props/market | 2.0 2.9 | Market stall | boarded counter, four posts and a sagging scalloped canvas roof
2.82 | barrow_market | props/transport | 1.4 2.2 | Market barrow | three-bay tilted tray on two spoked wheels, legs and shafts
2.83 | stall_table | props/market | 1.8 2.7 | Awning stall | plank table with a lean-to canvas on poles, crates below
2.84 | tub_wood | props/containers | .7 1.2 | Wash tub | wide staved tub with two iron hoops and two raised handle staves
2.85 | rack_firewood | props/household | .8 1.4 | Firewood rack | wrought iron cradle with curled posts, stacked split logs
2.86 | coat_stand | props/furniture | 1.5 2.1 | Coat stand | turned post with bent hooks, ring and four curved feet
2.87 | screen_folding | props/furniture | 1.5 2.1 | Folding screen | four hinged panels with carved arched tops, standing zigzag
2.88 | cage_square | props/dungeon | 1.5 2.3 | Iron cage | square riveted bar cage with a door and four short chains at the top corners
3.11 | barrel | props/containers | .8 1.2 | Barrel | bulging staves, four iron hoops, sunk head
3.12 | basket_lidded | props/containers | .4 .8 | Lidded basket | woven wicker drum with a braided rim and looped lid
3.13 | sack_tied | props/containers | .5 1.0 | Tied sack | full slumped sack with a gathered neck, cord and folds
3.14 | crate_braced | props/containers | .6 1.1 | Braced crate | plank box with corner posts and diagonal braces
3.15 | amphora | props/containers | .5 1.0 | Two-handled jar | clay jar with a swelling body, neck, two strap handles
3.17 | crock_lidded | props/containers | .3 .6 | Glazed crock | fat two-tone stoneware pot with small lugs and a knobbed lid
3.18,3.75 | bucket_wood | props/containers | .3 .7 | Wooden bucket | tapered staves, two hoops, bent handle with a grip
3.21 | flask_conical | props/alchemy | .18 .4 | Conical flask | cone flask with amber liquid, collar and cork
3.22,3.23 | potion_round | props/alchemy | .18 .4 | Round potion | ball flask with red liquid, cord round its neck, cork
3.24 | bottle_square | props/alchemy | .18 .4 | Square-shouldered bottle | straight bottle with green liquid, thick lip and cork
3.25 | mortar_pestle | props/alchemy | .18 .4 | Mortar and pestle | thick stone bowl on a foot with a leaning pestle
3.26 | pouch_herbs | props/alchemy | .18 .4 | Herb pouch | drawstring leather pouch with leaves showing at its mouth
3.27 | retort_stand | props/alchemy | .25 .5 | Retort on a stand | glass retort with a long bent spout on an iron tripod
3.28 | armillary | props/decor | .4 .8 | Armillary sphere | brass rings around a small globe on a turned foot
3.31 | candelabra | props/lighting | .4 .8 | Candelabra | five-armed brass stand with drip pans, candles and flames
3.33 | lantern_cage | props/lighting | .3 .7 | Iron cage lantern | domed iron cage with a ring, empty inside
3.34 | candle_cluster | props/lighting | .2 .5 | Candle cluster | four fat candles of different heights in one pool of wax, drips, flames
3.35 | chandelier_ring | props/lighting | .8 1.4 | Ring chandelier | iron hoop with six candles on arms, three chains to a crown and ring
3.36 | lamp_oil | props/lighting | .2 .5 | Oil lamp | long-spouted brass lamp with a lid, curled handle, foot and flame
3.37 | candlestick_pan | props/lighting | .15 .4 | Pan candlestick | dished pan with a ring handle, socket, candle and flame
3.38,3.78 | lantern_glazed | props/lighting | .3 .7 | Glazed lantern | four-sided iron lantern with crossed bars over warm glass, pitched cap, ring
3.41 | book_closed | props/writing | .2 .5 | Clasped tome | thick leather book with metal corners, raised spine bands, clasp, ribbon
3.42 | book_open | props/writing | .3 .6 | Open tome | open book with curved page blocks, simple text lines and an initial panel
3.43 | scrolls_tied | props/writing | .3 .6 | Tied scrolls | three rolled parchments bound with cord, spiral ends
3.44 | map_scroll | props/writing | .4 .8 | Map scroll | unrolled map with curled ends, torn edges and raised coastlines
3.45 | quill_inkwell | props/writing | .15 .4 | Quill and inkwell | brass ink pot with a curved feather standing in it
3.46 | hourglass | props/writing | .2 .5 | Hourglass | two glass bulbs with sand between round plates on four turned posts
3.47 | magnifier_stand | props/writing | .2 .5 | Magnifier on a stand | ringed lens with a wooden handle on a jointed brass foot
3.48 | letter_sealed | props/writing | .15 .4 | Sealed letter | folded parchment letter with cord and a wax seal
3.51 | tankard | props/tableware | .12 .3 | Pewter tankard | tapered mug with bands and a scrolled handle
3.52 | plate_carved | props/tableware | .2 .4 | Carved plate | turned wooden plate with a beaded rim
3.53 | jug_glazed | props/tableware | .2 .45 | Glazed jug | round-bellied two-tone jug with a pinched spout and strap handle
3.54 | ham_platter | props/food | .3 .6 | Ham on a platter | cut roast leg with bone, slices and leaves on a wooden plate
3.55 | bread_loaf | props/food | .2 .45 | Scored loaf | round loaf with a crossed crust pattern
3.56 | cheese_board | props/food | .25 .5 | Cheese on a board | wedge with holes on a handled board, a crumb beside it
3.57 | goblet_pewter | props/tableware | .12 .3 | Pewter goblet | deep cup with a relief band on a knopped stem
3.58 | bowl_spoon | props/tableware | .2 .45 | Bowl and spoon | wide clay bowl with a wooden spoon leaning in it
3.61 | cauldron_legs | props/household | .5 1.0 | Three-legged cauldron | fat iron pot with a thick lip, side rings, bail handle and three feet
3.62 | pot_hanging | props/household | .5 1.0 | Hanging pot | smaller iron pot on a high bail and hook
3.63 | garlic_string | props/food | .3 .6 | Garlic string | braided bulbs hanging from their tied stalks
3.64 | herb_bundle | props/food | .3 .6 | Herb bundle | hanging bunch of leafy stems tied with cord
3.65 | sausage_links | props/food | .3 .6 | Sausage links | coil of linked sausages with pinched joints
3.66 | tongs_smith | props/workshop | .4 .8 | Smith's tongs | two long reins crossing at a rivet, curved jaws
3.67 | hammer_smith | props/workshop | .3 .6 | Smith's hammer | faceted head with a wedge peen on a shaped wooden handle
3.68 | bellows_hand | props/workshop | .4 .8 | Hand bellows | pear-shaped boards with pleated leather, nozzle and two handles
3.71 | backpack_leather | props/travel | .4 .8 | Leather backpack | flap, buckled straps, two side pockets, loop and shoulder straps
3.72 | rope_coil | props/travel | .4 .8 | Coil of rope | several loose loops of thick twisted rope with two ends
3.73 | waterskin | props/travel | .25 .5 | Waterskin | pear-shaped leather flask with a stitched edge, stopper and strap
3.74 | bedroll | props/travel | .4 .8 | Bedroll | rolled blanket with a spiral end and two buckled straps
3.76 | watering_can | props/household | .35 .7 | Watering can | tin can with a long rose spout, brace and two handles
3.77 | hand_bell | props/decor | .15 .4 | Hand bell | flared brass bell with a turned wooden handle and clapper
3.81 | coin_stacks | props/treasure | .12 .35 | Coin stacks | three stacks of thick gold coins and a few lying loose
3.82 | coin_purse | props/treasure | .15 .4 | Spilled purse | leather purse on its side with coins sliding out
3.83 | chalice_jewelled | props/treasure | .15 .35 | Jewelled chalice | gold cup with set gems, knopped stem and stepped foot
3.84 | key_ring | props/treasure | .15 .4 | Ring of keys | iron ring with four different old keys fanned out
3.85 | skull_stand | props/decor | .2 .45 | Skull on a stand | human skull with clear sockets, cheekbones and teeth on a small footed board
3.86 | dice_cup | props/decor | .12 .3 | Dice and cup | carved leather cup and two bone dice with pips
3.87 | scales_balance | props/treasure | .35 .7 | Balance scales | brass post with a scrolled beam and two pans on chains
3.88 | strongbox | props/treasure | .25 .55 | Strongbox | small flat box with brass edges, corner plates and padlock
4.11 | shrine_wayside | props/religious | 1.6 2.6 | Wayside shrine | gabled stone niche on a stepped plinth with candles inside
4.12 | statue_veiled | props/statues | 1.6 2.6 | Veiled statue | standing robed woman with a hood, open hands and long folds on a round base
4.13 | obelisk_rune | props/magic | 1.8 3.2 | Rune obelisk | four-sided tapering stone with a pyramid tip and a glowing glyph column on each face
4.14 | circle_rune | props/magic | 1.8 3.2 | Rune circle | round stone dais with a ring of glowing glyphs, star figure and four cross blocks
4.15 | statue_monk | props/statues | 1.0 1.8 | Kneeling monk | robed kneeling figure with joined hands and hood down, on a square base
4.16 | altar_candles | props/religious | 1.4 2.2 | Stone altar | panelled block with corner shafts and a cracked slab, candles and wax on top
4.17 | statue_gargoyle | props/statues | 1.0 1.9 | Gargoyle statue | crouching horned beast with raised bat wings on a block
4.18 | stone_cross | props/graveyard | 1.2 2.0 | Ringed cross stone | tall grave slab with a ringed cross and interlace relief
4.21 | sign_hanging | props/street | 1.8 2.9 | Hanging sign | post with a wrought scroll arm and a shaped blank board on chains
4.22 | signpost | props/street | 1.7 2.6 | Signpost | post with four arrow boards pointing different ways
4.24 | cart_two_wheel | props/transport | 1.9 3.0 | Farm cart | plank box with slatted sides on two spoked wheels, shafts resting on the ground
4.25 | wheel_broken | props/transport | .9 1.5 | Broken wheel | spoked cart wheel missing part of its rim and a spoke, pieces beside it
4.26 | rail_hitching | props/street | 1.5 2.3 | Hitching rail | two posts and a round rail with rope looped over it
4.27 | wagon_covered | props/transport | 2.6 4.0 | Covered wagon | four spoked wheels, plank box, hooped canvas cover, driver's bench and shafts
4.28,4.32 | gravestone_round | props/graveyard | .9 1.5 | Gravestone | shouldered round-top slab with a chipped edge and blank sunk panel on a stepped foot
4.31 | gravestone_gothic | props/graveyard | 1.4 2.2 | Gothic grave marker | pointed niche stone with small pinnacles and a cross finial on a stepped base
4.33 | tomb_effigy | props/graveyard | 1.8 2.6 | Effigy tomb | sleeping robed figure on a tomb chest with arched side panels
4.34 | fence_iron_stone | architecture/fences | 2.3 3.4 | Iron fence on stone | spiked iron bars on a low wall between two capped block piers, tiles
4.35 | gate_graveyard | architecture/fences | 2.6 3.8 | Graveyard gate | two arched iron leaves with spikes and scrolls between two block piers
4.36 | mausoleum | architecture/buildings | 3.0 4.8 | Mausoleum | small steep-roofed stone chapel with corner pinnacles, pointed doorway and lancets
4.37 | statue_angel | props/statues | 1.6 2.7 | Praying angel | hooded robed figure with joined hands and tall folded feather wings
4.38 | tomb_broken | props/graveyard | 1.7 2.6 | Broken tomb | stone coffer with a cracked lid slid aside, dark inside, a chipped corner and fragments
4.41 | bridge_steps | architecture/bridges | 3.6 5.2 | Stepped stone bridge | small humped bridge with steps up, one arch and solid parapets
4.42 | campfire_cauldron | props/camp | 1.4 2.2 | Campfire with pot | ring of stones, crossed logs, flames, pot hanging from a lashed tripod bar
4.43 | gallows | props/dungeon | 2.8 4.0 | Gallows platform | plank platform with steps, braced frame and a hanging rope loop
4.44 | pillory | props/dungeon | 1.5 2.3 | Pillory | two braced posts with a hinged board of one large and two small holes
4.45 | chopping_block | props/workshop | .8 1.4 | Chopping block | split-topped log with a wood axe stuck in it, a few chips
4.46 | watchtower_wood | architecture/buildings | 3.4 5.4 | Wooden watchtower | braced four-post tower with a railed platform and a ladder
4.47 | palisade_spikes | architecture/fences | 1.9 3.0 | Spiked palisade | row of sharpened stakes tied to rails with slanted spikes in front, tiles
4.48,4.81 | gibbet_cage | props/dungeon | 2.2 3.4 | Hanging cage | round-topped iron strap cage on a chain from a braced post arm
4.51 | dock_end_roped | architecture/docks | 1.9 2.8 | Dock end | plank deck on four round piles with rope wrapped round their tops, barnacled feet
4.52 | dock_section | architecture/docks | 1.9 2.8 | Dock section | plank deck on posts and beams, 2 m long, tiles
4.53 | rowboat | props/transport | 2.6 4.0 | Rowboat | clinker-planked boat with ribs, three seats and two oars
4.54 | crane_dock | props/workshop | 2.6 4.0 | Dock crane | braced swinging jib with a winding wheel, rope and hook
4.55 | barrels_pallet | props/containers | 1.3 2.0 | Barrels on a pallet | four barrels, one lying, on a slatted pallet
4.56 | bollard_roped | props/street | .7 1.3 | Roped bollard | square stone post on a foot with thick rope wound round it and trailing
4.57 | rack_fish | props/market | 1.6 2.4 | Fish drying rack | two lashed pole trestles and a bar with four hanging fish
4.58 | rowboat_upturned | props/transport | 2.6 4.0 | Upturned rowboat | the rowboat lying keel up on the ground, showing planks and keel
4.61 | banner_heraldic | props/decor | 1.6 2.8 | Heraldic banner | hanging cloth with torn tails and a quartered shield relief, on a crossbar and pole
4.62 | banner_pole | props/decor | 1.8 2.9 | Tattered pennant | leaning pole with a pointed finial and a torn cloth tied to it
4.63 | brazier_tall | props/lighting | 1.0 1.8 | Tall brazier | fire basket on four bowed iron legs with ring stretchers, coals and flame
4.64 | lamp_post | props/lighting | 2.4 3.6 | Lamp post | slim iron post on a moulded foot with a scroll arm and hanging lantern
4.65 | firebowl_stone | props/lighting | 1.0 1.7 | Stone fire bowl | wide stone bowl on a flared square pedestal, coals and flame
4.67 | lantern_stone | props/lighting | 1.4 2.3 | Stone shrine lantern | tapering stone post with a small open light house, crossed bars and a pointed gabled cap
4.68 | brazier_basket | props/lighting | .7 1.3 | Basket brazier | iron strap basket on three short feet, coals and flame
4.71 | tree_dead | props/nature | 2.6 4.4 | Dead tree | thick twisted trunk splitting into bare crooked branches, spreading roots
4.72 | crystal_cluster | props/nature | .9 1.8 | Crystal cluster | six-sided crystals of different sizes fanning from a rock base
4.73 | dragon_skull | props/nature | 1.4 2.4 | Dragon skull | long horned skull with deep sockets, cheek spines and rows of teeth
4.74 | skeleton_beast | props/nature | 2.2 3.8 | Beast skeleton | skull, curved spine and a row of ribs half sunk in an earth mound
4.75 | rocks_roots | props/nature | 1.4 2.4 | Rocks with roots | three big faceted boulders gripped by thick roots
4.76 | log_hollow | props/nature | 1.4 2.4 | Hollow log | broken hollow trunk with a branch stub, ragged ends and shelf fungi
4.77 | root_tangle | props/nature | 1.4 2.4 | Root tangle | arching knot of bare roots over a hollow
4.78 | trunk_twisted | props/nature | 1.8 3.0 | Twisted trunk | tall broken trunk of wound strands with a splintered crown and root flare
4.82 | fountain_lion | props/street | 2.0 3.2 | Lion fountain | round basin with coping, pedestal and bowl topped by a lion head
4.83 | column_broken | architecture/ruins | 1.2 2.2 | Broken column | fluted stump with a ragged slanted break on a moulded base, fragments
4.84 | balustrade_broken | architecture/ruins | 1.8 2.8 | Broken balustrade | turned stone balusters under a rail that breaks off before the last one, end post
4.85 | rack_stretching | props/dungeon | 1.7 2.5 | Dungeon table | heavy plank table with a windlass and rope at one end, straps
4.87 | fountain_gargoyle | props/street | 1.4 2.4 | Gargoyle fountain | half-round wall basin with a small winged beast crouching over it
4.88 | arch_ruin | architecture/ruins | 2.4 3.8 | Ruined arch | round arch left standing in ragged stepped masonry
"""
STYLE = "Weathered gothic high fantasy, realistic proportions: grey-tan stone, dark oak, black iron, aged brass. "
def main():
    old = [t for t in json.load(open(ROOT / "fantasy/types.json", encoding="utf-8")) if "cells" not in t]
    types, used, ids = [], set(COVERED), {t["id"] for t in old}
    for ln in T.strip().splitlines():
        cells, i, cat, dim, name, brief = [x.strip() for x in ln.split("|")]
        cells = cells.split(","); assert i not in ids, i; ids.add(i)
        for c in cells: assert c not in used, c; used.add(c)
        types.append({"id": i, "category": cat, "culture": "fantasy", "name": name, "brief": f"{STYLE}{name}: {brief}.",
                      "max_dim_m": [float(x) for x in dim.split()], "cells": cells})
    json.dump(old + types, open(ROOT / "fantasy/types.json", "w", encoding="utf-8"), indent=1)
    every = {f"{s}.{r}{c}" for s in range(1, 5) for r in range(1, 9) for c in range(1, 9)}
    print(len(old), "old +", len(types), "new; unused cells:", sorted(every - used), "unknown:", sorted(used - every))
    from collections import Counter; print(Counter(t["category"] for t in types))
    refs = ROOT / "_scratch/fantasy_refs"
    if (refs / "f1.jpg").exists():
        from PIL import Image
        (refs / "cells").mkdir(exist_ok=True)
        for s in range(1, 5):
            im = Image.open(refs / f"f{s}.jpg").convert("RGB"); w = im.width / 8
            for r in range(8):
                for c in range(8):
                    im.crop([int(x * w) for x in (c, r, c + 1, r + 1)]).resize((400, 400)).save(refs / f"cells/{s}.{r+1}{c+1}.jpg")
main()
