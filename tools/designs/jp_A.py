"""Japanese set, batch A (shrine yard).  python tools/designs/jp_A.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *
from sdfkit import _arc

ROOT = pathlib.Path(__file__).resolve().parents[2]
VERM, DKW, AGW, PALE, PLAS = "#b8432f", "#5b3b28", "#8a6242", "#b58a5c", "#e6dfcd"
TILE, TILE2, ST, ST2, DKST = "#6d7787", "#59626f", "#9a9c94", "#7d8079", "#5f635f"
STRAW, BAM, BRZ, BRZ2, GOLD, IRON, MOSS, WATER, ASH = "#d9bf7a", "#a8a35a", "#6f7f5f", "#5d6b50", "#c39a3c", "#3b3f45", "#6f8a45", "#4f8590", "#b9b6ae"
PLAS_D, WET = "#b8b4a8", "#454b4a"


class Arc:
    """The underside of a slope(W, D, H, sag, t) facing +z, so timber can follow the same circle."""
    def __init__(self, D, H, t):
        self.D, self.H, self.t, self.sag = D, H, t, .06*math.hypot(D, H)
        self.zc, self.yc, self.R = _arc(D, H, self.sag)
    def under(self, z, drop=0): return self.yc - math.sqrt((self.R+self.t+drop)**2 - (z-self.zc)**2)
    def band(self, n, x, w, up, down, z1, c):
        """Curved timber under the shell: from `up` inside the shell to `down` below it, z 0..z1."""
        r = self.R+self.t
        return [cyl(f"{n}_o", [x, self.yc, self.zc], r+down, w, c, axis="x"), cyl(f"{n}_i", [x, self.yc, self.zc], r-up, w+1, c, axis="x", mode="sub"),
                box(f"{n}_clip", [x, self.H/2, z1/2], [w+.1, self.H+2*down+.6, z1], c, mode="intersect")]
    def timber(self, W, nraft, c, c2, sz=.07):
        return [grp("Rafters", [grp("row", self.band("rafter", 0, sz, .01, sz, self.D-.04, c), repeat=lin(nraft, 1, 1, (W-.3)/(nraft-1), 0, 0))]),
                grp("Barge", self.band("barge", W/2-.01, sz*.9, .03, sz*2, self.D+.02, c2), mirror="x")]


def seam(n, at, size, c, b=.022, **k): return box(n, at, size, c, mode="seam", blend=b, **k)
def spl(n, pts, c, **k): return {"name": n, "points": [list(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}


def temizuya():
    PX, PZ, L_, lean = 1.18, .82, 2.75, 2.6
    base = .34
    at_h = lambda y: (PX-(y-base)*math.tan(math.radians(lean)), PZ-(y-base)*math.tan(math.radians(lean)))
    top = base+L_-.02
    tx, tz = at_h(top); nx_, nz_ = at_h(2.60)
    mx, mz = at_h(top-.10)
    plate = top+.12
    W, a = 3.3, Arc(1.30, .80, .07)
    eave = plate - a.under(tz, .07)

    stone = [grp("Paving", [box("slab", [0, .08, 0], [3.2, .16, 2.5], ST2, round=.02),
                            seam("slab_bl", [-1.18, .15, -.85], [1.26, .6, .98], DKST),
                            seam("slab_br", [1.10, .15, -.72], [1.44, .6, 1.30], DKST),
                            seam("slab_fl", [-1.40, .15, .86], [.80, .6, .92], DKST),
                            seam("slab_mid", [-.19, .15, .62], [.96, .6, 1.64], DKST),
                            
                            box("drain", [0, .16, .66], [1.80, .12, .24], DKST, mode="sub", round=.1)]),
             grp("Pebbles", [ball("big", [0, .115, .63], [.13, .085, .11], ST, repeat=lin(12, 1, 1, .148, 0, 0)),
                             ball("small", [.06, .11, .72], [.11, .075, .09], PLAS_D, repeat=lin(12, 1, 1, .140, 0, 0))]),
             grp("Footings", [box("footing", [PX, .25, PZ], [.34, .20, .34], ST, round=.06, cone=.14)], mirror="xz"),
             grp("Trough", [box("natural", [0, .40, 0], [1.68, .50, .90], ST2, round=.16),
                            box("face_front", [0, .10, .56], [2.2, 1.0, .40], ST2, mode="sub", rotate=[24, 0, 0]),
                            box("face_back", [0, .10, -.58], [2.2, 1.0, .40], ST2, mode="sub", rotate=[-18, 0, 0]),
                            box("face_right", [.95, .08, 0], [.50, 1.0, 1.6], ST2, mode="sub", rotate=[0, 0, -28]),
                            box("face_left", [-.94, .06, 0], [.46, 1.0, 1.6], ST2, mode="sub", rotate=[0, 8, 20]),
                            
                            box("rim", [0, .655, 0], [1.72, .17, .94], ST, round=.04),
                            box("bowl", [0, .76, 0], [1.46, .42, .68], DKST, mode="sub", round=.06),
                            box("notch", [.40, .74, .42], [.18, .09, .24], DKST, mode="sub", round=.1),
                            box("wet_streak", [.40, .50, .42], [.17, .38, .30], WET, mode="paint", round=.5),
                            box("wet_band", [0, .57, 0], [2, .045, 1.2], WET, mode="paint")])]
    post = grp("Post", [grp("p", [box("post", [0, L_/2-.04, 0], [.17, L_-.08, .17], VERM, round=.04),
                                  box("shoe", [0, .06, 0], [.21, .12, .21], IRON, round=.04)], at=[PX, base, PZ], rotate=[-lean, 0, lean])], mirror="xz")
    wood = [post,
            grp("Masu", [box("block", [mx, top-.07, mz], [.30, .10, .30], DKW, round=.05),
                         box("seat", [mx, top-.15, mz], [.23, .08, .23], AGW, round=.05)], mirror="xz"),
            box("tie_long", [0, 2.60, nz_], [2*nx_+.40, .13, .09], VERM, round=.04, mirror="z"),
            box("tie_side", [nx_, 2.60, 0], [.09, .13, 2*nz_+.40], VERM, round=.04, mirror="x"),
            box("wedge_long", [nx_+.135, 2.60, nz_], [.045, .26, .055], PALE, cone=.45, mirror="xz"),
            box("wedge_side", [nx_, 2.60, nz_+.135], [.055, .26, .045], PALE, cone=.45, mirror="xz"),
            box("plate_long", [0, top+.05, tz], [W-.20, .14, .15], DKW, round=.04, mirror="z"),
            box("plate_side", [tx, top+.045, 0], [.14, .13, 2*tz+.34], DKW, round=.04, mirror="x"),
            grp("Strut", [box("strut", [0, (top+2.60)/2+.02, nz_-.015], [.10, top-2.60, .08], DKW)], mirror="z"),
            grp("Under_roof", a.timber(W, 11, PALE, DKW), at=[0, eave, 0], mirror="z"),
            grp("Gables", [box("infill", [tx, (top+eave+a.H)/2+.05, 0], [.07, eave+a.H-top-.1, 2*tz], PLAS),
                           cyl("under_cut", [tx, eave+a.yc, a.zc], a.R+a.t-.01, 1, PLAS, axis="x", mode="sub", mirror="z"),
                           box("king_post", [tx+.035, (top+eave+a.H)/2, 0], [.06, eave+a.H-top-.14, .11], DKW)], mirror="x"),
            grp("Gegyo", [grp("carved", [cyl("heart", [0, 0, 0], .15, .06, DKW, axis="x"),
                                         cyl("lobe", [0, .03, .15], .085, .06, DKW, axis="x", mirror="z"),
                                         box("tip", [0, -.11, 0], [.06, .15, .15], DKW, rotate=[45, 0, 0]),
                                         box("neck", [0, .15, 0], [.06, .16, .13], DKW),
                                         cyl("scallop", [0, -.11, .165], .075, .3, DKW, axis="x", mode="sub", mirror="z"),
                                         cyl("eye", [0, .035, .14], .03, .3, DKW, axis="x", mode="sub", mirror="z")], at=[W/2+.02, eave+a.H-.30, 0]),
                          cyl("boss", [W/2+.06, eave+a.H-.29, 0], .05, .04, GOLD, axis="x", round=.3)], mirror="x")]
    tile = [gable_roof("Roof", W, a.D, a.H, TILE, TILE2, at=(0, eave, 0))]
    y_rail, y_h = .775, .835
    ladle = lambda nm, x, ang, dz: grp(nm, [grp("turned", [cyl("cup", [0, .015, .32], .088, .13, PALE, round=.1),
                                                          cyl("hollow", [0, .07, .32], .064, .11, DKW, mode="sub"),
                                                          cyl("handle", [0, 0, -.07], .025, .68, BAM, axis="z", round=.2),
                                                          ], at=[0, 0, dz], rotate=[0, ang, 0])],
                                       at=[x, y_h, 0], repeat=lin(2, 1, 1, .48, 0, 0))
    wood += [grp("Ladles", [ladle("pair_a", -.02, 7, .0), ladle("pair_b", .22, -5, -.06)])]
    bx, bz = -.56, -.60
    accent = [box("Water", [0, .655, 0], [1.50, .05, .72], WATER),
              grp("Rack", [grp("rail", [cyl("pole", [0, y_rail, .12], .042, 1.80, BAM, axis="x", round=.1),
                                        box("notches", [.10, y_rail+.052, .12], [.06, .05, .12], AGW, mode="sub", round=.4, repeat=lin(4, 1, 1, .24, 0, 0))]),
                           grp("rail_b", [cyl("pole", [0, y_rail, -.12], .042, 1.80, BAM, axis="x", round=.1),
                                          box("notches", [.10, y_rail+.052, -.12], [.06, .05, .12], AGW, mode="sub", round=.4, repeat=lin(4, 1, 1, .24, 0, 0))]),
                           ]),
              grp("Spout", [cyl("stand", [bx, .68, bz], .07, 1.06, BAM, round=.08),
                            cyl("node", [bx, .55, bz], .082, .035, AGW, repeat=lin(1, 2, 1, 0, .42, 0)),
                            {"name": "pipe", "brush": "cylinder", "from": [bx, 1.16, bz-.08], "to": [bx, .98, -.16], "radius": .048, "color": BAM, "blend": 0, "round": 0},
                            cyl("binding", [bx, 1.11, bz], .09, .09, DKW, round=.2)])]
    about = ("Mass: paved slab, a trough from one natural block, four posts leaning in (one post mirrored xz), tiled gable roof on bracket blocks. "
             "Cut: paving seams, pebble drain, rough tilted faces on the trough, bowl, overflow notch, rack notches, ladle cups, carved gegyo. "
             "Repeats: rafters, ladles (two angles), pebbles. Carries: footings > posts > blocks > wall plates > rafters > roof; tie rails wedged through the posts.")
    return about, [L("Stone", stone, .9), L("Wood", wood, .75), L("Tile", tile, .6), L("Accent", accent, .4)]


def hokora_shrine():
    z0, W = -.11, 1.52
    ST_TOP, FL = .50, 1.00
    BX, ZF, ZB = .42, .20, -.42          # body half width, front and back faces
    PLATE = 2.06
    f = Arc(.90, .54, .055)
    ef = PLATE - f.under(ZF-z0, .05)
    ridge = ef+f.H
    lo, hi = .2, .7                       # back slope rise that meets the back wall plate at the same height
    for _ in range(40):
        mid = (lo+hi)/2; b = Arc(.62, mid, .055)
        lo, hi = (mid, hi) if ridge-mid+b.under(z0-ZB, .05) < PLATE else (lo, mid)
    b = Arc(.62, lo, .055); eb = ridge-b.H
    PZ, PX = z0+.70, .56
    beam_top = ef+f.under(PZ-z0, .05)
    print("beam_top", round(beam_top, 3), "door top", FL+.66)

    stone = [grp("Base", [box("tier1", [0, .12, .04], [1.76, .24, 1.70], ST2, round=.04),
                          seam("quoin1", [.88, .02, .66], [.84, .24, .60], DKST, mirror="x"),
                          seam("quoin1b", [.88, .02, -.63], [.60, .24, .76], DKST, mirror="x"),
                          ]),
             grp("Upper", [box("tier2", [0, .33, .06], [1.46, .18, 1.44], ST, round=.03),
                           seam("quoin2", [.73, .36, .78], [.92, .3, .66], DKST, mirror="x"),
                           seam("quoin2b", [.73, .36, -.66], [.62, .3, .84], DKST, mirror="x")]),
             grp("Top_mould", [box("lip", [0, .46, .06], [1.58, .08, 1.56], ST, round=.25),
                               ]),
             box("front_step", [0, .07, 1.03], [.59, .14, .28], ST, round=.08)]
    steps = grp("Steps", [box(f"step{i}", [0, ST_TOP+.05+i*.10, .485+(.31-i*.072)/2], [.48, .10, .31-i*.072], PALE if i % 2 else AGW, round=.04) for i in range(4)]
                + [box("stringer", [.265, ST_TOP+.17, .66], [.055, .09, .50], DKW, rotate=[55, 0, 0], mirror="x")])
    railing = grp("Railing", [box("posts_front", [.445, FL+.13, .47], [.06, .28, .06], VERM, round=.05, mirror="x", repeat=lin(2, 1, 1, .35, 0, 0)),
                              box("post_back", [.62, FL+.13, -.52], [.06, .28, .06], VERM, round=.05, mirror="x"),
                              box("rail_front", [.445, FL+.19, .47], [.41, .045, .04], VERM, mirror="x"),
                              box("rails_side", [.62, FL+.14, -.025], [.038, .04, 1.05], VERM, mirror="x", repeat=lin(1, 2, 1, 0, .10, 0))])
    st_h = FL-.08-ST_TOP
    wood = [box("core", [0, ST_TOP+st_h/2, z0], [.86, st_h, .64], DKW),
            box("stilts", [.56, ST_TOP+st_h/2, -.03], [.09, st_h, .09], DKW, mirror="x", repeat=lin(1, 1, 2, 0, 0, .90)),
            box("veranda", [0, FL-.04, -.035], [1.34, .08, 1.08], AGW, round=.03),
            
            steps, railing,
            grp("Body", [box("walls", [0, (FL+PLATE)/2, z0], [2*BX-.04, PLATE-FL, ZF-ZB], PALE),
                         seam("back_boards", [0, FL+.45, ZB], [2, .15, .07], DKW, b=.02, repeat=lin(1, 4, 1, 0, .30, 0)),
                         
                         box("doorway", [0, FL+.35, ZF], [.56, .62, .18], DKW, mode="sub")]),
            grp("Frame", [box("posts", [BX, (FL+PLATE)/2, (ZF+ZB)/2], [.10, PLATE-FL, .10], VERM, round=.1, mirror="x", repeat=lin(1, 1, 2, 0, 0, ZF-ZB)),
                          box("jamb", [.31, FL+.35, ZF+.01], [.07, .66, .07], VERM, round=.1, mirror="x"),
                          box("sill", [0, FL+.035, ZF+.02], [.94, .08, .10], VERM),
                          box("lintel", [0, FL+.70, ZF+.02], [.94, .09, .10], VERM),
                          box("plates", [0, PLATE-.04, (ZF+ZB)/2], [1.14, .09, .10], VERM, repeat=lin(1, 1, 2, 0, 0, ZF-ZB)),
                          box("back_rail", [0, FL+.45, ZB-.015], [2*BX, .085, .05], VERM, round=.1)]),
            grp("Doors", [box("leaf", [.137, FL+.355, ZF-.075], [.262, .58, .04], AGW),
                          box("panels", [.137, FL+.355, ZF-.05], [.16, .19, .03], DKW, mode="sub", repeat=lin(1, 2, 1, 0, .25, 0))], mirror="x"),
            box("front_post", [PX, (ST_TOP+beam_top)/2-.02, PZ], [.09, beam_top-ST_TOP-.04, .09], VERM, round=.1, mirror="x"),
            box("front_beam", [0, beam_top-.055, PZ], [1.34, .11, .10], VERM, round=.05),
            grp("Gables", [box("infill", [BX-.02, (PLATE+ridge)/2-.03, z0], [.06, ridge-PLATE+.02, ZF-ZB], PLAS),
                           cyl("cut_f", [BX-.02, ef+f.yc, z0+f.zc], f.R+f.t-.01, .6, PLAS, axis="x", mode="sub"),
                           cyl("cut_b", [BX-.02, eb+b.yc, z0-b.zc], b.R+b.t-.01, .6, PLAS, axis="x", mode="sub"),
                           ], mirror="x"),
            grp("Under_front", f.timber(W, 9, PALE, VERM, .05), at=[0, ef, z0]),
            grp("Under_back", b.timber(W, 9, PALE, VERM, .05), at=[0, eb, z0], rotate=[0, 180, 0])]
    stone += [box("post_foot", [PX, ST_TOP+.03, PZ], [.17, .08, .17], ST2, round=.1, mirror="x")]

    def side(name, a, e, turn):
        s = slope("s", W, a.D, a.H, TILE, TILE2, t=a.t, pitch=.13, roll=.03, course=.17, mirror=None, clip=[box("ghost", [0, 0, a.D/2], [W+.4, 2*a.H+.4, a.D+.3], TILE, mode="intersect")])
        s.pop("mirror")
        return grp(name, [s], at=[0, e, z0], **({"rotate": [0, 180, 0]} if turn else {}))
    cy, ky = ridge+.14, ridge+.165
    tile = [side("Front_slope", f, ef, False), side("Back_slope", b, eb, True),
            box("ridge", [0, ridge+.04, z0], [W+.02, .13, .17], TILE2, round=.1)]
    kat = lin(3, 1, 1, .31, 0, 0)
    wood += [grp("Chigi", [grp("cross", [box("front", [-.03, 0, 0], [.055, .72, .095], VERM, rotate=[45, 0, 0]),
                                         box("back", [.03, 0, 0], [.055, .72, .095], VERM, rotate=[-45, 0, 0]),
                                         box("slant_cut", [0, .74, 0], [.3, 1, 1.4], VERM, mode="sub", rotate=[0, 0, 0]),
                                         box("tip_f", [0, .30, .26], [.3, .16, .2], VERM, mode="sub", rotate=[-25, 0, 0]),
                                         box("tip_b", [0, .30, -.26], [.3, .16, .2], VERM, mode="sub", rotate=[25, 0, 0]),
                                         box("slot_f", [-.03, .12, .12], [.2, .12, .03], DKW, mode="sub", rotate=[45, 0, 0]),
                                         box("slot_b", [.03, .12, -.12], [.2, .12, .03], DKW, mode="sub", rotate=[-45, 0, 0])], at=[W/2-.10, cy, z0])], mirror="x"),
             grp("Saddles", [box("saddle", [0, -.05, 0], [.14, .09, .23], DKW, round=.1),
                             cyl("seat", [0, .03, 0], .058, .4, DKW, axis="z", mode="sub")], at=[0, ky, z0], repeat=kat),
             grp("Katsuogi", [grp("log", [lathe("taper", [0, 0, 0], [[.036, -.22], [.052, -.11], [.062, 0], [.052, .11], [.036, .22]], AGW)], rotate=[90, 0, 0])], at=[0, ky+.025, z0], repeat=kat)]
    metal = [grp("Door_fittings", [box("corner", [.137, FL+.355, ZF-.052], [.05, .05, .012], IRON, mirror="x", repeat=lin(2, 2, 1, .21, .52, 0)),
                                   grp("pull", [cyl("o", [.05, FL+.34, ZF-.045], .038, .018, GOLD, axis="z"), cyl("i", [.05, FL+.34, ZF-.045], .025, .1, GOLD, axis="z", mode="sub"),
                                                cyl("boss", [.05, FL+.38, ZF-.05], .016, .03, GOLD, axis="z")], mirror="x")]),
             grp("Log_caps", [cyl("cap", [0, 0, .215], .042, .025, GOLD, axis="z", round=.2, mirror="z")], at=[0, ky+.025, z0], repeat=kat),
             grp("Post_caps", [ball("giboshi", [.445, FL+.29, .47], .08, GOLD, mirror="x", repeat=lin(2, 1, 1, .35, 0, 0)),
                               ball("giboshi_b", [.62, FL+.29, -.52], .08, GOLD, mirror="x")])]
    a = 8.0; run = PX/math.cos(math.radians(a)); n = 14
    y_of = lambda x: beam_top-.165+x*math.tan(math.radians(a))
    strands = grp("strands", [ball("lobe", [0, 0, 0], [.055, .09, .075], STRAW, rotate=[0, 0, 40])], at=[run/2, 0, 0], repeat=lin(n, 1, 1, run/n, 0, 0))
    straw = [grp("Shimenawa", [grp("half", [strands], at=[0, y_of(0), PZ], rotate=[0, 0, a])], mirror="x"),
             grp("Tassels", [lathe("straw", [0, 0, 0], [[.032, -.045], [.022, .02], [.012, .05], [.013, .065]], STRAW)], at=[0, y_of(.19)-.085, PZ], repeat=lin(3, 1, 1, .19, 0, 0))]
    about = ("Mass: stepped cut-stone base with a moulded top, plank body, veranda on stilts, nagare roof (two slopes of one ridge, the front longer). "
             "Cut: corner-wrapping seams, back board seams, deep doorway, door panels, slanted and slotted chigi, ridge saddles. Repeats and mirror: rafters, katsuogi, door leaf, chigi pair, railing. "
             "Carries: stone > stilts > veranda > corner posts > wall plates > rafters; the long front eave rests on a beam on two posts, the rope hangs under it.")
    return about, [L("Stone", stone, .9), L("Wood", wood, .75), L("Tile", tile, .6), L("Metal", metal, .35, 1), L("Straw", straw, .95)]


def incense_burner_koro():
    OLD, WORN, LEG = "#4f5a48", "#78846a", "#56624f"
    stone = [grp("Plinth", [box("step1", [0, .07, 0], [1.64, .14, 1.64], ST2, round=.04),
                            box("step2", [0, .19, 0], [1.50, .12, 1.50], ST, round=.10),
                            box("die", [0, .31, 0], [1.30, .14, 1.30], ST2, round=.02),
                            grp("panels", [box("panel", [0, .31, 0], [1.0, .08, .07], DKST)], repeat=rad(4, .65), mode="sub"),
                            box("cap", [0, .425, 0], [1.48, .09, 1.48], ST, round=.22)])]
    P = .47
    Y = 1.30
    bowl = grp("Bowl", [lathe("body", [0, Y, 0], [[0, -.37], [.30, -.34], [.50, -.23], [.61, -.05], [.62, .06], [.57, .18], [.49, .28], [.48, .33], [.55, .41]], OLD),
                        lathe("hollow", [0, Y, 0], [[0, -.12], [.28, -.07], [.41, .08], [.42, .28], [.43, .55]], "#3a4236", mode="sub")])
    arcs = lambda nm, turn: grp(nm, [grp("wave", [cyl("o1", [0, 0, 0], .135, .05, OLD, axis="z"), cyl("i1", [0, 0, 0], .108, .2, OLD, axis="z", mode="sub"),
                                                   cyl("o2", [0, 0, 0], .078, .05, OLD, axis="z"), cyl("i2", [0, 0, 0], .050, .2, OLD, axis="z", mode="sub"),
                                                   cyl("dot", [0, 0, 0], .022, .05, OLD, axis="z"),
                                                   box("upper", [0, .12, 0], [.4, .25, .2], OLD, mode="intersect")], at=[0, Y-.095, 0], repeat=rad(14, .643))], rotate=[0, turn, 0], mode="sub")
    metal = [bowl,
             grp("Belt", [ring("band", Y-.115, Y+.125, .643, .50, WORN, round=.08), arcs("waves", 0)]),
             ring("Gold_low", Y-.14, Y-.115, .65, .50, GOLD), ring("Gold_high", Y+.125, Y+.15, .642, .50, GOLD),
             ring("Lip", Y+.37, Y+.46, .62, .43, WORN, round=.3),
             ring("Neck_bead", Y+.265, Y+.305, .525, .44, WORN, round=.3),
             cyl("Underside_boss", [0, Y-.37, 0], .17, .09, WORN, round=.3),
             grp("Legs", [grp("Lion_leg", [spl("limb", [(0, 1.04, -.02, .14), (0, .91, .17, .115), (0, .76, .19, .075), (0, .65, .11, .055), (0, .60, .15, .062)], LEG),
                                           ball("skull", [0, 1.04, .11], [.37, .31, .27], LEG, blend=.06),
                                           ball("muzzle", [0, .955, .23], [.29, .17, .18], LEG, blend=.035),
                                           box("mouth", [0, .925, .31], [.22, .042, .16], IRON, mode="sub", round=.3),
                                           lathe("fang", [.072, .928, .295], [[0, -.035], [.022, .025]], PLAS, mirror="x"),
                                           ball("socket", [.083, 1.055, .24], .095, IRON, mode="sub", mirror="x"),
                                           ball("eye", [.083, 1.05, .213], .072, GOLD, mirror="x"),
                                           box("brow", [.085, 1.115, .215], [.17, .05, .09], WORN, rotate=[0, 0, 20], round=.6, mirror="x"),
                                           ball("nose", [0, .995, .318], [.10, .06, .06], WORN),
                                           ball("ear", [.185, 1.115, .09], [.09, .13, .06], WORN, rotate=[0, 0, -42], mirror="x")]),
                          grp("Paw", [ball("pearl", [0, P+.085, .17], .18, WORN),
                                      ball("pad", [0, .61, .16], [.19, .12, .17], LEG),
                                      spl("claw_mid", [(0, .62, .20, .038), (0, .57, .265, .03), (0, .50, .272, .007)], WORN),
                                      spl("claw_side", [(.055, .62, .18, .036), (.10, .565, .22, .028), (.112, .50, .215, .007)], WORN, mirror="x")])],
                  repeat=rad(3, .45)),
             grp("Handles", [grp("loop", [box("outer", [0, .14, 0], [.11, .36, .40], OLD, round=.22),
                                          box("hole", [0, .15, 0], [.3, .17, .19], "#3a4236", mode="sub", round=.2),
                                          box("groove", [.055, .14, 0], [.03, .27, .30], "#3a4236", mode="seam", blend=.02)], at=[.545, Y+.40, 0], rotate=[0, 0, -12])], mirror="x")]
    ay = Y+.27
    stick = lambda i, x, z, h, dx=0, dz=0: {"name": f"stick{i}", "brush": "cylinder", "from": [x, ay, z], "to": [x+dx, ay+h, z+dz], "radius": .019, "color": "#6b5338", "blend": 0, "round": 0}
    spec = [(-.13, .05, .44, -.03, .01), (-.05, -.09, .50, 0, -.02), (.03, .08, .40, .02, .03), (.12, -.03, .47, .04, 0), (.02, -.01, .54, 0, 0)]
    accent = [cyl("Ash", [0, ay, 0], .44, .07, ASH, round=.1), lathe("Ash_heap", [0, ay+.05, 0], [[.26, -.03], [.16, .02], [0, .05]], ASH)]
    accent += [stick(i, *s) for i, s in enumerate(spec)]
    accent += [ball(f"ember{i}", [x+dx, ay+h, z+dz], .045, VERM) for i, (x, z, h, dx, dz) in enumerate(spec)]
    about = ("Mass: a turned dark bronze bowl on three lion-headed cabriole legs (one leg repeated round), each paw on a pearl, on a stepped square stone plinth. "
             "Cut: bowl hollow, lion mouth and eye sockets, sunk plinth panels, seigaiha arcs cut into a raised belt, loop holes and seam lines. "
             "Repeats: legs x3, wave scales x14. Mirror: handles, lion face. Ash bed with incense sticks inside the lip.")
    return about, [L("Stone", stone, .9), L("Metal", metal, .4, 1), L("Accent", accent, .9)]


TABLE = {f.__name__: f for f in (temizuya, hokora_shrine, incense_burner_koro)}
if __name__ == "__main__":
    for i in sys.argv[1:] or TABLE:
        d = ROOT/"japanese/architecture/shrine"/i/"candidates"
        n = 1+max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0)
        about, layers = TABLE[i]()
        json.dump({"about": about, "layers": layers}, open(d/f"c{n:02d}.json", "w", newline="\n"), indent=1)
        print(i, f"c{n:02d}")
