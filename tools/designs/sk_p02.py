"""Batch P02: FORM RULE 17 panel rework of cab_truck, cockpit_bubble, cockpit_interceptor, cockpit_fighter, cockpit_open_two.
Starts from each part's spec.json; only the panel work changes: old seam groups out, face-following lines / relief panels in."""
import json, sys
argv = sys.argv[1:]; sys.argv = ["x"]
from sk_p01 import ROOT, X, DARK, HULL, WHITE, CAB_BLUE, LINE_W, LINE_B, follow, lines, span, area, grp, onx, ony, lean, plan, top
BLUE_C = CAB_BLUE
IN = (0, -.2, 1.0)

def side(n, pts, margin, mirror=True, **k):
    """follow() on a face of the +x side, mirrored."""
    if mirror: k["mirror"] = "x"
    return follow(n, pts, margin, inside=IN, **k)
def onp(x, yz): return [(x, y, z) for y, z in yz]
def raised(n, kid): return grp(n, [kid], blend=.004)
def sunk(n, kid): return grp(n, [kid], mode="sub", blend=.004)
def over(n, y0, y1, z0, z1, cr=.04):        # side to side in one piece, never mirrored
    return span(n, -1.3, 1.3, y0, y1, z0, z1, DARK, blend=cr)

def cab_truck():
    roof_f = [(-.7, .86, 0), (.7, .86, 0), (.7, .86, 1.55), (-.7, .86, 1.55)]
    nose_f = [(-.66, -.3, 2.45), (.66, -.3, 2.45), (.753, .06, 2.2), (-.753, .06, 2.2)]
    return [lines("door_line", [area("leaf", .6, 1.3, -.36, .5, .9, 1.8, .09, mirror="x")], LINE_B, .022),
            lines("bonnet", [follow("skin", nose_f, [0, .09, .05, .09], open=[0], corner=.05, inside=IN)], LINE_B, .022),
            lines("roof_skin", [follow("skin", roof_f, [0, .09, .12, .09], open=[0], corner=.08, inside=IN),
                                over("over_shoulder", .55, 1.5, .98, 1.34, .05)], LINE_B, .022)]

def cockpit_bubble():
    ns = plan(.8, 1.3, .46, 3.0); sh = lean(.8, .2, .48, .82)
    aft_side = onp(.8, [(-.34, 0), (.12, 0), (.12, 1.3), (-.34, 1.3)])
    fore = [(.8, -.34, 1.3), (.8, .12, 1.3), (.58, .12, 2.4), (.46, -.2, 3.0), (.46, -.5, 3.0), (.545, -.595, 2.574)]
    shoulder = [(.48, .82, 0), (.48, .82, .38), (.517, .748, .56), (.8, .2, .56), (.8, .2, 0)]
    roof = [(-.48, .82, 0), (.48, .82, 0), (.48, .82, .38), (-.48, .82, .38)]
    slope = [(-.48, .82, .38), (.48, .82, .38), (.517, .748, .56), (-.517, .748, .56)]
    return [sunk("shoulder_recess", side("p", shoulder, [.09, .09, .09, .08, .1], corner=.04, c=WHITE, t=.032)),
            lines("flank", [side("aft", aft_side, [.15, .12, .07, 0], open=[3], corner=.05),
                            side("fore", fore, [0, .07, .07, .07, .07, .14], open=[0], corner=.05),
                            over("under_belly", -1.2, -.17, .42, .68)], LINE_W, .022),
            lines("roof_cover", [follow("flat", roof, [0, .1, 0, .1], open=[0, 2], corner=.05, inside=IN),
                                 follow("brow", slope, [0, .1, .06, .1], open=[0], corner=.05, inside=IN)], LINE_W, .022),
            lines("nose_cap", [area("c", -1, 1, -1, 1, 2.74, 3.8)], LINE_W, .022)]

