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
            box("stones_a", [0, .23, 0], [1.10, .46, 20], SJ, mode="seam", blend=.024, chamfer=True, repeat=lin(5, 20, 1, 2.2, .92)), box("stones_b", [0, .69, 0], [1.10, .46, 20], SJ, mode="seam", blend=.024, chamfer=True, repeat=lin(4, 20, 1, 2.2, .92)),
            box("side_stones", [0, .23, 0], [20, .46, .62], SJ, mode="seam", blend=.024, chamfer=True, repeat=lin(1, 20, 1, 0, .92))]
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
    sh.append(grp("Spandrel", [swirl("sp_s", 1.16, 3.78, .15, 300, 1, .042, zf+.02, SL, lead=[(1.24, 3.08), (1.25, 3.34), (1.24, 3.54)], turns=1.2), *leaf("sp_a", 1.10, 3.92, 172, .56, .066, zf+.02, SL, SD, bend=22), *leaf("sp_b", 1.20, 3.92, 122, .26, .055, zf+.02, SL, SD, bend=-70), *leaf("sp_c", 1.02, 3.76, 205, .30, .052, zf+.02, SL, SD, bend=60)], **MX))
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
    stem = [(2.14, 6.62), (2.20, 6.32), (2.36, 6.04), (2.62, 5.82), (2.78, 5.62)]
    sh.append(grp("Scrolls", [swirl("big", 2.52, 5.30, .27, 20, -1, .076, zs, SL, lead=stem, turns=1.35), spl("stem_line", [(x, y, zs+.082, .020) for x, y in stem+[(2.79, 5.36), (2.70, 5.14), (2.50, 5.06)]], SD, mode="sub"),
                              *leaf("s0", 2.15, 6.52, 85, .30, .060, zs, SL, SD, bend=-80), *leaf("s1", 2.20, 6.34, 62, .54, .080, zs, SL, SD, bend=-95), *leaf("s2", 2.36, 6.06, 50, .62, .086, zs, SL, SD, bend=-95), *leaf("s3", 2.60, 5.84, 36, .52, .076, zs, SL, SD, bend=-90),
                              *leaf("s4", 2.24, 6.20, 262, .42, .062, zs, SL, SD, bend=40), *leaf("s5", 2.46, 5.94, 235, .40, .060, zs, SL, SD, bend=45)], **MX))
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
    fan += [grp(f"ray{i}", [box("ray", P(0, .56, 0), P(.10, .70, .15), DWL, round=.1)], at=P(0, dsp, zd-.005), rotate=[0, 0, a]) for i, a in enumerate((-72, -48, -24, 0, 24, 48, 72))]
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


# ================================================================= churros with chocolate (units: cm, group size .01)
CH, CHD, SUG, PAP, PAPD, RED, CLAY, CLAYD, CREAM = "#b8732e", "#8f5420", "#e6c892", "#e8dfca", "#cdbf9f", "#b04a38", "#a95f3c", "#7c432a", "#e2d6b8"
def frames(pts, m):
    """Smooth points with a rolling frame along a curve."""
    from he01 import curve
    c = curve([(*p, 0) for p in pts], 24)[:, :3]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; keep = np.r_[True, np.diff(l) > 1e-6]; c, l = c[keep], l[keep]
    q = np.stack([np.interp(np.linspace(0, l[-1], m), l, c[:, i]) for i in range(3)], 1); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    u = np.cross(t, [0, 1, 0]); u /= np.linalg.norm(u, axis=1)[:, None]; return q, np.cross(u, t), u, l[-1]
def churro(n, pts, seed, r=1.05, up=0, sugar=True, ridges=8):
    """Extruded star section: ridges as parallel strands round a core, a slow twist, blunt torn ends. Sugar: rough crusts along the crests."""
    rng = random.Random(seed); m = 7; q, a, b, l = frames(pts, m); tw = rng.uniform(-25, 25); a0 = rng.uniform(0, 45); R_ = r*.72; rr = r*.30
    ex = [rng.uniform(-.25, .25) for _ in range(ridges)]; qc = q.copy(); qc[0] += unit_(q[1]-q[0])*r*.36; qc[-1] += unit_(q[-2]-q[-1])*r*.36; out = [spl(n+"_core", [(*p, R_*.99) for p in qc], "#a4652a")]; su = []
    for i in range(ridges):
        th = [a0+360*i/ridges+tw*j/(m-1) for j in range(m)]; ends = [(.80 if j in (0, m-1) else 1) for j in range(m)]
        t0, t1 = unit_(q[0]-q[1])*ex[i], unit_(q[-1]-q[-2])*ex[(i+3) % ridges]
        p = [q[j]+(a[j]*cs(th[j])+b[j]*sn(th[j]))*R_*ends[j]+(t0 if j == 0 else t1 if j == m-1 else 0) for j in range(m)]
        out.append(spl(f"{n}_ridge{i}", [(*v, rr) for v in p], CH))
        if sugar:
            M_ = 19; Q, A_, B_, _ = frames(pts, M_); e = cs(a0+360*i/ridges+tw/2+up)
            if e < -.45: continue
            s0, s1 = rng.randint(1, 2), M_-rng.randint(1, 3); T = [a0+360*i/ridges+tw*j/(M_-1) for j in range(M_)]
            pp = [(*(Q[j]+(A_[j]*cs(T[j]+rng.uniform(-3, 3))+B_[j]*sn(T[j]+rng.uniform(-3, 3)))*(R_+rr*.70)), rr*(rng.uniform(.32, .76) if s0 < j < s1-1 else .25)) for j in range(s0, s1)]
            su.append({**spl(f"{n}_sugar{i}", pp, SUG), "curvature": .25})
    return out, su
def unit_(v): return np.asarray(v, float)/np.linalg.norm(v)

