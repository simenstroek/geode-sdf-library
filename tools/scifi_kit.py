"""Shared parts and standards of the scifi_kitbash set (see _brief/SCIFI.md). Use with sdfkit: the same bolt, flange, pin and edge
section on every piece is what makes the set read as one kit. Everything faces +z with its back on z = 0 unless said otherwise."""
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

# neutral grey metal, one accent
HULL, HULL_L, HULL_D = "#7d8288", "#979ca1", "#5c6167"      # plate, raised or worn plate, recessed plate
FRAME, DARK, RUBBER = "#4a4e54", "#2e3136", "#26282b"       # structure, inside of seams and recesses, rubber and cable
STEEL, BRONZE, ACCENT = "#a9adb1", "#8a6a4a", "#d98a2b"     # bright rods and pins, heated or old metal, orange marks
YELLOW, RED, GLASS, LIGHT = "#d9a521", "#b2322a", "#3d5566", "#ffd9a0"
WHITE, BLUE = "#d3d6d6", "#4a6285"                          # painted shell and dark-blue tips (the pieces of sheet 10)

PIPE = (.03, .05, .08, .12)      # outer pipe radii; a collar is 1.25 x, a flange 1.7 x the pipe
PIN = (.03, .05, .08)            # joint pin radii; a hub is 2 x its pin


def bolt(n, at, r=.018, c=STEEL, **k):
    """Socket-head bolt facing +z on the face at `at`. mirror="xy" gives the four corners in 3 primitives; repeat=lin(...) a row."""
    return grp(n, [cyl("head", [at[0], at[1], at[2]+r*.35], r, r*1.1, c, axis="z", round=.3),
                   S("polygon", "socket", [at[0], at[1], at[2]+r*1.0], [r*1.1, r*1.2, r*1.1], DARK, points=6, axis="z", mode="sub")], **k)


def clip_plate(n, w, h, d, ch, c, at=(0, 0, 0), bevel=0, **k):
    """Plate w x h x d, back on z = at.z, its four corners clipped by `ch` at 45 degrees; bevel: 45 degree bevel round the front edge."""
    s = ch*2**.5
    kids = [box("plate", [0, 0, d/2], [w, h, d], c), box("clip", [w/2, h/2, d/2], [s, s, d*3], c, mode="sub", rotate=[0, 0, 45], mirror="xy")]
    if bevel:
        b = bevel*2**.5
        kids += [box("bev_x", [w/2, 0, d], [b, h*2, b], c, mode="sub", rotate=[0, 45, 0], mirror="x"),
                 box("bev_y", [0, h/2, d], [w*2, b, b], c, mode="sub", rotate=[45, 0, 0], mirror="y")]
    return grp(n, kids, at=at, **k)


def seam(n, at, size, depth=.006, c=DARK, **k):
    """Flush panel line where this box's surface crosses the body in front of it in the list. Longer than the body, or ending inside it."""
    return box(n, at, size, c, mode="seam", blend=depth, **k)


def flange(n, r, t=.03, c=FRAME, bolts=8, at=(0, 0, 0), **k):
    """Pipe flange for pipe radius r: disc 1.7 r, back on z = at.z, facing +z, bore 0.8 r, a ring of bolt heads."""
    return grp(n, [cyl("disc", [0, 0, t/2], 1.7*r, t, c, axis="z", round=.15), cyl("bore", [0, 0, t/2], .8*r, t*3, DARK, axis="z", mode="sub"),
                   grp("bolts", [cyl("nut", [0, 0, t], .17*r, .03+t*.2, STEEL, axis="z")], repeat=rad(bolts, 1.36*r, "z"))], at=at, **k)


def eye(n, r, w, c=HULL, at=(0, 0, 0), axis="x", **k):
    """Joint hub for pin radius r: drum 2 r, width w, raised cap and pin on both ends."""
    return grp(n, [cyl("drum", [0, 0, 0], 2*r, w, c, axis=axis, round=.12), cyl("cap", [0, 0, 0], 1.45*r, w*1.1, FRAME, axis=axis, round=.1),
                   cyl("pin", [0, 0, 0], r*.8, w*1.18, STEEL, axis=axis, round=.2)], at=at, **k)


def louvres(n, w, h, count, d=.05, c=HULL_L, at=(0, 0, 0), tilt=35, **k):
    """`count` tilted blades filling w x h, centred on `at` (put them in a cut opening with a DARK back)."""
    p = h/count
    return grp(n, [grp("row", [box("blade", [0, 0, 0], [w, d*1.1, .012], c, rotate=[tilt-90, 0, 0])], repeat=lin(ny=count, sy=p))], at=at, **k)
