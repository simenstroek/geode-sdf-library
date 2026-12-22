"""Japanese set, batch P (stone-drop bay, loophole parapet, barred keep window, ishigaki corner).
python tools/designs/jp_P.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
PLASTER, TRIM, HOLE = "#e6dfcd", "#f0ebdd", "#4b463e"
DKW, AGW, PALE, IRON = "#5b3b28", "#8a6242", "#b58a5c", "#3b3f45"
TILE, TILE2 = "#6d7787", "#59626f"
ST, ST2, ST3, DKST, STL = "#9a9c94", "#8b8e86", "#7d8079", "#5f635f", "#aaaca2"


def span(n, x, y, z, c, **k):
    """Box from (lo, hi) per axis."""
    return box(n, [(a+b)/2 for a, b in (x, y, z)], [b-a for a, b in (x, y, z)], c, **k)


def castle_ishiotoshi():
    zf = -.25                                                        # wall face
    W = (-.8, .8)
    body = [span("panel", (-1, 1), (0, 2.5), (-.5, zf), PLASTER),
            span("head_band", (-1, 1), (2.38, 2.5), (zf-.02, zf+.07), TRIM, round=.15),
            span("foot_band", (-1, 1), (0, .14), (zf-.02, zf+.05), TRIM, round=.1)]
    # flared skirt: a block whose front is scooped by one big cylinder, hollow underneath
    skirt = grp("Skirt", [span("block", W, (.45, 1.32), (zf-.02, zf+.72), PLASTER),
                          cyl("flare", [0, 1.378, 1.338], 1.27, 2.4, PLASTER, axis="x", mode="sub"),
                          span("chute", (-.68, .68), (.3, .66), (zf+.04, zf+.5), HOLE, mode="sub"),
                          span("loop_front", (-.39, -.27), (.72, .94), (zf+.12, 1), HOLE, mode="sub", repeat=lin(2, 1, 1, .66)),
                          span("loop_side", (.66, 1), (.72, .94), (-.14, -.04), HOLE, mode="sub", mirror="x")])
    bay = grp("Bay", [span("block", W, (1.3, 2.17), (zf-.02, zf+.3), PLASTER),
                      span("opening", (-.55, .55), (1.46, 1.9), (zf-.06, 1), HOLE, mode="sub")])
    body += [skirt, bay, span("waist", (-.84, .84), (1.25, 1.35), (zf-.02, zf+.34), TRIM, round=.2),
             grp("bars", [box("bar", [0, 0, 0], [.07, .48, .07], TRIM, rotate=[0, 45, 0])], at=[0, 1.68, -.03], repeat=lin(5, 1, 1, .19))]
    wood = [span("sill", (-.66, .66), (1.39, 1.47), (0, .11), DKW, round=.1),
            span("lintel", (-.66, .66), (1.89, 1.97), (0, .11), DKW, round=.1),
            span("jamb", (.54, .62), (1.43, 1.92), (0, .09), DKW, mirror="x"),
            span("plate", (-.86, .86), (2.02, 2.1), (.02, .11), DKW),
            span("rafter", (-.04, .04), (2.07, 2.14), (0, .19), AGW, repeat=lin(7, 1, 1, .26)),
            # lip of the chute: timber frame with the slat ends showing past it
            span("lip_beam", (-.88, .88), (.37, .48), (.38, .5), DKW, round=.1),
            span("lip_side", (.77, .89), (.37, .48), (zf, .5), DKW, mirror="x", round=.1),
            span("slat", (-.055, .055), (.38, .45), (zf, .56), PALE, repeat=lin(6, 1, 1, .25)),
            span("arm", (.56, .7), (.24, .38), (zf, .52), AGW, mirror="x", round=.1),
            S("cylinder", "brace", [.63, .15, -.07], [.11, .48, .11], AGW, rotate=[50, 0, 0], mirror="x"),
            span("shoe", (.54, .72), (0, .2), (zf-.02, zf+.07), DKW, mirror="x")]
    hood = slope("Hood", 1.8, .53, .22, TILE, TILE2, at=[0, 2.1, zf], mirror=None, t=.055, pitch=.225, roll=.045, course=.18)
    hood.pop("mirror")
    tile = [hood,
            span("flashing", (-.92, .92), (2.3, 2.39), (zf-.02, zf+.09), TILE2, round=.3),
            cyl("flash_roll", [0, 2.39, zf+.035], .04, 1.88, TILE, axis="x", round=.2)]
    about = ("Ishiotoshi bay, 2 m module; mounts by the back of the panel. Mass: wall panel, projecting upper bay, skirt. Cut: skirt front scooped by one large "
             "cylinder into a concave flare, chute hollowed from below, loopholes, window opening. Repeats: square plaster bars set on the diagonal, rafters, chute slats. "
             "Carried on two timber arms with braces; small tiled hood on a wall plate and rafters.")
    return about, [L("Plaster", body, .9), L("Wood", wood, .75), L("Tile", tile, .6)]


def castle_loophole_wall():
    W = 3.0
    zs = .28
    stone = [span("footing", (-1.5, 1.5), (0, .46), (-zs, zs), ST),
             box("batter", [0, .3, .42], [3.4, .9, .2], ST, rotate=[-14, 0, 0], mode="sub", mirror="z"),
             box("bed", [0, .23, 0], [3.4, .006, 1], DKST, mode="seam", blend=.022, chamfer=True, rotate=[0, 0, .5]),
             grp("heads_low", [box("j", [0, .1, 0], [.006, .28, 1], DKST, mode="seam", blend=.022, chamfer=True, rotate=[0, 0, 9])], repeat=lin(4, 1, 1, .71)),
             grp("heads_top", [box("j", [.3, .35, 0], [.006, .25, 1], DKST, mode="seam", blend=.022, chamfer=True, rotate=[0, 0, -11])], repeat=lin(3, 1, 1, .83)),
             # hikae-bashira: stone back posts tied into the parapet
             grp("Back_props", [span("post", (.64, .86), (0, 1.3), (-.82, -.6), ST2, round=.12),
                                span("tie", (.69, .81), (.98, 1.12), (-.7, -.15), ST3, round=.1),
                                span("foot", (.57, .93), (0, .12), (-.89, -.53), ST3, round=.15)], mirror="x")]
    PX = (-1.125, -.375, .375, 1.125)
    y = 1.08
    def tri(n, x, r, z0, z1, c, **k):
        return S("prism", n, [x, y-r*.12, (z0+z1)/2], [2*r, z1-z0, 2*r], c, rotate=[-90, 0, 0], **k)
    def ports(n, g, z0, z1, c, **k):
        return grp(n, [tri("triangle", PX[0], .17+g*1.4, z0, z1, c),
                       cyl("round", [PX[1], y, (z0+z1)/2], .12+g, z1-z0, c, axis="z"),
                       span("square", (PX[2]-.11-g, PX[2]+.11+g), (y-.11-g, y+.11+g), (z0, z1), c),
                       span("slot", (PX[3]-.07-g, PX[3]+.07+g), (y-.2-g, y+.2+g), (z0, z1), c)], **k)
    plaster = [span("wall", (-1.5, 1.5), (.44, 1.66), (-.2, .2), PLASTER),
               ports("Frames", .06, -.02, .235, TRIM),
               ports("Splays", .085, -.6, -.11, "#bdb6a5", mode="sub"),
               ports("Bores", 0, -.6, .6, HOLE, mode="sub"),
               span("foot_band", (-1.5, 1.5), (.44, .56), (-.235, .235), TRIM, round=.15),
               span("cornice_low", (-1.5, 1.5), (1.5, 1.6), (-.235, .235), TRIM, round=.2),
               span("cornice_high", (-1.5, 1.5), (1.58, 1.69), (-.29, .29), TRIM, round=.2),
               grp("gable_core", [span("core", (-1.5, 1.5), (1.66, 1.88), (-.2, .2), PLASTER),
                                  box("pitch", [0, 2.0, .24], [3.4, .26, .6], PLASTER, rotate=[30, 0, 0], mode="sub", mirror="z")])]
    tile = [slope("Coping", W, .42, .24, TILE, TILE2, at=[0, 1.68, 0], t=.05, pitch=.25, roll=.047, course=.2),
            span("ridge_low", (-1.5, 1.5), (1.89, 1.99), (-.1, .1), TILE2, round=.15),
            span("ridge_mid", (-1.5, 1.5), (1.98, 2.02), (-.12, .12), TILE, round=.3),
            cyl("ridge_roll", [0, 2.045, 0], .062, W, TILE2, axis="x", round=.1),
            box("ridge_joint", [0, 2.05, 0], [.008, .14, .3], "#454d59", mode="seam", blend=.012, repeat=lin(8, 1, 1, .36))]
    about = ("Dobei parapet, 3 m module, ends flush. Mass: plaster slab on a battered stone footing with joints as seams. Cut: four gun ports (triangle, round, square, slot) "
             "through raised plaster frames, splayed wider on the inside. Added: stepped eave cornice, tiled two-slope coping, stone back posts with tie beams.")
    return about, [L("Stone", stone, .92), L("Plaster", plaster, .9), L("Tile", tile, .6)]


def castle_window_barred():
    def opening(n, g, z0, z1, c, **k):
        return span(n, (-.63-g, .63+g), (.74-g, 1.6+g), (z0, z1), c, mode="sub", **k)
    plaster = [span("wall", (-1, 1), (0, 2.5), (-.2, .2), PLASTER),
               span("architrave", (-.8, .8), (.62, 1.72), (.1, .255), TRIM, round=.1),
               opening("hole", 0, -1, 1, "#8d877b"),
               opening("reveal", .07, .19, 1, TRIM),
               span("loop", (.4, .54), (.26, .42), (-1, 1), HOLE, mode="sub", mirror="x"),
               span("skirt", (-1, 1), (0, .14), (-.235, .235), TRIM, round=.15),
               span("waist", (-1, 1), (.53, .62), (-.23, .24), TRIM, round=.25),
               span("band_low", (-1, 1), (1.92, 2.01), (-.23, .24), TRIM, round=.2),
               span("band_high", (-1, 1), (2.0, 2.16), (-.27, .29), TRIM, round=.35),
               span("top_band", (-1, 1), (2.38, 2.5), (-.25, .25), TRIM, round=.15),
               grp("bars", [box("bar", [0, 0, 0], [.085, .92, .085], TRIM, rotate=[0, 45, 0])], at=[0, 1.17, .04], repeat=lin(5, 1, 1, .215))]
    A, H = 60, 1.86                                                   # prop angle, hinge height
    a = math.radians(A); Ln = .98
    at = lambda s, off=0: (H-s*math.cos(a)-off*math.sin(a), .3+s*math.sin(a)-off*math.cos(a))
    leaf = grp("Shutter", [span("leaf", (-.74, .74), (-Ln, 0), (-.03, .03), AGW),
                           box("plank_joint", [0, -Ln/2, 0], [.006, Ln+.3, .2], DKW, mode="seam", blend=.016, chamfer=True, repeat=lin(6, 1, 1, .212)),
                           span("batten", (-.76, .76), (-.545, -.455), (.01, .075), DKW, round=.1, repeat=lin(1, 3, 1, 0, .39)),
                           span("end_frame", (.71, .78), (-Ln, 0), (-.045, .055), DKW, mirror="x"),
                           ball("stud", [0, -.5, .075], .05, IRON, repeat=lin(6, 3, 1, .212, .39))],
               at=[0, H, .3], rotate=[-A, 0, 0])
    py, pz = at(.78, .03)
    wood = [leaf,
            cyl("hinge_bar", [0, H+.02, .3], .035, 1.62, DKW, axis="x", round=.2),
            span("hanger", (.62, .7), (H-.05, H+.07), (.2, .34), IRON, mirror="x"),
            span("sill", (-.74, .74), (.66, .745), (.12, .31), DKW, round=.1),
            {"name": "prop", "brush": "cylinder", "from": [.56, .72, .28], "to": [.56, round(py, 3), round(pz, 3)], "radius": .028, "color": PALE, "blend": 0, "mirror": "x"},
            # inside face: timber frame round the opening
            span("in_lintel", (-.8, .8), (1.6, 1.72), (-.25, -.17), AGW),
            span("in_sill", (-.8, .8), (.64, .74), (-.27, -.17), AGW),
            span("in_jamb", (.63, .72), (.7, 1.64), (-.235, -.17), AGW, mirror="x")]
    about = ("Barred keep window bay, 2 m module, ends flush, 0.4 m thick. Mass: one plaster slab. Cut: stepped opening through a raised architrave, two small loopholes. "
             "Repeats: square plaster bars set on the diagonal, shutter planks, battens and studs. Top-hung plank shutter propped out on two poles; moulded stepped head band.")
    return about, [L("Plaster", plaster, .9), L("Wood", wood, .75)]


# the straight segment's profile: fan curve from z 1.25 at the foot to vertical at z 0.15 on top
H, ZB, BATTER, TOPY = 5.0, 1.25, 1.1, 4.45
RAD = (H*H+BATTER*BATTER)/(2*BATTER)


def face(y):
    return ZB-BATTER+RAD-math.sqrt(RAD*RAD-(y-H)**2)


def fans(n, proud, c):
    """Cutters for both battered faces (+z and +x)."""
    d = ZB-BATTER+RAD+proud
    return [{"name": f"{n}_{ax}", "brush": "cylinder", "from": [a[0], H, a[1]], "to": [b[0], H, b[1]], "radius": round(RAD, 3), "color": c, "blend": 0, "mode": "sub"}
            for ax, a, b in (("z", (-6, d), (6, d)), ("x", (d, -6), (d, 6)))]


def wall_ishigaki_corner():
    def line(n, p, q, turned):
        """A joint on one face from (u, y) to (u, y): u runs toward the arris."""
        (u0, y0), (u1, y1) = p, q
        length = math.hypot(u1-u0, y1-y0)+.04; ang = math.degrees(math.atan2(y1-y0, u1-u0))
        z0 = face(max(y0, y1))-.3; z1 = 1.7; u = (u0+u1)/2; z = (z0+z1)/2
        at_, sz = ([z, (y0+y1)/2, u], [z1-z0, .006, length]) if turned else ([u, (y0+y1)/2, z], [length, .006, z1-z0])
        rot = [-ang, 0, 0] if turned else [0, 0, ang]
        return box(n, at_, sz, DKST, rotate=[round(r, 2) for r in rot], mode="seam", blend=.085, chamfer=True)
    E = -1.35
    joints = []
    # (end of bed lines is hidden under the corner stones)
    for turned, beds, heads in (
        (False, [[(E, .95), (-.3, .78), (.78, 1.02)], [(E, 1.72), (-.55, 1.98), (.55, 1.75)], [(E, 2.82), (-.45, 2.62), (.25, 2.85)], [(E, 3.55), (-.55, 3.75), (-.05, 3.55)]],
         [((-.55, 0), (-.3, .8)), ((.4, 0), (.3, .92)), ((-.2, .8), (-.55, 1.95)), ((.3, .92), (.55, 1.75)), ((-.65, 1.95), (-.4, 2.63)), ((.2, 1.83), (.0, 2.73)),
          ((-.75, 2.73), (-.6, 3.73)), ((-.1, 2.72), (-.2, 3.66)), ((-.85, 3.63), (-.7, TOPY))]),
        (True, [[(E, .7), (-.45, 1.05), (.78, .85)], [(E, 1.95), (-.2, 1.68), (.55, 1.9)], [(E, 2.65), (-.6, 2.9), (.25, 2.68)], [(E, 3.7), (-.4, 3.5), (-.05, 3.65)]],
         [((-.3, 0), (-.45, 1.03)), ((.55, 0), (.4, .9)), ((-.7, .86), (-.55, 1.8)), ((.15, .95), (-.15, 1.68)), ((-.3, 1.7), (-.55, 2.88)), ((.4, 1.85), (.2, 2.69)),
          ((-.8, 2.84), (-.9, 3.62)), ((-.25, 2.8), (-.4, 3.5)), ((-.6, 3.55), (-.75, TOPY))])):
        kids = []
        for i, pts in enumerate(beds):
            kids += [line(f"bed{i}_{j}", pts[j], pts[j+1], turned) for j in range(2)]
        kids += [line(f"head{i}", p, q, turned) for i, (p, q) in enumerate(heads)]
        # +X face: u = z, so the joints are built directly in world axes
        joints.append(grp("Joints_x" if turned else "Joints_z", kids))
    core = grp("Core", [span("mass", (-ZB, 1.6), (0, H), (-ZB, 1.6), ST), *fans("fan", 0, ST), *joints])
    # sangi-zumi: long stones laid alternately along one face and the other
    rows = [0, .68, 1.3, 1.94, 2.55, 3.18, 3.82, TOPY, H]
    cols = [STL, "#b6b4a6"]
    quoins = []
    for k in range(8):
        ya, yb = rows[k]+(.022 if k else 0), rows[k+1]-(.022 if k < 7 else 0)
        long_, short = 1.3-.035*k, .66-.012*k
        lz, lx = (long_, short) if k % 2 == 0 else (short, long_)
        x0, z0 = max(-ZB, face(ya)-lz), max(-ZB, face(ya)-lx)
        quoins.append(span(f"quoin{k}", (x0, 1.7), (ya, yb), (z0, 1.7), cols[k % 2], round=.04))
    quoins = grp("Quoins", quoins+fans("trim", .09, STL))
    top = grp("Top_course", [box("bed", [0, TOPY, 0], [5, .006, 5], DKST, mode="seam", blend=.05, chamfer=True),
                             box("head_x", [-.55, 4.9, 0], [.006, .9, 4], DKST, mode="seam", blend=.05, chamfer=True),
                             box("head_z", [-.45, 4.9, -.5], [4, .9, .006], DKST, mode="seam", blend=.05, chamfer=True)])
    about = ("Ishigaki corner, 2.5 x 2.5 m plan, 5 m high; same fan curve as the straight segment, flush at x -1.25 and z -1.25. Mass: one block with both faces cut by a "
             "large cylinder. Cut: irregular boulder joints as deep V seams. Added: eight squared corner stones alternating long and short (sangi-zumi), standing proud; level top course.")
    return about, [L("Stone", [core, top, quoins], .95)]


TYPES = {"castle_ishiotoshi": "castle", "castle_loophole_wall": "castle", "castle_window_barred": "castle", "wall_ishigaki_corner": "walls"}

if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        d = ROOT / "japanese/architecture" / TYPES[t] / t / "candidates"
        n = max([int(p.stem[1:]) for p in d.glob("c*.json")] or [0])+1
        about, layers = globals()[t]()
        (d / f"c{n:02}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(t, f"c{n:02}")