@design("latin_american/props/food/churros_chocolate")
def churros_chocolate():
    # ---- paper bag lying on its side, mouth to +x
    x0, x1, zb = -13.5, 1.2, 0; w, h = 9.4, 5.0; cx = (x0+x1)/2
    def skin(n, g, x_0, x_1, c, **k):
        return grp(n, [box("tube", P((x_0+x_1)/2, h/2+.05, 0), P(x_1-x_0, h+2*g, w+2*g), c, round=.55), ball("pillow", P(cx+1, h/2+.15, 0), P(16, h+1.0+2*g, w+.9+2*g), c, blend=1.2)], **k)
    bag = [grp("Bag", [skin("outer", 0, x0, x1+4, PAP), box("fold_flat", P(x0-.2, h+1.0, 0), P(7.5, 5, 20), PAP, rotate=[0, 0, 33], mode="sub", blend=.5), box("mouth", P(x1+10, 4, 0), P(20, 20, 20), PAP, mode="sub"),
                       grp("inside", [skin("in", -.18, x0+1.5, x1+6, PAPD), box("fold_in", P(x0-.05, h+.80, 0), P(7.5, 5, 20), PAPD, rotate=[0, 0, 33], mode="sub", blend=.5)], mode="sub"),
                       grp("zigzag", [box("tooth", [0, 0, 0], [.62, 20, .62], PAP, rotate=[0, 45, 0])], at=P(x1+.05, 5, 0), repeat=lin(1, 1, 13, 0, 0, .88), mode="sub"),
                       spl("crease1", [(x0+2.4, 4.1, -4.0, .10), (x0+4.2, 5.35, -1.5, .16), (x0+4.7, 5.45, 1.2, .14), (x0+3.8, 4.7, 3.5, .10)], PAP, .22), 
                       box("base", [0, -5, 0], [60, 10, 60], PAP, mode="sub")]),
           box("end_flap", P(x0-.02, 1.55, 0), P(1.1, 2.9, 7.4), PAPD, round=.35, rotate=[0, 0, 8])]
    stripes = [grp("Stripes", [skin("on", .05, x0-.5, x1-1.0, RED), box("bars", P(x0+8.6, 3, 0), P(.95, 20, 30), RED, mode="intersect", repeat=lin(4, 1, 1, 2.0)), skin("off", -.10, x0-3, x1+6, RED, mode="sub"), box("base", [0, -4.9, 0], [60, 10, 60], RED, mode="sub")])]
    # ---- five churros in it, one in the cup
    R0 = 1.12; y0 = .30+R0; D, G = [], []
    rows = [[(-9, y0, -2.7), (0, y0, -2.75), (6, y0+.05, -3.1), (10.6, y0-.18, -3.9)], [(-9, y0, -.1), (0, y0, 0), (6, y0-.05, .1), (12.2, y0-.22, -.25)], [(-9, y0, 2.6), (0, y0, 2.75), (5, y0, 3.1), (9.6, y0-.2, 3.9)],
            [(-9, y0+2.02, -1.4), (0, y0+2.02, -1.45), (5, y0+2.0, -1.5), (9.4, y0+1.9, -2.2)], [(-9, y0+2.05, 1.35), (0, y0+2.05, 1.35), (5, y0+2.0, 1.5), (10.4, y0+1.75, 1.75)]]
    for i, p in enumerate(rows): d, g = churro(f"churro{i}", p, 11+i, R0); D += d; G += g
    # ---- clay jug-cup, belly low, lip flaring
    mx, mz = 3.2, -9.0; H = 9.0
    prof = [(2.45, 0), (2.75, .25), (3.35, 1.1), (3.95, 2.3), (4.15, 3.5), (3.95, 4.7), (3.50, 5.7), (3.30, 6.5), (3.42, 7.5), (3.80, 8.5), (4.02, 9.0)]
    inn = [(2.0, .75), (2.95, 1.4), (3.50, 2.4), (3.70, 3.5), (3.50, 4.7), (3.06, 5.7), (2.88, 6.5), (3.00, 7.5), (3.42, 8.5), (3.75, 9.1)]
    cup = [grp("Cup", [turn("pot", prof, CLAY), spl("handle", [(-2.35, 7.2, 1.8, .60), (-3.9, 7.75, 3.0, .60), (-4.9, 6.6, 3.75, .56), (-4.75, 4.6, 3.65, .54), (-3.3, 2.9, 2.55, .66)], CLAY, .35), turn("well", inn, CLAYD, mode="sub"),
                       cyl("line1", [0, 5.35, 0], 4.2, .16, CLAYD, mode="seam", blend=.10), cyl("line2", [0, 2.0, 0], 5, .16, CLAYD, mode="seam", blend=.10), cyl("foot", [0, 0, 0], 1.8, .5, CLAYD, mode="sub", round=.1)], at=P(mx, 0, mz))]
    glaze = [grp("Glaze", [turn("band", [(3.64, 7.9), (3.86, 8.5), (4.08, 9.0), (3.98, 9.12)], CREAM), turn("bore", [(2.98, 7.5), (3.36, 8.5), (3.69, 9.2)], CREAM, mode="sub")], at=P(mx, 0, mz)),
             grp("Dots", [S("sphere", "petal", [0, 0, 0], [.62, 1.15, .40], CREAM, repeat=rad(16, 4.02))], at=P(mx, 3.65, mz))]
    d, g = churro("dip", [(mx-1.6, 1.9, mz+.9), (mx+.8, 6.2, mz-.7), (mx+2.55, 9.9, mz-1.6), (mx+4.5, 15.2, mz-2.5)], 31, R0, up=40); D += d; G += g
    u = lambda n, s: [grp(n, s, size=.01)]
    about = ("Churros in a paper bag with a clay cup, life size (churros 19 cm long, 2.2 thick). Mass: every churro is a star section, eight ridges run along a core with a slow twist and torn blunt ends; the sugar is a rough crust on their crests. The bag is a pillowed sleeve with a real bore, a pinked mouth and a folded end; the cup is a turned pot with a well. "
             "Repeats: teeth of the mouth, stripes, petals round the belly. Two rows, three and two, lie in the bag; a sixth churro stands in the cup. The chocolate is a socket.")
    lm = {"Churro": mat("dough"), "Sugar": mat("sugar"), "Paper": mat("paper"), "Paper_print": mat("paper", "printed"), "Clay": mat("terracotta"), "Clay_glaze": mat("ceramic", "glazed")}
    return about, tags("churros", ["churro", "fried dough", "street food", "hot chocolate", "sweet snack", "dessert"], "surface", lm, setting=["market", "festival"], sockets={"chocolate": sock("hot_chocolate", (mx*.01, .072, mz*.01), .060)}), \
        [L("Churro", u("Churros", D), .75), L("Sugar", u("Sugar_crust", G), .55), L("Paper", u("Paper_bag", bag), .9), L("Paper_print", u("Print", stripes), .9), L("Clay", u("Clay_cup", cup), .75), L("Clay_glaze", u("Glazing", glaze), .3)]


# ================================================================= gold hoard in a pot (units: cm)
AU, AUD, AUL, POT, POTD, POTL = "#c39a3c", "#8a6722", "#d9b455", "#6e5542", "#46352a", "#806551"
def twist(n, R_, r, a0, a1, turns, c, k=2, off=.62, m=54):
    """Cable of k strands wound round an arc of radius R_ (xy plane)."""
    out = []
    for q in range(k):
        pts = []
        for i in range(m):
            t = i/(m-1); a = a0+(a1-a0)*t; w = 360*(turns*t+q/k); rr = R_+off*r*2*cs(w)*.5; pts.append((rr*cs(a), rr*sn(a), off*r*sn(w), r*.62))
        out.append(spl(f"{n}{q}", pts, c))
    return out
def aim(d, up=(0, 0, 1)):
    """Rotation that lays local +y along d."""
    from people import basis, euler
    return euler(basis(d, up))
def coin(n, x, y, z, r, tilt=(0, 0, 0)):
    return grp(n, [cyl("disc", [0, 0, 0], r, .34, AU, round=.25), cyl("dish", [0, .17, 0], r*.78, .12, AUD, mode="sub", round=.2), S("sphere", "boss", [0, .10, 0], P(r*.95, .24, r*.45), AUL, rotate=[0, 35, 0])], at=P(x, y, z), rotate=list(tilt))
def armlet(n, at, rot_, R_, r, style, gap=34):
    b = [spl("hoop", [(R_*cs(a), 0, R_*sn(a), r*(1 if style else .86)) for a in np.linspace(gap/2, 360-gap/2, 22)], AU)]
    ends = []
    for s in (1, -1):
        a = s*gap/2; ends.append(grp(f"end{s}", [turn("bulb", [(r*.95, -.7), (r*1.15, -.35), (r*1.75, .15), (r*1.80, .5), (r*1.35, .85), (0, .95)], AUL), cyl("collar", [0, -.72, 0], r*1.28, .28, AUD, round=.4)], at=P(R_*cs(a), 0, R_*sn(a)), rotate=aim((s*sn(a)*s, 0, -s*cs(a)), (0, 1, 0))))
    if style == 1: b.append(grp("rings", [cyl("ring", [0, 0, 0], r*1.22, .34, AUD, axis="z", round=.3, repeat=rad(12, R_, "z"))], at=[0, 0, 0]))
    return grp(n, b+ends, at=P(*at), rotate=list(rot_))

