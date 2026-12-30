"""Repair of four weak animals of grow sheet 16. python tools/designs/gr_rep2.py [id ...]"""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
import numpy as np
from animal_kit import (A, R, patch, patches, Head, bounds, inflate, Hide)
from beasts import mark, side
import ev2_b36 as e
B, T = e.B, e.T
MX = dict(mirror="x")


def lift(x, g):
    """Coat colours read dark in the game's light: lift the middle tones, leave blacks and whites."""
    if isinstance(x, list): return [lift(v, g) for v in x]
    if not isinstance(x, dict): return x
    y = {k: (lift(v, g) if k == "children" else v) for k, v in x.items()}
    c = y.get("color")
    if c:
        v = [int(c[i:i+2], 16) for i in (1, 3, 5)]
        if 0x44 < max(v) < 0xee: y["color"] = "#"+"".join(f"{round(255*(q/255)**g):02x}" for q in v)
    return y

def done(about, core, coat, at, size, k=1.0, meat="meat", eyes=(), horn=(), skin=(), extra=(), mat="fur", name="Fur", thick=.06, setting=("farm",), aka=(), g=.75):
    """Feet on y = 0: flesh inside a hollow coat. at, size: the head spot in design units; k: metres per unit."""
    flesh = inflate([x for x in core if "size" not in x or min(x["size"]) > 4*thick], -thick, "#a8443c")
    ls = [(meat.capitalize(), meat, flesh, .6), (name, mat, list(coat), .85), ("Skin", "skin", list(skin), .5), ("Horn", "horn", list(horn), .42), ("Eyes", "obsidian", list(eyes), .12), *extra]
    ls = [(n, m, sh if m == "obsidian" else lift(sh, g), ro) for n, m, sh, ro in ls if sh]
    lo, hi = zip(*[bounds(l[2]) for l in ls]); lo, hi = np.min(lo, 0), np.max(hi, 0)
    off = A([-(lo[0]+hi[0])/2, -lo[1], -(lo[2]+hi[2])/2])
    out = []
    for n, m, sh, ro in ls:
        d = {"name": n, "roughness": ro, "metallic": 0, "shapes": [grp(n, [grp(n+"_m", sh, at=R(off))], size=round(k, 5))], "_tag": {"material": m}}
        if n == name: d["_tag"]["hollow"] = True
        out.append(d)
    tg = {"setting": list(setting), "sockets": {"head": {"takes": "head", "at": R((A(at)+off)*k), "size": round(size*k, 4)}}}
    if aka: tg["aka"] = list(aka)
    return about, out, tg


# ====================================================================== draught horse
def horse_head(c, mz, blaze):
    h = Head(c)
    h.mass(spl("topline", [(0, .08, .10, .155), (0, .07, .34, .140), (0, .015, .64, .098), (0, -.045, .87, .096)], c),
           spl("roman", [(0, .10, .30, .095), (0, .085, .55, .085), (0, .01, .80, .070)], c, .06),
           ball("jowl", [.058, -.11, .24], [.16, .37, .41], c, blend=.07, **MX), spl("under", [(0, -.14, .28, .112), (0, -.12, .55, .078), (0, -.11, .84, .078)], c, .07),
           ball("brow", [.10, .10, .32], [.09, .10, .17], c, blend=.04, **MX), ball("muzzle", [0, -.065, .90], [.25, .22, .23], mz, blend=.055))
    h.mass(patches("blaze", h.coat, [patch("star", (0, .24, .32), (.12, .24, .28)), patch("stripe", (0, .14, .60), (.15, .34, .62)), patch("snip", (0, -.01, .94), (.22, .20, .28))], blaze, .009, blend=.05))
    h.nostril((.068, -.035, .99), 34, (.050, .060), 24, c="#3a1f1c", rim=1)
    h.line("mouth", [(1.0, -.130), (.91, -.142), (.80, -.135)], .012, "#4a2f26", deep=.011)
    h.eye((.118, .085, .34), 66, .060, .046, -12, sink=.10, iris="#1c100a", el=4, brow=.6)
    h.ear((.088, .18, .10), (-4, 14, -16), .30, .15, inner="#6a4a3c")
    return h

