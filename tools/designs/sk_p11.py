"""P11: panel work redone to follow the shape (FORM RULE 17). Starts from each spec.json; only panels change."""
import copy, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import box, grp

DARK = "#3a3e44"
PARTS = ROOT / "scifi_kitbash/parts"

def find(kids, name):
    return next(k for k in kids if k.get("name") == name)

def shapes(d, layer):
    return find(d["layers"], layer)["shapes"]

def drop(kids, *names):
    for n in names: kids.remove(find(kids, n))

def rect(n, x0, x1, y0, y1, z0=-.5, z1=.5, **k):
    return box(n, [(x0+x1)/2, (y0+y1)/2, (z0+z1)/2], [x1-x0, y1-y0, z1-z0], DARK, **k)

def clips(w, h, c, z=0, depth=1, color=DARK):
    """45 degree corner cuts, c long on each side, for a w x h outline centred on the group."""
    s = c * 2**.5
    return box("clip", [w/2, h/2, z], [s, s, depth], color, mode="sub", rotate=[0, 0, 45], mirror="xy")

def module_power_box(d):
    door = find(shapes(d, "Hull"), "door")["children"]
    plate = find(door, "plate"); c = plate["color"]
    # the door takes the end plates' octagonal section, and its one line runs inside it with an even margin
    door[door.index(plate)] = grp("plate", [{**plate, "round": .08}, clips(.5, .36, .07, color=c)])
    drop(door, "line")
    latches = find(shapes(d, "Metal"), "latches"); latches["at"] = [.14, .42, .3]     # clear of the line's cut corners
    door.append(grp("line", [rect("face", -.224, .224, -.154, .154, -.05, .11), clips(.448, .308, .052, z=.03, depth=.16)],
                    mode="seam", blend=.007))

def module_control_box(d):
    body = find(shapes(d, "Hull"), "body")["children"]
    drop(body, "line")
    # one parting joint round the whole case: parallel to the face edges, square over the roll
    body.append(grp("joint", [rect("back", -1, 1, -.5, 1.5, -1, -.19)], mode="seam", blend=.007))

def intake_armoured(d):
    hull = shapes(d, "Hull")
    casting = find(hull, "casting")["children"]
    body = find(casting, "body")["children"]
    h = .014
    drop(casting, "cheek_seat"); drop(hull, "notch_cover", "cheek_covers")
    # cheek panels: the body grown by h, trimmed to an outline that runs over the upper and lower chamfers
    grown = copy.deepcopy(body)
    block = find(grown, "block"); block["size"] = [block["size"][0]+2*h, block["size"][1]+2*h, block["size"][2]]
    cl = find(grown, "clip"); cl["at"] = [cl["at"][0]+h*1.4142/2+h*.3, cl["at"][1]+h*1.4142/2+h*.3, cl["at"][2]]
    plan = copy.deepcopy(find(casting, "plan")); plan["at"] = [plan["at"][0]+h, plan["at"][1], plan["at"][2]+h]
    cut = grp("cut", [box("o", [.66, 0, .22], [.3, .39, .2], DARK), box("c", [.66, .195, .12], [.4, .07, .07], DARK, mode="sub", rotate=[45, 0, 0]),
                      box("c2", [.66, .195, .32], [.4, .07, .07], DARK, mode="sub", rotate=[45, 0, 0]),
                      box("c3", [.66, -.195, .12], [.4, .07, .07], DARK, mode="sub", rotate=[45, 0, 0]),
                      box("c4", [.66, -.195, .32], [.4, .07, .07], DARK, mode="sub", rotate=[45, 0, 0])], mode="intersect")
    i = casting.index(find(casting, "flange"))
    casting.insert(i, grp("cheek_panel", grown + [plan, cut], mirror="x", blend=.005))
    # notch panel: lies on the notch floor and bends down over the brow
    brow = copy.deepcopy(find(casting, "brow")); brow["at"] = [0, brow["at"][1]+h*.908, brow["at"][2]+h*.416]
    g2 = copy.deepcopy(body) ; find(g2, "block")["size"][1] += 2*h
    notch = copy.deepcopy(find(casting, "notch")); notch["at"] = [0, notch["at"][1]+h, 0]
    top = grp("cut", [rect("o", -.11, .11, .1, .4, .17, .56),
                      box("c", [.11, .25, .56], [.08, .5, .08], DARK, mode="sub", rotate=[0, 45, 0], mirror="x")], mode="intersect")
    casting.insert(i+1, grp("notch_panel", g2 + [brow, notch, top], blend=.005))
    metal = shapes(d, "Metal")
    cb = find(metal, "cheek_bolts"); cb["at"] = [0, 0, .22]     # the repeat is centred on this; cb["repeat"] = {"linear": [1, 2, 2], "steps": [0, .15, .11]}
    find(cb["children"], "head")["at"] = [.66+h+.004, 0, 0]
    nb = find(metal, "notch_bolts"); nb["at"] = [nb["at"][0], .21+h+.002, .3]

def cover_leading_edge(d):
    lines = find(find(shapes(d, "Hull"), "shell")["children"], "lines")["children"]
    # the two lengthwise lines turn and run square round the curve to the lips; the tiling ends are as before
    centre = find(lines, "centre"); centre["at"] = [0, 0, .1]; centre["size"] = [.26, .8, .6]; centre["blend"] = .03

def joint(d, *kids):
    skirt = find(shapes(d, "Hull"), "skirt")["children"]
    g = find(skirt, "lines"); g["children"] = list(kids)

def skirt_plated(d):    # two straight joints between pockets, square over every bevel
    joint(d, rect("mid", -.285, .285, -.3, .3, -.3, .3))

def skirt_slotted(d):
    joint(d, rect("centre", -.1, .1, -.3, .3, -.3, .3))

def skirt_plain(d):     # one U: down over the bevels, one round corner each side, along the front
    joint(d, rect("centre", -.24, .24, -.11, .3, -.3, .3))
    find(find(shapes(d, "Hull"), "skirt")["children"], "lines")["children"][0].update(round=.25)

def wall_ribbed_kick(d):
    casting = find(shapes(d, "Hull"), "casting")["children"]
    mid = find(find(casting, "kick_mid")["children"], "lid_line")
    mid["children"] = [rect("cover", -.09, .09, -.402, -.1, .06, .2, round=.2)]
    side = find(find(find(casting, "kick_side")["children"], "k")["children"], "lid_line")["children"]
    drop(side, "tab")
    find(side, "cover")["at"] = [.335, -.364, .095]

def panel_nine_tiles(d):    # one corner hatch: square to the tile edges, over both bevels, one round corner
    line = find(find(shapes(d, "Hull"), "pressing")["children"], "joint_line")
    line["children"] = [rect("corner", .315, .56, .305, .56, .045, .2, round=.22)]

FUNCS = [module_power_box, module_control_box, intake_armoured, cover_leading_edge, skirt_plated, skirt_slotted,
         skirt_plain, wall_ribbed_kick, panel_nine_tiles]

if __name__ == "__main__":
    for f in FUNCS:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        p = next(PARTS.glob("*/" + f.__name__))
        d = json.loads((p / "spec.json").read_text(encoding="utf8"))
        f(d)
        n = 1
        while (p / f"candidates/c{n:02}.json").exists(): n += 1
        (p / f"candidates/c{n:02}.json").write_text(json.dumps(d, indent=1), encoding="utf8")
        print(p.relative_to(ROOT).as_posix(), f"c{n:02}")