@design("celtic/props/decor/cup_hoard_gold")
def cup_hoard_gold():
    # ---- the pot on its side: it lies on belly and lip, mouth to the front right
    y_ = math.radians(41); t_ = math.radians(16); d = np.array([math.cos(t_)*math.cos(y_), -math.sin(t_), math.cos(t_)*math.sin(y_)]); C = np.array([-14., 16.3, -11.])
    out = [(6.8, -16.2), (8.2, -15.9), (11.6, -12.6), (14.8, -7.6), (16.4, -1.8), (16.2, 3.0), (14.2, 8.2), (11.2, 11.6), (10.0, 13.6), (10.4, 15.2), (12.0, 16.7), (12.4, 17.5), (11.6, 18.0), (0, 18.3)]
    inn = [(6.0, -14.6), (10.6, -11.6), (13.7, -7.0), (15.2, -1.6), (15.0, 3.0), (13.0, 7.8), (10.0, 11.0), (8.6, 13.6), (8.9, 15.4), (10.2, 17.2), (11.6, 21)]
    pot = [turn("jar", out, POT), cyl("cordon1", [0, 11.3, 0], 12.1, .9, POTL, round=.6), cyl("cordon2", [0, 7.4, 0], 15.1, .9, POTL, round=.6), cyl("foot", [0, -16.2, 0], 7.3, 1.1, POT, round=.4), turn("bore", inn, POTD, mode="sub"),
           cyl("line", [0, 1.0, 0], 20, .5, POTD, mode="seam", blend=.28), grp("combed", [box("stroke", [0, 0, 0], [.55, 6.2, 2.2], POTD, rotate=[0, 0, 32], round=.5)], at=[0, 4.3, 0], repeat=rad(13, 16.4), mode="sub"),
           grp("combed2", [box("stroke", [0, 0, 0], [.55, 6.2, 2.2], POTD, rotate=[0, 0, -32], round=.5)], at=[0, 4.3, 0], repeat=rad(13, 16.4), mode="sub"),
           grp("chip", [box("v1", [0, 0, 0], [5.2, 3.4, 5], POTD, rotate=[0, 0, 38]), box("v2", [3.6, .7, 0], [3.4, 2.2, 5], POTD, rotate=[0, 0, 28]), box("v3", [-3.2, .9, 0], [2.6, 1.8, 5], POTD, rotate=[0, 0, 60])], at=P(11*sn(-38), 18.2, 11*cs(-38)), rotate=[0, -38, 0], mode="sub")]
    clay = [grp("Pot", pot, at=P(*C), rotate=aim(d, (0, 1, 0)))]
    # ---- cup, half out of the mouth
    F = C+d*13.4; F[1] = 7.0; E = C+d*26.; E[1] = 5.7; dc = unit_(E-F); l = 11.6
    cp = [turn("cup", [(2.5, 0), (2.9, .3), (2.5, .9), (3.3, 1.7), (4.6, 3.4), (5.0, 5.2), (4.6, 7.0), (4.3, 8.2), (4.7, 10.0), (5.4, 11.6)], AU),
          grp("bands", [cyl("rib", [0, 0, 0], 5.32, .42, AUL, round=.7, repeat=lin(1, 3, 1, 0, 1.05))], at=[0, 5.1, 0]), cyl("lipband", [0, 11.3, 0], 5.62, .6, AUL, round=.6), turn("well", [(1.8, 1.6), (4.0, 3.5), (4.4, 5.2), (4.0, 7.0), (3.7, 8.2), (4.1, 10.0), (4.9, 11.8)], AUD, mode="sub"),
          grp("strap", [spl("handle", [(0, 10.6, 4.9, .55), (0, 10.9, 6.9, .55), (0, 8.4, 7.9, .52), (0, 5.4, 7.0, .52), (0, 3.6, 4.5, .58)], AU)], size=1)]
    cup = [grp("Cup", cp, at=P(*F), rotate=aim(dc, (-.5, 1, .4)))]
    # ---- torc, leaning on the belly of the pot with both terminals on the ground
    Rt = 9.2; th = [*twist("strand", Rt, 1.28, -48, 228, 9, AU, k=2)]
    for s in (1, -1):
        a = math.radians(-90+s*42); p = (Rt*math.cos(a), Rt*math.sin(a), 0); dd = (-s*math.cos(a+math.pi/2)*-1*-1, 0, 0)
        tg_ = np.array([-math.sin(a), math.cos(a), 0])*(-s)
        th.append(grp(f"terminal{s}", [turn("cone", [(1.15, -1.2), (1.05, -.4), (1.35, .5), (2.05, 1.5), (2.25, 2.0), (2.05, 2.35)], AUL), cyl("collar", [0, -.9, 0], 1.42, .5, AUD, round=.5), cyl("collar2", [0, -.2, 0], 1.32, .4, AUD, round=.5), ball("knob", [0, 2.35, 0], [2.0, 1.0, 2.0], AU)], at=P(*p), rotate=aim(tg_, (0, 0, 1))))
    torc = [grp("Torc", th, at=P(-19.5, 8.9, 10.2), rotate=[-24, -10, 0])]
    # ---- the little boat
    q, o = 24., 19.6; oy = 0
    def hull(g, c, dy, y0): return [S("sphere", "port", P(0, y0, -o), P(2*(q+g), dy, 2*(q+g)), c), S("sphere", "star", P(0, y0, o), P(2*(q+g), dy, 2*(q+g)), c, mode="intersect")]
    ends = math.sqrt(q*q-o*o)
    bt = [grp("hull", [*hull(0, AU, 22, 6.4), cyl("sheer", [0, 38, 0], 32.6, 40, AU, axis="z", mode="sub"), grp("inside", [*hull(-.62, AUD, 21, 7.0), box("floor", [0, 1.2-10, 0], [60, 20, 60], AUD, mode="sub")], mode="sub"), box("flat", [0, -5, 0], [80, 10, 80], AU, mode="sub")]),
          grp("benches", [box("bench", [0, 4.0, 0], [.95, .5, 6.0], AUL, repeat=lin(2, 1, 1, 5.2)), box("bench2", [7.4, 4.3, 0], [.95, .5, 3.6], AUL, mirror="x")]),
          rod("mast", (0, 1, 0), (0, 14.4, 0), .52, AU, rd=.5), rod("yard", (-6.4, 9.0, -1.8), (6.4, 11.6, 1.8), .46, AU, rd=.6), rod("sail", (-4.9, 8.75, -1.4), (4.9, 10.75, 1.4), .95, AUL, rd=.9), grp("ties", [cyl("tie", [0, 0, 0], 1.08, .5, AUD, round=.4, repeat=lin(1, 3, 1, 0, 3.4))], at=P(0, 9.7, 0), rotate=aim((9.8, 2.0, 2.8))), ball("masthead", [0, 14.5, 0], 1.5, AUL), cyl("maststep", [0, 1.6, 0], 1.1, .8, AUL, round=.3)]
    oars = [grp("oar", [rod("loom", (0, 6.6, 1.6), (0, .8, 8.6), .36, AU, rd=.5), S("sphere", "blade", [0, 1.05, 8.4], [1.35, .55, 3.4], AUL, rotate=[40, 0, 0])], at=P(x, 0, 0), **{}) for x in (0,)]
    bt.append(grp("Oars", [grp("side", [rod("loom", (0, 6.3, 1.4), (0, .7, 8.5), .38, AU, rd=.5), S("sphere", "blade", [0, 1.10, 8.0], [1.5, .75, 3.6], AUL, rotate=[38, 0, 0])], at=[0, 0, 0], repeat=lin(3, 1, 1, 5.2))], mirror="z"))
    bt += [ball("stem", [ends-.9, 7.2, 0], [1.4, 2.2, 1.1], AUL, mirror="x")]
    boat = [grp("Boat", bt, at=P(12.5, 0, 14.5), rotate=[0, 24, 0])]
    # ---- armlets and coins
    arms = [armlet("Armlet_a", (16.6, .95, 1.0), (0, 40, 0), 4.1, .82, 1), armlet("Armlet_b", (20.4, 3.0, -1.6), (0, 200, 40), 3.6, .72, 0), armlet("Armlet_c", (-6.4, .85, 14.8), (0, 250, 0), 3.7, .78, 0)]
    cz = [(-1.6, .18, 14.6, 0), (.4, .42, 12.6, 9), (3.0, .18, 11.4, 0),  (-3.4, .42, 17.2, -9), (-1.6, .18, 19.0, 0), (4.7, .18, 6.7, 0), (6.7, .42, 8.2, 9), (8.6, .18, 10.0, 0), (10.0, .42, 11.9, 9), (11.6, .30, 13.4, 0), (12.6, .18, 3.4, 0), (20.8, .18, 5.4, 0), (19.0, .42, 7.3, 9), (-10.6, .42, 12.0, 8), (22.6, .42, 7.6, -9)]
    coins = [coin(f"Coin{i}", x, y, z, 1.55, (0, 47*i % 360, t)) for i, (x, y, z, t) in enumerate(cz)]
    u = lambda n, s: [grp(n, s, size=.01)]
    about = ("A hoard spilling from a tipped jar, life size (pot 34 cm, boat 21 cm, torc 20 cm across). Mass: the jar, one turned profile with a true bore, lying on belly and lip; a chip out of the rim. Cut: comb strokes, lines. Added, each a clear piece on its own: a gold boat (two spheres crossed to a pointed hull, hollowed, benches, mast, six oars), a twisted torc with trumpet ends leaning on the pot, a ribbed cup half out of the mouth, three armlets, ten coins that lie flat or lean on one another. "
             "Repeats: strokes, oars, benches, ribs. Not symmetric. The gold pieces are loose.")
    G = mat("gold"); lm = {"Clay": {**mat("ceramic"), "condition": ["chipped"]}, "Gold_boat": G, "Gold_torc": G, "Gold_cup": G, "Gold_armlets": G, "Gold_coins": G}
    parts = {n: {"layers": [f"Gold_{n}"], "joint": "loose"} for n in ("boat", "torc", "cup")}
    return about, tags("treasure", ["gold hoard", "hoard", "pot of gold", "buried treasure", "gold torc", "golden boat", "celtic gold", "loot"], "ground", lm, setting=["tomb", "ruins"], parts=parts), \
        [L("Clay", u("Jar", clay), .85), L("Gold_boat", u("Golden_boat", boat), .3, 1), L("Gold_torc", u("Golden_torc", torc), .3, 1), L("Gold_cup", u("Golden_cup", cup), .3, 1), L("Gold_armlets", u("Golden_armlets", arms), .3, 1), L("Gold_coins", u("Golden_coins", coins), .35, 1)]