def cockpit_interceptor():
    sh = lean(.8, .12, .46, .7)
    flank = onp(.8, [(-.34, 0), (.12, 0), (.12, 1.15), (-.34, 1.15)])
    chine = [(.8, -.34, 0), (.8, -.34, 1.15), (.669, -.471, 1.7), (.44, -.7, 1.7), (.44, -.7, 0)]
    shoulder = [(.46, .7, 0), (.46, .7, .9), (.542, .56, 1.7), (.612, .44, 1.938), (.8, .12, 1.15), (.8, .12, 0)]
    return [raised("shoulder_pad", side("p", shoulder, [.08, .08, .08, .08, .08, .48], corner=.04, c=WHITE, t=.03)),
            lines("access", [side("p", flank, [.07, .045, .1, .12], corner=.05),
                             over("over_shoulder", .02, 1.5, .18, .38, .05)], LINE_W, .022),
            lines("chine_skin", [side("p", chine, [.075, .075, .07, .075, 0], open=[4], corner=.04)], LINE_W, .022),
            lines("nose_cap", [area("c", -1, 1, -1, 1, 2.94, 3.8)], LINE_W, .022)]

def cockpit_fighter():
    ns = plan(.8, 1.35, .27, 3.6)
    hatch = onx(ns, [(-.385, 1.5), (-.1, 1.5), (-.1, 2.55), (-.62, 2.5)])
    chine = [(.8, -.35, 0), (.8, -.35, 1.35), (.765, -.385, 1.5), (.45, -.7, 1.5), (.45, -.7, 0)]
    flank = onp(.8, [(-.35, .06), (.1, .06), (.1, .6), (-.35, .6)])
    return [sunk("flank_recess", side("p", flank, .07, corner=.035, c=HULL, t=.032)),
            lines("side_hatch", [side("p", hatch, [.05, .055, .06, .055], corner=.05)], DARK, .022),
            lines("chine_skin", [side("p", chine, [.07, .07, .07, .07, 0], open=[4], corner=.04),
                                 over("over_chine", -1.2, -.5, 1.0, 1.22)], DARK, .022),
            lines("nose_cap", [area("c", -1.5, 1.5, -1, 1, 3.12, 4.2)], DARK, .022),
            lines("gear_door", [area("d", -.21, .21, -.85, -.53, 1.45, 2.4)], DARK, .016)]

def cockpit_open_two():
    aft = onp(.9, [(-.35, 0), (.02, 0), (.02, 1.6), (-.35, 1.6)])
    fore = [(.9, -.35, 1.6), (.9, .02, 1.6), (.76, .02, 2.4), (.76, -.36, 2.4), (.794, -.456, 2.203)]
    chine = [(.55, -.7, 1.6), (.55, -.7, 0), (.9, -.35, 0), (.9, -.35, 1.6)]
    return [lines("flank", [side("aft", aft, [.075, .1, .07, 0], open=[3], corner=.05),
                            side("fore", fore, [0, .07, .09, .07, .075], open=[0], corner=.05),
                            over("under_belly", -1.2, -.2, .9, 1.22)], DARK, .022),
            lines("chine_aft", [side("p", chine, .08, corner=.04)], DARK, .022)]

PARTS = (cab_truck, cockpit_bubble, cockpit_interceptor, cockpit_fighter, cockpit_open_two)
if __name__ == "__main__":
    for f in PARTS:
        if argv and f.__name__ not in argv: continue
        d = ROOT / "scifi_kitbash/parts/hull" / f.__name__
        spec = json.loads((d / "spec.json").read_text())
        for l in spec["layers"]: l["shapes"] = [s for s in l["shapes"] if s.get("mode") != "seam"]
        next(l for l in spec["layers"] if l["name"] == "Hull")["shapes"] += f()
        n = max(int(p.stem[1:]) for p in (d / "candidates").glob("c*.json"))+1
        (d / "candidates" / f"c{n:02d}.json").write_text(json.dumps(spec, indent=1))
        print(f.__name__, f"c{n:02d}")
