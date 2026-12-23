"""Batch P04, FORM RULE 17 on the round engine bodies: only the panel work changes. Each part starts from the candidate that
is its spec.json (from sk_r14 / sk_r02 / sk_r09). Lines are rings round the axis and lines along it.
Usage: python tools/designs/sk_p04.py [type ...]"""
import copy, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import box, cyl, grp
from scifi_kit import *

ENG = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/engines"


def find(shapes, name):
    """(sibling list, index) of the first shape called `name`, depth first."""
    for i, s in enumerate(shapes):
        if s.get("name") == name: return shapes, i
        hit = find(s.get("children", []), name)
        if hit: return hit
def get(shapes, name): l, i = find(shapes, name); return l[i]
def drop(shapes, *names):
    for n in names: l, i = find(shapes, n); del l[i]
def after(shapes, name, *new): l, i = find(shapes, name); l[i+1:i+1] = new

def seam(n, kids, d=.024, **k): return grp(n, kids, mode="seam", blend=d, **k)     # square groove: a chamfered V is half as deep and reads pale
def ringcut(z, r=1.0): return cyl("aft", [0, 0, z-1], r, 2, DARK, axis="z")          # its front cap draws a ring at z
def span(n, x0, x1, y0, y1, z0, z1, c=DARK, **k): return box(n, [(x0+x1)/2, (y0+y1)/2, (z0+z1)/2], [x1-x0, y1-y0, z1-z0], c, **k)
def bore(r): return cyl("bore", [0, 0, 1.6], r, 4, DARK, axis="z", mode="sub")   # keeps a crossing line out of the duct
def clip45(n, at, half, c, axis):
    """Intersect box turned 45 degrees about `axis`: cuts the corners of a panel at 45."""
    size = [2*half*2**.5/2]*3; size["xyz".index(axis)] = 2
    rot = [0, 0, 0]; rot["xyz".index(axis)] = 45
    return box(n, at, size, c, rotate=rot, mode="intersect", blend=.012)
def panel(n, ang, w, z0, z1, clip=None, c=DARK, y0=.5, **k):     # y0: stay outside the duct, or the seam draws inside it
    """Panel seen at angle `ang` round the z axis (0 = top): sides run along the axis, ends are rings.
    clip: 45 degree corners of that length, else rounded ones."""
    zm = (z0+z1)/2
    kids = [span("face", -w/2, w/2, y0, .9, z0, z1, c, round=0 if clip else .3)]
    if clip: kids.append(clip45("clip", [0, .6, zm], w/2+(z1-z0)/2-clip, c, "y"))
    return grp(n, kids, rotate=[0, 0, ang], **k)
def shell(body, d):
    s = copy.deepcopy(body); s["profile"] = [[max(r+d, 0), h] for r, h in s["profile"]]; s["name"] = "copy"; s.pop("mode", None); return s
def raised(body, cut, h=.016): return grp("raised_"+cut["name"], [shell(body, h), cut | {"mode": "intersect", "blend": .006}], blend=.004)
def sunk(body, cut, h=.016): return grp("sunk_"+cut["name"], [cut, shell(body, -h) | {"mode": "sub"}], mode="sub", blend=.006)


def nacelle(H, F, M):
    cowl = get(H, "cowl")["children"]
    body = get(cowl, "body")
    drop(cowl, "lip_joint", "belly_cover", "doors")
    after(cowl, "body", raised(body, panel("belly", 180, .46, .95, 1.62, clip=.09, c=body["color"])))
    cowl += [seam("lip_ring", [ringcut(1.98)]),
             seam("top_lines", [span("run", -.22, .22, .30, 1.2, 0, 2.28), bore(.478)]),      # past the pylon foot, over the lip ring to the lip
             seam("doors", [panel("door_r", -47, .34, 1.06, 1.77), panel("door_l", 47, .34, 1.06, 1.77)])]
    get(M, "latches")["at"][1] = -.627
    drop(H, "nose_cut", "tail_cut")               # the raked cuts left thorn tips: one rounded blister instead
    pod = get(H, "pod"); pod["round"] = .9; pod["size"][2] = .80


def intake(H, F, M):
    sh = get(H, "shell")["children"]
    drop(sh, "lip_joint", "flank_cover", "belly_cover")
    belly = span("belly_plate", -.24, .24, -.596, -.564, .42, 1.06, HULL_L)
    plate = grp("belly_panel", [belly, clip45("clip", [0, -.58, .74], .24+.32-.09, HULL_L, "y")], blend=.004)
    l, i = find(sh, "face")
    l[i:i] = [plate,
              seam("ring", [span("fwd", -1, 1, -1, 1, 1.22, 2.6)]),
              seam("top_cover", [span("run", -.22, .22, .54, 1.0, .40, 1.42)]),          # from the open bay over the ring to the lip
              seam("shoulders", [span("side", .55, .90, .14, .90, .32, 1.22, mirror="x", round=.12)])]
    get(M, "latches")["at"][1] = .14


