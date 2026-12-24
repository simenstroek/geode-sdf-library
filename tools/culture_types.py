"""Type lists of the culture packs that were made from reference sheets (see _brief/CULTURES.md).

  python tools/culture_types.py            write <culture>/types.json for every pack below and create the type folders
  python tools/refs.py DIR                 cut the reference sheets (the `refs` command here only knows the first, old file names)
  python tools/culture_types.py left       per culture: the types without a promoted asset

One line per type: cells | id | category | name | real size in metres (largest side) | note. A * before the id marks a hero asset.
Small things are modelled enlarged: `scale` in type.json is the factor, and goes into the asset's tags."""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SHEETS = {"korean": "", "native_american": "(1)", "maori": "(2)", "first_nations": "(3)", "african": "(4)", "latin_american": "(5)", "norse": "(6)", "celtic": "(7)"}
NAMES = {"korean": "Korean (Joseon)", "native_american": "Native American", "maori": "Maori", "first_nations": "First Nations", "african": "African",
         "latin_american": "Latin American", "norse": "Norse (Viking Age)", "celtic": "Celtic"}
TABLE = {
"korean": """
1.1|onggi_lidded|props/containers|Lidded onggi jar|.8|loose lid, lug handles, one raised band
1.2|onggi_open|props/containers|Open onggi jar|.6|squatter than the lidded one; hollow
1.3|vase_maebyeong|props/ceramics|Celadon maebyeong vase|.4|small neck, high full shoulder, narrow waist; no crackle lines
1.4|ewer_celadon|props/ceramics|Celadon ewer|.3|pear body, curved spout, strap handle
1.5|tile_giwa_flat|architecture/roofs|Concave roof tile (amkiwa)|.4|
1.6|tile_giwa_round|architecture/roofs|Round roof tile with lotus end|.4|lotus relief on the end disc
1.7,8.4|roof_eave_giwa|architecture/roofs|Tiled eave and ridge section|1.6|merge both cells: rows of round and flat tiles, patterned end tiles, stacked ridge
1.8|*statue_haetae|props/statues|Haetae guardian statue|1.2|seated, scaled body, on a slab
2.1|bracket_gongpo|architecture/brackets|Bracket cluster (gongpo)|1.2|interlocking notched arms in stepped tiers
2.2|door_lattice_paper|architecture/doors|Papered lattice door|2.0|dense lattice bands top, middle, bottom; paper behind
2.3|*gate_tiled|architecture/gates|Tiled house gate|3.4|plank double door, tiled gable roof, stone post bases
2.4|chest_bandaji|props/furniture|Bandaji blanket chest|1.0|front upper half drops open; brass straps and butterfly plate
2.5|chest_medicine|props/furniture|Medicine chest (yakjang)|1.1|many small drawers, two little doors, upturned top ends
2.6|table_soban_square|props/furniture|Square soban tray table|.5|cut corners, raised rim, curved legs on runners
5.1|table_soban_round|props/furniture|Round soban tray table|.5|scalloped apron, tiger legs
2.7|screen_folding|props/furniture|Folding screen of fretwork|1.8|four hinged panels standing in a zigzag
2.8|strongbox_padlocked|props/containers|Box with brass padlock|.35|lid, corner plates, hasp and bar padlock
3.1|drum_janggu|props/instruments|Janggu hourglass drum|.6|two skins laced across a turned waist
3.2|drum_buk|props/instruments|Buk barrel drum|.5|zigzag lacing, pegs
3.3|zither_gayageum|props/instruments|Gayageum zither|1.5|twelve strings, movable bridges, curved board
3.4|*bell_temple|props/religious|Great temple bell|2.0|dragon loop on top, flute tube, lotus bosses in framed panels
3.5|incense_burner_brass|props/religious|Brass incense burner|.3|three legs, pierced domed lid, ring handles; smoke socket
3.6|lantern_stone|props/lighting|Stone temple lantern|2.2|octagonal shaft, open fire box, roof cap; flame socket
3.7|candlestick_brass|props/lighting|Brass candlestick|.45|turned stem, wide drip cup, empty pricket; flame socket only if a candle is modelled
3.8|gong_stand|props/instruments|Gong on a stand|1.0|
4.1|hat_gat|props/clothing|Gat horsehair hat|.4|wide flat brim, tall crown, tie ribbons kept chunky
4.2|hood_winter|props/clothing|Winter hood|.45|pointed crown, long neck flap, open face; cloth thickness
4.3|sandals_straw|props/clothing|Straw sandals (jipsin)|.28|a pair, side by side, twisted straw
4.4|clogs_namaksin|props/clothing|Wooden rain clogs (namaksin)|.28|a pair with turned-up toes; the real ones stand on two heel blocks
4.5|pouch_silk|props/clothing|Silk lucky pouch|.2|gathered neck, side tassels, simple raised flower
4.6|pendant_norigae|props/jewellery|Norigae tassel pendant|.35|knot, jade disc, three tassels
4.7|hairpins_brass|props/jewellery|Pair of hairpins|.2|
4.8|padlock_butterfly|props/hardware|Butterfly padlock|.15|
5.2|bowl_brass_lidded|props/tableware|Lidded brass bowl|.18|loose lid
5.3|spoon_chopsticks|props/tableware|Spoon and chopsticks on a rest|.25|
5.4|cauldron_gamasot|props/kitchen|Gamasot rice cauldron|.7|cast iron, heavy loose lid, wide flange
5.5|quern_hand|props/kitchen|Hand quern (maetdol)|.6|two stones over a basin with a spout, upright handle
5.6|mortar_wood|props/kitchen|Wooden mortar and pestle|.6|
8.5|mortar_stone|props/kitchen|Stone mortar and pestle|.3|rough stone on a foot
5.7|mallet_rice|props/tools|Rice cake mallet|.9|
5.8|lamp_oil_stand|props/lighting|Brass oil lamp stand|.5|cup on a stem with a tall wick rod; flame socket at the wick
6.1|teapot_celadon|props/tableware|Celadon teapot|.22|overhead wrapped handle, loose lid
6.2|kettle_brass|props/tableware|Brass kettle|.28|swing handle, loose lid
6.3|brush_pot|props/writing|Brush pot with brushes|.3|
6.4|basket_round_wicker|props/containers|Round wicker basket|.4|
7.2|basket_tall_wicker|props/containers|Tall two-handled basket|.5|
6.7|basket_straw_handled|props/containers|Straw carrying basket|.45|
6.5|box_mother_pearl|props/containers|Octagonal lacquer box|.35|shell inlay as clear flower shapes, brass latch, hinged lid
6.6|tray_gujeolpan|props/tableware|Nine-section dish (gujeolpan)|.35|octagonal, eight heaps of food round a stack of pancakes
6.8|brazier_brass|props/lighting|Brass brazier|.45|perforated grate, vent in the foot, ring handles; embers and a flame socket
7.1|bucket_well|props/containers|Well bucket|.4|staves, iron hoops, rope handle
7.3|abacus|props/writing|Abacus|.35|
7.4|sickle_homi|props/tools|Farm sickle|.45|
7.5|*mask_hahoe|props/masks|Hahoe laughing mask|.28|separate hanging jaw, deep laugh lines, crescent eyes
7.6|fan_folding|props/clothing|Folding fan|.4|open, pleated paper on ribs, tassel
7.7|cushion_silk|props/furniture|Silk floor cushion|.6|
7.8|pipe_gombangdae|props/household|Long tobacco pipe|.7|small brass bowl and mouthpiece
8.1|door_ring|props/hardware|Door ring on a scalloped plate|.2|
8.2|hinge_scalloped|props/hardware|Scalloped brass hinge|.2|
8.3|padlock_bar|props/hardware|Iron bar padlock|.2|
8.6|handbell_brass|props/religious|Brass handbell|.2|
8.7|mat_rolled|props/furniture|Rolled straw mat|.9|
8.8|*duck_wedding|props/decor|Carved wedding duck|.25|
""",
"native_american": """
1.1|basket_coiled|props/containers|Coiled basket|.35|stacked coils, stepped pattern in darker coils
1.2|jar_pueblo_painted|props/ceramics|Painted pueblo jar|.35|bands of steps and scrolls
1.3|bowl_blackware|props/ceramics|Polished blackware bowl|.3|carved wave band
1.4|*cradleboard|props/household|Cradleboard|.8|laced hide pouch on a board with a head bow
1.5|bag_parfleche_handled|props/containers|Beaded hide bag|.4|
1.6|envelope_parfleche|props/containers|Parfleche envelope|.6|folded rawhide, tied flap
1.7|box_birchbark|props/containers|Birchbark box|.35|stitched corners, loose lid
1.8|basket_splint|props/containers|Open splint basket|.35|
2.1|bow_wood|props/weapons|Wooden bow|1.5|
2.2|quiver_arrows|props/weapons|Quiver with arrows|.8|
2.3|tomahawk|props/weapons|Tomahawk|.5|
2.4|*pipe_stone|props/ceremonial|Red stone pipe|.7|bowl and stem in two materials
2.5,3.4|flute_courting|props/instruments|Wooden courting flute|.6|finger holes, tied block
2.6|spear_feathered|props/weapons|Spear with feathers|2.0|
2.7|knife_flint|props/weapons|Flint knife and sheath|.3|knapped facets
2.8|club_ball_head|props/weapons|Ball-headed club|.6|
3.1|drum_frame|props/instruments|Hide drum|.6|laced sides, painted head
3.2|drum_beater|props/instruments|Drum beater|.4|
3.3|rattle_gourd|props/instruments|Gourd rattle|.3|
3.5|dreamcatcher|props/decor|Dreamcatcher|.6|web of chunky cord, five feathers
3.6|pouch_medicine|props/clothing|Gathered hide pouch|.25|
3.7|belt_pouch|props/clothing|Belt with pouch|.4|
3.8|bag_shoulder_quilled|props/clothing|Quilled shoulder bag|.4|
4.1,4.2|snowshoes_pair|props/travel|Pair of snowshoes|1.0|laced webbing, two crossbars each
4.3|*canoe_birchbark|vehicles|Birchbark canoe|4.8|ribs, thwarts, sewn seams, hollow hull
4.4|ladle_wood|props/kitchen|Wooden ladle|.35|
4.5|metate_mano|props/kitchen|Metate and mano|.5|
4.6|awl_bone|props/tools|Bone awl|.2|
4.7,8.1|spoon_horn|props/kitchen|Horn spoon|.3|
4.8|tool_antler|props/tools|Antler tool|.3|
5.1|shield_hide|props/weapons|Painted hide shield|.6|
5.2|frame_hide_stretching|props/workshop|Hide stretching frame|2.0|
5.3|blanket_rolled|props/household|Rolled woven blanket|.7|stepped diamonds, fringe
5.4|cuff_turquoise|props/jewellery|Turquoise cuff|.08|
5.5|buckle_concho|props/jewellery|Silver concho|.1|
5.6|fan_feather|props/ceremonial|Feather fan|.5|
5.7|bundle_sage|props/ceremonial|Sage bundle|.25|unlit; no smoke
5.8|braid_sweetgrass|props/ceremonial|Sweetgrass braid|.5|
6.1|tripod_poles|props/camp|Lashed pole frame with hide|1.6|
6.2|saddlebag|props/travel|Beaded saddlebag|.45|
6.3,8.6|rope_lariat|props/travel|Coiled lariat|.45|eye loop at one end, tassel at the other
6.4|stakes_tent|props/camp|Bundle of tent stakes|.4|
6.5|comb_bone|props/household|Carved bone comb|.15|
6.6|pot_cooking|props/ceramics|Incised cooking pot|.35|
6.7|canteen_clay|props/ceramics|Clay canteen|.3|rope sling, stopper
6.8|bowl_painted|props/ceramics|Painted bowl|.3|
7.1|bag_woven|props/containers|Woven tote bag|.4|
7.2|moccasins|props/clothing|Beaded moccasins|.27|
7.3|sash_beaded|props/clothing|Beaded sash|.9|laid crossed as on the sheet
7.4|*mask_wood|props/masks|Carved wooden mask|.3|
7.5|bowl_wood|props/kitchen|Carved wooden bowl|.35|
7.6|bag_pipe|props/ceremonial|Fringed pipe bag|.5|
7.7|tray_winnowing|props/kitchen|Winnowing tray|.5|
7.8|basket_shell_trim|props/containers|Basket with shell trim|.35|
8.2|game_sticks|props/household|Stick game with dice|.25|
8.3|mortar_stone|props/kitchen|Stone mortar and pestle|.3|
8.4|gorget_silver|props/jewellery|Silver gorget|.2|
8.5|earrings_beaded|props/jewellery|Beaded rosette pendants|.15|
8.7|bag_bone_trim|props/clothing|Leather bag with bone drops|.3|
8.8|axe_trade|props/tools|Trade axe|.5|
""",
"maori": """
1.1|*mask_koruru|architecture/carvings|Koruru gable mask|.7|round shell eyes, tongue out, spiral grooves
1.2|bargeboards_maihi|architecture/roofs|Maihi bargeboards with koruru|3.0|
1.3|*door_surround_whakairo|architecture/doors|Carved door surround|2.4|two carved posts and a lintel (pare)
1.4|threshold_paepae|architecture/doors|Carved threshold (paepae)|2.0|
1.5|*post_figure_pou|architecture/posts|Carved figure post (pou)|2.6|
1.6|panel_poupou|architecture/walls|Carved wall panel (poupou)|2.0|big interlocking spirals
1.7|gable_tekoteko|architecture/roofs|Gable with tekoteko figure|3.0|
1.8|window_surround|architecture/windows|Carved window surround|1.6|
2.1|mere_pounamu|props/weapons|Greenstone mere|.4|
2.2|patu_whalebone|props/weapons|Carved whalebone patu|.4|
2.3|wahaika_wood|props/weapons|Wooden wahaika|.4|side notch
2.5|taiaha|props/weapons|Taiaha|1.6|tongue blade, feather collar
2.6|tewhatewha|props/weapons|Tewhatewha|1.4|
2.7|spear_plain|props/weapons|Lashed spear|2.0|
2.8|staff_tokotoko|props/weapons|Carved staff (tokotoko)|1.2|
3.1|*pendant_hei_tiki|props/jewellery|Hei tiki pendant|.12|
3.2|pendant_hei_matau|props/jewellery|Fish hook pendant (hei matau)|.1|
3.3|comb_heru|props/jewellery|Bone comb (heru)|.15|
3.4|pendant_toki|props/jewellery|Greenstone toki pendant|.1|
3.5|adze_toki|props/tools|Lashed stone adze (toki)|.6|
3.6|pendant_roimata|props/jewellery|Greenstone drop pendant|.1|
3.7|pendant_pekapeka|props/jewellery|Bone pekapeka pendant|.1|
3.8|pendant_manaia|props/jewellery|Bone manaia pendant|.1|
4.1|*waka_prow|vehicles|War canoe prow (tauihu)|2.6|a section: hull cut flat at the back
4.2|*waka_stern|vehicles|War canoe sternpost (taurapa)|3.0|a section: hull cut flat at the front
4.3|paddle_plain|props/travel|Plain paddle (hoe)|1.5|
4.4|paddle_carved|props/travel|Carved paddle (hoe)|1.5|
4.5|bailer_tata|props/travel|Canoe bailer (tata)|.45|
4.6|bench_carved|props/furniture|Low carved plank|1.4|
4.7|*mask_carved|architecture/carvings|Carved face with moko|.6|
4.8|raft_float|props/fishing|Lashed plank float|.9|
5.1|box_waka_huia|props/containers|Carved treasure box|.5|loose lid
5.2|box_papahou|props/containers|Oval carved treasure box|.5|loose lid
5.3|gourd_netted|props/containers|Netted gourd|.35|
5.4|gourd_carved|props/containers|Carved gourd (hue)|.35|
5.5,6.8|kete_plain|props/containers|Woven kete|.4|
5.6|kete_patterned|props/containers|Patterned kete|.4|
5.7|box_feathered|props/containers|Woven box with feathers|.4|
5.8|box_bark|props/containers|Bark container (patua)|.4|
6.1|trap_hinaki|props/fishing|Eel trap (hinaki)|1.0|
6.2|hook_bone|props/fishing|Bone fish hook|.12|
6.3|hook_composite|props/fishing|Composite fish hook|.18|
6.4|bird_snare|props/tools|Bird snare perch|.5|
6.5|net_fishing|props/fishing|Fishing net on poles|1.5|
6.6|sinker_stone|props/fishing|Stone net sinker|.25|
6.7|scraper|props/tools|Handled scraper|.3|
7.1|pounder_patu_muka|props/tools|Stone pounder|.25|
7.2|fire_sticks|props/tools|Lashed fire sticks|.4|
7.3|mat_flax|props/furniture|Half-rolled flax mat|1.2|
7.4|rope_flax|props/travel|Flax rope coil|.45|
7.5|digging_stick_ko|props/tools|Carved digging stick (ko)|1.6|
7.6|rake_wood|props/tools|Lashed garden rake|1.0|
7.7|beater_wood|props/tools|Pointed weaving peg (turuturu)|.5|
7.8|bowl_kumete|props/kitchen|Carved bowl (kumete)|.4|
8.1|flute_putorino|props/instruments|Carved flute|.45|
8.2,8.4|flute_koauau|props/instruments|Bound flute|.35|
8.3|trumpet_shell|props/instruments|Shell trumpet (putatara)|.3|carved mouthpiece
8.5|bullroarer|props/instruments|Bullroarer (purerehua)|.4|
8.6|*post_head|architecture/posts|Carved head post|1.8|clearly unlike post_figure_pou
8.7|spoon_carved|props/kitchen|Carved spoon|.3|
8.8|stool_curved|props/furniture|Curved seat|.6|
""",
"first_nations": """
1.1|*totem_eagle|props/monuments|Totem pole, eagle figure|4.0|
1.2|*totem_ravens|props/monuments|Totem pole, two birds|4.5|
1.3|*totem_human|props/monuments|Totem pole, carved human figure|3.6|
1.4|canoe_plain|vehicles|Dugout canoe|6.0|
1.5|*canoe_painted|vehicles|Painted ocean canoe|8.0|high prow and stern
1.6|paddle_painted|props/travel|Painted paddle|1.6|
1.7|paddle_notched|props/travel|Notched paddle|1.6|
1.8|paddle_plain|props/travel|Plain paddle|1.5|
2.1|box_bentwood_painted|props/containers|Painted bentwood box|.6|loose overhanging lid
2.2|box_bentwood_full|props/containers|Bentwood box, painted lid|.6|
2.3|box_bentwood_plain|props/containers|Plain bentwood box|.6|
4.5|box_drum|props/instruments|Box drum|.9|
2.4|*bowl_seal|props/kitchen|Seal-shaped bowl|.5|
2.5|*bowl_beaver|props/kitchen|Beaver-shaped bowl|.5|
2.6|spoon_horn|props/kitchen|Black horn spoon|.3|
2.7|spoon_ram_horn|props/kitchen|Mountain sheep horn ladle|.35|
2.8|spoon_wood|props/kitchen|Wooden spoon|.3|
3.1|*mask_eagle|props/masks|Eagle mask|.4|
3.2|*mask_raven|props/masks|Raven mask|.7|long beak, hinged lower jaw
3.3|*mask_wolf|props/masks|Wolf mask|.4|
3.4|*mask_bear|props/masks|Bear mask|.4|
3.5|*mask_sun|props/masks|Sun mask|.8|
3.6|hat_painted|props/clothing|Painted basketry hat|.45|
3.7|hat_cedar|props/clothing|Woven cedar hat|.45|
3.8|headband_cedar|props/clothing|Cedar bark headband|.22|
4.1|blanket_woven|props/household|Rolled woven robe|.8|
4.2|blanket_button|props/household|Folded button blanket|.6|
4.3|copper_shield|props/ceremonial|Ceremonial copper|.8|T-shaped ridge
4.4|vase_copper|props/containers|Hammered copper vessel|.4|
4.6|drum_hand|props/instruments|Painted hand drum|.5|
4.7|rattle_raven|props/instruments|Raven rattle|.35|
4.8|rattle_bird|props/instruments|Plain bird rattle|.35|
5.1|hook_halibut|props/fishing|Wood and bone halibut hook|.25|
5.2|hook_iron|props/fishing|Iron hook|.2|
5.3|trap_crab|props/fishing|Slatted trap|.8|
5.4|trap_fish|props/fishing|Basket fish trap|1.2|
5.5|adze_iron|props/tools|Elbow adze|.4|
5.6|adze_bone|props/tools|Bone-handled adze|.4|
5.7|maul_stone|props/tools|Stone hand maul|.2|
5.8|pestle_stone|props/tools|Stone pestle|.25|
6.1|snowshoe_tailed|props/travel|Tailed snowshoes|1.1|a pair
6.2|snowshoe_bearpaw|props/travel|Oval snowshoes|.8|a pair
6.3|toboggan|vehicles|Toboggan|2.2|
6.4|sled_wood|vehicles|Runner sled|1.6|
6.5|frame_hide|props/workshop|Hide stretching frame|1.8|
6.6|rack_fish_hanging|props/camp|Hanging fish rack|2.0|
6.7|rack_fish_grill|props/camp|Fish drying platform|1.8|
6.8|rope_cedar|props/travel|Cedar rope coil|.45|
7.1|basket_patterned|props/containers|Patterned basket|.35|
7.2|basket_square|props/containers|Square splint basket|.35|
7.3|basket_grass|props/containers|Rounded grass basket|.35|
7.4|bag_beaded_fringed|props/clothing|Beaded fringed bag|.35|
7.5|moccasins|props/clothing|Floral moccasins|.27|
7.6|mittens_fur|props/clothing|Fur-cuffed mittens|.3|
7.7|bag_quilled|props/clothing|Quilled bag|.35|
7.8|awl_needle|props/tools|Awl and bone needle|.2|
8.1|panel_argillite|props/decor|Carved argillite plaque|.35|
8.2|pendant_argillite|props/jewellery|Argillite pendant|.1|
8.3|harpoon_head|props/fishing|Barbed harpoon head|.25|
8.4|harpoon_toggle|props/fishing|Harpoon with antler hook|.4|
8.5|*screen_house|architecture/walls|Carved house screen|3.0|
8.6|*post_house_figure|architecture/posts|Roofed figure post|3.0|
8.7|knife_ulu|props/tools|Broad-bladed knife|.25|
8.8|dish_grease|props/kitchen|Two-handled dish|.35|leave it empty, with a socket
""",
"african": """
1.1|*stool_asante|props/furniture|Asante stool|.6|curved seat, pierced support, flat base
1.2|stool_crossed|props/furniture|Crossed-leg stool|.55|
1.3|headrest|props/furniture|Carved headrest|.3|
1.4|lock_door|props/hardware|Wooden door lock|.5|sliding bolt
1.5|*statue_king|props/statues|Seated king figure|.8|
1.6|stool_lattice|props/furniture|Lattice drum stool|.5|cylinder pierced by one radial cut pattern
1.7|stool_four_legs|props/furniture|Four-legged stool|.45|
1.8|*stool_caryatid|props/furniture|Caryatid stool|.55|figure holding up the seat
2.1|*mask_kanaga|props/masks|Kanaga mask|1.1|double-barred cross on top
2.2|*mask_punu|props/masks|White-faced mask|.35|
2.3|mask_dan|props/masks|Raffia-fringed mask|.35|
2.4|*mask_chokwe|props/masks|Scarified face mask|.35|
2.5|*mask_guro|props/masks|Horned mask|.5|
2.6|*reliquary_kota|props/ceremonial|Brass reliquary figure|.6|
2.7|mask_plank|props/masks|Painted plank mask|.6|
2.8|mask_ram|props/masks|Ram-horned mask|.45|
3.1|drum_djembe|props/instruments|Djembe|.65|
3.2|drum_talking|props/instruments|Talking drum and beater|.5|
3.3|kalimba|props/instruments|Thumb piano|.25|
3.4|kora|props/instruments|Kora|1.2|half gourd, skin, notched bridge, two hand posts
3.5|lute_ngoni|props/instruments|Ngoni lute|.9|
3.6|bell_double|props/instruments|Double iron bell|.4|
3.7|drum_barrel|props/instruments|Rope-tuned barrel drum|.7|
3.8|drum_slit|props/instruments|Slit drum and stick|.8|
4.1|mortar_tall|props/kitchen|Tall mortar and pestle|.9|
4.2|grindstone|props/kitchen|Saddle quern|.6|
4.3|gourd_carved|props/containers|Engraved gourd|.35|
4.4|jar_incised|props/ceramics|Incised water jar|.45|
4.5|pot_three_legged|props/kitchen|Three-legged pot|.4|loose lid
4.6|ladle_carved|props/kitchen|Carved ladle|.4|
4.7|bowl_carved|props/kitchen|Carved wooden bowl|.4|
4.8|pouch_cowrie|props/clothing|Cowrie pouch|.25|
5.1|basket_lidded|props/containers|Lidded coiled basket|.4|tall pointed lid
5.2|basket_deep|props/containers|Deep coiled basket|.4|
5.3|bowl_coiled|props/containers|Shallow coiled bowl|.4|
5.4|cloth_kente|props/household|Roll of kente cloth|.6|
5.5|cloth_bogolan|props/household|Roll of mud cloth|.6|
5.6|loom|props/workshop|Narrow-strip loom|1.4|
5.7|trap_fish|props/fishing|Conical fish trap|.9|
5.8|spindle|props/workshop|Spindle with cotton|.35|
6.1|*plaque_benin|props/decor|Bronze palace plaque|.45|
6.2|gold_weights|props/trade|Brass gold weights|.06|four small ones standing on a thin brass tray so that they are one piece
6.3|manillas|props/trade|Bronze manillas|.1|
6.4|collar_beaded|props/jewellery|Beaded collar|.35|
6.5|comb_figure|props/household|Figure comb|.25|
6.6|fly_whisk|props/ceremonial|Fly whisk|.6|
6.7|staff_bird|props/ceremonial|Bird-headed staff|1.3|
6.8|shekere|props/instruments|Shekere rattle|.35|
7.1|shield_zulu|props/weapons|Cowhide shield|1.3|
7.2|shield_maasai|props/weapons|Painted oval shield|1.1|
7.3|spear_leaf|props/weapons|Leaf-bladed spear|1.9|
7.4|knife_throwing|props/weapons|Throwing knife|.5|
7.5|spear_barbed|props/weapons|Barbed spear|1.9|
7.6|knobkerrie|props/weapons|Knobkerrie|.65|
7.7|dagger_sheath|props/weapons|Dagger in a sheath|.45|
7.8|axe|props/tools|Carved-handle axe|.6|
8.1|mancala|props/household|Mancala board|.5|
8.2|lamp_clay|props/lighting|Clay oil lamp|.15|flame socket at the spout
8.3|doll_akuaba|props/statues|Akuaba doll|.35|
8.4|*door_granary|architecture/doors|Carved granary door|1.1|
8.5|mat_rolled|props/furniture|Rolled reed mat|1.0|
8.6|*statue_ancestor|props/statues|Standing ancestor figure|.7|
8.7|tray_winnowing|props/kitchen|Winnowing tray|.5|
8.8|tongs_smith|props/tools|Blacksmith's tongs|.5|
""",
"latin_american": """
1.1|metate|props/kitchen|Three-legged metate|.5|
1.2|frieze_puuc|architecture/walls|Stepped-fret cornice block|1.4|
1.3|*glyph_block|architecture/carvings|Maya glyph panel|.8|invented glyph shapes
1.4|*sun_stone|architecture/carvings|Broken sun stone|1.6|
1.5|macuahuitl|props/weapons|Macuahuitl|.9|obsidian blades set in both edges
1.6|*jaguar_head|architecture/carvings|Stone jaguar head|1.0|
1.7|*mask_jade|props/masks|Jade mask|.3|
1.8|*figure_jade|props/statues|Jade seated figure|.3|
2.1|pot_jaguar_tripod|props/ceramics|Painted tripod pot|.35|
2.2|jar_aryballos|props/ceramics|Inca aryballos jar|.5|
2.3|censer|props/religious|Clay incense burner|.45|smoke socket
2.4|*vessel_portrait|props/ceramics|Portrait vessel|.35|stirrup spout
2.5|*figurine_jaguar|props/ceramics|Clay jaguar|.4|
2.6|vessel_double_spout|props/ceramics|Double-spout bottle|.3|
2.7|*temple_step|architecture/buildings|Stepped shrine|6.0|
2.8|ocarina_bird|props/instruments|Bird ocarina|.15|
4.5|ocarina_animal|props/instruments|Llama ocarina|.2|
3.1|blanket_andean|props/household|Rolled Andean blanket|.7|
3.2|loom_upright|props/workshop|Upright loom|1.6|
3.3|spindle_wool|props/workshop|Spindle of wool|.3|
3.4|poncho|props/clothing|Poncho|1.1|hanging sheet with folds and a neck slit
3.5|belt_woven|props/clothing|Coiled woven belt|.2|
3.6|hat_chullo|props/clothing|Chullo hat|.4|
3.7|*quipu|props/writing|Quipu|.7|
3.8|wool_skeins|props/workshop|Skeins of wool|.5|
4.1|panpipes|props/instruments|Panpipes|.45|
4.2|guitar|props/instruments|Guitar|1.0|
4.3|maracas|props/instruments|Maracas|.28|
4.4|cajon|props/instruments|Cajon|.5|
4.6|bells_copper|props/instruments|Copper bells on a ring|.2|
4.7|flute_quena|props/instruments|Quena flute|.4|
4.8|drum_bombo|props/instruments|Bombo drum and sticks|.6|
5.1|molinillo|props/kitchen|Chocolate whisk|.35|
5.2|pot_copper|props/kitchen|Copper pot|.5|
5.3|comal|props/kitchen|Comal griddle|.6|
5.4|jug_painted|props/ceramics|Painted jug|.3|
5.5|press_tortilla|props/kitchen|Tortilla press|.35|hinged arm
5.6|molcajete|props/kitchen|Molcajete|.25|
5.7|mate_gourd|props/tableware|Mate gourd and bombilla|.2|
5.8|basket_market|props/containers|Market basket|.45|
6.8|basket_laundry|props/containers|Two-handled basket|.55|
6.1|*retablo|props/religious|Painted retablo box|.45|
6.2|tile_talavera|architecture/floors|Talavera tile|.15|
6.3|lantern_iron|props/lighting|Hanging iron lantern|.7|flame socket inside
6.4|*spout_lion|architecture/carvings|Lion head wall block|.8|water socket in the mouth
8.7|*spout_serpent|architecture/carvings|Serpent head wall block|1.0|
6.5|sconce_iron|props/lighting|Iron wall sconce|.45|
6.6|mirror_tin|props/decor|Punched tin mirror|.6|
6.7|*tree_of_life|props/decor|Clay tree of life|.6|
7.1|*saddle|props/travel|Vaquero saddle|.9|
7.2|lasso|props/travel|Coiled lasso|.45|
7.3|spurs|props/travel|Pair of spurs|.2|rowels spin
7.4|stirrup|props/travel|Stirrup|.2|
7.5|satchel_tooled|props/travel|Tooled leather satchel|.4|
7.6|sombrero|props/clothing|Straw sombrero|.5|
7.7|chest_colonial|props/containers|Colonial chest|1.0|
7.8|hinge_strap|props/hardware|Iron strap hinge|.4|
8.1|wheel_cart|props/travel|Cart wheel|1.2|
8.2|door_panelled|architecture/doors|Carved panelled door|2.2|
8.3|*knocker_lion|props/hardware|Lion door knocker|.25|ring hangs from the mouth
8.4|capital_colonial|architecture/columns|Mission column capital|.9|
8.5|tiles_barrel|architecture/roofs|Clay barrel tile roof section|1.6|
8.6|baluster|architecture/stairs|Turned baluster|.9|
8.8|cart_wood|vehicles|Two-wheeled cart|3.0|
""",
"norse": """
1.1|sword|props/weapons|Viking sword|.9|lobed pommel, wide fuller
1.2|axe_bearded|props/weapons|Bearded axe|.7|
1.3|axe_broad|props/weapons|Broad axe|1.1|
1.4|spearhead|props/weapons|Socketed spearhead|.4|
1.5|spear|props/weapons|Spear|2.1|
1.6|*helmet_mail|props/armour|Spectacle helmet with mail|.5|mail as a clear raised pattern, few shapes
1.7|helmet_cheek|props/armour|Spectacle helmet with cheek plates|.35|
1.8|shield_plain|props/weapons|Plank round shield|.9|
2.6|shield_painted|props/weapons|Painted round shield|.9|
2.1|*prow_dragon|vehicles|Dragon ship prow|3.0|a section: cut flat at the back
2.2|*prow_spiral|vehicles|Spiral ship stem|3.0|a section
2.3|gable_carved|architecture/roofs|Carved gable end|3.0|
8.7|*gable_dragon|architecture/roofs|Gable with dragon finial|3.2|
2.4|*runestone|props/monuments|Carved memorial stone|2.2|interlaced beast band; no real runes
2.5|*idol_wood|props/statues|Wooden idol|1.4|
2.7|mail_folded|props/armour|Folded mail shirt|.5|
2.8|knife_sheath|props/weapons|Knife and sheath|.35|
3.1|chest_domed|props/containers|Domed iron-bound chest|.9|
3.2|chest_carved|props/containers|Interlace-carved chest|.8|
3.3|barrel|props/containers|Barrel|.9|
3.4|bucket|props/containers|Iron-hooped bucket|.45|
3.5|tankard|props/tableware|Wooden tankard|.2|
3.6|horn_blowing|props/instruments|Brass-bound horn|.5|
3.7|pot_clay|props/kitchen|Clay pot|.3|
3.8|cauldron_tripod|props/kitchen|Cauldron on a tripod|1.6|
4.1|lamp_spike|props/lighting|Spiked iron lamp|.35|stands in a small wooden block; flame socket
4.2|comb_case|props/household|Bone comb and case|.18|
4.3|brooches_oval|props/jewellery|Pair of oval brooches|.11|
4.4|pendant_hammer|props/jewellery|Hammer pendant|.08|
4.5|brooch_penannular|props/jewellery|Ring brooch|.1|
4.6|fire_steel|props/tools|Fire steel|.09|
4.7|pouch_belt|props/clothing|Belt pouch|.2|
4.8|sewing_kit|props/workshop|Needle case and shears|.18|
5.1|spindle|props/workshop|Spindle with stone whorl|.3|
5.2|loom_weights|props/workshop|Loom weights|.15|
5.3|knife_antler|props/tools|Antler-handled knife|.22|
5.4|tablet_needle|props/workshop|Weaving tablet and needle|.12|
5.5|hinge_strap|props/hardware|Strap hinge|.4|
5.6|hinge_scrolled|props/hardware|Scrolled hinge|.45|
5.7|padlock_keys|props/hardware|Padlock with keys|.15|
5.8|skate_bone|props/travel|Bone skates|.28|a pair; the real ones are a flattened leg bone with thongs, no metal blade
6.1|oar|props/travel|Steering paddle|1.6|
6.2|rope_hank|props/travel|Hank of rope|.5|
6.3|*sled_chair|vehicles|High-backed sled|1.8|
6.4|sled_low|vehicles|Low sled|1.8|
6.5|anchor|props/travel|Iron anchor|1.3|
6.6|rack_pot_hooks|props/kitchen|Iron rack with pot hooks|1.5|
6.7|bowl_wood|props/kitchen|Turned bowl|.3|
6.8|spoon_carved|props/kitchen|Carved spoon|.22|
7.1|quern|props/kitchen|Rotary quern|.45|
7.2|sickle|props/tools|Sickle|.4|
7.3|billhook|props/tools|Billhook|.4|
7.4|scoop|props/kitchen|Wooden scoop|.3|
7.5|sinker|props/fishing|Rope-tied stone sinker|.25|
7.6|fish_spear|props/fishing|Fish spear|1.8|
7.7|bellows|props/workshop|Hand bellows|.8|
7.8|hammer|props/tools|Smith's hammer|.4|
8.1|tongs|props/tools|Smith's tongs|.5|
8.2|wedge_iron|props/tools|Iron wedge|.2|
8.3|nails|props/hardware|Handful of iron nails|.1|lying across each other in one touching heap
8.4|chisels|props/tools|Three chisels|.25|lying side by side on a leather strip
8.5|panel_interlace|architecture/walls|Interlace wall panel|1.8|
8.6|post_carved|architecture/posts|Carved post|2.4|
8.8|*chair_high_seat|props/furniture|High seat|1.4|
""",
"celtic": """
1.1|*cross_high|props/monuments|High cross|3.6|on a stepped base, ring with open quarters
1.7|cross_ringed|props/monuments|Ringed grave cross|1.6|
1.2|stone_ogham|props/monuments|Notched standing stone|1.8|notches only, no real word
1.3|dolmen_carved|props/monuments|Spiral-carved trilithon|2.8|
1.5|stone_spiral|props/monuments|Spiral standing stone|2.0|
1.8|pillar_carved|props/monuments|Carved pillar stone|2.0|
1.4|*corbel_beast|architecture/brackets|Beast corbel|.9|
1.6|bracket_stone|architecture/brackets|Arched stone bracket|1.0|
2.1|sword|props/weapons|Celtic sword|.8|horned hilt, leaf blade
2.2|spearhead_iron|props/weapons|Iron spearhead|.35|
2.3|spearhead_bronze|props/weapons|Bronze spearhead|.35|a different outline from the iron one
2.4|shield_oval|props/weapons|Oval shield|1.2|spindle boss
2.5|*helmet_horned|props/armour|Horned ceremonial helmet|.45|
2.6|*carnyx|props/instruments|Carnyx boar-head horn|1.8|
2.7|dagger_scabbard|props/weapons|Dagger in a scabbard|.4|
2.8|axe_battle|props/weapons|Battle axe|.8|
7.7|axe_wood|props/tools|Woodcutter's axe|.7|clearly unlike axe_battle
3.1|torc|props/jewellery|Twisted torc|.2|
3.2|brooch_gold|props/jewellery|Gold and amber brooch|.12|
3.3,3.7|brooch_ring|props/jewellery|Ring brooch|.1|
3.4|necklace_amber|props/jewellery|Amber necklace|.25|
3.5|mirror_bronze|props/household|Bronze mirror|.3|engraved back facing front
3.6|armband_spiral|props/jewellery|Spiral armband|.1|
3.8|rings_linked|props/jewellery|Linked bronze rings|.12|
4.1|*harp|props/instruments|Harp|1.1|
4.2|bodhran|props/instruments|Bodhran and beater|.45|
4.3|*bagpipes|props/instruments|Bagpipes|.9|the sheet is wrong: a real set has a bag, blowpipe, chanter and three drones
4.4|horn_bronze|props/instruments|Bronze horn|.7|
4.5|flute_bone|props/instruments|Bone whistle|.2|
4.6|whistles_wood|props/instruments|Two wooden whistles|.35|lying across each other
4.7|bells_crotal|props/instruments|Crotal bells on a ring|.15|
4.8|handbell|props/religious|Handbell|.25|
5.1|cauldron|props/kitchen|Hanging cauldron|.6|
5.2|flagon_bronze|props/tableware|Bronze flagon|.4|animal handle, hinged lid
5.3|quern|props/kitchen|Rotary quern|.45|
5.4|churn|props/kitchen|Butter churn|1.1|
5.5|tankard|props/tableware|Bronze-bound tankard|.2|
5.6|horn_drinking|props/tableware|Drinking horn|.4|
5.7|lamp_clay|props/lighting|Clay lamp|.15|flame socket
5.8|pot_clay|props/kitchen|Two-handled pot|.3|
6.1|basket_wicker|props/containers|Wicker basket|.45|
6.2|*spinning_wheel|props/workshop|Spinning wheel|1.3|wheel spins
6.3|spindle|props/workshop|Drop spindle|.3|
6.4|shears|props/tools|Shears|.3|
6.5|satchel_strap|props/clothing|Leather satchel|.35|
6.8|pouch_tooled|props/clothing|Tooled leather pouch|.3|
6.6|blanket_plaid|props/household|Rolled plaid blanket|.7|
6.7|scales_bronze|props/trade|Bronze balance scales|.6|
7.1|chest_bronze_bound|props/containers|Bronze-bound chest|.9|
7.2|door_ring|props/hardware|Iron ring handle|.25|
7.3|tongs|props/tools|Smith's tongs|.5|
7.4|horse_bit|props/travel|Bronze horse bit|.25|
7.5|wheel_chariot|vehicles|Chariot wheel|.9|
7.6|roof_shingle|architecture/roofs|Wood shingle roof section|3.0|
7.8|firedogs|props/kitchen|Pair of firedogs|.8|joined by the crossbar as on the sheet
8.1|spoon_bronze|props/tableware|Bronze spoon|.2|
8.8|spoon_wood|props/kitchen|Wooden spoon|.3|
8.2|sickle_bronze|props/tools|Bronze sickle|.35|
8.3|billhook|props/tools|Billhook|.4|
8.4|bowl_quaich|props/tableware|Two-lugged drinking bowl|.25|
8.5|bucket_bronze|props/containers|Bronze-bound bucket|.4|
8.6|mount_wheel_cross|props/decor|Bronze wheel cross|.25|
8.7|latch_iron|props/hardware|Iron door bolt|.35|bolt slides
""",
}