@piece("draft_horse")
def draft_horse():
    # Clydesdale, measured on the picture (500 px = 1.80 m at the withers): ground to belly .90 (half the height), body depth .92,
    # head .78 long, held 50 deg nose down, neck rising 55 deg from the shoulder, chest to buttock 2.0 m
    C, D, W, K, H = "#9a4e26", "#7a3a1c", "#f4efe2", "#2a201c", "#8a7460"
    core = [spl("barrel", [(0, 1.31, .55, .40), (0, 1.29, .05, .41), (0, 1.34, -.45, .39), (0, 1.40, -.70, .34)], C),
            spl("topline", [(0, 1.62, .48, .18), (0, 1.50, .02, .19), (0, 1.55, -.40, .22), (0, 1.52, -.75, .26)], C, .14),
            ball("chest", [.17, 1.24, .74], [.40, .60, .42], C, blend=.10, **MX), ball("shoulder", [.25, 1.40, .55], [.32, .68, .46], C, blend=.09, rotate=[22, 0, 0], **MX),
            ball("quarter", [.20, 1.43, -.72], [.46, .66, .68], C, blend=.10, **MX),
            spl("neck", [(0, 1.40, .68, .31), (0, 1.80, .98, .22), (0, 2.12, 1.18, .145)], C, .12),
            spl("crest", [(0, 1.70, .48, .14), (0, 2.02, .80, .14), (0, 2.21, 1.14, .095)], C, .10)]
    legs, low, feet, hoofs = [], [], [], []
    for sx, n in ((1, "l"), (-1, "r")):
        dz = .09*sx
        fz, hz = .66+dz, -.86-dz
        legs += [spl(f"fl_arm{n}", [(sx*.25, 1.30, .64, .175), (sx*.27, .98, .66, .135), (sx*.27, .66, fz, .086)], C, .07),
                 spl(f"hl_thigh{n}", [(sx*.23, 1.36, -.66, .24), (sx*.28, 1.05, -.66, .165), (sx*.28, .70, hz-.10, .090)], C, .08)]
        low += [spl(f"f_cannon{n}", [(sx*.27, .70, fz, .088), (sx*.27, .60, fz+.01, .094), (sx*.27, .46, fz, .078), (sx*.27, .22, fz+.02, .082)], K, .01),
                spl(f"h_cannon{n}", [(sx*.28, .74, hz-.11, .090), (sx*.28, .64, hz-.11, .095), (sx*.28, .44, hz-.05, .078), (sx*.28, .22, hz+.03, .084)], K, .01)]
        for m, x, z in (("f", sx*.27, fz+.02), ("h", sx*.28, hz+.03)):
            hoofs.append(lathe(f"hoof_{m}{n}", [x, 0, z+.03], [[.135, 0], [.128, .04], [.112, .11]], H))
            bell = [lathe("bell", [0, 0, 0], [[.170, .082], [.160, .11], [.112, .20], [.088, .31], [.078, .44]], W)]
            for i, a in enumerate((40, -40, 135, -135)):
                s_, c_ = sn(a), cs(a)
                bell.append(spl(f"lock{i}", [(s_*.040, .36, c_*.040, .052), (s_*.100, .17, c_*.100, .070), (s_*.190, .075, c_*.190, .018)], W, .035))
            feet.append(grp(f"feather_{m}{n}", bell, at=R((x, 0, z))))
    mane = [spl("mane_ridge", [(0, 2.34, 1.22, .060), (0, 2.22, .93, .085), (0, 1.98, .64, .085), (0, 1.77, .44, .040)], K, .04)]
    for i, (y, z) in enumerate(((2.23, 1.06), (2.01, .78), (1.78, .52))):
        mane.append(spl(f"mane{i}", [(.02, y+.03, z, .105), (.16, y-.14, z-.10, .130), (.23, y-.42, z-.18, .018)], K, .075))
    mane.append(spl("forelock", [(0, 2.36, 1.22, .060), (.03, 2.33, 1.40, .055), (.08, 2.14, 1.47, .014)], K, .02))
    tail = [spl("tail", [(0, 1.62, -.96, .085), (0, 1.20, -1.25, .15), (0, .62, -1.22, .035)], K, .02)]
    h = horse_head(C, "#dc9e90", W)
    hd = h.place((0, 2.19, 1.21), (50, 0, 0), .78)
    return done("Draught horse, Clydesdale: tall heavy bay with arched neck, deep chest and round hindquarters, long Roman-nosed head with a white blaze, black mane, tail and lower legs above white feathered feet.",
                core, [*core, *legs, *low, *feet, *hd["coat"], *mane, *tail], (0, 2.30, 1.38), .34, eyes=hd["eyes"], horn=[*hoofs, *hd["horn"]], thick=.08, g=.64,
                aka=["clydesdale", "shire horse", "plough horse", "heavy horse"])


