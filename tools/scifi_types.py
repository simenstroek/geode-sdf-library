"""The scifi_kitbash type list. One line per piece: cells | id | category | min max size (m) | name | brief.
cells: sheet.rowcolumn of the reference sheets (_scratch/kitbash_refs/6..10.jpg, 8x8 each); a piece may merge several cells.
Run: python tools/scifi_types.py          writes scifi_kitbash/types.json and the cell crops, prints cells no piece uses
     python tools/lib.py init scifi_kitbash/types.json   makes the folders"""
import json, pathlib
ROOT = pathlib.Path(__file__).parent.parent
T = """
6.11,10.43 | gun_rotary | weapons | 1.2 2.0 | Rotary cannon | six-barrel cluster with front and rear clamp discs, drum motor, cable loops, block rear mount
6.12 | scope_cluster | sensors | 0.6 1.2 | Five-lens scope head | one central and four outer ribbed scope tubes with green lenses on a rotary hub, flange behind
6.13 | drill_core_barrel | tools | 1.0 1.8 | Telescoping core drill | stepped tapering barrel out of a block motor housing with cable loops
6.14 | drill_roadheader | tools | 1.0 1.8 | Cutter head | ball head of three spiral lobes set with conical picks on a collared motor
6.15 | drill_auger | tools | 1.0 1.8 | Auger drill | tapering screw flights with a pilot tip on a collared motor
6.16,6.17 | shear_jaws | tools | 1.2 2.2 | Hydraulic shears | hooked upper jaw, serrated lower jaw, two big pivot discs, rotary base
6.18 | claw_heavy | tools | 1.0 1.8 | Four-finger grab, closed | thick two-part fingers with actuators around a hub, hanging from an arm knuckle
6.21 | claw_three | tools | 0.9 1.6 | Three-finger claw | slim curved fingers with links and a centre probe, on a collar
6.22 | claw_orange_peel | tools | 1.0 1.8 | Orange-peel grab | five curved tines with cylinders around a hub
6.23 | bucket_digger | tools | 0.9 1.6 | Digger bucket | curved bucket with side cheeks, five teeth, pin ears on top
6.24 | bucket_clamshell | tools | 1.0 1.8 | Clamshell bucket | two scoop halves on side links with a pair of cylinders
6.25 | hopper_scoop | tools | 0.9 1.6 | Hopper scoop | square open scoop with a feed funnel on its back
6.26 | drum_cutter | tools | 0.9 1.6 | Twin drum cutter | two spiked drums in a side-plate housing with hazard strip and end caps
6.27 | magnet_lift | tools | 0.9 1.6 | Lifting magnet | thick chamfered square plate with hazard edge, four stays to a hub and arm knuckle
6.28 | breaker_hammer | tools | 0.9 1.6 | Hydraulic breaker | tapering body with side plates, hose loop, chisel
6.31 | coupling_valve | pipes | 0.4 0.8 | Hose coupling with ball valve | cylindrical coupling, lever handle, accent ring, open bore
6.32 | connector_power | power | 0.4 0.8 | Power connector | cylindrical multi-pin plug with locking ring and lever, blue accent
6.33 | exhaust_stack | vents | 0.6 1.2 | Exhaust stack | slant-cut pipe on a cone shoulder, vented drum body, footed base ring
6.34 | pipe_cross | pipes | 0.4 0.9 | Flanged pipe cross | four-way pipe body with bolted flanges
6.35,8.57 | radiator_block | thermal | 0.6 1.2 | Radiator block | row of deep fins between end tanks, two pipe stubs, side return pipe
6.36 | heat_exchanger_box | thermal | 0.6 1.2 | Boxed heat exchanger | fin core in a frame with top cradle lugs, side bolts, small feet
6.37,9.51 | vent_louvre | vents | 0.4 1.0 | Louvre vent | thick frame with corner bolts and eight angled blades over a shallow box
6.38 | rail_pair | structure | 0.9 2.1 | Rail pair | two I-section rails with cross clamps, tiles end to end
6.41,6.42 | cable_drum | tools | 0.6 1.2 | Winch drum | wound cable between flanged discs on A-frame cradles, loose end with a loop
6.43 | pressure_chamber | tanks | 0.7 1.3 | Pressure chamber | round vessel lying on its side with a bolted wheel-spoked cover, neck flange, port
6.44,6.45 | valve_gate | pipes | 0.5 1.0 | Gate valve | flanged body and bonnet with a spoked handwheel
6.46,7.34 | valve_manifold | pipes | 0.6 1.2 | Valve manifold | pipe body with four ports and three handwheels
6.47 | spotlight_round | lights | 0.4 0.9 | Searchlight | round housing with deep reflector and lens in a yoke on a disc foot
6.48 | floodlight_led | lights | 0.4 0.9 | LED work light | chamfered housing with six round emitters, finned back, U bracket
6.51 | arm_gripper | actuators | 1.0 1.8 | Robot arm with gripper | base, three joints with disc hubs, boxed links, two-finger gripper
6.52 | arm_welder | actuators | 1.0 1.8 | Robot arm with welding head | same arm family, slim torch wrist
6.53 | torch_plasma | tools | 0.4 1.0 | Plasma torch head | angular grip body, copper nozzle, cable, flange behind
6.54 | rivet_tool | tools | 0.3 0.7 | Powered rivet tool | hand tool with front grip, stepped nose, status screen
6.55 | arm_camera | sensors | 0.9 1.6 | Camera on a folding arm | two slim links with disc joints carrying a boxy camera
6.56 | suction_lifter | tools | 0.8 1.4 | Suction foot | hub with four suction cups under an arm knuckle
6.57 | hand_robot | actuators | 0.6 1.2 | Mechanical hand | palm plate, four segmented fingers and a thumb, cuffed forearm
6.58 | tripod_mount | landing | 0.8 1.6 | Four-leg mount | square pillar on four braced telescoping legs with foot plates
6.61 | server_rack | electronics | 0.6 1.2 | Server rack | frame with six drawer units, handles, vent slots, status lights
6.62 | network_unit | electronics | 0.4 0.8 | Stacked network unit | two flat ruggedised units with corner guards and green lights
6.63 | laptop_rugged | electronics | 0.3 0.6 | Rugged laptop | open clamshell with bumpers and carry handle
6.64 | case_tool | containers | 0.4 0.9 | Tool case | chamfered lid, two latches, top handle, corner guards
6.65,10.68 | cabinet_two_door | containers | 0.8 1.6 | Two-door equipment cabinet | double doors with recessed pulls, hinges, vent, side brace
6.66 | instrument_case | electronics | 0.4 0.8 | Portable instrument | box with screen, buttons, top handle, bumpers
6.67 | canister_glass | containers | 0.4 1.0 | Specimen canister | clear cylinder between heavy lobed caps with a holder inside
6.68 | drum_hazard | containers | 0.6 1.2 | Hazard drum | lobed end caps, hazard bands, warning plate
6.71 | shield_radiation | panels | 0.8 1.4 | Folded shield plate | plate bent once along its height with a side handle and radiation sign
6.72 | cask_radiation | containers | 0.8 1.4 | Radiation cask | octagonal cask with corner posts, lobed lid, signs
6.73 | shock_coil_heavy | actuators | 0.5 1.0 | Coil-over shock, heavy | thick spring between collars, forked eyes at both ends
6.74 | damper_plain | actuators | 0.5 1.0 | Damper | smooth cylinder and rod with eye ends
6.75 | shock_coil_slim | actuators | 0.5 1.0 | Coil-over shock, slim | short spring at the top, long rod, eye ends
6.76 | caster_wheel | landing | 0.3 0.8 | Swivel caster | top plate, bearing, fork, wide rubber wheel
6.77 | tow_bar | hooks | 0.9 1.8 | Tow bar | V drawbar with two hinge lugs and a clevis nose, hazard marks
6.78,7.82 | hook_plate | hooks | 0.3 0.8 | Hook on a wall plate | bolted plate, clevis, swinging lifting hook with safety catch
6.81 | tank_scrubber | tanks | 0.8 1.6 | Upright filter tank | open neck, two clamp bands, side pipe bend
6.82 | tank_reactor | tanks | 0.9 1.8 | Process vessel | domed vessel on three legs with a pipe over the top and lid clamps
6.83 | generator_frame | power | 0.7 1.4 | Portable generator | box with screens and grille inside a tube roll cage
6.84,8.87,10.67 | tank_horizontal | tanks | 0.8 1.8 | Horizontal gas tank | domed cylinder on two saddles, two necks, front port with hose
6.85 | pump_motor | power | 0.8 1.6 | Pump with motor | volute with flanges, finned motor, base rails
6.86 | linear_rail | actuators | 0.8 1.6 | Linear rail with carriages | grooved beam with two clamped sliding blocks
6.87 | ladder_platform | access | 1.0 2.2 | Hooked ladder | tube ladder with bent top rails and grated treads
6.88 | outrigger_pair | landing | 0.9 1.8 | Outrigger pair | centre block, two parallel-link arms, screw jacks with foot plates
7.11 | plate_hex_long | panels | 0.8 1.2 | Long chamfered hull block | elongated octagon slab with clipped corners, seam lines, side sockets
7.12 | armour_cap_pyramid | panels | 0.8 1.2 | Faceted cap | truncated pyramid shoulder over a half octagon base, corner plate seams
7.13 | armour_pod_faceted | panels | 0.8 1.4 | Faceted pod | long faceted hexagonal pod with triangle and square recesses at its end
7.14 | armour_pod_strapped | panels | 0.8 1.4 | Strapped hull pod | octagonal section with two clamp bands and a raised plate
7.15 | panel_six_plates | panels | 0.95 1.05 | Six-plate panel | 1 x 1 m wall panel of 3 x 2 bolted plates with seam joints
7.16 | hatch_square_latched | hatches | 0.7 1.05 | Latched access hatch | square plate with rounded gasketed door, four clamps, slot handle
7.17 | panel_nine_tiles | panels | 0.95 1.05 | Nine-tile panel | 1 x 1 m panel with 3 x 3 raised pillowed tiles, bolts in the corners
7.18 | strip_riveted_raised | trims | 0.95 1.05 | Raised cover strip | 1 m strip with bevelled raised centre and rivets along both flanges
7.21 | wall_ribbed_kick | panels | 0.95 1.05 | Ribbed wall with kick plates | wall module with two vertical ribs, horizontal slats and sloped boxes at the foot
7.22 | frame_octagon_truss | structure | 0.95 1.05 | Braced square frame | open 1 x 1 m frame with corner blocks and diagonal braces
7.23 | floor_grate | floors | 0.95 1.05 | Floor grate | 1 x 1 m slotted grate in two halves with foot tabs
7.24 | floor_tread_plate | floors | 0.95 1.05 | Tread plate | 1 x 1 m floor plate of four tread-patterned squares
7.25 | ladder_rungs_flat | access | 0.9 2.1 | Ladder with flat treads | two plate stiles, four textured treads, mounting tabs
7.26 | ladder_grab | access | 0.8 1.6 | Three-rung grab ladder | bent tube stiles with wall plates, knurled rungs
7.27 | wall_window_octagon | panels | 0.95 1.05 | Wall with octagonal opening | ribbed wall module, moulded octagon opening
7.28 | gantry_portal | structure | 1.0 2.2 | Portal frame | heavy door portal of folded plate with sloped feet
7.31 | pipe_loop_bundle | pipes | 0.7 1.4 | Folded pipe bundle | two stacked pipe loops with bends, sleeves and one box valve
7.32 | hose_corrugated | pipes | 0.6 1.3 | Corrugated hose | S-bent bellows hose with clamp collars
7.33 | hose_braided_pair | pipes | 0.6 1.3 | Braided hose pair | two S-bent braided hoses with crimped ends
7.35 | bottles_gas_pair | tanks | 0.6 1.2 | Gas bottle pair | two bottles with valves, cross pipe, straps and back frame
7.36 | bellows_joint | pipes | 0.6 1.2 | Expansion joint | bellows between bolted flanges with stub ends
7.37 | pipe_union | pipes | 0.5 1.0 | Pipe with two unions | straight pipe, two hex union nuts, collared ends
7.38 | pipe_tee | pipes | 0.5 1.0 | Pipe tee with unions | tee with hex nuts and threaded side stub
7.41 | cable_tray | power | 0.95 1.05 | Cable tray | 1 m channel with eight bundled cables and two straps
7.42 | pipe_clamp_double | pipes | 0.6 1.05 | Clamped pipe pair | two parallel pipes in one split clamp
7.43 | cable_bundle | power | 0.6 1.2 | Tied cable bundle | cables fanning out both sides of a tight collar
7.44 | junction_box_large | power | 0.7 1.3 | Junction box | box with glands and pipes on all four sides, small panels, warning sign
7.45 | breaker_box | power | 0.6 1.2 | Breaker box | two big switches behind frames, three conduits above and below
7.46 | battery_rack | power | 0.7 1.3 | Battery rack | open frame with two rows of five cells and orange links
7.47 | transformer | power | 0.6 1.2 | Transformer | finned body, three bushings with cable loops, base feet
7.48 | junction_box_cross | power | 0.7 1.3 | Cross junction | chamfered box with four corner clamps, conduit pairs on four sides
7.51 | console_desk | controls | 0.6 1.3 | Control console | angled screen over a sloped keyboard deck with coloured keys
7.52 | joystick | controls | 0.25 0.6 | Joystick | contoured grip with buttons, bellows boot, base box
7.53 | seat_pilot | controls | 1.0 1.6 | Pilot seat | shell with head rest, harness, padded arms, rail base
7.54 | throttle_quadrant | controls | 0.3 0.7 | Throttle quadrant | curved slotted housing with two T-handle levers
7.55 | pedals_pair | controls | 0.3 0.8 | Foot pedals | two slotted pedals on hinge brackets with springs
7.56 | panel_instrument | controls | 0.4 0.9 | Instrument panel | bolted plate with screen, key pad, switches and dial
7.57 | terminal_folding | controls | 0.4 0.9 | Folding terminal | wall bracket, tilted screen, keyboard shelf
7.58 | avionics_box | electronics | 0.5 1.0 | Avionics box | seamed box, front with screen, sockets and switch rows
7.61 | light_recessed | lights | 0.4 0.8 | Recessed lamp | square plate with deep round reflector
7.62 | beacon_caged | lights | 0.3 0.7 | Caged beacon | ribbed lens in a wire cage on a finned base
7.63 | beacon_red | lights | 0.3 0.7 | Warning beacon | red dome with inner lamp on a bolted base
7.64 | extinguisher | access | 0.5 0.9 | Fire extinguisher | red bottle with valve, hose, two bracket straps
7.65 | emergency_box | controls | 0.4 0.8 | Emergency release box | hooded box with hazard stripes, warning sign, turn handle
7.66 | floodlight_flat | lights | 0.4 0.9 | Floodlight | wide wedge housing, finned back, U handle
7.67 | panel_switches | controls | 0.3 0.7 | Switch panel | narrow plate with rocker, vents, green and red buttons
7.68 | camera_block | sensors | 0.3 0.8 | Hull camera | faceted armoured housing with a deep lens and side handle
7.71 | beam_pedestal | structure | 0.5 1.05 | I-beam pedestal | short I-section post with flared plates and gussets
7.72 | bracket_gusset | structure | 0.4 0.9 | Gusset bracket | triangular web with rounded triangular hole and two flanges
7.73 | strut_adjustable | actuators | 0.5 1.0 | Turnbuckle strut | threaded strut between two clevis plates
7.74 | mount_vibration | structure | 0.3 0.7 | Vibration mount | rubber bellows between two bolted plates
7.75 | strip_rivet_pair | trims | 0.95 1.05 | Rivet strips | two slim 1 m strips with rivets
7.76 | bracket_shelf | structure | 0.5 1.05 | Braced bracket | right-angle bracket of box section with diagonal
7.77,8.38 | hinge_heavy | actuators | 0.4 0.9 | Heavy hinge bracket | back and base plates joined by two cheeks and a thick pin
7.78 | door_sliding_rail | hatches | 0.9 2.2 | Sliding door on rails | panelled door leaf between top and bottom rails
7.81 | ring_shackle | hooks | 0.25 0.6 | Shackle ring on a plate | bolted plate, lugs, hanging D ring
7.83 | cleat_mooring | hooks | 0.3 0.8 | Mooring cleat | two-horned cleat on a bolted foot
7.84 | step_folding_ramp | access | 0.5 1.05 | Drop-down ramp step | slotted plate held by two dampers from wall hinges
7.85 | step_folding | access | 0.4 0.9 | Folding step | ribbed step on two hinge arms
7.86 | latch_hatch_small | hatches | 0.3 0.8 | Latch cover | narrow plate with raised lidded box
7.87 | tiedown_flush | hooks | 0.25 0.6 | Flush tie-down | square plate with folding D ring in a recess
7.88 | handle_lever | hooks | 0.25 0.6 | Door lever | plate with lever handle and key covers
8.11 | wing_swept_canted | wings | 3.0 6.0 | Swept wing with upturned tips | pair of swept wings on a low body, tips bent up, panel seams
8.12 | tail_delta_fin | wings | 2.5 5.0 | Delta tail with fin | delta plane with tall centre fin
8.13 | wing_tip_pod | wings | 2.5 5.0 | Wing with fin and tip rails | flat wing, root fin, boxed tip rail
8.14 | cockpit_fighter | hull | 2.5 4.5 | Fighter cockpit | long wedge nose with faceted canopy, open rear mating face
8.15 | cockpit_open_two | hull | 2.0 3.6 | Open two-seat cab | cut-open tub with two seats and front blocks
8.16 | cockpit_shuttle | hull | 2.0 3.6 | Shuttle cab | bulky rounded-chamfer cab with big windscreen
8.17 | nose_wedge | hull | 1.8 3.6 | Wedge nose cover | broad faceted wedge with side grilles, flat rear face
8.18 | sensor_head_wide | sensors | 1.0 2.0 | Wide sensor head | centre block with two side pods full of lenses
8.21 | engine_rocket_piped | engines | 1.5 3.0 | Piped rocket engine | big bell, body wrapped in pipes, flange behind
8.22 | engine_nozzle_petal | engines | 1.5 3.0 | Petal nozzle engine | variable petal nozzle, actuator ring, collar
8.23 | pod_winged_jet | engines | 1.8 3.6 | Finned jet pod | round jet pod with three fins, vented dorsal fin
8.24 | thrusters_quad | engines | 1.0 2.2 | Four-thruster cluster | 2 x 2 bells on a frame
8.25 | thrusters_six | engines | 1.0 2.2 | Six-thruster cluster | 3 x 2 bells on a frame
8.26 | engine_turbofan | engines | 1.5 3.0 | Turbofan | bladed fan with spinner, open nacelle with gear
8.27 | intake_scoop_louvre | vents | 1.0 2.2 | Armoured intake scoop | faceted scoop with louvred mouth, flat mounting face
8.28,10.77 | radiator_vent_finned | thermal | 0.8 1.6 | Louvred cooler | rounded frame with louvres in front, finned box behind
8.31 | hatch_round | hatches | 0.8 1.5 | Round pressure hatch | domed round door with spokes, latch and hinge in a ring
8.32,10.55 | ring_docking_slim | hatches | 1.0 2.0 | Docking ring, slim | open ring with six lugs and inner gasket steps
8.33 | hatch_octagon | hatches | 0.9 1.6 | Octagonal cargo hatch | clipped square, X ribs, two grab bars
8.34 | actuator_knee | actuators | 0.8 1.6 | Knee joint with cylinder | bent link with a hydraulic cylinder across it
8.35 | link_knee | actuators | 0.7 1.4 | Bent double link | two boxed links with three big hubs
8.36 | cylinder_heavy | actuators | 0.8 1.6 | Heavy hydraulic cylinder | armoured cylinder with side rods and forked ends
8.37 | cylinder_plain | actuators | 0.8 1.6 | Tie-rod cylinder | square end blocks, tie rods, bright piston rod, eye ends
8.41 | turret_twin | weapons | 1.5 3.0 | Twin turret | round base ring, yoke, two gun pods
8.42 | turret_multibarrel | weapons | 1.5 3.0 | Multi-barrel turret | yoke with a rotary gun
8.43,10.44 | launcher_pod | weapons | 1.2 2.6 | Rocket pod launcher | boxed pods with round tubes on a swivel
8.44,10.42 | railgun | weapons | 1.8 3.6 | Rail gun | long split rail barrel with coils, angular breech
8.45 | turret_single | weapons | 1.5 3.0 | Single-gun turret | heavy gun with sleeve in a yoke on a star base
8.46,10.47 | rack_missiles | weapons | 1.2 2.6 | Missile rack | four finned missiles on a rack beam
8.47 | solar_hexagon | power | 1.0 2.0 | Hexagonal energy panel | six trapezoid cells around a hexagon in a thin frame
8.48 | sensor_winged | sensors | 0.9 1.8 | Winged sensor | camera block with two small solar wings on a swivel foot
8.51 | solar_tracker | power | 1.5 3.0 | Solar array on a tracker | two tilted panels on a post
8.52 | radiator_wings | thermal | 1.5 3.0 | Folding radiator | two louvred leaves on a centre hinge post
8.53 | collar_docking_deep | hatches | 1.0 2.2 | Docking collar, deep | deep ring with stepped inside, clamps and marks
8.54 | coupling_telescoping | pipes | 0.9 1.8 | Telescoping coupling | stepped tubes with collars, open bore
8.55 | pipe_rack_bends | pipes | 0.9 1.8 | Pipe harp | two headers with cross pipes and bent ends
8.56,10.78 | heatsink_double | thermal | 0.6 1.2 | Finned heat sink | two finned blocks front to back in a plate frame
8.58 | radiator_flat | thermal | 0.9 1.6 | Flat radiator | thin framed panel of vertical slats in two bays
8.61,10.61 | crate_cube | containers | 0.8 1.3 | Reinforced cube crate | corner castings, X-braced faces, edge beams
8.62,10.65 | bag_kit | containers | 0.5 1.0 | Kit bag | canvas bag with straps, buckles and side pockets
8.63 | bag_saddle | containers | 0.5 1.0 | Saddle pack | tall flap pack with two straps, flat back
8.64 | hook_block | hooks | 0.5 1.1 | Hook block | sheave block with rope ends and hook
8.65 | clamp_gripper | tools | 0.5 1.1 | Clamp gripper | flat upper and lower jaw on a hinged wall arm
8.66 | handle_double | hooks | 0.3 0.7 | Double grip handle | two padded bars between side plates
8.67,10.83 | handle_grab | hooks | 0.4 1.0 | Grab handle | bent bar with rubber sleeve and foot plates
8.68 | railing | access | 0.95 2.1 | Railing | rounded tube railing with mid rail on a base strip, tiles
8.71 | antenna_mast_panels | sensors | 1.5 3.0 | Antenna mast | post with panel antennas and whip
8.72,10.16 | dish_antenna | sensors | 1.2 2.6 | Dish antenna | dish with feed on a geared tilt mount
8.73 | sensor_ball | sensors | 0.5 1.0 | Gimbal sensor ball | ball with two lenses in a yoke
8.74 | camera_hooded | sensors | 0.5 1.0 | Hooded camera | long box with rain hood and big lens on a foot
8.75 | lidar_puck | sensors | 0.4 0.9 | Lidar puck | dark window band under a cap on a box foot
8.76 | rangefinder_box | sensors | 0.5 1.1 | Twin-lens rangefinder | long chamfered box with two lenses and top rail
8.77 | sensor_post_dual | sensors | 0.6 1.4 | Dual sensor post | box with two stacked lenses, whip aerial, round foot
8.78 | antenna_blades | sensors | 1.2 2.6 | Blade antenna | post with two flat blades and spike
8.81,10.51 | leg_landing_foot | landing | 1.2 2.6 | Landing leg with foot | hydraulic strut, drag link, flat foot
8.82 | leg_landing_skid | landing | 1.2 2.8 | Landing leg with skid | strut on a long upturned skid
8.83 | leg_landing_armoured | landing | 1.2 2.6 | Armoured landing leg | boxed leg link on a clawed foot
8.84 | module_power_box | power | 0.7 1.4 | Power module | box between two X-ribbed end plates with corner nodes
8.85 | module_control_box | power | 0.7 1.4 | Control module | plain seamed box with door, slots and fuses
8.86 | module_cells | power | 0.7 1.4 | Cell bank module | round cells in a frame with ribbed end plates
8.88 | housing_faceted | hull | 0.8 1.8 | Faceted equipment housing | chamfered cab-like box with side cover
9.11 | armour_hex | panels | 0.5 1.05 | Hexagon armour plate | bevelled hexagon with bronze edge inlays and bolts
9.12 | panel_honeycomb | panels | 0.95 1.05 | Honeycomb armour panel | field of raised hexagon tiles, stepped outline
9.13 | armour_trapezoid | panels | 0.5 1.05 | Trapezoid armour plate | bevelled trapezoid with inlays
9.14 | armour_bipyramid | panels | 0.6 1.05 | Faceted armour boss | long diamond boss of folded plates with seams
9.15 | armour_lapped_column | panels | 0.95 1.05 | Lapped plate column | stepped overlapping plates with side ears, tiles upward
9.16 | armour_octagon_framed | panels | 0.8 1.05 | Framed octagon plate | octagon plate in four corner blocks with inlays
9.17 | armour_triangle | panels | 0.5 1.05 | Triangle armour plate | clipped triangle with bevels and inlays
9.18 | panel_chevron | panels | 0.95 1.05 | Chevron armour panel | stacked V plates between side blocks, tiles upward
9.21 | panel_curved_diamond | panels | 0.95 1.05 | Curved panel, diamond ribs | gently curved sheet with a raised diagonal lattice
9.22 | panel_quilted | panels | 0.95 1.05 | Quilted insulation | 4 x 3 soft pillows with piped edge
9.23 | panel_curved_blocks | panels | 0.95 1.05 | Curved ribbed tiles | gently curved field of 4 x 4 blocks with fine grooves
9.24 | armour_spine | panels | 0.95 1.05 | Spine armour | overlapping centre plates over curved side plates
9.25 | shell_half_banded | panels | 0.95 1.05 | Half-pipe shell, banded | half cylinder skin with two wide bands and rivets
9.26 | shell_half_plated | panels | 0.95 1.05 | Half-pipe shell, plated | half cylinder skin with plate seams and bolts
9.27 | shell_segmented | panels | 0.95 1.05 | Segmented sleeve | half sleeve with four interlocking raised bands
9.28 | panel_curved_mesh | panels | 0.95 1.05 | Curved perforated panel | six dimpled bays in a frame, gently curved
9.31 | panel_access_recessed | hatches | 0.7 1.05 | Recessed access panel | frame with stepped recess and four latches
9.32 | panel_access_clamped | hatches | 0.7 1.05 | Clamped access panel | clipped plate with four clamps and side grips
9.33 | panel_access_flush | hatches | 0.7 1.05 | Flush access door | door flush in its frame by a seam line, hinge and latch
9.34 | panel_access_quarter_turn | hatches | 0.7 1.05 | Quarter-turn access panel | flush door with four fastener tabs
9.35 | panel_access_handles | hatches | 0.7 1.05 | Lift-out access cover | raised cover with two side handles
9.36 | panel_access_split | hatches | 0.7 1.05 | Three-door service panel | one tall and two small doors flush in one frame
9.37 | panel_access_slots | hatches | 0.7 1.05 | Finger-slot access panel | flush door with four finger slots
9.38 | panel_access_hinged | hatches | 0.7 1.05 | Raised hinged cover | domed-edge cover with two hinges and latch flap
9.41 | corner_block_chamfer | corners | 0.4 1.05 | Chamfered corner block | cube corner with all outer edges broad-chamfered, bolts
9.42 | corner_channel_l | corners | 0.4 1.05 | L channel corner | L of open double-lip channel, same section as trim_channel
9.43 | corner_edge_l | corners | 0.4 1.05 | L edge corner | bevelled edge trim turning 90 degrees by a 45 degree piece, light slot
9.44 | corner_edge_y | corners | 0.4 1.05 | Three-way edge corner | three edge trims meeting at a cube corner
9.45 | edge_cover_long | trims | 0.95 1.05 | Edge cover | 1 m rounded edge profile with banded ends
9.46 | corner_round_cover | corners | 0.4 1.05 | Round edge cover | broad rounded edge block with end bolts
9.47 | corner_armoured_three | corners | 0.4 1.05 | Armoured cube corner | three lapped plates with a hexagon boss at the point
9.48 | edge_interlocked | trims | 0.95 1.05 | Interlocked edge trim | bevelled edge profile with stepped seam joints
9.52 | strip_vent_slots | vents | 0.95 1.05 | Slotted vent strip | 1 m bevelled strip with a row of vertical slots
9.53 | grille_perforated | vents | 0.7 1.05 | Perforated plate | framed plate with a staggered field of round holes
9.54 | grille_mesh | vents | 0.7 1.05 | Slot grille | framed plate with six columns of short slots
9.55 | cowl_opening | vents | 0.7 1.4 | Air opening cowl | bevelled hood around a long open slot
9.56 | intake_armoured | vents | 0.8 1.6 | Armoured twin intake | faceted hood with two louvred mouths and centre notch
9.57 | strip_teeth | trims | 0.95 1.05 | Toothed strip | 1 m strip with a rack of block teeth
9.58 | vent_hooded | vents | 0.7 1.4 | Protruding vent | wedge housing with louvres on front and slope
9.61 | seam_bolted_flange | trims | 0.95 1.05 | Bolted flange joint | two flanges back to back with large bolts, 1 m
9.62 | strip_riveted_flat | trims | 0.95 1.05 | Riveted strap | 1 m flat strap with domed rivets on both edges
9.63 | panel_brick_plates | panels | 0.95 1.05 | Staggered plate panel | running-bond armour bricks with toothed edges, tiles
9.64 | strip_puzzle | trims | 0.95 1.05 | Interlocking plate strip | flat plates with stepped puzzle seams
9.65 | conduit_clamped | trims | 0.95 1.05 | Clamped conduit cover | bevelled cover with three strap clamps
9.66 | strip_segmented | trims | 0.95 1.05 | Segmented folded strip | eight folded plates side by side with bolts
9.67 | seam_gusseted | trims | 0.95 1.05 | Gusseted flange | flange joint with triangular gussets and bolts
9.68 | bumper_rounded | trims | 0.95 1.05 | Rounded bumper | bumper rail with round returning ends and grooves
9.71 | frame_window_clipped | frames | 0.7 1.05 | Window frame, clipped corners | deep bevelled frame with gasket step
9.72 | frame_window_round | frames | 0.7 1.05 | Window frame, round corners | thin rounded frame with service ports
9.73 | rail_notched | trims | 0.95 1.05 | Notched rail | channel rail with notches and slots
9.74 | rail_slotted | trims | 0.95 1.05 | Slotted rail | channel with ten slots and bolted flanges
9.75 | frame_light_slot | frames | 0.7 1.05 | Lit slot frame | long rounded frame with six light bars
9.76 | frame_window_armoured | frames | 0.7 1.05 | Armoured window frame | heavy frame with bolted corner blocks and grab bar
9.77 | frame_sleeve | frames | 0.7 1.05 | Slot sleeve | long deep clipped-corner sleeve
9.78 | frame_tube_clamped | frames | 0.7 1.05 | Tube frame with clamps | tube loop held by six clamps
9.81 | rail_accessory | trims | 0.95 1.05 | Castellated accessory rail | block-toothed rail on a channel base
9.82 | skirt_plated | trims | 0.95 1.05 | Plated skirt | sloped skirt of five recessed plates
9.83 | skirt_plain | trims | 0.95 1.05 | Folded skirt | sloped folded sheet with diagonal seams
9.84 | skirt_slotted | trims | 0.95 1.05 | Skirt with service slots | sloped skirt with framed slots
9.85 | panel_corrugated | panels | 0.95 1.05 | Corrugated shield | deep trapezoid corrugation, 1 x 1 m
9.86 | cover_leading_edge | trims | 0.95 1.05 | Leading-edge cover | curved cover with four clip tabs
9.87 | bumper_hazard | trims | 0.95 1.05 | Hazard bumper | bumper with returning ends and yellow stripes
9.88 | bumper_segmented | trims | 0.95 1.05 | Segmented bumper | bumper with inset panels and two bands
10.11 | cockpit_interceptor | hull | 2.5 4.5 | Interceptor cockpit | steep faceted nose, split canopy, open rear mating face
10.12 | nose_section_drone | hull | 2.5 4.5 | Drone nose section | long blunt nose with small windows and roof hatch
10.13 | cab_truck | hull | 2.0 3.6 | Utility cab | blocky cab with wrap-round windows, side door, front lamps
10.14 | cockpit_bubble | hull | 2.5 4.5 | Glazed cockpit | large flat glass panes in thin frames
10.15 | sensor_turret_multi | sensors | 0.8 1.8 | Optics turret | three sensor blocks on a swivel base
10.17 | radome | sensors | 1.2 2.6 | Radome | seamed ball on a footed ring
10.18 | control_unit_rugged | electronics | 0.6 1.3 | Control unit | long box with dark instrument face and side vents
10.21 | wing_straight_body | wings | 3.0 6.0 | Wing pair on a centre body | tapered wings with dark tips and flaps
10.22 | tail_l | wings | 2.5 5.0 | L tail | upright fin and one tailplane from one root
10.23 | tail_folding | wings | 2.5 5.0 | Folding tail | fin and plane joined by an exposed hinge mechanism
10.24 | wing_canard | wings | 2.5 5.0 | Nose with canards | small fuselage piece with two canard wings
10.25 | pylon | structure | 1.0 2.4 | Wing pylon | raked blade pylon with twin rail head and long foot
10.26 | wing_engine_pod | wings | 3.0 6.0 | Wing with engine pod | thick stub wing with a boxed intake pod and nozzle
10.27 | nose_cone_faired | hull | 1.8 3.8 | Nose fairing | smooth half-open nose shell with dark tip
10.28 | tail_cross | wings | 2.5 5.0 | Tail with fin and planes | swept fin and two tailplanes on a boom
10.31 | engine_jet_open | engines | 1.5 3.0 | Open jet engine | fan, exposed casing gear, pipes, petal exhaust
10.32 | engine_twin | engines | 1.5 3.0 | Twin engine block | two petal nozzles side by side in a saddle
10.33 | fan_tiltrotor_pair | engines | 1.8 3.6 | Twin lift fans | two vertical ducted fans on a centre bridge
10.34 | engine_nacelle | engines | 1.5 3.0 | Engine nacelle | smooth nacelle with fan, side fairings, petal exhaust
10.35 | thruster_ball | engines | 0.8 1.8 | Attitude thruster ball | ball with eight small bells
10.36 | engine_plasma | engines | 1.5 3.0 | Plasma engine | blue ringed core with glowing throat and wrapped pipes
10.37 | intake_nacelle_front | engines | 1.5 3.0 | Intake fairing | soft-square intake lip with spike and half shell body
10.38 | engine_turbine_short | engines | 1.2 2.6 | Short turbine | wide fan in a white band with ribbed exhaust
10.41 | turret_dual_dome | weapons | 1.5 3.0 | Domed twin turret | sensor-faced dome with a gun each side
10.45 | turret_arm_gun | weapons | 1.5 3.0 | Arm-mounted gun | twin-barrel gun on a cranked arm base
10.46 | cannon_beam | weapons | 1.5 3.0 | Beam cannon | long white-shelled energy cannon with top sight, underside mount
10.48 | projector_octagon | sensors | 0.8 1.8 | Field emitter | octagonal dish on a hub in front of a second octagon plate
10.52 | leg_landing_folding | landing | 1.2 2.6 | Folding landing leg | two-link scissor leg on a flat foot
10.53 | strut_ball_ends | actuators | 0.8 1.6 | Strut with twin hubs | fat damper with cross hubs at both ends
10.54 | link_parallel | actuators | 0.8 1.6 | Parallel link | two side plates, cross tube and three hubs
10.56 | door_airlock | hatches | 1.2 2.3 | Airlock door | clipped oblong pressure door, X ribs, centre lock, thick rim
10.57 | joint_rotary | actuators | 0.6 1.3 | Rotary joint | motor drum with three hinge ears behind
10.58 | link_triangle | actuators | 0.8 1.6 | Triangular suspension arm | A-arm with three hubs and damper side
10.62 | tank_strapped | tanks | 0.9 2.0 | Strapped fuel tank | domed tank in straps and cradle with a round port
10.63 | canister_smooth | tanks | 0.8 1.8 | Drop canister | smooth capsule with bands and end ring
10.64 | case_transit | containers | 0.6 1.2 | Transit case | deep case with ribbed lid, straps, side handles
10.66 | battery_bank | power | 0.6 1.3 | Battery bank | 4 x 2 x 2 separate cells clamped as one block
10.71 | radiator_slim | thermal | 0.8 1.4 | Slim radiator | framed fin panel with corner blocks
10.72 | fins_open | thermal | 0.6 1.3 | Open cooling fins | six bare plates on a back bar
10.73 | solar_array_flat | power | 1.5 3.0 | Solar panel, six cells | 3 x 2 cell panel with gaps, low frame
10.74 | generator_module | power | 0.8 1.6 | Reactor module | open-framed core with fan plate and orange pipes
10.75 | pipe_flanged_saddles | pipes | 0.9 1.8 | Pipe on saddles | wide pipe with big collars on two saddles
10.76 | cooler_housing | thermal | 0.8 1.6 | Cooling unit | chamfered housing with a full louvred face
10.81 | antenna_whips | sensors | 1.0 2.4 | Whip antennas | two whips with coil bases on one plate
10.82 | antenna_relay | sensors | 0.8 1.8 | Relay post | flared post with box, cable and whip
10.84 | handle_ladder_double | hooks | 0.5 1.1 | Double grab bar | two sleeved bars bent out from two wall plates
10.85 | truss_box | structure | 1.9 2.1 | Box truss | 2 m square truss with X bracing, tiles
10.86 | bracket_braced | structure | 0.6 1.3 | Braced stand | upright plate frame with two diagonal braces and base
10.87 | frame_node_square | structure | 0.5 1.05 | Square frame with nodes | small frame with four bolted cube corners
10.88 | clamp_c_jointed | actuators | 0.6 1.3 | Jointed grapple | C-shaped jaw of four hinged links
"""
def main():
    types, used, ids = [], set(), set()
    for ln in T.strip().splitlines():
        cells, i, cat, dim, name, brief = [x.strip() for x in ln.split("|")]
        cells = cells.split(","); assert i not in ids, i; ids.add(i)
        for c in cells: assert c not in used, c; used.add(c)
        types.append({"id": i, "category": "parts/" + cat, "culture": "scifi_kitbash", "name": name,
                      "brief": f"Sci-fi kitbash part for vehicles and spaceships. {name}: {brief}.",
                      "max_dim_m": [float(x) for x in dim.split()], "cells": cells})
    (ROOT / "scifi_kitbash").mkdir(exist_ok=True)
    json.dump(types, open(ROOT / "scifi_kitbash/types.json", "w"), indent=1)
    every = {f"{s}.{r}{c}" for s in range(6, 11) for r in range(1, 9) for c in range(1, 9)}
    print(len(types), "types; unused cells:", sorted(every - used), "unknown:", sorted(used - every))
    from collections import Counter; print(Counter(t["category"][6:] for t in types))
    refs = ROOT / "_scratch/kitbash_refs"
    if (refs / "6.jpg").exists():
        from PIL import Image
        (refs / "cells").mkdir(exist_ok=True)
        for s in range(6, 11):
            im = Image.open(refs / f"{s}.jpg").convert("RGB"); w = im.width / 8
            for r in range(8):
                for c in range(8):
                    im.crop([int(x * w) for x in (c, r, c + 1, r + 1)]).resize((400, 400)).save(refs / f"cells/{s}.{r+1}{c+1}.jpg")
main()