# ================================================================= ancient hollow yew
YB, YD, YL, YH = "#7d4833", "#56301f", "#935c43", "#2c1711"; YG = ["#24452a", "#2c5230", "#36603a"]; YC = "#18301e"; ARIL = "#c0302a"
def polar(az, r, y): return np.array([r*sn(az), y, r*cs(az)])
def bough(n, p, d, l, w, c, roll=0, k=8, a=46, sag=14):
    """Flat yew bough: slender sprays set herringbone, k a side (one shape repeated and mirrored), the outer ones shorter, a sharp tip."""
    from people import basis, euler
    z = unit_(d); x = unit_(np.cross([0, 1, 0], z)); y = np.cross(z, x); x, y = x*cs(roll)+y*sn(roll), y*cs(roll)-x*sn(roll)
    def row(m, q, z0, st, a):
        t = unit_([sn(a), -sn(sag), cs(a)]); r = min(.082, st*.46); return rod("spray", P(0, 0, z0), P(t[0]*q, t[1]*q, z0+t[2]*q), r, c, rd=1, repeat=lin(1, 1, m, 0, 0, st), mirror="x")
    h = k//2; st = l*.76/k
    return grp(n, [row(h, w*.58, l*.06+(h-1)*st/2, st, a+4), row(h, w*.42, l*.06+(h+(h-1)/2)*st, st*.92, a-8), rod("tip", (0, -.01, l*.70), (0, -.05, l*.93), .056, c, rd=1), rod("spine", (0, -.015, l*.08), (0, -.015, l*.78), .052, YC, rd=1)], at=P(*p), rotate=euler(np.column_stack([x, y, z])))

@design("celtic/props/plants/tree_yew_ancient")
def tree_yew_ancient():
    rng = random.Random(7); hol = 24                                              # the hollow looks to azimuth 24
    # ---- one bole: core and flutes that run from the roots up into the limbs
    env = lambda y: np.interp(y, [0, .22, .6, 1.1, 1.6, 2.1], [1.10, .84, .68, .60, .60, .66]); sq = lambda p: np.array([p[0]*1.12, p[1], p[2]*.94])
    bole = [turn("core", [(.95, -.1), (.80, .3), (.70, .8), (.66, 1.3), (.66, 1.8), (.55, 2.15), (0, 2.35)], YB)]
    az = [0, 28, 52, 84, 112, 140, 170, 196, 226, 252, 283, 310, 336]
    for i, a in enumerate(az):
        r = (.17, .23, .15, .20, .25, .16)[i % 6]; tw = rng.uniform(-9, 9); f = rng.uniform(1.05, 1.32); pts = []
        for y in (-.05, .16, .5, 1.0, 1.5, 2.0): pts.append((*sq(polar(a+tw*y, env(y)*(f if y < .1 else 1+(f-1)*.45 if y < .3 else 1), y)), r*(1.15 if y < .1 else 1.1 if y < .3 else 1 if y < 1.8 else .85)))
        bole.append(spl(f"flute{i}", pts, (YB, YL, YB, YD)[i % 4], .055))
    # limbs: azimuth, reach, height at the shoulder, height at the end, thickness
    LB = [(92, 2.40, 2.25, 2.20, .27), (148, 2.15, 2.45, 2.75, .23), (205, 2.25, 2.30, 2.30, .25), (268, 2.45, 2.20, 2.05, .28), (322, 1.95, 2.55, 2.70, .22), (38, 1.80, 2.85, 3.00, .20)]
    pads = []
    for i, (a, l, y1, y2, r) in enumerate(LB):
        b = rng.uniform(-14, 14); pts = [(*sq(polar(a, .30, 1.35)), r*1.15), (*sq(polar(a, .72, 1.92)), r), (*polar(a+b*.4, l*.52, y1), r*.74), (*polar(a+b, l*.78, (y1+y2)/2+.10), r*.50), (*polar(a+b*1.2, l, y2), r*.30)]
        bole.append(spl(f"limb{i}", pts, (YB, YL)[i % 2], .10)); pads.append((polar(a+b*1.1, l*.93, y2+.16), (1.75, .55, 1.45), a+b))
        q = polar(a+b*.4, l*.52, y1); e = polar(a-24*(1 if i % 2 else -1), l*.80, y1+.62); bole.append(spl(f"bough{i}", [(*q, r*.55), (*((q+e)/2+[0, .16, 0]), r*.42), (*e, r*.24)], YB, .05))
        if i in (0, 2, 3, 4): pads.append((e+[0, .1, 0], (1.35, .50, 1.2), a-20))
    for i, (a, l, y) in enumerate(((60, .80, 4.05), (185, .95, 3.85), (300, .80, 4.45))):
        e = polar(a, l, y); bole.append(spl(f"leader{i}", [(*polar(a, .22, 1.7), .27), (*polar(a+20, .42, 2.5), .20), (*polar(a+5, l*.7, 3.2), .14), (*e, .07)], YB, .10)); pads.append((e+[0, .02, 0], (1.75, .62, 1.6), a))
    bole += [spl("snag", [(*sq(polar(118, .5, 1.25)), .17), (*sq(polar(116, .95, 1.42)), .13), (*sq(polar(112, 1.22, 1.62)), .085)], YL, .07), ball("burr", P(*sq(polar(-62, .80, .95))), [.34, .44, .34], YL, blend=.08), ball("burr2", P(*sq(polar(168, .78, 1.15))), [.38, .32, .32], YB, blend=.08)]
    # the hollow: a cavity, a tall cleft in front, a narrow one behind it, rolled lips round the front one
    lip = lambda s: spl(f"lip{s}", [(*sq(polar(hol+s*25, 1.05, -.05)), .13), (*sq(polar(hol+s*28, .84, .35)), .125), (*sq(polar(hol+s*25, .78, .85)), .12), (*sq(polar(hol+s*15, .78, 1.35)), .115), (*sq(polar(hol+s*3, .78, 1.68)), .10)], YL, .05)
    bole += [lip(1), lip(-1), grp("hollow", [ball("cavity", [0, .72, 0], [1.02, 2.1, .92], YH), grp("cleft", [S("sphere", "front", [0, .30, .8], [.62, 2.55, 1.9], YH), S("sphere", "back", [.06, .35, -.8], [.34, 1.9, 1.9], YH)], rotate=[0, hol, 0])], mode="sub", blend=.03),
             box("ground", [0, -1, 0], [12, 2, 12], YB, mode="sub")]
    # ---- foliage: flat herringbone boughs, laid from the outside in like shingles, over dark cushions
    core, fr, fruit = [], [], []; k = 0
    for i, (c, sz, a) in enumerate(pads):
        big = sz[0] > 1.5; hi = i >= len(pads)-3; core.append(ball(f"cushion{i}", P(*(c+[0, -.12, 0])), P(sz[0]*.66, sz[1]*.80, sz[2]*.66), YC, rotate=[rng.uniform(-6, 6), a, rng.uniform(-6, 6)]))
        fan = ((0, 80, -80, 178) if hi else (0, 52, -52, 170)) if big else (0, 78, -78)
        for j, t in enumerate(fan):
            t = a+t+rng.uniform(-8, 8); back = abs(fan[j]) > 160; pitch = -(8 if back else rng.uniform(13, 24)); d = np.array([sn(t)*cs(pitch), sn(pitch), cs(t)*cs(pitch)]); l = rng.uniform(1.23, 1.38)*(1 if big else .84)*(1 if j == 0 or hi else .80 if back else .92)
            p = c-np.array([sn(t), 0, cs(t)])*l*.20+[0, .22+.06*(j % 3), 0]
            fr.append(bough(f"bough{k}", p, d, l, l*rng.uniform(.70, .80), YG[k % 3], roll=rng.uniform(-9, 9))); k += 1
            if k % 4: f, u = ((.62, .17), (.74, -.10), (.50, -.20))[k % 3]; fruit.append(ball(f"aril{k}", P(*(p+d*l*f+np.array([cs(t), -.10, -sn(t)])*u+[0, .03, 0])), .135, ARIL))
    about = ("Ancient hollow yew, about 6 m across. Mass: ONE squat bole 2 m thick, a turned core with thirteen flutes blended on to it that spread into the roots and run up into the limbs. Cut: a cavity with a tall cleft in front, rolled bark lips round it, and a narrow slit behind, so that light shows through. "
             "Added: six low limbs that reach out nearly level, side boughs, three leaders, a broken snag, burrs. Crown: flat yew boughs, each one slender spray set herringbone along a spine (two rows, repeated and mirrored, the outer ones shorter); small dark cushions under them. Red arils sit on the boughs. Not symmetric.")
    return about, tags("tree", ["yew", "yew tree", "ancient yew", "hollow tree", "churchyard tree", "sacred tree", "old tree"], "ground", {"Bark": mat("bark"), "Leaf": mat("leaf"), "Fruit": mat("fruit")}, setting=["graveyard", "forest"]), [L("Bark", bole, .9), L("Leaf", core+fr, .75), L("Fruit", fruit, .4)]