# ====================================================================== highland cow
@piece("highland_cow")
def highland():
    # measured on the picture (510 px = 1.20 m at the back): visible legs .45 (38 %), body depth .75, straight back, head .55 long
    # and held upright (face 70 deg from level), neck short and rising 30 deg, horns 1.3 m from tip to tip
    C, D, LT, MZ, H, HN = "#b5662e", "#a35a2a", "#c2763a", "#dda88a", "#4a382a", "#dcc8a0"
    body = [spl("barrel", [(0, .82, .34, .37), (0, .82, -.05, .375), (0, .83, -.55, .365)], C),
            ball("rump", [0, .86, -.62], [.70, .68, .52], C, blend=.09), ball("shoulder", [0, .90, .34], [.72, .72, .62], C, blend=.10), ball("chest", [0, .76, .55], [.54, .60, .44], C, blend=.10),
            spl("neck", [(0, .92, .50, .28), (0, 1.04, .84, .19)], C, .10), spl("dewlap", [(0, .68, .66, .14), (0, .92, .90, .10)], C, .09)]
    legs, hoofs = [], []
    for sx, n in ((1, "l"), (-1, "r")):
        dz = .05*sx
        legs += [spl(f"leg_f{n}", [(sx*.22, .80, .40, .17), (sx*.23, .40, .43+dz, .105), (sx*.23, .13, .44+dz, .092)], C, .07),
                 spl(f"leg_h{n}", [(sx*.21, .84, -.56, .21), (sx*.23, .46, -.68-dz, .112), (sx*.23, .13, -.63-dz, .090)], C, .08)]
        for m, z in (("f", .45+dz), ("h", -.62-dz)):
            for i, d in enumerate((-.043, .043)):
                hoofs.append(spl(f"hoof_{m}{n}{i}", [(sx*(.23+d), .14, z, .058), (sx*(.23+d*1.2), .052, z+.035, .062)], H, .008))
    locks = []
    for i, (z, y1, c) in enumerate(((.36, .34, D), (.02, .31, C), (-.34, .35, D))):
        locks.append(spl(f"skirt{i}", [(.20, .78, z+.04, .150), (.30, .57, z-.01, .125), (.30, y1+.07, z-.09, .070), (.27, y1-.02, z-.17, .012)], c, .09, **MX))
    locks.append(spl("bib", [(.09, .82, .64, .14), (.12, .58, .73, .11), (.11, .42, .72, .055), (.09, .33, .66, .012)], D, .08, **MX))
    head = [ball("skull", [0, 1.12, .98], [.42, .34, .32], C, blend=.07),
            spl("face", [(0, 1.14, 1.02, .165), (0, .98, 1.11, .130), (0, .88, 1.15, .120)], C, .06),
            ball("jaw", [.085, .94, 1.01], [.19, .28, .22], C, blend=.06, **MX),
            ball("muzzle", [0, .845, 1.165], [.33, .21, .22], MZ, blend=.028), ball("chin", [0, .755, 1.12], [.22, .10, .16], MZ, blend=.035),
            ball("nostril", [.078, .875, 1.27], [.062, .046, .06], "#4a2620", mode="sub", blend=.012, rotate=[0, 0, 25], **MX),
            spl("mouth", [(0, .785, 1.262, .009), (.07, .782, 1.245, .009), (.125, .80, 1.20, .006)], "#6b3a30", .005, mode="sub", **MX)]
    ears = [grp("ear", [ball("flap", [.11, 0, 0], [.27, .16, .10], D), ball("cup", [.13, -.008, .055], [.17, .085, .07], "#c9916c", mode="sub", blend=.012)], at=[.17, 1.12, .93], rotate=[0, -8, -12], blend=.03, **MX)]
    fringe = []
    for i, (x, y1) in enumerate(((-.13, 1.04), (-.066, .99), (0, 1.015), (.066, .985), (.13, 1.045))):
        fringe.append(spl(f"fringe{i}", [(x*.55, 1.28, .99, .062), (x*.95, 1.22, 1.145, .052), (x*1.15, y1, 1.215 if i in (1, 2, 3) else 1.17, .010)], LT if i % 2 == 0 else C, .012))
    horns = [spl("horn", [(.14, 1.24, .95, .072), (.40, 1.23, .96, .060), (.58, 1.31, .98, .042), (.66, 1.55, 1.0, .012)], HN, .0, **MX)]
    tail = [spl("tail", [(0, 1.08, -.82, .05), (0, .92, -.93, .036), (0, .60, -.93, .032)], C, .02), spl("switch", [(0, .66, -.93, .042), (0, .46, -.92, .085), (0, .24, -.91, .014)], D, .015)]
    hs = Hide(head)
    eyes = e.eye(head, (0, 1.09, 1.0), 48, 0, .027, "#1c100a", rim=None, sink=.3)
    return done("Highland cow standing: stocky ginger cattle with a straight back, short legs, broad hanging locks along the belly, a thick fringe over the eyes, broad pink nose and wide horns rising at the tips.",
                body, [*body, *legs, *locks, *head, *ears, *fringe, *tail], (0, 1.25, 1.0), .42, meat="beef", eyes=eyes, horn=[*horns, *hoofs], thick=.07, g=.68,
                aka=["highland cattle", "hairy cow", "scottish cow"])