def turbine(H, F, M):
    cowl = get(H, "cowl")["children"]
    skin = get(cowl, "skin")
    drop(cowl, "case_joint", "covers")
    after(cowl, "skin", sunk(skin, panel("hatch", -46, .48, .83, 1.04, clip=.07, c=HULL_D)))
    cowl += [seam("case_joint", [ringcut(.76)]),
             seam("hatch_edge", [panel("edge", -46, .48, .83, 1.04, clip=.07)]),
             seam("top_lines", [span("run", -.24, .24, .30, 1.0, 0, 2)])]           # aft band to intake ring, over the joint


def pod(H, F, M):
    sh = get(H, "shell")["children"]
    drop(sh, "hatch_lines", "belly_lines")
    plate = grp("facet_plate", [span("face", -.13, .13, .517, .547, .94, 1.52, HULL_L),
                                clip45("clip", [0, .532, 1.23], .13+.29-.07, HULL_L, "y")], rotate=[0, 0, -135])
    l, i = find(sh, "duct")
    l[i:i] = [grp("belly_plates", [plate], mirror="x", blend=.004)]
    sh.append(seam("hatch_lines", [grp("turn", [box("main", [0, .57, 1.20], [.33, .12, .46], DARK, round=.2)], rotate=[0, 0, -45])], d=.022, mirror="x"))
    l, i = find(sh, "cowl_joint")
    l[i] = seam("cowl_joint", [ringcut(1.80)], d=.022)      # one edge: the 15 mm slot came out dashed
    get(H, "rudder_line")["blend"] = .022
    flap = get(H, "flap")        # wing flap: parallel to the swept trailing edge
    flap["blend"] = .022
    flap["children"] = [box("main", [.95, 0, .61], [.50, .4, .40], DARK, round=.1, rotate=[0, -10, 0])]


def turbofan(H, F, M):
    cowl = get(H, "cowl")["children"]
    skin = get(cowl, "skin")
    drop(cowl, "joint", "covers")
    after(cowl, "skin", raised(skin, panel("belly", 180, .40, 1.50, 1.76, clip=.07, c=skin["color"])))
    cowl += [seam("joint", [ringcut(1.42)]),
             seam("top_lines", [span("run", -.20, .20, .30, 1.2, 1.0, 1.86), bore(.62)]),
             seam("covers", [panel("cover_r", -45, .34, 1.53, 1.79, clip=.07, y0=.62), panel("cover_l", 45, .34, 1.53, 1.79, clip=.07, y0=.62)])]
    rear = get(H, "rear_cowl")["children"]
    drop(rear, "joint")
    rear += [seam("joint", [ringcut(.46)]),
             seam("top_lines", [span("run", -.20, .20, .30, 1.0, 0, 1.0)])]


def jet(H, F, M):
    intk = get(H, "intake")["children"]
    drop(intk, "joint", "covers")
    intk += [seam("hatches", [panel("hatch", -45, .32, 2.03, 2.27)], mirror="x"),
             seam("joint", [ringcut(1.98, .8)]),
             seam("belly_lines", [span("run", -.28, .28, -1.0, -.25, 1.5, 2.31), bore(.515)])]
    drop(get(H, "compressor")["children"], "joint")        # clutter between the flanges


def twin(H, F, M):
    one = get(get(H, "drums")["children"], "one")["children"]
    drop(one, "joint", "cover")
    one += [seam("joint", [ringcut(.42, .7)], d=.018, chamfer=True),
            seam("flank_lines", [grp("turn", [span("run", -.14, .14, .30, .70, 0, 1.6)], rotate=[0, 0, -135])], d=.018, chamfer=True)]
    acc = get(H, "access_drum")["children"]
    arm = get(acc, "armour")["children"]
    l, i = find(arm, "plate")
    l[i] = grp("plate", [cyl("copy", [0, 0, .72], .465, .46, HULL_L, axis="z"),
                         span("side", .20, .70, -.19, .19, .49, .95, HULL_L, mode="intersect"),
                         clip45("clip", [.45, 0, .72], .19+.23-.08, HULL_L, "x")])
    get(arm, "latch")["at"][0] = .478
    top = get(acc, "top_hatch")["children"]
    l, i = find(top, "lid")
    l[i] = grp("lid", [cyl("copy", [0, 0, .72], .47, .44, HULL_L, axis="z"),
                       span("top", -.15, .15, .20, .70, .50, .94, HULL_L, mode="intersect", round=.2)])
    get(top, "slot")["at"][1] = .47


PARTS = {"engine_nacelle": (nacelle, 3), "intake_nacelle_front": (intake, 5), "engine_turbine_short": (turbine, 3),
         "pod_winged_jet": (pod, 3), "engine_turbofan": (turbofan, 6), "engine_jet_open": (jet, 6), "engine_twin": (twin, 4)}

if __name__ == "__main__":
    for t in sys.argv[1:] or PARTS:
        fn, src = PARTS[t]
        d = ENG / t / "candidates"
        spec = json.load(open(d / f"c{src:02}.json"))
        fn(*[l["shapes"] for l in spec["layers"][:3]])
        num = max(int(p.stem[1:]) for p in d.glob("c*.json")) + 1
        json.dump(spec, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