# ================================================================= silver relief cauldron (units: dm, group size .1)
AG, AGD, AGL, GT, GTD = "#aeb3b8", "#767c83", "#c6cacd", "#c39a3c", "#8a6722"
PY = 3.02                                                                          # middle of the panels
def wall_r(y): return 3.36+(y-2.0)*.115
def on_wall(x, y, h, inner=False):
    r = wall_r(PY+y)+h; a = x/3.45; return (r*math.sin(a), PY+y, r*math.cos(a))
def st(n, pts, c, sg=1, **k): return spl(n, [(*on_wall(sg*x, y, h), r) for x, y, h, r in pts], c, **k)
def blob(n, x, y, h, size, c, turn_=0, sg=1, **k):
    return ball(n, P(*on_wall(sg*x, y, h)), P(*size), c, rotate=[-6.5, math.degrees(sg*x/3.45), sg*turn_], **k)
def god(kind):
    """Bust in high relief, symmetric in x. kind: 0 bearded, 1 goddess, 2 antlered, 3 moustached."""
    s_, g = [], []; f = kind == 1
    s_ += [blob("chest", 0, -.60, -.02, (1.75, .66, .56), AG), blob("neck", 0, -.36, .05, (.42, .40, .40), AG, blend=.05), blob("scalp", 0, .28, .0, (.88, .84, .50), AGD), blob("face", 0, .12, .10, ((.62 if f else .68), .92, .66), AGL, blend=.03), blob("jaw", 0, -.14, .16, ((.36 if f else .46), .34, .44), AGL, blend=.06)]
    s_ += [st("brow", [(.02, .24, .42, .035), (.13, .315, .42, .040), (.28, .23, .29, .034)], AGL, blend=.02, **MX), st("nose", [(0, .27, .40, .040), (0, .10, .47, .050), (0, .00, .50, .070)], AGL, blend=.03), blob("eye", .155, .165, .36, (.20, .115, .12), AG, 6, **MX), blob("pupil", .155, .165, .425, (.055, .055, .08), AGD, mode="sub", **MX),
           st("mouth", [(0, -.145, .44, .022), (.10, -.150, .41, .020)], AGD, mode="sub", **MX)]
    if f: s_ += [st("lip", [(0, -.185, .42, .035), (.08, -.170, .395, .022)], AGL, blend=.015, **MX)]
    if kind in (0, 2, 3): s_.append(st("moustache", [(.015, -.085, .455, .045), (.16, -.12, .40, .050), (.33, -.20, .26, .040), (.42, -.13, .17, .022)], AG, **MX))
    if kind in (0, 2):
        for i, (x0, x1, y1) in enumerate(((.05, .05, -.58), (.17, .17, -.52), (.27, .32, -.42))): s_.append(st(f"beard{i}", [(x0, -.20, .36-.05*i, .065), (x0*1.05, -.38, .36-.05*i, .062), (x1, y1, .30-.05*i, .045), (x1+.07, y1-.02, .28-.05*i, .025)], AG, **MX))
    # hair: strands combed back from the brow; the goddess has two plaits
    for i, (x, y, dx, dy) in enumerate(((.05, .42, .02, .24), (.15, .40, .07, .22), (.24, .34, .12, .17), (.30, .24, .13, .09))): s_.append(st(f"hair{i}", [(x, y-.02, .34-.05*i, .055), (x+dx*.6, y+dy*.62, .27-.04*i, .074), (x+dx, y+dy, .13, .058)], AG, **MX))
    if f:
        s_ += [st("lock", [(.33, .22, .14, .085), (.42, -.04, .14, .085), (.44, -.34, .20, .080), (.40, -.62, .28, .070), (.36, -.84, .27, .045)], AG, **MX)]
        g += [blob("plait_ring", .41, -.60, .28, (.19, .07, .19), GT, **MX), blob("plait_ring2", .435, -.30, .20, (.21, .07, .21), GT, **MX)]
    else: s_.append(st("side_hair", [(.36, .12, .08, .070), (.43, -.06, .06, .066), (.44, -.24, .05, .050), (.52, -.30, .05, .030)], AG, **MX))
    # torc
    y = -.52; g += [st("torc", [(.09, y-.11, .33, .052), (.24, y-.05, .30, .050), (.36, y+.07, .20, .048), (.38, y+.18, .08, .042)], GT, **MX), blob("torc_end", .075, y-.115, .345, (.13, .15, .15), GT, **MX)]
    # arms and what they hold
    if kind == 1: s_ += [st("arm", [(.78, -.66, .10, .150), (.72, -.86, .20, .130), (.42, -.80, .33, .105), (.16, -.76, .38, .085)], AG, blend=.04, **MX), blob("fist", .12, -.76, .40, (.20, .17, .16), AGL, 0, blend=.02, **MX)]
    else: s_ += [st("arm", [(.74, -.62, .10, .150), (.98, -.56, .12, .125), (1.02, -.26, .14, .100), (.95, -.02, .16, .080)], AG, blend=.04, **MX), blob("fist", .94, .08, .18, (.24, .22, .22), AGL, blend=.02, **MX), st("fingers", [(.85, .10, .285, .012), (1.03, .10, .275, .012)], AGD, mode="sub", **MX), st("cuff", [(.88, -.12, .24, .028), (.98, -.13, .27, .028), (1.09, -.12, .22, .028)], AGL, **MX)]
    if kind == 0: g += [st("wheel", [(.95+.18*cs(a), .40+.18*sn(a), .10, .036) for a in range(0, 361, 30)], GT, **MX), st("spoke", [(.77, .40, .10, .026), (1.13, .40, .10, .026)], GT, **MX), st("spoke2", [(.95, .22, .10, .026), (.95, .58, .10, .026)], GT, **MX), blob("hub", .95, .40, .11, (.12, .12, .13), GT, **MX)]
    if kind == 2: g += [st("antler", [(.20, .56, .16, .060), (.40, .66, .13, .056), (.72, .66, .10, .050), (1.02, .84, .08, .030)], GT, **MX), st("tine1", [(.42, .66, .13, .045), (.46, .86, .09, .024)], GT, **MX), st("tine2", [(.68, .66, .10, .045), (.75, .86, .08, .024)], GT, **MX), st("tine3", [(.62, .66, .10, .042), (.72, .46, .10, .024)], GT, **MX)]
    if kind == 3: s_ += [st("branch", [(.97, .10, .12, .034), (.95, .40, .08, .032), (.86, .78, .06, .026)], AGL, **MX)]; g += [blob(f"leaf{i}", x, y, .08, (.11, .24, .10), GT, a, **MX) for i, (x, y, a) in enumerate(((1.07, .40, -38), (.82, .44, 42), (1.00, .64, -32), (.74, .68, 48), (.83, .84, 8)))]
    return s_, g