# ====================================================================== silkie
@piece("silkie_chicken")
def silkie():
    # measured on the picture (645 px = 36 cm; 1 unit = 100 px): legs to belly 1.0, body cushion 2.8 deep and 3.6 long, head 1.25 across
    # under a crest 1.6 wide, neck rising 65 deg, tail cushion up to 4.6
    W, SH, DK, BL, LOBE = "#fbf8f1", "#f0ece2", "#50566a", "#3a3c48", "#5f93b4"
    core = [B("body", (0, 2.45, -.05), (3.0, 2.8, 3.4), W), B("chest", (0, 2.95, .80), (2.15, 2.40, 1.95), W, .55),
            T("neck", [(0, 3.20, .95, 1.02), (0, 3.90, 1.25, .84), (0, 4.45, 1.45, .62)], W, .55),
            T("tail", [(0, 2.80, -.85, 1.25), (0, 3.50, -1.50, .98), (0, 3.95, -1.85, .66)], W, .6)]
    plumes = [B("plume_side", (.45, 3.60, -2.05), (.80, .90, .90), W, .22, **MX), B("plume_top", (0, 4.35, -1.82), (.95, .90, .90), W, .25),
              B("plume_end", (0, 3.75, -2.35), (.80, .85, .80), SH, .22)]
    hc = A([0, 4.55, 1.55])
    head = [B("head", hc, (1.20, 1.16, 1.22), W, .2)]
    crest = [B("crest", (0, 5.35, 1.40), (1.74, 1.28, 1.68), W, .08)]
    for i, (x, y, z, d) in enumerate(((0, 5.77, 1.45, .66), (.45, 5.63, 1.60, .58), (.62, 5.33, 1.30, .56), (.36, 5.57, .95, .58), (0, 5.33, .77, .56), (.34, 5.21, 1.97, .50), (0, 5.45, 2.05, .50))):
        crest.append(B(f"tuft{i}", (x, y, z), d, W, .09, **(MX if x else {})))
    face = patches("darkface", head, [B("f", (0, 4.51, 2.17), (1.30, .74, .80), DK)], DK, .02, blend=0)
    lobes = [B("lobe", (.555, 4.33, 1.77), (.20, .34, .30), LOBE, .03, **MX)]
    wings = [grp("wing", [B("plate", (1.22, 2.85, .0), (.55, 1.45, 2.05), SH, rotate=[-12, 0, 0]),
                          T("tip", [(1.22, 2.80, -.55, .34), (1.10, 2.75, -1.20, .24), (.90, 2.90, -1.72, .06)], SH, .15)], blend=.07, **MX),
             T("wing_line", [(1.50, 2.75, .50, .055), (1.54, 2.45, -.20, .055), (1.34, 2.50, -.95, .03)], "#d8d3c8", .03, mode="sub", **MX)]
    trousers = [B("trouser", (.68, 1.38, .15), (1.15, 1.35, 1.30), W, .28, **MX), T("shank_fluff", [(.70, 1.20, .25, .40), (.76, .55, .38, .27)], W, .15, **MX),
                T("foot_feather", [(.80, .50, .35, .22), (1.18, .24, .42, .15), (1.52, .10, .52, .04)], W, .08, **MX),
                T("foot_feather2", [(.80, .50, .30, .22), (1.12, .24, .08, .15), (1.40, .10, -.10, .04)], SH, .08, **MX)]
    toes = [T("ankle", [(.76, .75, .36, .15), (.77, .16, .42, .14)], DK, .02, **MX)]
    for j, (x, z) in enumerate(((.42, 1.14), (.79, 1.30), (1.17, 1.10), (.55, -.28), (.90, -.22))):
        toes.append(T(f"toe{j}", [(.77, .17, .42, .130), ((x+.77)/2, .17, (z+.42)/2, .105), (x, .075, z, .072)], DK, .03, **MX))
    beak = [T("beak", [(0, 4.53, 2.07, .220), (0, 4.44, 2.46, .140), (0, 4.30, 2.62, .075)], BL, .02)]
    eyes = e.eye(head, hc, 44, 6, .125, "#120a08", sink=.3, rim="#2c2c34")
    comb = [B("comb", (0, 4.83, 2.07), (.36, .22, .28), "#5a4458", .05)]
    return done("White silkie chicken: a round soft cushion of white plumage running up into the tail, a pompom crest, dark face with a small beak and blue ear lobes, short wings, fluffy trousers and dark five-toed feet.",
                core+head, [*core, *plumes, *head, *crest, *wings, *trousers, face], hc+[0, .5, 0], 1.3, k=.056, meat="poultry", mat="feather", name="Feather", eyes=eyes,
                horn=[*beak, *toes], extra=[("Skin_comb", "skin", [*comb, *lobes], .5)], thick=.25, aka=["silkie", "fluffy chicken"], g=.8)