def rows(culture):
    for line in TABLE[culture].strip().splitlines():
        cells, tid, cat, name, size, note = line.split("|")
        yield cells.split(","), tid.lstrip("*"), tid[0] == "*", cat, name, float(size), note


def spec(culture):
    out = []
    for cells, tid, hero, cat, name, size, note in rows(culture):
        scale = next(s for s in (1, 2, 3, 5, 10, 20) if size*s >= .3 or s == 20)
        L = size*scale
        cat = "props/vehicles" if cat == "vehicles" else cat
        brief = f"{NAMES[culture]}: {name[0].lower()+name[1:]}, about {size:g} m at its largest in real life" + (f", modelled {scale} times life size" if scale > 1 else "") + "." + (f" {note[0].upper()+note[1:]}." if note else "")
        out.append({"id": tid, "category": cat, "culture": culture, "name": name, "brief": brief, "max_dim_m": [round(L*.7, 2), round(L*1.4, 2)],
                    "scale": scale, "cells": cells, "hero": hero})
    assert len({t["id"] for t in out}) == len(out), culture
    return out


def main():
    sys.path.insert(0, str(ROOT / "tools"))
    from lib import init
    for c in TABLE:
        (ROOT / c).mkdir(exist_ok=True)
        f = ROOT / c / "types.json"
        old = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
        new = spec(c); ids = {t["id"] for t in new}
        f.write_text(json.dumps(new + [t for t in old if t["id"] not in ids], indent=1), encoding="utf-8")   # keeps types added by hand (architecture)
        init(f)