def beast(kind, sg=1):
    """A beast in profile, walking to +x (sg -1: to -x). kind: bull, stag, boar, hound."""
    A, B = [], []; q = lambda n, pts, c=AG, **k: A.append(st(n, pts, c, sg, **k))
    J = dict(bull=((-.72, .12, .36), (-.15, .06, .34), (.38, .16, .42), (.72, .36, .29), (.80, .34, .21), (1.05, .04, .125)), stag=((-.68, .06, .30), (-.15, .02, .26), (.34, .10, .32), (.62, .42, .17), (.70, .52, .15), (.98, .38, .075)),
             boar=((-.70, .04, .32), (-.15, .10, .36), (.32, .14, .42), (.62, .06, .32), (.70, .02, .25), (1.10, -.20, .095)), hound=((-.70, .04, .25), (-.15, .00, .21), (.34, .08, .29), (.62, .32, .18), (.68, .36, .165), (1.10, .20, .062)))[kind]
    q("body", [(x, y, -.05 if kind != "hound" else 0, r) for x, y, r in J[:4]]); q("head", [(x, y, .10, r) for x, y, r in J[4:]], AGL, blend=.05)
    t = dict(bull=.12, stag=.085, boar=.10, hound=.085)[kind]; e = -.86; by = J[1][1]-J[1][2]
    lift = .30 if kind in ("stag", "hound") else .12
    q("fore1", [(.42, .0, .14, t*1.7), (.62, -.40, .14, t), (.62+lift*.3, -.62+lift*.4, .14, t*.8), (.74, e+lift*.6, .14, t*.9)], blend=.04); q("fore2", [(.26, -.05, .04, t*1.5), (.20, -.46, .04, t), (.26, e+.05, .04, t*.85), (.35, e+.02, .04, t*.8)], AG, blend=.04)
    q("hind1", [(-.68, .0, .14, t*2.1), (-.66, -.34, .14, t*1.25), (-.90, -.56, .14, t*.85), (-.80, e+.04, .14, t*.85), (-.70, e+.02, .14, t*.8)], blend=.04); q("hind2", [(-.50, -.05, .04, t*1.8), (-.40, -.40, .04, t*1.1), (-.58, -.62, .04, t*.8), (-.48, e+.05, .04, t*.8), (-.38, e+.03, .04, t*.75)], AG, blend=.04)
    hx, hy, hr = J[4]; mx, my, mr = J[5]; ex, ey = hx+(mx-hx)*.32, hy+(my-hy)*.32+hr*.25
    A += [blob("eye", ex, ey, .10+hr*.72, (.10, .085, .10), AGL, 0, sg), blob("pupil", ex, ey, .10+hr*.72+.05, (.035, .035, .06), AGD, 0, sg, mode="sub"), st("mouth", [(mx+mr*.9, my-mr*.35, .15, .014), (mx-mr*.4, my-mr*.30, .10+mr, .014), (mx-mr*2, my-mr*.2, .10+mr*1.1, .012)], AGD, sg, mode="sub")]
    A.append(blob("ear", hx-hr*.55, hy+hr*1.0, .14, (.13, .26, .10), AG, 38 if kind != "bull" else 75, sg))
    # mane cuts
    for i in range(3): u = .15+.3*i; x, y, r = [a+(b-a)*u for a, b in zip(J[2], J[3])]; A.append(st(f"mane{i}", [(x-.10, y+r*.85, r*.42-.05, .020), (x+.02, y+r*.35, r*.90-.055, .028), (x+.05, y-r*.25, r*.95-.055, .020)], AGD, sg, mode="sub"))
    if kind == "bull": B += [st("horn", [(.76, .54, .16, .070), (.96, .66, .16, .060), (1.02, .84, .14, .030)], GT, sg), st("horn2", [(.66, .56, .06, .060), (.60, .74, .06, .050), (.70, .90, .06, .026)], GT, sg)]; q("tail", [(-1.02, .28, .02, .050), (-1.16, .52, .04, .042), (-1.02, .76, .05, .042), (-.84, .74, .06, .085)], blend=.02); q("dewlap", [(.70, .06, .04, .09), (.56, -.24, .03, .07)], blend=.05)
    if kind == "stag": B += [st("beam", [(.62, .62, .12, .046), (.42, .74, .10, .044), (.10, .72, .08, .040), (-.14, .86, .06, .022)], GT, sg), *[st(f"tine{i}", [(x, .73, .09, .036), (x+.06, .91, .06, .020)], GT, sg) for i, x in enumerate((.42, .16))], st("brow_tine", [(.66, .62, .14, .040), (.86, .80, .12, .020)], GT, sg)]; q("scut", [(-.96, .20, .02, .070), (-1.08, .10, .03, .045)], blend=.03)
    if kind == "boar": B += [st("tusk", [(.96, -.18, .22, .034), (1.06, -.06, .23, .030), (1.02, .06, .20, .014)], GT, sg)]; A += [st(f"bristle{i}", [(x, y, .06, .055), (x-.09, y+.22, .04, .022)], AGL, sg) for i, (x, y) in enumerate(((.52, .36), (.34, .50), (.14, .48), (-.06, .42), (-.27, .38), (-.48, .32)))]; q("tail", [(-1.00, .14, .02, .045), (-1.16, .24, .03, .036), (-1.12, .38, .03, .034), (-1.02, .32, .03, .022)], blend=.02)
    if kind == "hound": B += [st("collar", [(.40, .42, .06, .040), (.49, .28, .23, .044), (.58, .08, .15, .040)], GT, sg)]; q("tail", [(-.92, .10, .02, .060), (-1.12, .30, .03, .046), (-1.08, .56, .03, .040), (-.90, .62, .03, .026)], blend=.02)
    return A, B

