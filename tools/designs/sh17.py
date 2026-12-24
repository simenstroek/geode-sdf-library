"""SH17: Maori architecture from reference sheets (posts, fences, door, roofs, gable wall, open hall; storehouses, gates, pa works, bridge).
Usage: python tools/designs/sh17.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he02 import W, WD, WM, spl, spiral, scaled
from he05 import WL, coil, ridge, boss
from ma02 import S2, head
from he18 import (THA, THD, REED, REEDD, KRED, CARVED, TAG_EYE, small_face, post_v, beam_h, maihi, under, thatch, lashes, tekoteko)
from sh09 import shag, fringe, STR, pyramid_thatch
from sh07 import clump
from he12 import poly

FUN, TYPES = {}, {}
def design(p):
    def f(fn): TYPES[p.split("/")[-1]] = "maori/architecture/"+p; FUN[p.split("/")[-1]] = fn; return fn
    return f
def M(m, **k): return {"material": m, **k}
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, "setting": ["town"], **k}
def r4(v): return round(float(v), 4)
def R(v): return [r4(x) for x in v]
def sin(a): return math.sin(math.radians(a))
def cos(a): return math.cos(math.radians(a))
def walls2(x): return {"left": {"joins": "wall", "at": [-x, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [x, 0, 0], "dir": [1, 0, 0]}}
def rod(n, a, b, r, c, rd=.3, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "round": rd, "blend": 0, **k}
CORD, CORD2 = "#c6a76a", "#a98c55"
NAT, NATD, NATL = "#8a6645", "#5c4129", "#b59067"
SM = {"material": "lumber"}; RM = {"material": "rope"}; TM = {"material": "thatch"}

def torus(n, c, R_, r, u, v, col=CORD, m=12, **k):
    """A ring of cord: centre c, radius R_, in the plane of the vectors u, v (v may lean, giving a slanting wrap)."""
    p = [(c[0]+R_*(u[0]*math.cos(t)+v[0]*math.sin(t)), c[1]+R_*(u[1]*math.cos(t)+v[1]*math.sin(t)), c[2]+R_*(u[2]*math.cos(t)+v[2]*math.sin(t)), r) for t in [2*math.pi*i/m for i in range(m+1)]]
    return spl(n, p, col, **k)
def lash_x(n, c, R_, r, lean=.55, m=2, gap=.05):
    """Wraps round a bar along x: two leaning turns that cross at the front, with m upright turns beside them."""
    x, y, z = c
    out = [torus(f"{n}a", c, R_, r, (lean, 1, 0), (0, 0, 1)), torus(f"{n}b", c, R_*1.03, r, (-lean, 1, 0), (0, 0, 1), CORD2)]
    for i in range(m):
        q = (-1 if i % 2 else 1)*(R_*lean+gap*(i//2))
        out.append(torus(f"{n}c{i}", (x+q, y, z), R_, r, (0, 1, 0), (0, 0, 1)))
    return out


# ================================================================ PART 1
@design("posts/post_figure_capital")
def post_figure_capital():
    hf, he = head("Head", .56, .015, [0, 1.56, .05], pitch=.062, tongue=(.22, .32), wide=1.25)
    base = [box("foot", [0, .19, 0], [.54, .38, .54], W, round=.05), box("split", [.09, .12, .27], [.028, .30, .06], WD, mode="sub"),
            box("foot_line", [0, .33, 0], [.7, .025, .7], WD, mode="seam", blend=.018)]
    knobs = [ball("knob", [.135, .50, .05], [.30, .27, .36], W, mirror="x"), grp("knob_cuts", [torus("e", (.14, .52, .235), .06, .017, (1, 0, 0), (0, 1, 0), WD, mode="sub"),
             box("mouth", [.135, .43, .22], [.18, .035, .10], WD, mode="sub")], mirror="x")]
    back = [box("spine", [0, 1.20, -.125], [.30, 1.75, .20], W, round=.08), box("neck", [0, 1.60, -.02], [.24, .30, .22], W, round=.2)]
    body = [spl("leg", [(.13, 1.10, .0, .11), (.215, .92, .145, .098), (.175, .78, .07, .075), (.14, .66, .06, .07)], W, .015, mirror="x"),
            ball("foot_b", [.14, .645, .115], [.15, .10, .25], W, mirror="x"), ball("hip", [0, 1.12, -.01], [.38, .26, .28], W, blend=.04),
            ball("belly", [0, 1.24, .035], [.30, .32, .27], W, blend=.05), ball("chest", [0, 1.44, .0], [.42, .34, .26], W, blend=.05),
            spl("arm", [(.175, 1.53, -.01, .085), (.255, 1.38, .0, .072), (.245, 1.22, .07, .064), (.14, 1.29, .165, .052), (.05, 1.37, .18, .045)], W, .01, mirror="x")]
    hands = [spl(f"fing{i}", [(.005, 1.415-.036*i, .195, .019), (.075, 1.40-.036*i, .205, .020)], WL, mirror="x") for i in range(3)]
    hands += [spl("belt", [(0, 1.13, .16, .024), (.11, 1.14, .13, .024), (.20, 1.17, .02, .024)], WL, mirror="x"), box("apron", [0, 1.02, .10], [.15, .22, .09], WL, round=.2),
              box("apron_cut", [0, 1.02, .15], [.02, .18, .04], WD, mode="sub"), torus("navel", (0, 1.245, .17), .042, .014, (1, 0, 0), (0, 1, 0), WD, mode="sub"),
              *[torus(f"sh{i}", (s*.235, 1.47, .065), .048, .014, (1, 0, 0), (0, 1, .2), WD, mode="sub") for i, s in enumerate((-1, 1))],
              *[torus(f"th{i}", (s*.20, .955, .235), .048, .014, (1, 0, 0), (0, 1, .3), WD, mode="sub") for i, s in enumerate((-1, 1))]]
    cap = [box("cap_low", [0, 2.135, 0], [.56, .15, .50], W, round=.05), box("cap_top", [0, 2.29, 0], [.66, .17, .58], W, round=.05), box("cap_gap", [0, 2.21, 0], [.8, .024, .8], WD, mode="seam", blend=.02),
           grp("cap_notch", [box("n", [0, 2.29, .29], [.026, .12, .05], WD, mode="sub", repeat=lin(5, 1, 1, .115, 0, 0)), box("n2", [0, 2.135, .25], [.026, .10, .05], WD, mode="sub", repeat=lin(4, 1, 1, .115, 0, 0))], mode="sub")]
    wood = [grp("Base", base), grp("Knobs", knobs), grp("Back", back), grp("Body", body+hands), grp("Capital", cap), hf]
    about = ("Mass: one square timber: a foot block, two carved knob heads, a squatting ancestor figure with a big head cut from the front of the post, and a two stepped bracket block on top. Cut: eyes, mouths, spirals on shoulders and thighs, notches and joint lines. Added: face, tongue, hands on the chest, apron. Mirror x; shell eyes.")
    return about, tags("post", ["figure post", "carved post", "post with bracket", "pou", "maori post", "carved pillar"], "ground", {"Wood": CARVED, "Shell": TAG_EYE}, depicts="ancestor"), [L("Wood", wood, .6), L("Shell", [he], .25)]


@design("fences/fence_rail_lashed")
def fence_rail_lashed():
    posts, rails, ties = [], [], []
    for i, (x, h) in enumerate(((-.66, 1.36), (.66, 1.44))):
        posts.append(grp(f"post{i}", [cyl("s", [0, h/2, 0], .115, h, NAT, round=.06), cyl("top", [0, h, 0], .085, .05, NATL, round=.3),
                                      grp("splits", [box("sp", [0, h/2, 0], [.018, h+.2, .03], NATD)], repeat=rad(7, .116), mode="seam", blend=.016)], at=[x, 0, -.03]))
    for k, y in enumerate((.47, 1.05)):
        rails.append(grp(f"rail{k}", [cyl("s", [0, y, .155], .095, 2.0, NAT, axis="x", round=.05), cyl("end", [.99, y, .155], .072, .045, NATL, axis="x", round=.1, mirror="x"),
                                      grp("splits", [box("sp", [.1*k, 0, .095], [2.2, .016, .03], NATD, rotate=[0, 0, .4])], at=[0, y, .155], repeat=rad(5, .0001, "x"), mode="seam", blend=.014)]))
        for x in (-.66, .66):
            ties += lash_x(f"t{k}{'l' if x < 0 else 'r'}", (x, y, .155), .11, .023, .75)
            ties += [torus(f"p{k}{x}a", (x, y+.095, -.03), .125, .022, (1, .0, 0), (0, .25, 1), CORD2), torus(f"p{k}{x}b", (x, y-.095, -.03), .125, .022, (1, 0, 0), (0, -.25, 1))]
    about = "Mass: two round posts and two round rails lying along their front, 2 m long, rails ending flat so that copies at 2 m meet. Cut: drying splits. Added: thick cord lashings, two crossing turns and a turn either side at each joint. Uneven post heights."
    return about, tags("fence", ["rail fence", "lashed fence", "wooden fence", "post and rail", "maori fence"], "ground", {"Wood": SM, "Rope": RM}), [L("Wood", posts+rails, .8), L("Rope", ties, .9)]


@design("doors/door_plank_paua")
def door_plank_paua():
    ow, oh = 1.00, 1.86; hy = .045
    frame = [box("jamb", [ow/2+.09, 1.0, 0], [.18, 2.0, .26], W, round=.06, mirror="x"), box("lintel", [0, oh+.155, 0], [1.56, .22, .30], W, round=.06), box("sill", [0, hy/2+.01, 0], [1.40, .07, .30], W, round=.1),
             grp("lin_notch", [box("n", [0, oh+.155, .155], [.03, .16, .05], WD, mode="sub", repeat=lin(13, 1, 1, .105, 0, 0), rotate=[0, 0, 24])], mode="sub"),
             box("jline", [ow/2+.09, 1.0, .13], [.045, 1.84, .035], WD, mode="sub", mirror="x")]
    leaf = [box(f"plank{i}", [(i-1.5)*.248, .075+(oh-.05)/2, 0], [.243, oh-.05, .08], ("#96482f", "#8c432c", "#9c4e33", "#8f4630")[i], round=.08) for i in range(4)]
    leaf += [box("back", [0, .95, -.02], [.97, 1.7, .035], WD)]
    for i, y in enumerate((.40, 1.60)):
        leaf.append(box(f"ledge{i}", [-.01, y, .06], [.93, .16, .055], "#a0523a", round=.1))
    metal = []
    for i, y in enumerate((.40, 1.60)):
        metal += [box(f"strap{i}", [.32, y, .096], [.36, .065, .024], "#4d5257", round=.2), box(f"tip{i}", [.13, y, .096], [.075, .075, .024], "#4d5257", rotate=[0, 0, 45]),
                  cyl(f"knuckle{i}", [.515, y, .075], .032, .20, "#4d5257", round=.2),
                  cyl(f"nail{i}", [-.23, y, .092], .028, .04, "#565a5f", axis="z", round=.6, repeat=lin(3, 1, 1, .17, 0, 0))]
    pz = .04
    shell = [ball("shell", [0, 1.04, pz], [.25, .30, .07], "#5fb7b0"), torus("swirl", (-.015, 1.05, pz+.03), .06, .012, (.8, .3, 0), (-.3, 1, 0), "#2f6f8c", mode="paint"),
             spl("swirl2", [(x, y, pz+.028, .012) for x, y in spiral(.01, 1.03, .085, .02, 1.4, 40, 1)], "#a9dcc9"), spl("swirl3", [(x, y, pz+.033, .009) for x, y in spiral(-.02, 1.07, .045, .012, 1.0, 200, -1)], "#2f6f8c")]
    mount = [torus("bezel", (0, 1.04, .048), 1.0, .022, (.135, 0, 0), (0, .16, 0), "#565a5f", m=16)]
    shell = [s for s in shell if s.get("mode") != "paint"]
    about = "Mass: a plain carved surround of two jambs, a lintel and a sill, and a leaf of four upright planks. Cut: plank joints, a groove down each jamb, slanting notches on the lintel. Added: two ledges with iron straps, knuckles and nails, an oval paua shell in an iron bezel in the middle. The cut's edge runs behind the middle of the frame."
    tg = tags("door", ["plank door", "paua door", "wooden door", "maori door", "red door"], "opening", {"Wood": CARVED, "Wood_door": SM, "Metal_door": M("iron"), "Shell_door": M("shell")},
              parts={"door": {"layers": ["Wood_door", "Metal_door", "Shell_door"], "joint": "hinge", "pivot": [.515, .9, .06], "axis": [0, 1, 0]}}, cut={"shape": "rect", "at": [0, 0, 0], "size": [ow+.18, oh+.14]})
    return about, tg, [L("Wood", frame, .65), L("Wood_door", leaf, .65), L("Metal_door", metal+mount, .5, .7), L("Shell_door", shell, .2)]


# ---------------------------------------------------------------- roofs
def gable_frames(half, apex, A, run, x_in):
    """Two plain A frames under a roof whose ridge lies along x, at x = +-x_in."""
    e = R((0, apex-run*sin(A), run*cos(A)))
    return [grp("frames", [rod("rafter", (x_in, apex-.10, 0), (x_in, max(.06, e[1]-.05), e[2]-.05), .055, "#6e4a2c"), rod("tie", (x_in, .06, 0), (x_in, .06, e[2]-.03), .05, "#7a5434")], mirror="xz"),
            cyl("ridge_beam", [0, apex-.14, 0], .065, 2*x_in+.2, "#6e4a2c", axis="x", round=.2)]
def slopes(apex, A, kids): return grp("slopes", [grp("turned", kids, at=[0, apex, 0], rotate=[A, 0, 0])], mirror="z")
def straws(n, half, z, ln, y, seed, w=.05, down=0.0, yaw=8, sets=((.085, 0), (.125, 1), (.165, 2))):
    r = random.Random(seed); out = []
    for i, (p, c) in enumerate(sets):
        m = max(1, int((2*half-w)/p)); l = ln*r.uniform(.82, 1.18)
        out.append(box(f"{n}{i}", R([r.uniform(-.02, .02), y+r.uniform(-.018, .018), z+l/2+r.uniform(-.06, .06)]), R([w, l, w*.75]), STR[(c+seed) % 3], cone=.45,
                       rotate=R([90+down+r.uniform(-2.5, 2.5), r.uniform(-yaw, yaw), 0]), repeat=lin(m, 1, 1, p, 0, 0)))
    return out

def coat(half, run, rows, ln, w, y, seed, sets=((.075, 0), (.113, 1), (.171, 2)), yaw=7, down=-2.0, start=-.02):
    """A slope laid with rows of long straws: each row ends ragged over the next one down."""
    out = []; st = (run-ln*.8-start)/max(1, rows-1)
    for i in range(rows):
        out += straws(f"row{i}", half, start+st*i, ln, y+.008*(i % 2), seed+i*5, w=w, down=down, yaw=yaw, sets=sets)
    return out

@design("roofs/roof_thatch_loose")
def roof_thatch_loose():
    A, run, half = 42.0, 1.30, 1.15; apex = (run+.17)*sin(A)+.04
    k = [box("bed", [0, -.04, run*.45], [2*half-.06, .10, run*.90], "#9a7c46", round=.3)]
    k += coat(half, run+.08, 3, .66, .042, .03, 20, sets=((.069, 0), (.103, 1), (.157, 2)), yaw=8)
    k += straws("long", half, .72, .72, .015, 41, w=.036, down=0, yaw=13, sets=((.091, 0), (.149, 1), (.233, 2)))
    k += straws("loose", half, 1.0, .52, -.02, 33, w=.032, down=3.0, yaw=17, sets=((.127, 0), (.217, 1)))
    wood = gable_frames(half, apex, A, run, half-.14)
    poles = [cyl("ridge_pole", [0, apex+.13, 0], .055, 2*half+.12, "#c9a86a", axis="x", round=.3), box("ridge_bundle", [0, apex+.02, 0], [2*half-.04, .14, .20], "#b48f4c", round=.7)]
    ties = [torus(f"tie{i}", (x, apex+.06, 0), .12, .025, (0, 1, 0), (0, 0, 1)) for i, x in enumerate((-.85, 0, .85))]
    about = "Mass: a small gable of loose reed thatch on two plain A frames, 2.4 m long. Repeats: four rows of long straws of three uneven periods, the lowest hanging ragged past the eave. Added: a ridge pole tied down over a reed bundle. Sits on walls."
    return about, tags("roof", ["thatched roof", "reed thatch", "straw roof", "grass roof", "maori roof"], "roof", {"Wood": SM, "Thatch": TM, "Rope": RM}), [L("Wood", wood, .7), L("Thatch", [slopes(apex, A, k), *poles], .95), L("Rope", ties, .9)]

@design("roofs/roof_mat_woven")
def roof_mat_woven():
    A, run, half = 40.0, 1.20, 1.10; apex = run*sin(A)+.14
    A1, B1, C1_ = "#cdb272", "#b59859", "#a3854a"
    cw = (2*half-.12)/6; strips = []
    for i in range(6):
        x = -half+.06+cw*(i+.5); s = 1 if i % 2 else -1
        strips.append(grp(f"col{i}", [box("weft", [0, 0, 0], [cw*1.30, .055, .072], A1 if i % 2 else B1, rotate=[0, s*40, 0], round=.3)], at=[x, .02, run*.5], repeat=lin(1, 1, 12, 0, 0, run/11)))
    mat = [grp("weave", [*strips, box("clip", [0, 0, run*.5+.01], [2*half-.08, .4, run-.08], A1, mode="intersect")])]
    k = [box("bed", [0, -.015, run*.5], [2*half, .06, run], C1_, round=.1), *mat,
         cyl("eave", [0, .0, run], .055, 2*half+.04, A1, axis="x", round=.4), cyl("verge", [half, .005, run*.5], .058, run+.02, A1, axis="z", round=.4, mirror="x"),
         grp("eave_wraps", [box("w", [0, 0, 0], [.035, .15, .15], C1_, rotate=[0, 30, 0])], at=[0, .0, run], repeat=lin(18, 1, 1, .12, 0, 0), mode="seam", blend=.022),
         grp("verge_wraps", [box("w", [0, 0, 0], [.16, .15, .035], C1_, rotate=[0, 30, 0])], at=[half, 0, run*.5], repeat=lin(1, 1, 10, 0, 0, .115), mirror="x", mode="seam", blend=.022)]
    wood = gable_frames(half, apex, A, run, half-.10)
    pole = [cyl("ridge_pole", [0, apex+.07, 0], .085, 2*half+.22, "#c2a25f", axis="x", round=.2), cyl("pole_end", [half+.11, apex+.07, 0], .06, .03, "#8f7240", axis="x", mirror="x")]
    ties = []
    for i in range(8):
        x = -.94+i*.27
        ties += [torus(f"a{i}", (x, apex+.055, 0), .105, .022, (.2, 1, 0), (0, 0, 1)), torus(f"b{i}", (x+.055, apex+.055, 0), .105, .022, (-.1, 1, 0), (0, 0, 1), CORD2)]
    about = "Mass: two flat woven mats leaning on a ridge pole over two plain A frames. Repeats: slanting wefts in six columns, turn and turn about, giving a bold herringbone; wrapped rolls along the eaves and verges; paired cord turns along the ridge."
    return about, tags("roof", ["woven mat roof", "flax mat roof", "woven roof", "mat shelter", "maori roof"], "roof", {"Wood": SM, "Fibre": M("reed"), "Rope": RM}), [L("Wood", wood, .7), L("Fibre", [slopes(apex, A, k), *pole], .9), L("Rope", ties, .9)]

@design("roofs/roof_thatch_poles")
def roof_thatch_poles():
    A, run, half = 40.0, 1.40, 1.18; apex = (run+.14)*sin(A)+.06
    k = [box("bed", [0, -.04, run*.49], [2*half-.05, .13, run*.98], "#9a7c46", round=.35)]
    for i, (z, y) in enumerate(((-.02, .035), (.34, .045), (.70, .045), (.98, .025))):
        k += [box(f"mat{i}", [0, y-.035, z+.17], [2*half-.09, .07, .34], ("#a8874a", "#b3924f")[i % 2], round=.55, rotate=[-4, 0, 0])]
        k += straws(f"row{i}", half, z+.04, .43, y, 60+i*7, w=.036, down=-1.0, yaw=11, sets=((.064, 0), (.107, 2)))
    PL, PD = "#a8865a", "#8a6a44"
    front = [rod(f"down{i}", (x, .14, -.30), (x+.04, .14, run*.80), .055, PL) for i, x in enumerate((-.70, .06, .80))]
    back = [rod(f"down{i}", (x+.10, .14, -.30), (x+.06, .14, run*.80), .055, PD) for i, x in enumerate((-.70, .06, .80))]
    purl = [cyl(f"purlin{j}", [0, .185, z], .048, 2*half-.10, PD, axis="x", round=.3) for j, z in enumerate((.30, run*.66))]
    poles = [grp("front", [*front, *purl], at=[0, apex, 0], rotate=[A, 0, 0]),
             grp("back", [grp("turn", [grp("tilt", [*back, *[dict(p) for p in purl]], at=[0, apex, 0], rotate=[A, 0, 0])])], rotate=[0, 0, 0])]
    bk = [rod(f"bdown{i}", (x+.10, apex+.14*cos(A)+.30*sin(A), .30*cos(A)-.14*sin(A)), (x+.06, apex+.14*cos(A)-run*.8*sin(A), -(run*.8*cos(A)+.14*sin(A))), .055, PD) for i, x in enumerate((-.70, .06, .80))]
    zs = lambda z, y=.185: (apex+y*cos(A)-z*sin(A), z*cos(A)+y*sin(A))
    bk += [cyl(f"bpurl{j}", [0, zs(z)[0], -zs(z)[1]], .048, 2*half-.10, PD, axis="x", round=.3) for j, z in enumerate((.30, run*.66))]
    poles = [poles[0], *bk, cyl("ridge_pole", [0, apex+.11, 0], .06, 2*half+.04, PL, axis="x", round=.3)]
    ties = [torus(f"top{i}", (x+.05, apex+.12, 0), .12, .025, (.3, 1, 0), (0, 0, 1)) for i, x in enumerate((-.70, .06, .80))]
    for j, z in enumerate((.30, run*.66)):
        y, q = zs(z, .17)
        for i, x in enumerate((-.69, .08, .82)):
            ties += [torus(f"c{j}{i}{s}", (x, y, s*q), .09, .022, (.7*s2, cos(A)*0, 1), (0, cos(A), s*sin(A))) for s in (1, -1) for s2 in (1,)]
    wood = gable_frames(half, apex, A, run, half-.16)
    about = "Mass: a thick shaggy thatch gable of three overlapping tiers on two A frames. Added: a frame of poles that holds it down, purlins along each slope and long poles down it that cross above the ridge, lashed at the crossings."
    return about, tags("roof", ["thatched roof", "pole thatch", "straw roof", "crossed pole roof", "maori roof"], "roof", {"Wood": SM, "Thatch": TM, "Rope": RM}), [L("Wood", wood+poles, .75), L("Thatch", [slopes(apex, A, k)], .95), L("Rope", ties, .9)]


@design("fences/railing_carved")
def railing_carved():
    RW, RL = "#98442e", "#a95238"
    posts = [box("post", [.92, .625, 0], [.16, 1.25, .16], RW, round=.05), box("cap", [.92, 1.285, 0], [.20, .09, .20], RL, round=.15), box("cap_top", [.92, 1.35, 0], [.13, .06, .13], RL, round=.3),
             box("neck", [.92, 1.20, 0], [.24, .022, .24], WD, mode="seam", blend=.016)]
    frame = [grp("posts", posts, mirror="x"), box("top", [0, 1.11, 0], [1.72, .11, .11], RL, round=.1), box("top_cap", [0, 1.18, 0], [1.72, .05, .15], RW, round=.2), box("bottom", [0, .20, 0], [1.72, .12, .11], RW, round=.1)]
    bal = [box("bal", [x, .66, 0], [.06, .84, .065], RW, round=.15) for x in (-.77, -.29, -.17, .29, .41)]
    bal = [box(f"bal{i}", [x, .66, 0], [.062, .84, .065], RW, round=.15) for i, x in enumerate((-.76, -.29, .29, .76))]
    def panel(n, x, flip):
        s = [box("stile", [.175, .66, 0], [.05, .84, .06], RW, round=.15, mirror="x")]
        for j, y in enumerate((.385, .66, .935)):
            h = flip*(1 if j % 2 == 0 else -1); a0 = 90 if h > 0 else 90
            s.append(spl(f"koru{j}", [(px, py, 0, t) for px, py, z, t in coil(h*.018, y, .128, .018, 1.55, 180 if h > 0 else 0, h, .030, .022, 0)], RL))
            s.append(spl(f"link{j}", [(-h*.175, y-.10, 0, .024), (-h*.07, y-.135, 0, .024), (h*.02, y-.128, 0, .024)], RL))
            s.append(spl(f"tie{j}", [(h*.145, y, 0, .024), (h*.185, y+.06, 0, .024)], RL))
        return grp(n, s, at=[x, 0, 0])
    panels = [panel("p_l", -.525, 1), panel("p_m", 0, -1), panel("p_r", .525, 1)]
    about = "Mass: two square posts with stepped caps, a capped top rail and a bottom rail, 2 m long. Three pierced panels of stacked koru spirals between plain balusters. Full posts at both ends as the sheet shows; repeats at 2 m with the posts side by side."
    return about, tags("railing", ["carved railing", "balustrade", "spiral railing", "fence", "maori railing"], "ground", {"Wood": CARVED}), [L("Wood", frame+bal+panels, .6)]


@design("posts/joint_lashed")
def joint_lashed():
    y = .47
    def log(n, a, b, r, ax):
        d = [b[i]-a[i] for i in range(3)]; k = [sum(x*x for x in d)**.5]
        mid = [(a[i]+b[i])/2 for i in range(3)]
        out = [cyl("s", mid, r, k[0], NAT, round=.08, **({"axis": ax} if ax != "y" else {}))]
        ends = (b,) if ax == "z" else (a, b) if ax == "x" else (b,)
        if ax == "z": ends = (b, a)
        for i, e in enumerate(ends):
            out.append(cyl(f"end{i}", e, r*.84, .022, NATL, **({"axis": ax} if ax != "y" else {})))
            out.append(torus(f"grain{i}", [e[j]+(0 if j != "xyz".index(ax) else (.012 if e[j] > mid[j] else -.012)) for j in range(3)], r*.45, .010, (0, 0, 1) if ax == "x" else (1, 0, 0), (0, 0, 1) if ax == "y" else (0, 1, 0), NATD, mode="sub"))
        u = [0, 0, 0]; u["xyz".index(ax)] = 1
        for j, ang in enumerate((15, 80, 140, 215, 290)):
            p = [c*cos(ang), c*sin(ang)] if False else None
            off = [mid[0], mid[1], mid[2]]; o = [i for i in range(3) if i != "xyz".index(ax)]
            off[o[0]] += r*cos(ang); off[o[1]] += r*sin(ang)
            sz = [.012, .012, .012]; sz["xyz".index(ax)] = k[0]+.1
            out.append(box(f"split{j}", off, sz, NATD, mode="seam", blend=.013))
        return grp(n, out)
    wood = [log("upright", (0, 0, -.03), (0, .98, -.03), .125, "y"), log("cross", (-.50, y, .02), (.50, y, .02), .108, "x"), log("through", (0, y-.03, -.30), (0, y-.03, .43), .112, "z")]
    ties = []
    for i, yy in enumerate((.628, .668, .708)):
        ties.append(torus(f"up{i}", (0, yy, -.03), .140, .022, (1, 0, 0), (0, .06*(i-1), 1), CORD if i % 2 == 0 else CORD2))
    for i, yy in enumerate((.245, .285)):
        ties.append(torus(f"dn{i}", (0, yy, -.03), .140, .022, (1, 0, 0), (0, .05*(1-2*i), 1), CORD if i % 2 == 0 else CORD2))
    for i, x in enumerate((.165, .205)):
        ties += [torus(f"r{i}", (x, y, .02), .125, .022, (.28-.1*i, 1, 0), (0, 0, 1)), torus(f"l{i}", (-x, y, .02), .125, .022, (-.28+.1*i, 1, 0), (0, 0, 1), CORD2)]
    ties += [torus("f0", (0, y-.03, .17), .128, .022, (1, 0, 0), (0, 1, .15)), torus("f1", (0, y-.03, .21), .128, .022, (1, 0, 0), (0, 1, -.15), CORD2),
             torus("d0", (0, y, .03), .215, .022, (.71, .71, 0), (-.25, .25, .93)), torus("d1", (0, y, .03), .215, .022, (-.71, .71, 0), (.25, .25, .93), CORD2)]
    about = "Mass: three short round poles meeting: an upright, one across and one coming forward. Cut: drying splits and a ring of grain on the ends. Added: thick cord in wraps round the upright above and below, turns round each arm and two diagonal turns over the crossing."
    return about, tags("joint", ["lashed joint", "rope lashing", "tied poles", "lashed posts", "frame joint"], "ground", {"Wood": SM, "Rope": RM}), [L("Wood", wood, .8), L("Rope", ties, .9)]


@design("walls/gable_wall_reed")
def gable_wall_reed():
    A = 33.0; tn = math.tan(math.radians(A)); cs = cos(A); apex = 3.50; X = 2.05
    below = lambda drop: apex-drop
    cl = lambda n, kids, drop: grp(n, [grp("half", [*kids, under(A, below(drop), W)])], mirror="x")
    panel = cl("panel", [box("reed", [X/2-.02, 1.70, 0], [X-.04, 3.2, .12], "#c4a464"), box("lines", [X/2, 1.7, 0], [X+.2, .016, .5], "#8f7240", mode="seam", blend=.018, repeat=lin(1, 36, 1, 0, .088, 0))], .30)
    batt = cl("battens", [box("b", [x, 1.70, .085], [.085, 3.2, .06], "#8e4a30", round=.15, mirror="z") for x in (.34, .70, 1.06, 1.42)] + [box("mid", [X/2, 1.17, .08], [X-.1, .075, .05], "#8e4a30", round=.15, mirror="z")], .36)
    frame = [box("sill", [0, .14, 0], [2*X, .20, .30], KRED, round=.05), box("sill_base", [0, .025, 0], [2*X, .05, .30], W),
             box("post", [X-.13, 1.02, 0], [.26, 2.04, .30], KRED, round=.04, mirror="x"),
             box("post_line", [X-.13, 1.0, .15], [.05, 1.7, .04], WD, mode="sub", mirror="x"), grp("pl_b", [box("l", [X-.13, 1.0, -.15], [.05, 1.7, .04], WD, mirror="x")], mode="sub"),
             box("king", [0, 1.62, 0], [.17, 3.1, .26], KRED, round=.05), box("sill_groove", [0, .14, .15], [2*X-.3, .045, .03], WD, mode="sub")]
    boards = grp("boards", [maihi("Maihi", apex, .075, A, 3.10, .36, .19, [(.45, .95), (1.40, 1.95)], fingers=.60)], mirror="z")
    fw, fe = small_face("Top", .42, [0, 3.06, .17])
    top = [box("finial_post", [0, 3.50, 0], [.20, .44, .22], W, round=.1), box("finial", [0, 3.80, 0], [.16, .16, .14], W, rotate=[0, 0, 45]), box("finial_tip", [0, 3.93, 0], [.09, .18, .10], W, round=.3)]
    chev = [box(f"chev{i}", [.05, y, .15], [.14, .035, .05], WL, rotate=[0, 0, 40], mirror="x") for i, y in enumerate((2.66, 2.80, 2.94))]
    wood = [grp("Frame", frame), batt, boards, *top, grp("front", [fw, *chev], mirror="z")]
    about = ("Mass: a gable end: sill, two stout end posts and a centre post under two carved bargeboards, reed panels between uprights and a mid rail. Cut: reed courses, grooves in posts and sill, spirals and finger ends on the boards. Added: a face and finial at the apex. Both faces alike. Ends flat at the outer faces of the posts, the board ends hang past them.")
    return about, tags("wall", ["gable wall", "reed gable", "meeting house front", "end wall", "maori wall"], "ground", {"Wood": CARVED, "Reed": M("reed", finish=["painted"]), "Shell": TAG_EYE}, sockets=walls2(X)), [L("Wood", wood, .62), L("Reed", [panel], .9), L("Shell", [grp("Eyes", [fe], mirror="z")], .25)]


@design("buildings/house_cutaway_frame")
def house_cutaway_frame():
    A = 34.0; tn = math.tan(math.radians(A)); cs = cos(A); hx, hz = 2.35, 1.95; fl = .30; wy = 2.10; apex = wy+hx*tn+.10; run = (hx+.36)/cs; th = .24
    PLK, PNL, FRM = "#a5774a", "#7d5634", "#5e3a22"
    floor = [box("deck", [0, fl-.04, .05], [2*hx+.20, .09, 2*hz+.34], PLK, round=.05), box("boards", [0, fl, .05], [.016, .05, 2*hz+.6], FRM, mode="seam", blend=.016, repeat=lin(17, 1, 1, .27, 0, 0)),
             box("joist", [0, .11, .05], [.14, .22, 2*hz+.46], FRM, round=.05, repeat=lin(13, 1, 1, .385, 0, 0))]
    side = [box("panel", [hx, fl+(wy-fl)/2, 0], [.10, wy-fl, 2*hz], PNL), box("stud", [hx, fl+(wy-fl)/2, 0], [.18, wy-fl, .11], FRM, round=.05, repeat=lin(1, 1, 6, 0, 0, (2*hz-.11)/5)),
            box("plate", [hx, wy, 0], [.22, .14, 2*hz+.06], FRM, round=.05), box("sill", [hx, fl+.07, 0], [.20, .14, 2*hz], FRM), box("rail", [hx, 1.25, 0], [.15, .08, 2*hz], FRM),
            box("slats", [hx+.05, fl+.9, 0], [.04, wy-fl, .022], FRM, mode="seam", blend=.018, repeat=lin(1, 1, 18, 0, 0, .21))]
    z = -hz
    back = [grp("back_half", [box("panel", [hx/2, 2.1, z], [hx, 3.8, .10], "#8a6038"), *[box(f"stud{i}", [x, 2.1, z+.06], [.11, 3.8, .09], FRM, round=.05) for i, x in enumerate((.55, 1.15, 1.75, hx))],
                              box("rail", [hx/2, 1.25, z+.065], [hx, .08, .08], FRM), box("plate", [hx/2, wy, z+.07], [hx, .13, .09], FRM), box("sill", [hx/2, fl+.07, z+.07], [hx, .14, .09], FRM),
                              *[box(f"ostud{i}", [x, 2.1, z-.06], [.10, 3.8, .08], PLK, round=.05) for i, x in enumerate((.30, .90, 1.50, 2.10))],
                              box("orail", [hx/2, 1.25, z-.075], [hx, .11, .08], FRM), box("oplate", [hx/2, wy, z-.08], [hx, .13, .09], FRM), box("osill", [hx/2, fl+.07, z-.08], [hx, .14, .09], FRM),
                              under(A, apex-.06, FRM)], mirror="x")]
    raft = grp("Rafters", [grp("turned", [box("rafter", [run*.49, -.10, -.05], [run*.95, .14, .11], KRED, round=.1, repeat=lin(1, 1, 5, 0, 0, .92))], rotate=[0, 0, -A])], at=[0, apex, 0], mirror="x")
    wood = [grp("Floor", floor), grp("Side", side, mirror="x"), *back, raft, box("ridge_beam", [0, apex-.19, .05], [.16, .18, 2*hz+.3], W, round=.1)]
    # carved front edge
    wood += [maihi("Maihi", apex+.14, hz+.33, A, run+.04, .25, .11, [(.45, .95), (1.45, 1.95)], fingers=.42)]
    pw, pe = [], []
    for i, y in enumerate((1.50, .72, 2.30)):
        fw, fe = small_face(f"F{i}", .46, [0, y, 1.42+.17]); pw.append(fw); pe.append(fe)
    ph = apex-.2-fl
    pou = [cyl("pou", [0, fl+ph/2, 1.42], .21, ph, W, round=.04), box("pou_foot", [0, fl+.12, 1.42], [.46, .24, .42], W, round=.08),
           *[cyl(f"collar{i}", [0, y, 1.42], .215, .07, WL, round=.4) for i, y in enumerate((.66, 1.30, 2.16, 2.88))],
           *[spl(f"sp{i}", [(x, q, 1.42+.195, .028) for x, q in spiral(0, y, .11, .02, 1.6, 90, 1)], WL) for i, y in enumerate((.98, 1.86))]]
    tk, te = tekoteko(.62, apex+.08, hz+.30)
    wood += [grp("Pou", pou), *pw, tk]
    # thatch: rows of straw on a bed, both slopes
    hl = hz+.22
    k = [box("bed", [0, th*.34, run*.49], [2*hl+.04, th*.68, run*.98], "#96773f", round=.2)]
    for i in range(4):
        z = -.02+i*(run-.04)/4
        k += [box(f"mat{i}", [0, th*.70, z+run*.13], [2*hl-.03, th*.40, run*.25], ("#a8874a", "#b8975a")[i % 2], round=.5, rotate=[-5, 0, 0])]
        k += straws(f"row{i}", hl, z+.05, run*.27, th*.90, 80+i*7, w=.06, down=-1.0, yaw=8, sets=((.102, 0), (.173, 1)))
    k += straws("eave", hl, run-.26, .40, th*.45, 120, w=.055, down=7, yaw=10, sets=((.131, 2),))
    roof = [grp("Roof", [grp("slope", [grp("along", k, at=[0, 0, -.02], rotate=[0, 90, 0])], at=[0, apex, 0], rotate=[0, 0, -A])], mirror="x"),
            cyl("ridge", [0, apex+th*1.12, -.02], .13, 2*hl+.06, THA, axis="z", round=.3),
            cyl("ridge_tie", [0, apex+th*1.12, -.02], .15, .09, "#a8884c", axis="z", round=.5, repeat=lin(1, 1, 7, 0, 0, (2*hl-.3)/6))]
    about = ("Mass: a gabled hall open to the front: a plank floor on joists, two framed side walls and a framed back gable, two thatch slopes on painted rafters and a ridge beam. A carved centre post with faces and spirals stands in the open front. Added: carved bargeboards and the figure on the gable.")
    tg = tags("house", ["meeting hall", "open hall", "meeting house", "wharenui", "cutaway house", "maori house"], "ground", {"Wood": CARVED, "Thatch": TM, "Shell": TAG_EYE})
    return about, tg, [L("Wood", wood, .65), L("Thatch", roof, .95), L("Shell", [grp("Eyes", pe+[te])], .25)]


# ================================================================ PART 2
EA, EA_L, EA_D = "#86694a", "#9d805c", "#634d37"
EM, GM = {"material": "earth"}, {"material": "grass"}
PALS = ("#8a6645", "#7d5b3d", "#96714e", "#846143")
RED, REDL, REDM = "#98442e", "#b05a3c", "#6e2a1c"
def tint(x, pal):
    if isinstance(x, list): return [tint(q, pal) for q in x]
    if "color" in x: x["color"] = pal.get(x["color"], x["color"])
    for q in x.get("children", []): tint(q, pal)
    return x
def reddened(x): return tint(x, {W: RED, WL: REDL, WM: REDM})
def stake(n, x, z, y0, h, r, rn, tip=.24):
    c = PALS[rn.randrange(4)]; ln = h-tip
    return grp(n, [cyl("s", [0, ln/2, 0], r, ln, c, round=.04), lathe("pt", [0, ln+tip/2, 0], [[r*1.03, -tip/2-.01], [r*.72, -.02], [.012, tip/2]], NATL)],
               at=R([x, y0, z]), rotate=R([rn.uniform(-1.4, 1.4), rn.uniform(0, 60), rn.uniform(-1.8, 1.8)]))
def stakes(n, x0, x1, z, y0, h, r, seed, pitch=None, vary=.16):
    rn = random.Random(seed); pitch = pitch or r*2.55; m = max(1, int((x1-x0)/pitch)); st = (x1-x0)/m
    return [stake(f"{n}{i}", x0+st*(i+.5)+rn.uniform(-.012, .012), z+rn.uniform(-.015, .015), y0, h+rn.uniform(-vary, vary), r*rn.uniform(.88, 1.1), rn) for i in range(m)]
def rails(n, x0, x1, z, ys, r, knot=.22):
    """Horizontal rails with flat ends and crossed cord knots. (wood, rope)"""
    wood = [cyl(f"{n}{k}", [(x0+x1)/2, y, z], r, x1-x0, "#6f5036", axis="x", round=.03) for k, y in enumerate(ys)]
    m = max(1, int((x1-x0)/knot)); st = (x1-x0)/m; ties = []
    for k, y in enumerate(ys):
        ties.append(grp(f"{n}_tie{k}", [box("a", [0, 0, 0], [.032, r*3.4, .035], CORD, round=.45, rotate=[0, 0, 38]), box("b", [0, 0, .005], [.032, r*3.4, .035], CORD2, round=.45, rotate=[0, 0, -38])],
                        at=[(x0+x1)/2, y, z+r*.95], repeat=lin(m, 1, 1, st, 0, 0)))
    return wood, ties
def turned(n, kids, at, ry): return grp(n, [grp("turn", kids, rotate=[0, ry, 0])], at=R(at))

def prism(n, pts, x0, x1, c, soft=.04):
    """Convex (z, y) side profile drawn out along x."""
    return grp(n, [poly("p", pts[::-1], x1-x0, c, soft=soft)], at=R([(x0+x1)/2, 0, 0]), rotate=[0, -90, 0])
def clods(n, x0, x1, za, ya, zb, yb, m, seed, s=1.0):
    """Broken earth on a slope from (za, ya) to (zb, yb): broad swelling masses of the same soil with slanting gouges between them."""
    rn = random.Random(seed); out = []; sg = 1 if za > zb else -1
    for i in range(m):
        t = .25+.5*((i*3) % 5)/4; x = x0+(x1-x0)*(i+.5)/m+rn.uniform(-.1, .1)
        out.append(box(f"{n}{i}", R([x, ya+(yb-ya)*t, za+(zb-za)*t-sg*.09]), R([rn.uniform(.34, .62)*s, rn.uniform(.30, .52)*s, .22]), (EA, EA, "#8f7150", "#7b6043")[i % 4], round=.75, blend=.09,
                       rotate=R([sg*-28, rn.uniform(-14, 14), rn.uniform(-35, 35)])))
    for i in range(max(2, m-2)):
        t = rn.uniform(.3, .75); x = x0+(x1-x0)*(i+1)/(m-1 if m > 3 else m+1)
        out.append(box(f"{n}g{i}", R([x, ya+(yb-ya)*t, za+(zb-za)*t+sg*.06]), R([rn.uniform(.16, .3), rn.uniform(.35, .65)*s, .17]), "#6f563b", mode="sub", round=.9, blend=.09,
                       rotate=R([sg*-28, 0, rn.uniform(-55, 55)])))
    return out
def strata(n, y0, y1, step, wide=20):
    m = max(1, int((y1-y0)/step))
    return box(n, [0, (y0+y1)/2, 0], [wide, .022, wide], EA_D, mode="seam", blend=.035, repeat=lin(1, m, 1, 0, step, 0))
def turf(n, x0, x1, z0, z1, y, seed, tufts=10, th=.07):
    rn = random.Random(seed)
    out = [box("mat", R([(x0+x1)/2, y, (z0+z1)/2]), R([x1-x0, th, z1-z0]), "#6d7f3a", round=.5)]
    for i in range(tufts):
        x = x0+.08+(x1-x0-.16)*(i+.5)/tufts; z = z0+.08+(z1-z0-.16)*((i*3) % 5)/4
        out.append(clump(f"tuft{i}", [x+rn.uniform(-.06, .06), y, z], rn, rn.uniform(.55, .85)))
    return grp(n, out)


@design("buildings/storehouse_plain")
def storehouse_plain():
    rn = random.Random(5); fy = 1.30; hx, hz = 1.25, .95; wt = 2.55; A = 44.0; apex = wt+hz*sin(A)/cos(A)+.12; run = (hz+.55)/cos(A)
    legs = [grp(f"leg{i}", [cyl("l", [0, (fy-.2)/2, 0], .125+rn.uniform(-.008, .012), fy-.2, PALS[i % 4], round=.05),
                            box("split", [0, .5, .12], [.016, .8, .04], NATD, mode="sub")], at=R([x, 0, z]), rotate=R([0, i*23, 0]))
            for i, (x, z) in enumerate(((-1.2, .9), (0, .9), (1.2, .9), (-1.2, -.9), (0, -.9), (1.2, -.9)))]
    floor = [box("bearer", [0, fy-.19, .9], [2*hx+.55, .14, .15], "#6f5036", round=.08), box("bearer_b", [0, fy-.19, -.9], [2*hx+.55, .14, .15], "#6f5036", round=.08),
             box("joist", [0, fy-.085, 0], [.13, .11, 2*hz+.62], "#7a5a3c", round=.1, repeat=lin(6, 1, 1, .51, 0, 0)),
             box("deck", [0, fy, 0], [2*hx+.5, .08, 2*hz+.42], "#96714e", round=.08), box("deck_line", [0, fy+.04, 0], [4, .03, .016], NATD, mode="seam", blend=.016, repeat=lin(1, 1, 11, 0, 0, .21))]
    n = 7; lh = (wt-fy-.04)/n; walls = []
    for i in range(n):
        y = fy+.04+lh*(i+.5); c = PALS[(i*3) % 4]
        walls += [cyl(f"logf{i}", [0, y, hz-.07], lh*.56, 2*hx+.06, c, axis="x", round=.15), cyl(f"logb{i}", [0, y, -hz+.07], lh*.56, 2*hx+.06, c, axis="x", round=.15),
                  cyl(f"logs{i}", [hx-.07, y+.02, 0], lh*.54, 2*hz+.04, PALS[(i*3+1) % 4], axis="z", round=.15, mirror="x")]
    walls += [cyl("corner", [hx-.02, (fy+wt)/2, hz-.02], .085, wt-fy, "#7d5b3d", round=.1, mirror="xz"), box("core", [0, (fy+wt)/2, 0], [2*hx-.18, wt-fy-.02, 2*hz-.18], NATD)]
    # gable ends
    gh = apex-wt-.06
    gab = [grp("gable", [box("g", [hx-.08, wt+gh/2, 0], [.10, gh, 2*hz], "#8a6645"), grp("half", [box("h", [0, -3, 0], [8, 6, 8], W)], at=[0, apex-.05, 0], rotate=[A, 0, 0], mode="intersect"),
                         grp("half2", [box("h", [0, -3, 0], [8, 6, 8], W)], at=[0, apex-.05, 0], rotate=[-A, 0, 0], mode="intersect"),
                         box("lines", [hx, wt+gh/2, 0], [.4, gh+.2, .02], NATD, mode="seam", blend=.022, repeat=lin(1, 1, 10, 0, 0, .19)),
                         box("tie", [hx-.03, wt+.04, 0], [.12, .14, 2*hz+.1], "#6f5036", round=.1), box("king", [hx-.02, wt+gh*.45, 0], [.08, gh*.9, .10], "#6f5036", round=.1)], mirror="x")]
    door = [box("leaf", [.05, fy+.55, hz+.045], [.62, 1.02, .07], "#8a6645", round=.05), box("boards", [.05, fy+.55, hz+.085], [.018, 1.2, .03], NATD, mode="seam", blend=.018, repeat=lin(3, 1, 1, .155, 0, 0)),
            box("ledge", [.05, fy+.84, hz+.09], [.56, .09, .045], "#6f5036", round=.2), box("ledge2", [.05, fy+.28, hz+.09], [.56, .09, .045], "#6f5036", round=.2), box("pull", [.28, fy+.56, hz+.11], [.06, .18, .06], NATD, round=.4)]
    frame = [box("djamb", [.05-.37, fy+.58, hz+.02], [.11, 1.14, .12], "#6f5036", round=.08), box("djamb2", [.05+.37, fy+.58, hz+.02], [.11, 1.14, .12], "#6f5036", round=.08), box("dlintel", [.05, fy+1.15, hz+.02], [.94, .12, .14], "#6f5036", round=.08)]
    half = 1.62
    k = coat(half, run, 3, .62, .046, .06, 11, sets=((.082, 0), (.131, 1), (.197, 2)), yaw=8)
    k = [box("bed", [0, -.02, run*.5], [2*half-.05, .13, run], "#9a7c46", round=.3), *k]
    yr = apex
    ridge_ = [cyl("ridge", [0, yr+.09, 0], .09, 2*half, "#b48f4c", axis="x", round=.4)]
    xs = (-1.2, -.6, 0, .6, 1.2)
    poles = [grp("pins", [rod(f"pin{i}", (x, apex+.19*cos(A)+.22*sin(A), .22*cos(A)-.19*sin(A)), (x, apex+.19*cos(A)-.55*sin(A), -(.55*cos(A)+.19*sin(A))), .042, "#7d5b3d") for i, x in enumerate(xs)]),
             grp("pins2", [rod(f"pin{i}", (x+.07, apex+.19*cos(A)+.22*sin(A), -(.22*cos(A)-.19*sin(A))), (x+.07, apex+.19*cos(A)-.55*sin(A), .55*cos(A)+.19*sin(A)), .042, "#6f5036") for i, x in enumerate(xs)]),
             cyl("batten", [0, apex+.19*cos(A)-.36*sin(A), .36*cos(A)+.19*sin(A)], .035, 2*half-.1, "#6f5036", axis="x", round=.3, mirror="z")]
    finial = [grp("horns", [rod("h", (half-.02, apex-.35, .50), (half-.02, apex+.46, -.30), .055, "#7d5b3d"), rod("h2", (half-.09, apex-.35, -.50), (half-.09, apex+.46, .30), .055, "#6f5036")], mirror="x")]
    wood = legs+floor+walls+gab+frame+finial+poles
    about = "Mass: a small log house on six round legs under a steep thatch gable. Repeats: stacked wall logs, joists with their ends out, long straws. Added: plank door with its frame, gable planking, ridge pins and battens, crossed gable horns. Bare and empty."
    tg = tags("storehouse", ["pataka", "raised storehouse", "food store", "hut on stilts", "granary", "log hut"], "ground", {"Wood": SM, "Thatch": M("thatch"), "Wood_door": SM},
              parts={"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": [-.26, r4(fy+.55), r4(hz+.05)], "axis": [0, 1, 0]}})
    return about, tg, [L("Wood", wood, .75), L("Thatch", [slopes(apex, A, k), *ridge_], .95), L("Wood_door", door, .7)]


@design("buildings/platform_plain")
def platform_plain():
    rn = random.Random(8); y = 1.25
    legs = [grp(f"leg{i}", [cyl("l", [0, (y-.2)/2, 0], .13+rn.uniform(-.012, .014), y-.2, PALS[i % 4], round=.04), box("split", [0, .55, .13], [.018, .7, .04], NATD, mode="sub")], at=R([x, 0, z]), rotate=[0, i*31, 0])
            for i, (x, z) in enumerate((x, z) for x in (-1.5, -.5, .5, 1.5) for z in (-1.1, 1.1) if not (z < 0 and abs(x) == .5))]
    legs.append(cyl("mid", [0, (y-.2)/2, -1.1], .13, y-.2, PALS[2], round=.04))
    frame = [box("bearer", [0, y-.13, 1.1], [3.55, .19, .17], "#6f5036", round=.08, mirror="z"), box("joist", [0, y+.01, 0], [.14, .13, 2.85], "#7a5a3c", round=.1, repeat=lin(7, 1, 1, .55, 0, 0)),
             box("peg", [0, y-.13, 1.2], [.06, .06, .07], NATD, round=.3, mirror="z", repeat=lin(4, 1, 1, 1.0, 0, 0))]
    boards = [box(f"plank{i}", [rn.uniform(-.025, .025), y+.11, -1.3+.26*(i+.5)-.0], [3.6, .085, .252], ("#a5805a", "#96714e", "#ad8a64", "#9d7953")[(i*3) % 4], round=.1) for i in range(10)]
    about = "Mass: a bare deck of ten planks on joists and two bearers, on round posts. Repeats: joists with their ends out, planks of slightly uneven ends and tones, pegs. Cut: drying splits in the legs."
    return about, tags("platform", ["timber platform", "wooden deck", "raised platform", "stage", "staging"], "ground", {"Wood": SM}), [L("Wood", legs+frame+boards, .75)]


def rails_at(x0, x1, ys, z, r=.045): return rails("rail", x0, x1, z, ys, r)

@design("gates/gate_arched_palisade")
def gate_arched_palisade():
    X = 2.02; px = 1.18; ph = 2.90; pw = .30; rn = random.Random(2)
    post = [box("post", [px, ph/2, 0], [pw, ph, .28], RED, round=.04), box("cap", [px, ph+.04, 0], [pw*.92, .16, .26], RED, round=.5), box("neck", [px, ph-.17, 0], [.5, .028, .5], REDM, mode="seam", blend=.022),
            box("foot", [px, .11, 0], [pw+.05, .22, .30], RED, round=.05)]
    rel = []
    for i, yy in enumerate((.66, 1.36, 2.06)):
        h = 1 if i % 2 else -1
        rel += S2(f"s{i}", px-.04*h, yy-.19, px+.04*h, yy+.19, .098, .027, .145, hand=h, a0=180 if h < 0 else 0, line=False)
    rel += [boss(f"k{i}", px+(-1)**i*.075, y, .12, .038, .06) for i, y in enumerate((.34, 1.01, 1.71, 2.45))]
    # arch: a band of a circle between the posts
    yc, Ro = .80, 2.50; ri = Ro-.36; rm = (Ro+ri)/2
    arch = grp("arch", [cyl("o", [0, yc, 0], Ro, .22, RED, axis="z"), cyl("i", [0, yc, 0], ri, .5, REDM, axis="z", mode="sub"), box("clip", [0, 3.0, 0], [2*px-.2, 1.7, 1], RED, mode="intersect")])
    zf = .125; carv = []
    for i, a in enumerate((64, 75, 105, 116)):
        u, v = rm*cos(a), yc+rm*sin(a); h = 1 if i % 2 else -1
        carv += [spl(f"c{i}", [(x, y, zf-.012, t) for x, y, z_, t in coil(u, v, .13, .018, 1.6, a+90*h, h, .030, .022, 0)], REDL)]
    for r_ in (Ro-.035, ri+.035):
        carv.append(spl(f"edge{r_}", [(r_*cos(a), yc+r_*sin(a), zf-.015, .027) for a in (50, 60, 70, 80, 90, 100, 110, 120, 130)], REDL))
    arch_front = grp("carving", [*carv, box("clip", [0, 3.0, 0], [2*px-.2, 1.9, 1], RED, mode="intersect")], mirror="z")
    hf, he = head("Head", .60, .015, [0, 2.83, .095], pitch=.062, tongue=(.20, .30))
    keyst = [box("key", [0, 3.14, 0], [.40, .66, .24], RED, round=.25), box("crown", [0, 3.47, 0], [.34, .12, .22], REDL, round=.35)]
    rails_w, ties = rails_at(px+.1, X, (.55, 1.45), .115)
    pal = []
    for i, (x, h) in enumerate(((1.44, 2.38), (1.62, 1.92), (1.78, 2.04), (1.93, 1.80))):
        pal.append(stake(f"st{i}", x, -.005, 0, h, .082, rn, .32))
    half_w = [grp("post", post), grp("relief", rel, mirror="z")]
    wood = [grp("Gate", half_w, mirror="x"), arch, arch_front, *keyst, reddened(hf), grp("pal_r", pal+rails_w)]
    rnl = random.Random(6)
    wood += [grp("pal_l", [stake(f"sl{i}", x, -.005, 0, h, .082, rnl, .32) for i, (x, h) in enumerate(((-1.93, 1.86), (-1.77, 1.98), (-1.61, 1.90), (-1.44, 2.34)))] + rails_at(-X, -px-.1, (.55, 1.45), .115)[0])]
    rope = [grp("ties_r", ties), grp("ties_l", rails_at(-X, -px-.1, (.55, 1.45), .115)[1])]
    about = "Mass: two square carved posts joined by a curved carved lintel with a head at its crown, a short run of pointed stakes outside each post. Cut: neck grooves. Added: double spirals on posts and arch, a face with shell eyes, rails lashed to the stakes. Ends flat at the rail ends."
    tg = tags("gateway", ["arched gate", "palisade gate", "carved gate", "waharoa", "pa entrance", "maori gate"], "ground", {"Wood": CARVED, "Rope": RM, "Shell": TAG_EYE}, depicts="ancestor", sockets=walls2(X))
    return about, tg, [L("Wood", wood, .65), L("Rope", rope, .9), L("Shell", [he], .25)]


@design("gates/gate_thatched")
def gate_thatched():
    X = 1.47; A = 42.0; top = 2.55; apex = 3.42; run = 1.18; half = 1.80; rn = random.Random(4)
    wood, rope = [], []
    for i, (x, z) in enumerate((x, z) for x in (-1.36, 1.36) for z in (-.46, .46)):
        wood.append(cyl(f"post{i}", [x, (top+.08)/2, z], .13, top+.08, PALS[i % 4], round=.04, rotate=[0, i*40, 0]))
        for j, y in enumerate((.42, .66, 2.02)):
            rope += [torus(f"w{i}{j}a", (x, y, z), .14, .029, (1, 0, 0), (0, .08, 1)), torus(f"w{i}{j}b", (x, y+.066, z), .14, .029, (1, 0, 0), (0, -.08, 1), CORD2)]
    wood += [box("plate", [0, top+.06, .46], [3.25, .15, .16], "#6f5036", round=.12, mirror="z"), box("cross", [1.36, top-.14, 0], [.13, .13, 1.30], "#7a5a3c", round=.15, mirror="x"),
             box("cross_top", [1.45, top+.16, 0], [.12, .13, 1.55], "#6f5036", round=.1, mirror="x"), rod("king", (1.45, top+.16, 0), (1.45, apex-.05, 0), .065, "#7a5a3c"),
             grp("raft", [rod("r", (1.53, apex-.02, 0), (1.53, apex-run*sin(A)-.04, run*cos(A)-.02), .058, "#6f5036")], mirror="xz"), cyl("beam", [0, apex-.14, 0], .07, 2*half-.3, "#6f5036", axis="x", round=.2)]
    k = [box("bed", [0, -.02, run*.5], [2*half-.14, .12, run], "#9a7c46", round=.3), *coat(half-.05, run+.02, 3, .56, .046, .055, 31, sets=((.085, 0), (.137, 1), (.203, 2)), yaw=8)]
    zz = lambda t, u: (apex+u*cos(A)-t*sin(A), t*cos(A)+u*sin(A))
    for s_, dx, c in ((1, 0, "#7d5b3d"), (-1, .08, "#6f5036")):
        for i, x in enumerate((-1.2, -.6, 0, .6, 1.2)):
            a, b = zz(-.22, .17), zz(.55, .17)
            wood.append(rod(f"pin{s_}{i}", (x+dx, a[0], s_*a[1]), (x+dx, b[0], s_*b[1]), .042, c))
    bt = zz(.34, .165)
    wood += [cyl("batten", [0, bt[0], bt[1]], .036, 2*half-.1, "#6f5036", axis="x", round=.3, mirror="z"),
             grp("horns", [rod("h", (half-.02, apex-.32, .46), (half-.02, apex+.46, -.30), .058, "#7d5b3d"), rod("h2", (half-.11, apex-.32, -.46), (half-.11, apex+.46, .30), .058, "#6f5036")], mirror="x")]
    roof = [slopes(apex, A, k), cyl("ridge", [0, apex+.08, 0], .095, 2*half-.04, "#b48f4c", axis="x", round=.4)]
    about = "Mass: four round posts carrying a long steep thatch gable over an open way. Added: tie beams and rafters in the gable ends, cord wraps round the posts, ridge pins crossing over a batten, crossed horns. Ends at the outer faces of the posts."
    tg = tags("gateway", ["thatched gate", "roofed gate", "gatehouse", "lychgate", "maori gate"], "ground", {"Wood": SM, "Thatch": M("thatch"), "Rope": RM}, sockets=walls2(X))
    return about, tg, [L("Wood", wood, .75), L("Thatch", roof, .95), L("Rope", rope, .9)]


@design("buildings/tower_carved_figure")
def tower_carved_figure():
    fy = 3.05; b0, b1 = 1.12, .88; rn = random.Random(9)
    at = lambda y: b0+(b1-b0)*y/fy
    wood, rope = [], []
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        wood.append(rod(f"leg{i}", (sx*b0, 0, sz*b0), (sx*b1, fy, sz*b1), .095, PALS[i % 4], .1))
    face_ = []
    for j, (y0, y1) in enumerate(((.30, 1.62), (1.62, 2.82))):
        a, b = at(y0), at(y1)
        face_ += [rod(f"x{j}a", (-a, y0, a+.02), (b, y1, b+.02), .045, "#7d5b3d"), rod(f"x{j}b", (a, y0, a+.08), (-b, y1, b+.08), .045, "#6f5036"), rod(f"h{j}", (-a-.12, y0, a+.05), (a+.12, y0, a+.05), .048, "#6f5036")]
        for s_ in (-1, 1): rope += [torus(f"t{j}{s_}{ry}", ((s_*a, y0, a+.04) if ry == 0 else (a+.04, y0, s_*a) if ry == 90 else (-s_*a, y0, -a-.04) if ry == 180 else (-a-.04, y0, -s_*a)), .11, .024, (0, 1, 0), (.7, 0, .7)) for ry in (0, 90) ]
    wood += [grp(f"face{ry}", [dict(x) for x in face_], rotate=[0, ry, 0]) for ry in (0, 90, 180, 270)]
    wood += [box("bearer", [0, fy-.06, b1], [2*b1+.5, .14, .14], "#6f5036", round=.1, mirror="z"), box("deck", [0, fy+.06, 0], [2.3, .11, 2.3], "#96714e", round=.1),
             box("deck_line", [0, fy+.12, 0], [.018, .03, 2.4], NATD, mode="seam", blend=.016, repeat=lin(10, 1, 1, .22, 0, 0))]
    # parapet
    hw = 1.06
    par = [box("rail_top", [0, fy+.80, hw], [2*hw+.14, .09, .11], "#6f5036", round=.2), box("rail_low", [0, fy+.22, hw], [2*hw, .08, .08], "#6f5036", round=.2),
           cyl("pale", [0, fy+.47, hw-.01], .058, .76, "#8a6645", round=.1, repeat=lin(15, 1, 1, .14, 0, 0))]
    wood += [grp(f"side{ry}", [dict(x) for x in par], rotate=[0, ry, 0]) for ry in (90, 180, 270)]
    wood += [grp("front", [grp("half", [box("rail_top", [.70, fy+.80, hw], [.86, .09, .11], "#6f5036", round=.2), box("rail_low", [.70, fy+.22, hw], [.8, .08, .08], "#6f5036", round=.2),
                                        cyl("pale", [.70, fy+.47, hw-.01], .058, .76, "#8a6645", round=.1, repeat=lin(5, 1, 1, .15, 0, 0))], mirror="x")])]
    eave = fy+1.62
    wood += [cyl("roof_post", [hw-.04, (fy+eave)/2+.05, hw-.04], .08, eave-fy+.1, "#7d5b3d", round=.05, mirror="xz"), box("plate", [0, eave+.05, hw-.04], [2*hw+.1, .11, .12], "#6f5036", round=.1, mirror="z"),
             box("plate_s", [hw-.04, eave+.05, 0], [.12, .11, 2*hw], "#6f5036", round=.1, mirror="x")]
    rf = pyramid_thatch("roof", [0, eave+.02, 0], 1.48, 1.02, 3, 5)
    hips = [rod(f"hip{i}", (0, eave+1.13, 0), (sx*1.44, eave+.17, sz*1.44), .05, "#7d5b3d") for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    wood += [cyl("finial", [0, eave+1.27, 0], .05, .42, "#6f5036", round=.4)]
    # the carved figure post standing before the tower
    hf, he = head("FigHead", .60, .016, [0, 2.02, .03], pitch=.064, tongue=(.22, .30))
    body = [box("plinth", [0, .15, 0], [.56, .30, .50], W, round=.08), box("spine", [0, 1.35, -.10], [.34, 2.2, .24], W, round=.3), box("headback", [0, 2.30, -.04], [.44, .60, .24], W, round=.4),
            spl("leg", [(.14, 1.05, .0, .12), (.20, .82, .15, .105), (.14, .55, .08, .082), (.14, .36, .08, .075)], W, .02, mirror="x"), ball("foot", [.14, .34, .13], [.17, .11, .27], W, mirror="x"),
            ball("hip", [0, 1.10, .0], [.42, .34, .32], W, blend=.04), ball("belly", [0, 1.34, .03], [.34, .42, .30], W, blend=.06), ball("chest", [0, 1.70, .0], [.48, .46, .30], W, blend=.06),
            spl("arm", [(.19, 1.86, -.01, .10), (.29, 1.62, .0, .088), (.27, 1.38, .09, .075), (.14, 1.46, .19, .062), (.02, 1.56, .20, .052)], W, .01, mirror="x"),
            *[spl(f"fing{i}", [(.0, 1.62-.042*i, .21, .022), (.09, 1.60-.042*i, .22, .023)], WL, mirror="x") for i in range(3)],
            spl("belt", [(0, 1.14, .17, .028), (.13, 1.15, .14, .028), (.22, 1.18, .02, .028)], WL, mirror="x"), box("apron", [0, 1.0, .12], [.17, .24, .10], WL, round=.25),
            box("apron_cut", [0, 1.0, .17], [.022, .20, .04], WD, mode="sub")]
    fig = grp("Figure", scaled([reddened(grp("Body", body)), reddened(hf)], 1.18), at=[.42, 0, b0+.34])
    eyes = grp("Eyes", scaled([he], 1.18), at=[.42, 0, b0+.34])
    about = "Mass: a lookout of four leaning poles with crossed braces on every side, a deck with a paled parapet, four short posts and a steep hipped thatch roof. Before it a tall carved ancestor post. Added: cord knots, hip poles and a finial."
    tg = tags("watchtower", ["lookout tower", "guard tower", "tower", "pa tower", "carved figure tower", "maori tower"], "ground", {"Wood": CARVED, "Thatch": M("thatch"), "Rope": RM, "Shell": TAG_EYE}, depicts="ancestor")
    return about, tg, [L("Wood", wood+hips+[fig], .7), L("Thatch", [rf], .95), L("Rope", rope, .9), L("Shell", [eyes], .25)]


@design("fences/palisade_corner_figure")
def palisade_corner_figure():
    D = .92; rn = random.Random(12)
    wf = stakes("a", -D, D-.19, D, 0, 2.20, .074, 3, pitch=.165, vary=.15)
    rw, rt = rails("ra", -D, D-.1, D+.095, (.50, 1.55), .045)
    wr = [turned("run_b", stakes("b", -D, D-.19, 0, 0, 2.20, .074, 14, pitch=.165, vary=.15), (D, 0, 0), 90)]
    sw, st = rails("rb", -D, D-.1, .095, (.50, 1.55), .045)
    wr.append(turned("rail_b", sw, (D, 0, 0), 90))
    post = [cyl("log", [0, 1.55, 0], .20, 3.10, RED, round=.05), ball("crown", [0, 3.10, 0], [.40, .26, .40], RED, blend=.02),
            box("back", [0, 2.80, .10], [.34, .50, .18], RED, round=.3),
            *[cyl(f"ring{i}", [0, y, 0], .225, .08, REDL, round=.45) for i, y in enumerate((.10, 1.02, 2.20))]]
    for i, y in enumerate((.56, 1.45, 1.90)):
        h = 1 if i % 2 else -1
        post += [spl(f"sp{i}", [(px, py, .192-1.4*(px*px), t) for px, py, z_, t in coil(h*.01, y, .14, .02, 1.55, 90 if h > 0 else 270, h, .034, .026, 0)], REDL),
                 spl(f"brow{i}", [(-.17, y+.19, .11, .028), (0, y+.245, .20, .033), (.17, y+.19, .11, .028)], REDL)]
    hf, he = head("Head", .52, .014, [0, 2.45, .165], pitch=.06, tongue=(.2, .28))
    corner = grp("corner", [grp("facing", [*post, reddened(hf)], rotate=[0, 45, 0])], at=[D, 0, D])
    eyes = grp("eyes", [grp("facing", [he], rotate=[0, 45, 0])], at=[D, 0, D])
    wood = wf+rw+wr+[corner]
    rope = [grp("ties", rt), turned("ties_b", st, (D, 0, 0), 90)]
    X = D
    about = "Mass: two runs of pointed stakes meeting at a tall carved corner post. Added: two rails to each run, lashed, a face with shell eyes and spirals on the post, facing out from the corner. Stake heights and leans uneven; runs end flat."
    tg = tags("fence", ["palisade corner", "stockade corner", "carved corner post", "pa fence", "maori fence"], "ground", {"Wood": CARVED, "Rope": RM, "Shell": TAG_EYE}, depicts="ancestor",
              sockets={"left": {"joins": "wall", "at": [-X, 0, X], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [X, 0, -X], "dir": [0, 0, -1]}})
    return about, tg, [L("Wood", wood, .7), L("Rope", rope, .9), L("Shell", [eyes], .25)]


@design("fences/rampart_palisade")
def rampart_palisade():
    X = 1.8
    bank = grp("bank", [prism("body", [(1.05, 0), (-1.05, 0), (-.62, 1.0), (.52, 1.0)], -X-.1, X+.1, EA, soft=.08),
                        *clods("cf", -X, X, 1.05, 0, .52, 1.0, 9, 3), *clods("cb", -X, X, -1.05, 0, -.62, 1.0, 7, 8), strata("s", .12, .95, .29),
                        box("ends", [0, 1.2, 0], [2*X, 2.4, 4], EA, mode="intersect")])
    grass = [grp("top", [turf("t", -X+.03, X-.03, -.60, .50, 1.0, 5, 15), box("ends", [0, 1.2, 0], [2*X, 2, 4], "#6d7f3a", mode="intersect")])]
    st_ = stakes("s", -X, X, -.05, .85, 2.05, .072, 21, pitch=.18, vary=.17)
    rw, rt = rails("r", -X, X, .045, (1.40, 2.25), .043)
    about = "Mass: a bank of earth with battered sides, turf on top and a palisade of pointed stakes set in it. Cut: strata grooves. Added: lumps of earth, grass tufts, two lashed rails. 3.6 m long with flat ends."
    tg = tags("rampart", ["earthwork", "palisade bank", "pa defences", "stockade", "fortification", "earth wall"], "ground", {"Earth": EM, "Grass": GM, "Wood": SM, "Rope": RM}, sockets=walls2(X))
    return about, tg, [L("Earth", [bank], .95), L("Grass", grass, .9), L("Wood", st_+rw, .75), L("Rope", rt, .9)]


@design("buildings/fighting_stage")
def fighting_stage():
    X = 2.15; rn = random.Random(17); deck = 1.45
    base = grp("base", [box("block", [0, .2, 0], [2*X, .46, 2.3], EA, round=.12), box("back", [0, .42, -.75], [2*X-.05, .4, .75], EA, round=.3, blend=.1),
                        *clods("c", -X+.2, X-.2, 1.15, .05, 1.12, .40, 8, 4, .8), strata("s", .14, .4, .17), box("floor", [0, -1, 0], [9, 2, 9], EA, mode="sub")])
    grass = [turf("t", -X+.06, -X+.75, -.9, 1.05, .43, 2, 4), turf("t2", X-.75, X-.06, -.9, 1.05, .43, 3, 4), turf("tb", -X+.1, X-.1, -1.12, -.90, .60, 7, 8)]
    pal = stakes("s", -X+.02, X-.3, -.72, .35, 2.75, .072, 33, pitch=.19, vary=.18)
    rw, rt = rails("r", -X+.02, X-.3, -.63, (1.15, 2.45), .044)
    wood = pal+rw
    x0, x1 = -1.55, 1.85
    wood += [cyl(f"rev{i}", [(x0+x1)/2, .52+.19*i, .55+.012*(i % 2)], .098, x1-x0+.05*(i % 2), PALS[(i*3) % 4], axis="x", round=.1) for i in range(5)]
    wood += [cyl("rev_side", [x0+.1, .55, -.05], .095, 1.2, PALS[1], axis="z", round=.1, repeat=lin(1, 4, 1, 0, .2, 0)), cyl("rev_side2", [x1-.1, .55, -.05], .095, 1.2, PALS[3], axis="z", round=.1, repeat=lin(1, 4, 1, 0, .2, 0))]
    wood += [box("bed", [(x0+x1)/2, deck-.11, -.04], [x1-x0, .14, 1.20], "#6f5036", round=.05),
             box("planks", [(x0+x1)/2, deck, -.02], [.165, .085, 1.34], "#96714e", round=.12, repeat=lin(19, 1, 1, (x1-x0)/19, 0, 0))]
    posts = [(-1.5, 2.05), (-.65, 2.20), (.2, 2.12), (1.02, 2.28), (1.82, 2.40)]
    wood += [cyl(f"fp{i}", [x, h/2+.1, .70], .072, h-.2, PALS[i % 4], round=.15, rotate=[0, 0, (-1.0, .8, -.5, 1.1, -.9)[i]]) for i, (x, h) in enumerate(posts)]
    wood += [cyl("fp_back", [1.84, 1.35, -.5], .07, 1.9, PALS[0], round=.15), rod("top_rail", (-1.68, 1.94, .79), (2.0, 2.06, .79), .05, "#6f5036"), rod("side_rail", (1.90, 2.04, .80), (1.90, 2.00, -.62), .045, "#7a5a3c")]
    ties = rt+[torus(f"k{i}", (x, 1.95+.12*(x+1.68)/3.68, .72), .105, .022, (1, 0, 0), (0, .5, 1)) for i, (x, h) in enumerate(posts)]
    ties += [torus(f"m{i}", (x, deck-.12, .70), .085, .022, (1, 0, 0), (0, .3, 1)) for i, (x, h) in enumerate(posts)]
    about = "Mass: a low earth footing with a tall palisade along its back and a plank fighting stage before it on a log revetment. Added: front posts with a rail, side rail, cord lashings, turf at both ends."
    tg = tags("platform", ["fighting stage", "fighting platform", "puwhara", "palisade platform", "fortification", "rampart walk"], "ground", {"Earth": EM, "Grass": GM, "Wood": SM, "Rope": RM})
    return about, tg, [L("Earth", [base], .95), L("Grass", grass, .9), L("Wood", wood, .75), L("Rope", ties, .9)]


@design("buildings/terrace_defended")
def terrace_defended():
    X = 2.45; h = .62
    tiers = []
    steps = ((1.85, 1.55), (.90, .62), (-.05, -.33))   # foot and lip of each riser, z
    for i, (za, zb) in enumerate(steps):
        tiers.append(prism(f"step{i}", [(za, h*i-.04 if i else 0), (-1.75, h*i-.04 if i else 0), (-1.75+.12*i, h*(i+1)), (zb, h*(i+1))], -X+.07*i, X-.07*i, (EA, "#8e714f", EA)[i], soft=.07))
    lumps_ = [x for i, (za, zb) in enumerate(steps) for x in clods(f"c{i}", -X+.25, X-.25, za, h*i, zb, h*(i+1), 5, 40+i, 1.1)]
    bank = grp("bank", [*tiers, *lumps_, strata("s", .2, 1.75, .41), box("floor", [0, -1, 0], [9, 2, 9], EA, mode="sub")])
    grass = [turf("g0", -X+.25, X-.25, 1.00, 1.47, h, 1, 5), turf("g1", -X+.3, X-.3, .05, .54, 2*h, 2, 5), turf("g2", -X+.35, X-.35, -1.35, -.42, 3*h, 3, 7)]
    st_ = stakes("s", -1.95, 1.95, -.98, 3*h-.15, 1.50, .068, 51, pitch=.18, vary=.13)
    st_ += [cyl("mid", [.1, 3*h+.6, -.98], .085, 1.6, PALS[1], round=.2)]
    rw, rt = rails("r", -2.0, 2.0, -.895, (3*h+.30, 3*h+.90), .04)
    about = "Mass: three broad earth steps cut back one behind the other, turf on the treads, a palisade along the top. Cut: strata. Added: lumps on the risers, grass tufts, two lashed rails and a taller post."
    tg = tags("terrace", ["pa terrace", "defended terrace", "earthwork", "hill fort", "stepped rampart", "fortification"], "ground", {"Earth": EM, "Grass": GM, "Wood": SM, "Rope": RM})
    return about, tg, [L("Earth", [bank], .95), L("Grass", grass, .9), L("Wood", st_+rw, .75), L("Rope", rt, .9)]


@design("bridges/bridge_ditch")
def bridge_ditch():
    rn = random.Random(23); H = 1.20; X, Z = 2.0, 1.35; wt, wb = .92, .50
    def side(n, sg):
        pts = [(wb, .22), (wt, H), (X, H), (X, 0), (wb, 0)]
        return grp(n, [box("block", [(wb+X)/2, H/2, 0], [X-wb, H, 2*Z], EA, round=.04), box("batter", [wb-.12, H/2+.2, 0], [.56, 1.6, 3.2], EA_D, mode="sub", rotate=[0, 0, -23])])
    # one bank drawn with its face on -x of the ditch, mirrored
    bank = grp("banks", [side("b", 1),
                         *[ball(f"lump{i}", R([x, y, z]), R([a, b, c]), EA_L if i % 2 else EA_D, blend=.06) for i, (x, y, z, a, b, c) in enumerate(
                             ((.72, .45, .7, .22, .4, .6), (.82, .78, -.5, .2, .42, .7), (1.3, .45, Z-.04, .6, .3, .14), (1.72, .8, Z-.05, .42, .24, .14), (1.05, .9, -Z+.04, .5, .26, .14), (X-.05, .5, .4, .14, .3, .7), (1.6, .25, Z-.05, .5, .2, .13)))],
                         strata("s", .15, 1.1, .34), *[ball(f"dent{i}", R([x, y, Z+.07]), R([a, b, .22]), EA_D, mode="sub", blend=.05) for i, (x, y, a, b) in enumerate(((1.0, .45, .5, .3), (1.55, .75, .6, .22), (1.7, .28, .4, .25)))],
                         box("ends", [0, H/2, 0], [2*X, H, 2*Z], EA, mode="intersect")], mirror="x")
    ditch = box("bed", [0, .11, 0], [2*wb+.3, .22, 2*Z], EA, round=.06)
    grass = [grp("g", [turf("a", 1.05, X-.03, .55, Z-.03, H, 4, 8), turf("b", 1.05, X-.03, -Z+.03, -.55, H, 6, 8)], mirror="x")]
    wood = [cyl("bearer", [0, H+.04, .34], .075, 2.9, "#6f5036", axis="x", round=.1, mirror="z")]
    n = 14; st = 2.9/n
    for i in range(n):
        wood.append(box(f"plank{i}", R([-1.45+st*(i+.5), H+.14+rn.uniform(-.008, .012), rn.uniform(-.03, .03)]), R([st-.022, .085, rn.uniform(.98, 1.1)]), PALS[(i*3) % 4], round=.18, rotate=R([0, rn.uniform(-2.5, 2.5), 0])))
    about = "Mass: a block of ground split by a ditch with battered sides, and a plank footbridge on two bearers across it. Cut: the ditch, strata. Added: lumps, turf on both banks, fourteen uneven planks."
    tg = tags("bridge", ["plank bridge", "footbridge", "ditch bridge", "wooden bridge", "trench crossing"], "ground", {"Earth": EM, "Grass": GM, "Wood": SM})
    return about, tg, [L("Earth", [bank, ditch], .95), L("Grass", grass, .9), L("Wood", wood, .75)]


def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def main(args):
    nf = ROOT / "_scratch/sh17/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t] / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (d / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{TYPES[t]}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
