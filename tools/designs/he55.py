"""HE55: baroque church front, churros with chocolate, gold hoard; ancient yew, silver relief cauldron, stone warrior.
Usage: python tools/designs/he55.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from sh35 import P, sn, cs, tags, sock, spl, rod, turn, r4
from sh35 import M as mat
from he54 import leaf, swirl, rosette
FUN, TYPES = {}, {}
MX = dict(mirror="x")
def bx(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), P(x1-x0, y1-y0, z1-z0), c, **k)
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = fn; return fn
    return f


# ================================================================= baroque church front
ST, SD, SL, SJ = "#bda886", "#9d8a6c", "#d2c1a0", "#8f7c5f"       # stone, deep, light trim, joints
DW, DWL, DWD, IR = "#6e4327", "#7d4f30", "#4a2c19", "#35363a"
def bay(n, w, y0, y1, z0, z1, c, xs=(1.72, 3.20), **k):
    """The same block in front of all four columns: one shape, repeated and mirrored."""
    m = (xs[0]+xs[1])/2; g = {x: k.pop(x) for x in ('mode',) if x in k}
    return grp(n, [bx(n+"_b", m-w/2, m+w/2, y0, y1, z0, z1, c, repeat=lin(2, 1, 1, xs[1]-xs[0]), **k)], **MX, **g)
def band(n, p, y0, y1, c, w=3.95, d=.60, **k): return bx(n, -w-p, w+p, y0, y1, -d-p, d+p, c, **k)
def arch_z(n, r, y0, sp, z0, z1, c, x=0, **k):
    return grp(n, [bx("low", x-r, x+r, y0, sp+.001, z0, z1, c), cyl("top", [x, sp, (z0+z1)/2], r, z1-z0, c, axis="z")], **k)
def arc_ring(n, x, y, ro, ri, z0, z1, c, clip=None, sq=1, **k):
    """Half ring over y, or clipped to `clip` (x0, x1, y0, y1); sq: height over width."""
    e = max(ro, ro*sq)+1; q = clip or (x-ro-.1, x+ro+.1, y, y+ro+.1); t = ro-ri; m = (z0+z1)/2
    return grp(n, [S("cylinder", "o", P(x, y, m), P(2*ro, z1-z0, 2*(ri*sq+t)), c, axis="z"), S("cylinder", "i", P(x, y, m), P(2*ri, z1-z0+.2, 2*ri*sq), c, axis="z", mode="sub"), bx("q", q[0], q[1], q[2], q[3], z0-1, z1+1, c, mode="intersect")], **k)
def finial(n, x, y, z, s, c=SL, **k):
    """Stepped block, a waisted neck, a four-sided spire with a ball."""
    return grp(n, [box("foot", [0, .06, 0], [.62, .12, .62], c), box("die", [0, .24, 0], [.46, .26, .46], c), box("cap", [0, .395, 0], [.56, .07, .56], c), turn("neck", [(.16, .42), (.115, .47), (.13, .53), (.20, .58), (.20, .62), (.14, .65)], c),
                   box("spire", [0, .93, 0], [.30, .62, .30], c, cone=.62, round=.04), ball("tip", [0, 1.27, 0], .13, c)], at=P(x, y, z), size=s, **k)
def saint(x, y, z, s):
    """A robed stone figure of 1.35 m, hands folded over a book, carved in one with its foot block."""
    c, d = SL, SD; F = []
    for i, (a, r) in enumerate(((-58, .030), (-30, .024), (-6, .032), (20, .024), (44, .030), (70, .026))):
        F.append(spl(f"fold{i}", [(.115*sn(a), .72, .02+.095*cs(a), r*.7), (.155*sn(a+3), .42, .015+.125*cs(a), r), (.205*sn(a), .09, .02+.165*cs(a), r*1.15)], c, .018))
    robe = grp("robe", [S("cylinder", "hem", [0, .10, .01], [.40, .12, .32], c, round=.2), S("sphere", "skirt", [0, .42, .0], [.37, .98, .29], c, blend=.05), ball("chest", [0, .87, 0], [.36, .44, .24], c, blend=.06), ball("shoulders", [0, 1.00, -.005], [.42, .17, .20], c, blend=.05), *F])
    arms = [spl("sleeve", [(.185, .98, 0, .062), (.215, .80, .045, .070), (.125, .735, .150, .066), (.055, .765, .175, .050)], c, .02, **MX), ball("cuff_drape", [.135, .66, .125], [.12, .20, .10], c, blend=.04, **MX), ball("hand", [.035, .790, .195], [.075, .10, .055], c, blend=.01, **MX)]
    mantle = [spl("mantle", [(.12, 1.045, -.03, .055), (.205, .92, -.07, .060), (.225, .62, -.075, .062), (.215, .30, -.07, .066), (.205, .10, -.06, .064)], c, .03, **MX), spl("sash", [(-.17, 1.02, .07, .022), (-.02, .88, .125, .026), (.12, .74, .125, .024), (.17, .56, .11, .018)], c, .01)]
    head = [ball("neck", [0, 1.09, .005], [.115, .16, .115], c, blend=.03), ball("skull", [0, 1.225, .0], [.165, .225, .195], c, blend=.02), ball("jaw", [0, 1.165, .035], [.115, .13, .13], c, blend=.03),
            spl("nose", [(0, 1.245, .088, .011), (0, 1.205, .106, .016)], c, .008), spl("eye", [(.018, 1.235, .100, .010), (.050, 1.234, .086, .010)], d, mode="sub", blend=.004, **MX), spl("beard", [(.055, 1.185, .055, .030), (.03, 1.115, .085, .040), (0, 1.07, .095, .034)], c, .015, **MX), spl("mouth", [(-.022, 1.165, .112, .010), (.022, 1.165, .112, .010)], d, mode="sub"),
            spl("hair", [(0, 1.325, .02, .045), (.070, 1.275, .0, .042), (.088, 1.17, -.02, .038), (.075, 1.07, -.03, .034)], c, .012, **MX)]
    return grp("Saint", [box("block", [0, .035, .01], [.44, .07, .36], c, round=.05), robe, *arms, *mantle, *head], at=P(x, y, z), size=s)

@design("latin_american/architecture/buildings/church_baroque_front")
def church_baroque_front():
    W, D = 3.95, .60; zf = D; xi, xo = 1.72, 3.20; zc = zf+.50                       # columns stand clear of the wall
    e0, e1 = 4.15, 4.95; u0, u1 = 5.35, 7.30; g = 7.80; Rg = 1.42; yo = 6.62
    dr, dsp, dy = .98, 2.42, .24                                                    # door: half width, springing, floor
    ogx, ogy = 2.60, (yo+g)/2; rx, ry = .65, (g-yo)/2
    # ---- the wall slab: silhouette first, joints, then every opening
    wall = [bx("slab", -W, W, 0, yo, -D, D, ST), bx("middle", -1.95, 1.95, yo-.1, g, -D, D, ST), cyl("gable", [0, g, 0], Rg, 2*D, ST, axis="z"),
            grp("ogee", [bx("raise", 1.90, W-.70, yo-.1, ogy, -D, D, ST), S("cylinder", "hollow", P(ogx+rx, ogy, 0), P(2*rx, 3*D, 2*ry), ST, axis="z", mode="sub"), S("cylinder", "swell", P(ogx-rx, ogy, 0), P(2*rx, 2*D, 2*ry), ST, axis="z")], **MX),
            box("stones_a", [0, .23, 0], [1.10, .46, 20], SJ, mode="seam", blend=.016, chamfer=True, repeat=lin(5, 20, 1, 2.2, .92)), box("stones_b", [0, .69, 0], [1.10, .46, 20], SJ, mode="seam", blend=.016, chamfer=True, repeat=lin(4, 20, 1, 2.2, .92)),
            box("side_stones", [0, .23, 0], [20, .46, .62], SJ, mode="seam", blend=.016, chamfer=True, repeat=lin(1, 20, 1, 0, .92))]
    door_cut = arch_z("doorway", dr, dy, dsp, -2, 2, SD, mode="sub")
    win = (.40, 5.72, 6.55)
    wall += [door_cut, arch_z("window_hole", win[0], win[1], win[2], -2, 2, SD, mode="sub"),
             grp("niche", [cyl("shaft", [2.46, 2.45, zf], .34, 1.40, SD), S("sphere", "head", P(2.46, 3.15, zf), P(.68, .68, .68), SD)], mode="sub", **MX),
             grp("lunette", [cyl(f"lobe{i}", P(.17*sn(a), 8.42+.17*cs(a), zf), .20, .20, SD, axis="z") for i, a in enumerate((0, 90, 180, 270))], mode="sub")]
    sh = [grp("Wall", wall)]
    # ---- plinth and the two orders
    sh += [band("plinth", .12, 0, .34, SD), band("plinth_top", .06, .34, .46, ST), grp("doorway_floor", [bx("cutf", -dr, dr, dy, .60, -2, 2, SD)], mode="sub"),
           bx("step1", -1.42, 1.42, 0, .12, .5, zf+1.15, ST), bx("step2", -1.30, 1.30, 0, dy, .3, zf+.80, ST)]
    zp = zc+.33
    sh += [bay("ped_foot", .78, 0, .30, zf-.1, zp+.07, SD), bay("ped_foot2", .70, .30, .38, zf-.1, zp+.03, ST), bay("ped_die", .62, .38, 1.00, zf-.1, zp-.01, ST), bay("ped_cap", .72, 1.00, 1.08, zf-.1, zp+.04, SL), bay("ped_cap2", .80, 1.08, 1.17, zf-.1, zp+.08, SL),
           bay("ped_panel", .40, .50, .88, zp-.05, zp+.05, SD, mode="sub"), bay("ped_boss", .24, .59, .79, zp-.1, zp-.015, SL, round=.2)]
    H = e0-1.17
    col = [box("sq", [0, .04, 0], [.56, .08, .56], SL), turn("base", [(.275, .08), (.285, .11), (.275, .15), (.225, .165), (.225, .19), (.250, .205), (.250, .235), (.205, .26)], SL),
           turn("shaft", [(.200, .24), (.205, .9), (.200, 1.5), (.185, 2.2), (.172, H-.46)], SL), turn("cinch", [(.205, 1.06), (.245, 1.075), (.245, 1.12), (.215, 1.13), (.215, 1.15), (.240, 1.16), (.240, 1.19), (.200, 1.205)], SL),
           cyl("flute", [0, .66, 0], .030, .62, SD, round=.9, mode="sub", repeat=rad(10, .215)),
           turn("neck", [(.172, H-.50), (.215, H-.485), (.215, H-.45), (.176, H-.44), (.190, H-.25), (.265, H-.10)], SL),
           ball("leaf_low", [0, H-.36, 0], [.13, .20, .09], SL, repeat=rad(8, .195)), ball("leaf_tip", [0, H-.275, 0], [.10, .06, .08], SL, repeat=rad(8, .235)), 
           grp("horns", [cyl("horn", [.235, H-.13, .235], .070, .10, SL, axis="z", round=.2)], rotate=[0, 0, 0], mirror="xz"), box("abacus", [0, H-.04, 0], [.58, .08, .58], SL, round=.05)]
    sh.append(grp("Columns", [grp("column", col, at=P((xi+xo)/2, 1.17, zc), repeat=lin(2, 1, 1, xo-xi))], **MX))
    # ---- entablature: a run round the wall, breaking forward over the columns
    for i, (n, y0, y1, p, c) in enumerate((("arch_a", e0, e0+.12, .06, SL), ("arch_b", e0+.12, e0+.24, .10, SL), ("frieze", e0+.24, e0+.50, .05, ST), ("bed", e0+.50, e0+.58, .12, SL), ("corona", e0+.58, e0+.70, .24, SL), ("cyma", e0+.70, e1, .30, SL))):
        sh += [band(n, p, y0, y1, c), bay(n+"_r", .50+2*p, y0, y1, 0, zc+.25+p, c)]
    sh += [grp("dentils", [bx("dentil", -.035, .035, e0+.50, e0+.58, zf, zf+.20, SL, repeat=lin(13, 1, 1, .165))]),
           bay("frieze_boss", .22, e0+.29, e0+.45, zc+.25, zc+.335, SL, round=.3)]
    # ---- doorway: jambs, imposts, two rings, keystone
    jamb = [bx("jamb", dr-.02, dr+.24, .46, dsp-.16, 0, zf+.16, SL), bx("jamb_in", dr-.06, dr+.10, dy, dsp-.16, 0, zf+.09, SL), bx("jamb_foot", dr-.05, dr+.29, dy, .52, 0, zf+.21, SL),
            bx("impost", dr-.08, dr+.30, dsp-.16, dsp-.08, 0, zf+.20, SL), bx("impost2", dr-.10, dr+.34, dsp-.08, dsp+.02, 0, zf+.25, SL)]
    sh += [grp("Jambs", jamb, **MX), arc_ring("arch_outer", 0, dsp+.01, dr+.30, dr+.16, 0, zf+.20, SL), arc_ring("arch_mid", 0, dsp+.01, dr+.18, dr+.04, 0, zf+.13, SL), arc_ring("arch_in", 0, dsp+.01, dr+.08, dr-.06, 0, zf+.07, SL),
           grp("keystone", [bx("key", -.21, .21, dsp+dr-.10, e0+.02, 0, zf+.30, SL), bx("taper", .15, .55, dsp+dr-.4, e0+.4, -1, 2, SL, rotate=[0, 0, -11], mode="sub", **MX)]), ball("key_boss", P(0, dsp+dr+.36, zf+.31), [.18, .30, .10], SL)]
    for s in (1,):                                                                # spandrel leaves
        sh.append(grp("Spandrel", [*leaf("sp_a", .98, 3.72, 20, .46, .055, zf+.02, SL, SD, bend=-60), *leaf("sp_b", 1.10, 3.60, -40, .36, .05, zf+.02, SL, SD, bend=50), rosette("sp_r", .99, 3.68, .10, zf+.02, SL, SD, petals=6, d=.10)], **MX))
    # back of the doorway
    sh += [arc_ring("back_arch", 0, dsp+.01, dr+.24, dr-.04, -zf-.08, -.3, SL), bx("back_jamb", dr-.04, dr+.24, dy, dsp+.01, -zf-.08, -.3, SL, **MX), bx("back_step", -1.30, 1.30, 0, dy, -zf-.45, 0, ST)]
    # ---- niches with shell and saint
    nx, nz = 2.46, zf
    sh += [grp("Niches", [arc_ring("n_arch", nx, 3.15, .43, .33, zf-.1, zf+.08, SL), grp("n_jamb", [bx("n_j", .32, .43, 1.72, 3.16, zf-.1, zf+.07, SL, **MX)], at=[nx, 0, 0]), bx("n_sill", nx-.47, nx+.47, 1.62, 1.74, zf-.1, zf+.20, SL), bx("n_sill2", nx-.40, nx+.40, 1.53, 1.63, zf-.1, zf+.13, SL), turn("n_drop", [(.02, 1.22), (.08, 1.29), (.10, 1.36), (.21, 1.46), (.25, 1.54)], SL, at=[nx, 0, zf]),
                          grp("shell", [spl(f"rib{i}", [(.03*cs(a), .04*sn(a), -.27, .022), (.18*cs(a), .18*sn(a), -.21, .036), (.285*cs(a), .285*sn(a), -.07, .045)], SL) for i, a in enumerate((8, 41, 74, 106, 139, 172))], at=P(nx, 3.15, zf)),
                          bx("key", nx-.07, nx+.07, 3.42, 3.68, zf-.1, zf+.13, SL), saint(nx, 1.74, zf-.10, 1.02)], **MX)]
    # ---- upper order
    ui, uo = 1.02, 1.62; zu = zf+.20
    pair = lambda n, w, y0, y1, z1, c, **k: bay(n, w, y0, y1, 0, z1, c, xs=(ui, uo), **k)
    sh += [bx("attic", -2.02, 2.02, e1, u0-.10, 0, zf+.10, ST), bx("attic_cap", -2.08, 2.08, u0-.10, u0, 0, zf+.16, SL), pair("u_ped", .48, e1, u0-.10, zu+.24, ST), pair("u_ped_cap", .54, u0-.10, u0, zu+.28, SL),
           pair("u_pil", .30, u0, u1, zf+.05, ST)]
    h = u1-u0
    ucol = [box("sq", [0, .03, 0], [.40, .06, .40], SL), turn("base", [(.195, .06), (.200, .09), (.190, .125), (.155, .14), (.170, .165), (.145, .18)], SL), turn("shaft", [(.142, .16), (.148, .7), (.138, 1.2), (.122, h-.28)], SL), turn("cinch", [(.146, .60), (.172, .615), (.172, .66), (.144, .675)], SL),
            turn("cap", [(.122, h-.30), (.155, h-.285), (.155, h-.255), (.128, h-.245), (.140, h-.14), (.195, h-.05)], SL), ball("leaf", [0, h-.165, 0], [.10, .15, .07], SL, repeat=rad(8, .150)), box("abacus", [0, h-.025, 0], [.42, .06, .42], SL, round=.05)]
    sh.append(grp("Upper", [grp("ucol", ucol, at=P((ui+uo)/2, u0, zu), repeat=lin(2, 1, 1, uo-ui))], **MX))
    for n, y0, y1, p, c in (("u_arch", u1, u1+.13, .05, SL), ("u_frieze", u1+.13, u1+.27, .02, ST), ("u_corona", u1+.27, u1+.37, .12, SL), ("u_cyma", u1+.37, g, .18, SL)):
        sh += [bx(n, -1.95-p, 1.95+p, y0, y1, -D-p, zf+p, c), grp(n+"_r", [bx(n+"_b", ui-.20-p, uo+.20+p, y0, y1, 0, zu+.18+p, c)], **MX)]
    # window: frame, brackets, hood
    r, w0, wsp = win
    sh += [arc_ring("w_arch", 0, wsp, r+.17, r-.02, .2, zf+.13, SL), arc_ring("w_arch2", 0, wsp, r+.08, r-.05, .2, zf+.07, SL), bx("w_jamb", r-.03, r+.17, w0, wsp+.01, .2, zf+.13, SL, **MX), bx("w_imp", r-.05, r+.21, wsp-.09, wsp, .2, zf+.18, SL, **MX), bx("w_key", -.09, .09, wsp+r-.06, u1+.02, .2, zf+.22, SL),
           bx("w_sill", -.68, .68, w0-.12, w0, .2, zf+.28, SL), bx("w_sill2", -.60, .60, w0-.20, w0-.12, .2, zf+.20, SL), bx("w_bracket", .40, .54, e1+.02, w0-.18, .2, zf+.18, SL, **MX),
           arc_ring("w_back", 0, wsp, r+.14, r-.03, -zf-.06, -.3, SL), bx("w_backj", r-.03, r+.14, w0, wsp+.01, -zf-.06, -.3, SL, **MX), bx("w_backs", -.62, .62, w0-.12, w0, -zf-.10, -.3, SL)]
    # ---- copings: ogee and round gable, corner blocks, finials
    t = .15; zz = D+.13
    sh += [grp("Coping", [arc_ring("low", ogx+rx, ogy, rx+t, rx, -zz, zz, SL, clip=(ogx-t, ogx+rx+.02, yo-t, ogy), sq=ry/rx), arc_ring("high", ogx-rx, ogy, rx, rx-t, -zz, zz, SL, clip=(ogx-rx-.1, ogx, ogy-.001, g+.1), sq=(ry-t)/(rx-t)),
                          bx("corner_a", W-.78, W+.08, yo-.22, yo-.10, -D-.08, D+.08, SL), bx("corner_b", W-.86, W+.16, yo-.10, yo+.06, -D-.16, D+.16, SL)], **MX),
           arc_ring("gable_cap", 0, g, Rg+.10, Rg-.06, -zz-.03, zz+.03, SL), arc_ring("gable_in", 0, g, Rg-.05, Rg-.16, -D-.06, D+.06, SL),
           grp("Finials", [finial("f_corner", W-.42, yo+.06, 0, 1.12), finial("f_pier", 1.72, g, .10, .92), finial("f_order", xo, e1, zc-.08, .86)], **MX), bx("top_block", -.30, .30, g+Rg-.02, g+Rg+.24, -.30, .30, SL), finial("f_top", 0, g+Rg+.22, 0, 1.05)]
    # ---- carving: rosette in the gable, scrolls beside the upper order
    zs = zf+.03
    sh += [grp("Medallion", [rosette("heart", 0, 0, .19, zf-.03, SL, SD, petals=8, d=.13), *[q for a in (45, 135, 225, 315) for q in leaf(f"ray{a}", .30*cs(a), .30*sn(a), a, .22, .05, zf+.02, SL, SD, bend=0)], grp("rim", [arc_ring(f"rim{i}", .17*sn(a), .17*cs(a), .245, .19, zf-.08, zf+.05, SL, clip=(-.17-.3 if a == 270 else (.12 if a == 90 else -.155), -.12 if a == 270 else (.5 if a == 90 else .155), -.5 if a == 180 else (.12 if a == 0 else -.155), .5 if a == 0 else (-.12 if a == 180 else .155))) for i, a in enumerate((0, 90, 180, 270))])], at=[0, 8.42, 0])]
    sh.append(grp("Scrolls", [swirl("big", 2.52, 5.50, .24, 200, -1, .062, zs, SL, lead=[(2.16, 6.42), (2.22, 6.05)], turns=1.2), swirl("small", 3.00, 5.24, .15, 120, 1, .046, zs, SL, lead=[(2.78, 5.62)], turns=1.1),
                              *leaf("s1", 2.24, 6.02, 40, .52, .060, zs, SL, SD, bend=-70), *leaf("s2", 2.36, 5.86, 10, .56, .062, zs, SL, SD, bend=-50), *leaf("s3", 2.72, 5.62, 35, .48, .055, zs, SL, SD, bend=-60), *leaf("s4", 2.18, 6.32, 65, .34, .045, zs, SL, SD, bend=-60)], **MX))
    # ---- timber
    zd = .02
    def lf(s):
        q = [bx("leaf", .012, dr-.01, dy+.012, dsp-.075, zd-.045, zd+.045, DW)]
        for z in (zd+.045, zd-.045): q.append(grp("panels", [box("field", [0, 0, 0], [.33, .52, .05], DWD, repeat=lin(2, 3, 1, .455, .66))], at=P(.495, 1.285, z), mode="sub"))
        q += [grp("raised", [box("boss", [0, 0, 0], [.23, .42, .085], DWL, round=.15, repeat=lin(2, 3, 1, .455, .66))], at=P(.495, 1.285, zd))]
        if s > 0: q.append(bx("astragal", -.045, .045, dy+.03, dsp-.09, zd+.03, zd+.085, DWL, round=.3))
        m = [grp("studs", [ball("stud", [0, 0, 0], [.06, .06, .05], IR, repeat=lin(3, 4, 1, .41, .66))], at=P(.495, 1.285, zd+.045)), cyl("rose", P(.13, 1.30, zd+.055), .055, .03, IR, axis="z", round=.2), grp("pull", [S("cylinder", "o", [0, 0, 0], [.17, .024, .17], IR, axis="z"), S("cylinder", "i", [0, 0, 0], [.12, .1, .12], IR, axis="z", mode="sub")], at=P(.13, 1.23, zd+.082))]
        if s < 0:
            for x in q+m: flipx(x)
        return q, m
    wl, ml = lf(-1); wr, mr = lf(1)
    fan = [grp("lunette", [arch_z("board", dr+.02, dsp-.02, dsp, zd-.04, zd+.03, DWD), bx("half", -2, 2, dsp-.06, 5, -1, 1, DW, mode="intersect")]), bx("transom", -dr-.02, dr+.02, dsp-.075, dsp+.05, zd-.075, zd+.085, DWL), arc_ring("rim", 0, dsp, dr+.02, dr-.09, zd-.05, zd+.07, DW), arc_ring("hub", 0, dsp, .24, .05, zd-.05, zd+.075, DWL)]
    fan += [grp(f"ray{i}", [box("ray", P(0, .56, 0), P(.10, .70, .07), DWL, round=.1)], at=P(0, dsp, zd+.02), rotate=[0, 0, a]) for i, a in enumerate((-72, -48, -24, 0, 24, 48, 72))]
    wz = .22
    lat = [arc_ring("w_rim", 0, wsp, r+.02, r-.055, wz-.04, wz+.04, DW), bx("w_stile", r-.055, r+.02, w0-.01, wsp+.01, wz-.04, wz+.04, DW, **MX), bx("w_rail", -r-.01, r+.01, w0-.02, w0+.06, wz-.04, wz+.04, DW), bx("w_mull", -.028, .028, w0, wsp+r-.02, wz-.035, wz+.035, DW), grp("w_bars", [bx("bar", -r-.01, r+.01, -.022, .022, wz-.03, wz+.03, DW, repeat=lin(1, 3, 1, 0, .29))], at=[0, wsp-.27, 0])]
    glass = [arch_z("pane", r+.02, w0-.01, wsp, wz-.013, wz+.013, "#2f3b40")]
    lm = {"Stone": mat("sandstone", "carved"), "Wood": mat("lumber"), "Glass": mat("glass"), "Wood_left": mat("lumber"), "Metal_left": mat("wrought_iron"), "Wood_right": mat("lumber"), "Metal_right": mat("wrought_iron")}
    parts = {f"leaf_{n}": {"layers": [f"Wood_{n}", f"Metal_{n}"], "joint": "hinge", "pivot": P(s*dr, 1.3, zd-.045), "axis": [0, 1, 0]} for n, s in (("left", -1), ("right", 1))}
    about = ("Baroque church front, a free-standing show wall 1.2 m thick that a nave can be put behind. Mass: one slab whose outline is the design: square shoulders, an ogee sweep up to the middle, a round gable. Cut from it: the arched doorway and the window (right through), two half-round niches, a four-lobed sinking. Joints: seams of coursed stone on all faces. "
             "Repeats: four columns on pedestals below, four slim ones above, each one group repeated and mirrored; the entablature runs round the wall and breaks forward over every column. Added: archivolt with keystone, niche shells with robed stone saints, scroll carving, copings, spires. Doors are two hinged leaves below a fixed fan. Symmetric in x but for the door's cover strip.")
    return about, tags("church", ["church front", "church facade", "baroque facade", "cathedral front", "mission church", "church entrance", "portal"], "ground", lm, setting=["town", "church"], style=["baroque"], parts=parts), [L("Stone", sh, .85), L("Wood", fan+lat, .65), L("Glass", glass, .15), L("Wood_left", wl, .6), L("Metal_left", ml, .5, 1), L("Wood_right", wr, .6), L("Metal_right", mr, .5, 1)]
def flipx(x):
    if "at" in x: x["at"] = [-x["at"][0], *x["at"][1:]]


# ================================================================= writing
def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def main(args):
    nf = ROOT / "_scratch/he55/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t] / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (d / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{t}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    nf.write_text(json.dumps(nums)); print()
if __name__ == "__main__":
    main(sys.argv[1:])