@design("celtic/props/statues/cauldron_gundestrup")
def cauldron_gundestrup():
    out = [(0, 0), (.90, .01), (1.25, .07), (1.7, .20), (2.2, .41), (2.7, .73), (3.05, 1.07), (3.25, 1.41), (3.35, 1.78), (3.38, 2.15), (3.48, 3.1), (3.60, 4.10)]
    inn = [(0, .22), (.9, .24), (1.5, .38), (2.1, .62), (2.58, .94), (2.90, 1.26), (3.10, 1.62), (3.20, 2.1), (3.30, 3.1), (3.43, 4.10), (3.46, 4.5)]
    ves = [grp("Vessel", [turn("shell", out, AG), turn("ground", [(wall_r(2.0)+.015, 2.0), (wall_r(3.0)+.015, 3.0), (wall_r(4.0)+.015, 4.0)], AGD)])]
    band_ = lambda n, y, h, t, c, **k: grp(n, [cyl("b", [0, y, 0], wall_r(y)+t, h, c, round=.5), cyl("v", [0, y, 0], wall_r(y)-.10, h+.4, AGD, mode="sub")], **k)
    ves += [band_("belt", 2.03, .13, .10, AGL), band_("top_band", 3.98, .13, .08, AGL), grp("Rim", [spl("tube", [(3.55*sn(a), 4.14, 3.55*cs(a), .135) for a in range(0, 361, 15)], AGL)]),
            ball("beading", [0, 1.88, 0], .20, AGL, repeat=rad(80, 3.31)), cyl("joint", [0, 1.60, 0], 5, .5, AGD, mode="seam", blend=.02)]
    ves.append(grp("Straps", [grp("strap", [spl("s", [(0, 2.05, wall_r(2.05)+.02, .085), (0, 3.95, wall_r(3.95)+.02, .085)], AGL), *[ball(f"rivet{i}", P(0, y, wall_r(y)+.10), [.12, .12, .09], AGL) for i, y in enumerate((2.45, 3.02, 3.60))]], repeat=rad(8, 0))], rotate=[0, 22.5, 0]))
    # panels, clockwise from the front: gods and beasts in turn
    gilt = []
    for i, (n, d) in enumerate((("God_wheel", god(0)), ("Bull", beast("bull")), ("Goddess", god(1)), ("Boar", beast("boar", -1)), ("God_antler", god(2)), ("Hound", beast("hound")), ("God_branch", god(3)), ("Stag", beast("stag", -1)))):
        ves.append(grp(n, d[0], rotate=[0, 45*i, 0])); gilt.append(grp(n+"_gilt", d[1], rotate=[0, 45*i, 0]))
    # inside: a scroll per panel, a whirl of three on the floor
    ves.append(turn("bore", inn, AGD, mode="sub"))
    def zi(x, y, h=.0, r=.075): q = 3.20+(y-2.2)*.11-h; return (q*math.sin(x/3.25), y, q*math.cos(x/3.25), r)
    sc = [(-.70+.30*(1-t_/20)*cs(90+t_*34), 3.22+.30*(1-t_/20)*sn(90+t_*34)) for t_ in range(15)]
    ves += [grp("Inner", [grp("scroll", [spl("s", [zi(*q, 0, .080) for q in sc[::-1]]+[zi(-.28, 3.44, 0, .085), zi(0, 3.07, 0, .10), zi(.28, 2.70, 0, .085)]+[zi(-x, 6.14-y, 0, .080) for x, y in sc], AGL), ball("boss1", P(*zi(-.12, 2.68)[:3]), [.30, .30, .20], AGL), ball("boss2", P(*zi(.12, 3.46)[:3]), [.30, .30, .20], AGL)], repeat=rad(8, 0))], rotate=[0, 22.5, 0]),
            grp("Whirl", [grp("arm", [spl("curl", [(0, .27, 0, .10), (.35, .27, .10, .10), (.62, .28, .42, .095), (.55, .30, .78, .085), (.22, .33, .92, .075), (.02, .31, .70, .065), (.18, .29, .56, .055)], AGL)], repeat=rad(3, 0)), ball("hub", [0, .26, 0], [.42, .26, .42], AGL)])]
    u = lambda n, s: [grp(n, s, size=.1)]
    about = ("Silver relief cauldron, .73 m across the rim. Mass: one turned shell, a round bowl under an upright wall, really hollow. Eight panels between riveted straps stand round the wall: four busts of gods in high relief, each modelled as one half and mirrored (one with wheels, a goddess with plaits, one with antlers, one with leafy boughs), and between them four beasts in profile (bull, boar, hound, stag) with cut manes. Own design. "
             "Repeats: straps, beads, inner scrolls, the whirl of three on the floor. Joints: beaded belt, tube rim. Torcs, horns and antlers are gilded.")
    lm = {"Silver": mat("silver"), "Silver_gilt": mat("silver", "gilded")}
    return about, tags("cauldron", ["silver cauldron", "ritual cauldron", "gundestrup cauldron", "celtic cauldron", "relief bowl", "treasure"], "ground", lm, setting=["shrine", "tomb"], sockets={"brew": sock("potion", (0, .335, 0), .64)}), [L("Silver", u("Cauldron", ves), .35, 1), L("Silver_gilt", u("Gilding", gilt), .3, 1)]