def refs(folder):
    from PIL import Image
    for c, suffix in SHEETS.items():
        im = Image.open(next(pathlib.Path(folder).glob(f"Gemini_Generated_Image_*6e{suffix}.jpeg"))).convert("RGB")
        out = ROOT / "_scratch/refs" / c
        out.mkdir(parents=True, exist_ok=True)
        s = im.width/8
        for r in range(8):
            for k in range(8):
                im.crop((round(k*s), round(r*s), round((k+1)*s), round((r+1)*s))).resize((512, 512), Image.LANCZOS).save(out / f"{r+1}.{k+1}.jpg", quality=90)


def left():
    for c in SHEETS:
        ts = json.loads((ROOT / c / "types.json").read_text(encoding="utf-8"))
        todo = [t for t in ts if not (ROOT / c / t["category"] / t["id"] / "meta.json").exists()]
        print(f"{c}: {len(ts)-len(todo)} of {len(ts)} done")
        for hero in (True, False):
            print("  " + ("hero: " if hero else "rest: ") + " ".join(f"{t['category']}/{t['id']}" for t in todo if t.get("hero", False) == hero))


if __name__ == "__main__":
    {"refs": refs, "left": left}[sys.argv[1]](*sys.argv[2:]) if len(sys.argv) > 1 else main()
