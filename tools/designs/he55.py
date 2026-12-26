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
    glaze = [grp("Glaze", [turn("band", [(4.05-.0, 7.95), (3.75, 7.96), (3.86, 8.5), (4.10, 8.98), (4.02, 9.12), (3.75, 9.13)] if False else [(3.64, 7.9), (3.86, 8.5), (4.08, 9.0), (3.98, 9.12)], CREAM), turn("bore", [(2.98, 7.5), (3.36, 8.5), (3.69, 9.2)], CREAM, mode="sub")], at=P(mx, 0, mz)),
             grp("Dots", [S("sphere", "petal", [0, 0, 0], [.62, 1.15, .40], CREAM, repeat=rad(16, 4.02))], at=P(mx, 3.65, mz))]
    d, g = churro("dip", [(mx-1.6, 1.9, mz+.9), (mx+.8, 6.2, mz-.7), (mx+2.55, 9.9, mz-1.6), (mx+4.5, 15.2, mz-2.5)], 31, R0, up=40); D += d; G += g
    u = lambda n, s: [grp(n, s, size=.01)]
    about = ("Churros in a paper bag with a clay cup, life size (churros 19 cm long, 2.2 thick). Mass: every churro is a star section, eight ridges run along a core with a slow twist and torn blunt ends; the sugar is a rough crust on their crests. The bag is a pillowed sleeve with a real bore, a pinked mouth and a folded end; the cup is a turned pot with a well. "
             "Repeats: teeth of the mouth, stripes, petals round the belly. Two rows, three and two, lie in the bag; a sixth churro stands in the cup. The chocolate is a socket.")
    lm = {"Churro": mat("dough"), "Sugar": mat("sugar"), "Paper": mat("paper"), "Paper_print": mat("paper", "printed"), "Clay": mat("terracotta"), "Clay_glaze": mat("ceramic", "glazed")}
    return about, tags("churros", ["churro", "fried dough", "street food", "hot chocolate", "sweet snack", "dessert"], "surface", lm, setting=["market", "festival"], sockets={"chocolate": sock("liquid", (mx*.01, .072, mz*.01), .060)}), \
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
    if style == 1: b += [grp("ribs", [box("rib", [0, 0, 0], [.22, 5, 5], AUD, mode="add")], at=[0, 0, 0])] if False else []
    ends = []
    for s in (1, -1):
        a = s*gap/2; ends.append(grp(f"end{s}", [turn("bulb", [(r*.95, -.7), (r*1.15, -.35), (r*1.75, .15), (r*1.80, .5), (r*1.35, .85), (0, .95)], AUL), cyl("collar", [0, -.72, 0], r*1.28, .28, AUD, round=.4)], at=P(R_*cs(a), 0, R_*sn(a)), rotate=[90*s*-1, 0, 0] if False else aim((s*sn(a)*s, 0, -s*cs(a)), (0, 1, 0))))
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
          grp("strap", [spl("handle", [(0, 10.6, 4.9, .52), (0, 10.9, 6.9, .52), (0, 8.4, 7.9, .50), (0, 5.4, 7.0, .50), (0, 3.6, 4.5, .55)], AU, mirror=None) if False else spl("handle", [(0, 10.6, 4.9, .55), (0, 10.9, 6.9, .55), (0, 8.4, 7.9, .52), (0, 5.4, 7.0, .52), (0, 3.6, 4.5, .58)], AU)], size=1)]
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
def bough(n, p, d, l, w, c, roll=0, k=6, a=48, sag=14):
    """Flat yew bough: slender sprays set herringbone, k a side (one shape repeated and mirrored), the outer ones shorter, a sharp tip."""
    from people import basis, euler
    z = unit_(d); x = unit_(np.cross([0, 1, 0], z)); y = np.cross(z, x); x, y = x*cs(roll)+y*sn(roll), y*cs(roll)-x*sn(roll)
    def row(m, q, z0, st, a):
        t = unit_([sn(a), -sn(sag), cs(a)]); r = min(.082, st*.47); return rod("spray", P(0, 0, z0), P(t[0]*q, t[1]*q, z0+t[2]*q), r, c, rd=1, repeat=lin(1, 1, m, 0, 0, st), mirror="x")
    h = k//2; st = l*.76/k
    return grp(n, [row(h, w*.58, l*.06+(h-1)*st/2, st, a+4), row(h, w*.42, l*.06+(h+(h-1)/2)*st, st*.92, a-8), S("sphere", "tip", [0, -.02, l*.80], P(.17, .10, l*.36), c), S("sphere", "spine", [0, -.01, l*.44], P(.10, .10, l*.84), YC)], at=P(*p), rotate=euler(np.column_stack([x, y, z])))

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
            t = a+t+rng.uniform(-8, 8); back = abs(fan[j]) > 160; pitch = -(8 if back else rng.uniform(13, 24)); d = np.array([sn(t)*cs(pitch), sn(pitch), cs(t)*cs(pitch)]); l = rng.uniform(1.30, 1.46)*(1 if big else .84)*(1 if j == 0 or hi else .80 if back else .92)
            p = c-np.array([sn(t), 0, cs(t)])*l*.20+[0, .22+.06*(j % 3), 0]
            fr.append(bough(f"bough{k}", p, d, l, l*rng.uniform(.70, .80), YG[k % 3], roll=rng.uniform(-9, 9))); k += 1
            if k % 4: f, u = ((.62, .17), (.74, -.10), (.50, -.20))[k % 3]; fruit.append(ball(f"aril{k}", P(*(p+d*l*f+np.array([cs(t), -.10, -sn(t)])*u+[0, .03, 0])), .135, ARIL))
    about = ("Ancient hollow yew, about 6 m across. Mass: ONE squat bole 2 m thick, a turned core with thirteen flutes blended on to it that spread into the roots and run up into the limbs. Cut: a cavity with a tall cleft in front, rolled bark lips round it, and a narrow slit behind, so that light shows through. "
             "Added: six low limbs that reach out nearly level, side boughs, three leaders, a broken snag, burrs. Crown: flat yew boughs, each one slender spray set herringbone along a spine (two rows, repeated and mirrored, the outer ones shorter); small dark cushions under them. Red arils sit on the boughs. Not symmetric.")
    return about, tags("tree", ["yew", "yew tree", "ancient yew", "hollow tree", "churchyard tree", "sacred tree", "old tree"], "ground", {"Bark": mat("bark"), "Leaf": mat("leaf"), "Fruit": mat("fruit")}, setting=["graveyard", "forest"]), [L("Bark", bole, .9), L("Leaf", core+fr, .75), L("Fruit", fruit, .4)]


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