# ================================================================= stone warrior
WS, WD, WL = "#989282", "#6b6659", "#aaa493"
@design("celtic/props/statues/statue_warrior_stone")
def statue_warrior_stone():
    from people import SDF, Coat, lens
    # ---- the pillar: body, skirt, legs and the slab behind them are one stone
    body = [box("trunk", [0, 1.07, 0], [.56, .74, .37], WS, round=.8), spl("shoulders", [(0, 1.40, -.01, .165), (.20, 1.365, -.01, .150), (.275, 1.30, 0, .115)], WS, .07, **MX), box("skirt", [0, .665, .005], [.60, .46, .43], WS, round=.55, blend=.05)]
    legs = [box("backing", [0, .36, -.07], [.46, .42, .25], WS, round=.3), spl("leg", [(.135, .52, .02, .105), (.138, .40, .045, .100), (.130, .27, .02, .078)], WS, .02, **MX), ball("foot", [.140, .250, .130], [.150, .115, .310], WS, blend=.02, **MX),
            spl("shoe_line", [(.075, .268, .20, .010), (.14, .306, .165, .010), (.205, .268, .20, .010)], WD, mode="sub", **MX), spl("shin_band", [(.045, .40, .100, .014), (.09, .392, .138, .014), (.14, .388, .148, .014), (.19, .392, .134, .014), (.225, .40, .095, .014)], WL, **MX), spl("shin_band2", [(.055, .335, .070, .014), (.09, .328, .112, .014), (.14, .324, .126, .014), (.19, .328, .112, .014), (.215, .335, .075, .014)], WL, **MX)]
    cloak = [box("cloak", [0, .90, -.150], [.665, 1.16, .20], WS, round=.75, blend=.03), box("hem_cut", [0, .30, -.2], [1, .14, .3], WS, mode="sub", rotate=[0, 0, 2])]
    C = Coat(body); A = []; body.append(spl("upper", [(.292, 1.335, .0, .098), (.346, 1.18, .015, .092), (.350, 1.045, .055, .080)], WS, .045, **MX))
    for i, (a, w) in enumerate(((13, .020), (27, .024), (42, .020), (58, .026))): A.append(C.lay(f"pleat{i}", [(a*.92, .84), (a, .66), (a*1.05, .47)], [w*.55, w, w*1.15], WD, lift=.004, mode="sub", **MX))
    A += [grp("belt", [box("o", [0, 1.0, .002], [.592, .74, .402], WL, round=.8), box("slab", [0, .885, 0], [2, .072, 2], WL, mode="intersect")]), grp("hem", [box("o", [0, .665, .005], [.622, .60, .452], WL, round=.55), box("slab", [0, .478, 0], [2, .046, 2], WL, mode="intersect")])]
    for i, x in enumerate((.05, .145, .235)): A.append(spl(f"fold{i}", [(x*.75, 1.36, -.262, .010), (x*.9, 1.05, -.254, .018), (x*1.05, .70, -.252, .024), (x*1.12, .34, -.250, .030)], WD, mode="sub", **MX))
    A += [spl("cloak_edge", [(.03, 1.525, -.11, .040), (.13, 1.505, .00, .040), (.200, 1.455, .092, .038), (.238, 1.36, .140, .034), (.262, 1.24, .152, .030), (.285, 1.12, .125, .026)], WL, .010, **MX), cyl("brooch", [-.205, 1.425, .135], .058, .05, WL, axis="z", round=.3), cyl("brooch_in", [-.205, 1.425, .162], .036, .03, WD, axis="z", mode="sub"), ball("brooch_boss", [-.205, 1.425, .150], .036, WL)]
    # sword, point down, below the arms
    zs = .222; sw = [grp("blade", [box("flat", [0, .655, 0], [.098, .72, .050], WL), box("edge", [.049, .655, .025], [.040, .80, .040], WL, rotate=[0, 45, 0], mode="sub", **MX), box("point", [.075, .275, 0], [.10, .22, .2], WL, rotate=[0, 0, -24], mode="sub", **MX), box("fuller", [0, .70, .027], [.020, .52, .018], WD, mode="sub")], at=[0, 0, zs+.012]),
          spl("guard", [(0, 1.015, zs+.03, .034), (.055, 1.005, zs+.03, .030), (.092, .965, zs+.03, .026)], WL, .01, **MX), ball("guard_end", [.095, .955, zs+.03], .066, WL, **MX), rod("grip", (0, 1.0, zs+.02), (0, 1.36, zs+.0), .030, WL),
          spl("pommel", [(0, 1.345, zs+.012, .034), (.045, 1.358, zs+.012, .029), (.082, 1.400, zs+.010, .024)], WL, .01, **MX), ball("pommel_end", [.086, 1.412, zs+.010], .060, WL, **MX), ball("pommel_head", [0, 1.395, zs+.012], [.066, .075, .062], WL)]
    # arms: the left lies below, the right across it, hands flat on the chest
    def arm(sg, dz, dy):
        X = lambda *p: (sg*p[0], *p[1:]); c = WS
        up = [spl("fore", [X(.350, 1.045, .055, .082), X(.245, 1.062+dy*.3, .185+dz*.5, .070), X(.06, 1.120+dy*.8, .270+dz, .058), X(-.035, 1.150+dy, .272+dz, .050)], c, .03),
              ball("palm", P(*X(-.095, 1.168+dy, .262+dz)), [.150, .108, .068], c, rotate=[0, sg*-14, sg*-17], blend=.02)]
        for i in range(4): y = 1.198+dy-.027*i; up.append(spl(f"finger{i}", [X(-.095, y-.002, .272+dz, .0165), X(-.172, y+.018, .264+dz, .0155), X(-.222-.012*(i in (1, 2)), y+.032, .234+dz, .0135)], c, .010))
        up.append(spl("thumb", [X(-.060, 1.198+dy, .285+dz, .018), X(-.090, 1.238+dy, .276+dz, .0165), X(-.128, 1.262+dy, .258+dz, .0140)], c, .008))
        q0, q1 = np.array(X(.06, 1.120+dy*.8, .270+dz)), np.array(X(-.035, 1.150+dy, .272+dz)); t = unit_(q1-q0); e = np.array([0, 0, 1.]); e = unit_(e-t*(e@t)); g = np.cross(t, e); m = q0+(q1-q0)*.35
        up.append(spl("cuff", [(*(m+(e*cs(a)+g*sn(a))*.058), .0135) for a in range(0, 361, 30)], WL)); up.append(spl("armring", [(sg*(.349+.097*sn(a)), 1.205, .010+.097*cs(a), .016) for a in range(0, 361, 30)], WL))
        return grp("Arm_"+("left" if sg > 0 else "right"), up)
    arms = [arm(1, .0, .055), arm(-1, .052, -.012)]
    # ---- head: a big calm face, hair combed back in heavy locks, long moustache
    y0 = 1.555; H = .46; W = lambda x, y, z: (x*H, y0+y*H, z*H)
    m = [ball("cranium", P(*W(0, .66, -.05)), P(.66*H, .70*H, .78*H), WS), ball("face", P(*W(0, .44, .08)), P(.58*H, .86*H, .62*H), WS, blend=.03), ball("jaw", P(*W(0, .17, .12)), P(.46*H, .32*H, .46*H), WS, blend=.03), ball("chin", P(*W(0, .06, .27)), P(.20*H, .13*H, .15*H), WS, blend=.02), rod("neck", W(0, -.35, -.06), W(0, .25, -.05), .100, WS, blend=.03)]
    G = SDF(m); z = lambda x, y: float(G.hits([[x*H, y0+y*H, 1.5]], [[0, 0, -1]])[0][0, 2])/H
    fc = [spl("brow", [(*W(.02, .575, z(.02, .575)-.01), .013), (*W(.12, .612, z(.12, .612)-.005), .017), (*W(.22, .590, z(.22, .59)-.012), .015), (*W(.275, .530, z(.275, .53)-.02), .011)], WS, .008, **MX),
          spl("nose", [(*W(0, .60, z(0, .60)-.03), .015), (*W(0, .47, z(0, .47)+.025), .017), (*W(0, .355, z(0, .355)+.060), .024)], WS, .010), ball("wing", P(*W(.048, .335, z(0, .335)+.025)), P(.075*H, .070*H, .10*H), WS, blend=.006, **MX),
          grp("eye", [lens("lid", [0, 0, 0], .052, .026, .034, WL), lens("opening", [0, 0, .014], .042, .017, .030, WD, mode="sub"), ball("ball", [0, 0, -.004], [.062, .034, .036], WL), ball("pupil", [0, 0, .016], [.014, .016, .012], WD, mode="sub")], at=P(*W(.142, .492, z(.142, .492)+.006)), rotate=[0, 17, -3], blend=.004, **MX),
          spl("mouth", [(*W(-.10, .182, z(.10, .182)+.002), .0085), (*W(0, .188, z(0, .188)+.004), .0095), (*W(.10, .182, z(.10, .182)+.002), .0085)], WD, mode="sub"), spl("lower_lip", [(*W(-.07, .150, z(.07, .15)-.008), .009), (*W(0, .145, z(0, .145)-.006), .012), (*W(.07, .150, z(.07, .15)-.008), .009)], WS, .006),
          spl("moustache", [(*W(.012, .268, z(.012, .268)+.012), .017), (*W(.10, .240, z(.10, .24)+.012), .021), (*W(.20, .165, z(.2, .165)+.014), .018), (*W(.265, .060, .235), .014), (*W(.330, .035, .19), .011), (*W(.345, .095, .185), .010)], WL, **MX),
          grp("ear", [ball("shell", [0, 0, 0], [.036, .100, .064], WS), ball("bowl", [.016, .004, .004], [.022, .058, .036], WD, mode="sub")], at=P(*W(.318, .43, -.02)), rotate=[0, -20, -5], **MX)]
    for i, (x, y, zz, xt, yt) in enumerate(((.05, .80, .30, .055, .16), (.155, .775, .275, .16, .12), (.25, .71, .20, .26, .10), (.31, .60, .10, .33, .08))):
        top = 1.045-.075*i-.03*(i == 3); fc.append(spl(f"lock{i}", [(*W(x*.95, y-.03, zz), .021), (*W(x*1.05, y+.10+(top-y-.10)*.4, zz-.06), .031), (*W(x*1.18, top, -.10), .036), (*W((x+xt)*.6, top-.10, -.33+.05*i), .037), (*W(xt*1.12, .68-.03*i, -.46+.075*i), .036), (*W(xt*1.0, .34, -.45+.06*i), .032), (*W(xt*.92, yt-.05, -.40+.05*i), .020)], (WS, WL)[i % 2], .004, **MX))
    fc.append(ball("crown", P(*W(0, .70, -.10)), P(.70*H, .74*H, .80*H), WS))
    # torc: a heavy twisted cable with ball ends
    tq = grp("Torc", [*twist("cable", .172, .030, 111, 429, 9, WL, off=.62, m=60), *[ball(f"end{s}", P(.172*cs(90+s*17), .172*sn(90+s*17), 0), .078, WL) for s in (1, -1)], *[ball(f"collar{s}", P(.172*cs(90+s*27), .172*sn(90+s*27), 0), .060, WL) for s in (1, -1)]], at=[0, 1.522, -.005], rotate=[108, 0, 0])
    # ---- rough plinth in one with the figure; a few old knocks
    pl = [grp("Plinth", [box("block", [0, .11, .015], [.84, .22, .66], WS, round=.06), *[box(f"face{i}", at, [1.4, .9, .5], WS, rotate=r, mode="sub", blend=.006) for i, (at, r) in enumerate((([.16, .10, .592], [-10, 7, 0]), ([-.30, .16, .600], [-4, -9, 3]), ([.12, .10, -.555], [9, 5, 0]), ([-.25, .16, -.56], [4, -8, 0]), ([.668, .10, .10], [0, 82, 7]), ([.68, .16, -.2], [0, 100, 4]), ([-.668, .14, -.02], [0, 96, 7]), ([.555, .24, .50], [-22, 50, 0]), ([-.60, .10, .50], [-12, -47, 0]), ([-.555, .24, -.44], [20, 50, 0]), ([0, .665, .52], [50, 0, 2])))]])]
    nicks = [box("nick1", [.31, .47, .20], [.07, .05, .06], WS, rotate=[30, 20, 40], mode="sub"), box("nick2", [-.325, .70, -.22], [.06, .10, .05], WS, rotate=[10, 40, 15], mode="sub"), box("nick3", [.33, .98, -.23], [.05, .08, .06], WS, rotate=[35, 10, 25], mode="sub")]
    stone = [grp("Figure", [*legs, grp("coat", [*cloak, *body], blend=.0), *A, *nicks]), grp("Sword", sw, at=[0, -.045, 0]), *arms, grp("Head", m+fc), tq, *pl]
    about = ("Stone warrior, 2 m: a pillar figure cut from one block, archaic, with a large head. Mass: rounded trunk, skirt, legs left in low relief before a backing slab, cloak behind. Cut: pleats, cloak folds, eyelids, mouth, blade edges, tilted faces of the rough plinth. "
             "Added in the same stone: long sword point down with forked hilt, the right forearm crossed over the left above it, hands with fingers, twisted torc with ball ends, moustache with curled tips, heavy locks combed back. Mirrored in x but for the arms and the knocks.")
    return about, tags("statue", ["stone warrior", "celtic warrior", "warrior statue", "stone figure", "standing stone", "pillar statue", "idol"], "ground", {"Stone": mat("sandstone", "carved")}, depicts="warrior", setting=["tomb", "ruins"], sockets={"head": {"takes": "head", "at": [0, 1.865, -.04], "size": .415}}), [L("Stone", stone, .9)]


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