# ====================================================================== striped wild piglet
@piece("boar_piglet_striped")
def piglet():
    # measured on the picture (100 px = 1 unit; 32 cm to the back): ground to belly 2.0 (40 %), body depth 2.6, head 2.3 high and 2.6 long
    # with a short snout, neck level to 30 deg, ears upright 1.3 high
    C, D, CR, P, HF = "#a87542", "#6c4526", "#f2dcae", "#c98a80", "#3c2a20"
    body = [T("barrel", [(0, 3.25, .55, 1.22), (0, 3.30, -.45, 1.34), (0, 3.28, -1.35, 1.20)], C), B("ham", (.55, 3.15, -1.35), (1.25, 1.85, 1.55), C, .3, **MX),
            B("shoulder", (.52, 3.20, .60), (1.20, 1.80, 1.35), C, .3, **MX), T("neck", [(0, 3.45, .80, 1.10), (0, 3.85, 1.65, .98)], C, .4)]
    hc = A([0, 3.95, 2.05])
    head = [B("head_skull", hc, (2.25, 2.10, 2.05), C, .3), B("head_cheek", (.55, 3.50, 2.25), (1.20, 1.15, 1.35), C, .35, **MX),
            T("head_muzzle", [(0, 3.70, 2.55, .82), (0, 3.28, 3.45, .50)], C, .35),
            T("head_jaw", [(0, 3.05, 2.30, .50), (0, 2.90, 3.15, .28)], C, .25)]
    disc = [grp("disc", [B("end", (0, 3.25, 3.55), (1.08, .92, .80), P), box("flat", [0, 3.25, 4.30], [2, 2, 1.0], P, mode="sub", blend=.06)], blend=.08),
            B("nostril", (.22, 3.27, 3.83), (.22, .30, .28), "#4a241e", .03, mode="sub", **MX)]
    mouth = [T("mouthline", [(0, 2.92, 3.42, .045), (.36, 2.98, 3.14, .045), (.66, 3.17, 2.72, .03)], "#4a2a20", .02, mode="sub", **MX)]
    ears = grp("head_ear", [T("shell", [(0, -.2, 0, .55), (0, .35, 0, .52), (0, .80, 0, .30), (0, 1.02, 0, .12)], C),
                          T("cup", [(0, .10, .50, .28), (0, .42, .42, .28), (0, .76, .24, .09)], "#d99c8c", .04, mode="sub")], at=[.74, 4.62, 1.80], rotate=[-4, 20, -30], blend=.14, mirror="x")
    legs, hoofs = [], []
    for sx, n in ((1, "l"), (-1, "r")):
        dz = .22*sx
        legs += [T(f"leg_f{n}", [(sx*.62, 2.85, .70, .52), (sx*.68, 1.60, .82+dz*.6, .30), (sx*.68, .75, .88+dz, .24)], C, .25),
                 T(f"leg_h{n}", [(sx*.62, 3.0, -1.35, .68), (sx*.72, 1.65, -1.70-dz*.6, .32), (sx*.70, .75, -1.50-dz, .24)], C, .3)]
        for m, z in (("f", .90+dz), ("h", -1.48-dz)):
            hoofs += [T(f"hoof_{m}{n}{i}", [(sx*(.69+d), .76, z, .19), (sx*(.69+d*1.4), .53, z+.14, .18)], HF, .02) for i, d in enumerate((-.11, .11))]
    tail = [T("tail", [(0, 3.75, -2.35, .18), (0, 3.30, -2.85, .10), (0, 2.65, -2.90, .09)], C, .08), T("tuft", [(0, 2.80, -2.90, .11), (0, 2.45, -2.90, .17), (0, 2.10, -2.88, .03)], D, .04)]
    under = [*body, *legs]
    F = Hide(body)
    def over(x, z): return A([x, 8., z]), A([0, -1., 0])
    stripes = [mark("stripe_back", F, over, [(0, 1.0), (0, .25), (0, -.55), (0, -1.35), (0, -2.1)], [.04, .13, .14, .13, .04], CR, .025)]
    for sg, n in ((1, "l"), (-1, "r")):
        for k, y in (("hi", 4.02), ("mid", 3.30)):
            zs = (1.05, .60, .15, -.30, -.75, -1.20, -1.65, -2.05)
            stripes.append(mark(f"stripe_{k}{n}", F, side(sg), [(z, y+.05*sn(i*80)-(.2 if i == 7 else 0)) for i, z in enumerate(zs)], [.05, .14, .16, .16, .16, .16, .13, .04], CR, .025))
    belly = patches("pale", under, [B("b", (0, 1.95, -.4), (3.4, 1.35, 3.6), "#d8b886"), B("c", (0, 3.0, 1.7), (1.4, 1.6, 1.0), "#d8b886")], "#d8b886", .018, blend=.1, only=("barrel", "neck"))
    face = patches("chin", head, [B("m", (0, 2.95, 2.9), (2.0, .95, 1.7), "#d8b886"), B("ck", (.95, 3.30, 2.35), (.8, .7, 1.1), "#d8b886", mirror="x")], "#d8b886", .018, blend=.1, only=("head_cheek", "head_jaw"))
    eyes = e.eye(head, hc, 42, 6, .22, "#2c180c", pupil="#0a0604", rim="#4a2e1c", sink=.45)
    return done("Striped wild boar piglet standing: big head with a short snout and pink disc, upright ears, round brown body on thin legs with five long cream stripes along back and flanks.",
                body, [*body, *legs, *head, *disc, *mouth, ears, *tail, belly, face, *stripes], hc+[0, .6, 0], 2.25, k=.063, meat="pork", eyes=eyes, horn=hoofs, thick=.22, g=.75,
                setting=("forest",))


run(__file__)
