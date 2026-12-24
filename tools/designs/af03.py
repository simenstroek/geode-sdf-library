"""AF03: African small props, shields and weapons.  python tools/designs/af03.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, L
TMP = ROOT / "_scratch/af03"

def R(v): return [round(float(x), 4) for x in v]
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [R(p) for p in pts], "color": c, "blend": blend, "curvature": .9, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "round": k.pop("round", .4), "blend": k.pop("blend", 0), **k}
def lat(n, P, c, **k): return lathe(n, [0, 0, 0], [R(p) for p in P], c, **k)
def interp(P, y):
    for (r0, a), (r1, b) in zip(P, P[1:]):
        if a <= y <= b: return r0+(r1-r0)*(y-a)/(b-a)
    return P[-1][0] if y > P[-1][1] else P[0][0]
def torus(n, at, r, t, c, **k):
    """ring round the y axis, tube radius t"""
    return grp(n, [lathe("o", [0, 0, 0], [R([r-t*.7, -t]), R([r+t*.45, -t*.85]), R([r+t, 0]), R([r+t*.45, t*.85]), R([r-t*.7, t])], c),
                   cyl("i", [0, 0, 0], r-t*.7, t*4, c, mode="sub"),
                   grp("inner", [lathe("p", [0, 0, 0], [R([r-t*.45, -t*.85]), R([r, -t*.6]), R([r, t*.6]), R([r-t*.45, t*.85])], c), cyl("j", [0, 0, 0], r-t, t*4, c, mode="sub")])], at=R(at), **k)
def T(is_, aka, mats, mount="ground", **k):
    return {"schema": 1, "is": is_, "aka": aka, "mount": mount, **k, "layers": {n: (m if isinstance(m, dict) else {"material": m}) for n, m in mats.items()}}

# ============================================================ PART 1
LEA, LEA_D, LEA_L = "#8a4a27", "#4f2712", "#a5633a"
def pouch_cowrie():
    P = [(0, 0), (.10, .002), (.145, .022), (.170, .062), (.174, .110), (.160, .170), (.132, .228), (.096, .284), (.064, .326), (.046, .354), (.048, .378), (0, .384)]
    def on(a, y, d=0): r = interp(P, y)+d; return (r*math.sin(a), y, r*math.cos(a))
    body = [lat("bag", P, LEA),
            ball("sag_l", [-.085, .075, .045], [.19, .14, .17], LEA, blend=.04), ball("sag_r", [.092, .064, .02], [.17, .12, .18], LEA, blend=.04)]
    # folds falling from the tie, uneven
    for i, (a, y1, sw) in enumerate(((-2.6, .22, .1), (-1.9, .19, -.12), (-1.15, .17, .18), (-.55, .23, -.1), (.5, .20, .14), (1.05, .25, -.12), (1.7, .17, .1), (2.5, .21, -.15), (3.14, .2, .1))):
        body.append(spl(f"fold{i}", [(*on(a, .342, .004), .006), (*on(a+sw*.4, (.342+y1)/2+.02, .003), .012), (*on(a+sw, y1, .007), .006)], LEA_D, .016, mode="sub"))
    body.append(spl("slump", [(*on(-1.0, .085, .012), .005), (*on(-.45, .105, .004), .013), (*on(-.15, .14, .012), .004)], LEA_D, .018, mode="sub"))
    # soft pleated mouth: uneven rounded folds flaring from the neck
    mouth = []
    for i, (h, out) in enumerate(((.458, .078), (.446, .072), (.466, .082), (.450, .070), (.462, .080), (.444, .074), (.456, .076))):
        a = i*2*math.pi/7+.22
        q = lambda r, y, da=0: (r*math.sin(a+da), y, r*math.cos(a+da))
        mouth.append(spl(f"lobe{i}", [(*q(.030, .372), .018), (*q(.040, .405), .020), (*q(out*.82, h-.025, .08), .025), (*q(out, h, .12), .017)], LEA_L if i % 2 else LEA, .016))
    mouth = grp("mouth", mouth+[lat("hole", [(0, .385), (.014, .40), (.040, .432), (.060, .462), (.070, .50)], LEA_D, mode="sub", blend=.008)])
    cord_c, cord_d = "#b9854c", "#94602f"
    cord = [torus("tie_a", [0, .358, 0], .055, .0095, cord_c), torus("tie_b", [0, .377, 0], .054, .0095, cord_d, rotate=[5, 0, -4]),
            ball("knot", [.030, .366, .056], [.032, .028, .026], cord_c),
            spl("end_a", [(.030, .362, .058, .0095), (.062, .325, .100, .0095), (.066, .280, .122, .0095), (.084, .232, .138, .0095)], cord_c),
            spl("end_b", [(.030, .364, .058, .0095), (.040, .330, .096, .0095), (.030, .296, .112, .0095)], cord_d),
            ball("end_a_knot", [.085, .228, .139], [.027, .034, .027], cord_d), ball("end_b_knot", [.029, .294, .112], [.026, .032, .026], cord_c),
            spl("loop", [(-.054, .362, 0, .0105), (-.115, .345, .0, .0105), (-.165, .268, .0, .0105), (-.188, .165, .022, .0105), (-.206, .062, .052, .0105), (-.218, .012, .100, .0105),
                         (-.150, .011, .185, .0105), (-.030, .011, .202, .0105), (.085, .011, .196, .0105), (.188, .011, .150, .0105), (.222, .012, .060, .0105), (.170, .011, -.010, .0105), (.130, .015, -.04, .0105)], cord_c),
            spl("loop_back", [(.054, .362, 0, .0105), (.112, .342, -.01, .0105), (.158, .268, -.02, .0105), (.175, .170, -.035, .0105), (.180, .07, -.04, .0105), (.165, .012, -.02, .0105)], cord_d),
            ball("floor_knot", [-.03, .013, .202], [.046, .026, .030], cord_d),
            ball("side_knot_l", [-.161, .278, 0], [.032, .034, .032], cord_d), ball("side_knot_r", [.154, .280, -.018], [.032, .034, .032], cord_c)]
    shells = []
    for i in range(7):
        y = .058+i*.040; dr = (interp(P, y+.012)-interp(P, y-.012))/.024; tilt = math.degrees(math.atan(dr))
        z = interp(P, y)+.001
        shells.append(grp(f"cowrie{i}", [ball("shell", [0, 0, 0], [.031, .043, .024], "#eee4cc"),
                                         ball("slit", [0, 0, .012], [.008, .034, .010], "#6e5334", mode="sub")], at=[0, y, round(z, 4)], rotate=[round(tilt, 1), 0, (-7, 5, -3, 8, -6, 3, -5)[i]]))
    about = ("Mass: a turned soft leather bag, heavy low belly, slumped by two blended lumps. Cut: uneven folds falling from the tie, a slump crease, the open mouth. "
             "Added: seven rounded uneven pleats flaring from the neck, two turns of tie cord with knot and ends, a long carrying cord falling in soft curves to lie round the foot, seven cowries down the front.")
    t = T("pouch", ["cowrie bag", "money bag", "coin pouch", "leather pouch", "medicine bag"], {"Leather": {"material": "leather", "hollow": True}, "Rope": "rope", "Shell": "shell"}, setting=["market"], scale=2)
    return about, t, [L("Leather", body+[mouth], .7), L("Rope", cord, .85), L("Shell", shells, .35)]

BR, BRD, BRL = "#b08d3f", "#6f5522", "#c9a656"
def gold_weights():
    tray = [cyl("plate", [0, .010, 0], .182, .020, "#8f7232", round=.25), torus("rim", [0, .022, 0], .174, .009, BR),
            cyl("ring_line", [0, .02, 0], .145, .012, BRD, mode="seam", blend=.004)]
    def frustum(n, w, h, d, taper, c): return box(n, [0, h/2, 0], [w, h, d], c, cone=taper, round=.04)
    def loop(n, y, ro, c): return grp(n, [cyl("o", [0, 0, 0], ro, .028, c, axis="z", round=.6), cyl("i", [0, 0, 0], ro*.48, .2, c, axis="z", mode="sub")], at=[0, y, 0])
    def bell(n, at, w, h, ry, motif):
        kids = [box("foot", [0, .011, 0], [w*1.06, .022, w*1.06], BRD, round=.1),
                grp("trunk", [frustum("block", w, h, w, .34, BR)], at=[0, .016, 0]),
                box("cap", [0, .016+h, 0], [w*.70, .018, w*.70], BRL, round=.15), loop("loop", .016+h+.030, .030, BR)]
        # raised emblem on each face
        face = []
        zf = w/2*(1-.34*.5)
        tl = -math.degrees(math.atan(w*.17/h))
        if motif == 0:
            face = [torus("coil", [0, 0, 0], .022, .006, BRL, rotate=[90, 0, 0]), ball("dot", [0, 0, 0], .016, BRL)]
        elif motif == 1:
            face = [box("d", [0, 0, 0], [.038, .038, .012], BRL, rotate=[0, 0, 45], round=.1), box("di", [0, 0, .006], [.016, .016, .012], BRD, rotate=[0, 0, 45], mode="sub")]
        else:
            face = [box(f"bar{j}", [0, j*.018-.018, 0], [.044-j*.008, .009, .012], BRL, round=.3) for j in range(3)]
        for a in (0, 90, 180, 270):
            kids.append(grp(f"face{a}", [grp("m", face, at=[0, .016+h*.5, zf-.001], rotate=[round(tl, 1), 0, 0])], rotate=[0, a, 0]))
        return grp(n, kids, at=R(at))
    a = bell("weight_tall", [.025, .016, -.082], .108, .105, 0, 0)
    b = bell("weight_mid", [.100, .016, .030], .088, .078, 0, 1); b["rotate"] = [0, -14, 0]
    c = grp("weight_low", [box("step", [0, .016, 0], [.108, .032, .108], BR, round=.08), box("top", [0, .042, 0], [.080, .024, .080], BRL, round=.1),
                           box("line", [0, .016, 0], [.2, .007, .2], BRD, mode="seam", blend=.004),
                           loop("loop", .080, .033, BR),
                           grp("studs", [ball("stud", [.027, .054, .027], .016, BR)], repeat=rad(4, 0))], at=[-.004, .016, .098], rotate=[0, 10, 0])
    d = grp("weight_house", [box("base", [0, .013, 0], [.100, .026, .100], BRD, round=.08),
                             grp("posts", [cyl("post", [.028, .050, .028], .011, .060, BR)], repeat=rad(4, 0)), cyl("core", [0, .05, 0], .012, .06, BRD),
                             box("roof", [0, .088, 0], [.096, .022, .096], BR, round=.08), box("roof2", [0, .105, 0], [.064, .018, .064], BRL, round=.1),
                             ball("knob", [0, .128, 0], .034, BR), grp("studs", [ball("stud", [.033, .101, .033], .013, BRL)], repeat=rad(4, 0))], at=[-.096, .016, -.004], rotate=[0, -8, 0])
    about = ("Mass: a round brass tray with a rim; on it four weights: two tapered square blocks with loops and raised emblems, a low stepped square with a big loop, "
             "a tiny open house (four posts, stepped roof, knob).")
    return about, T("weights", ["gold weights", "brass weights", "ashanti weights", "akan gold weights", "scale weights"], {"Brass": "brass"}, mount="surface", scale=5), [L("Brass", tray+[a, b, c, d], .32, .85)]

def manillas():
    BZ, BZD, BZL = "#97763c", "#4f3c1a", "#b59552"
    r, t = .090, .0215
    def manilla(n):
        gap = 34  # half angle of the opening, at +z
        kids = [torus("ring", [0, 0, 0], r, t, BZ),
                box("gap", [0, 0, r], [2*r*math.sin(math.radians(gap)), .2, .11], BZ, mode="sub")]
        for s in (-1, 1):
            a = math.radians(s*(gap+2)); tang = (-s*math.cos(a), 0, s*math.sin(a))  # towards the opening
            p = (r*math.sin(a), 0, r*math.cos(a))
            def q(d): return (p[0]+tang[0]*d, 0, p[2]+tang[2]*d)
            kids += [rod(f"flare{s}", q(-.004), q(.012), .0285, BZL, round=.3), rod(f"lip{s}", q(.008), q(.020), .0325, BZ, round=.6),
                     rod(f"band{s}", q(-.030), q(-.020), .0252, BZL, round=.5)]
        for i, deg in enumerate((86, 122, 150, 180, 210, 238, 274)):
            a = math.radians(deg); p = (r*math.sin(a), 0, r*math.cos(a)); tang = (math.cos(a), 0, -math.sin(a))
            if deg in (122, 238): kids.append(rod(f"rib{i}", [p[k]-tang[k]*.006 for k in range(3)], [p[k]+tang[k]*.006 for k in range(3)], t+.0038, BZL, round=.6))
            elif deg == 180: kids.append(grp(f"diamond{i}", [box("d", [0, 0, 0], [.028, .012, .028], BZL, rotate=[0, 45, 0], round=.1), box("di", [0, .004, 0], [.011, .02, .011], BZD, rotate=[0, 45, 0], mode="sub")], at=R((p[0], t-.001, p[2])), rotate=[0, deg, 0]))
            else:
                kids.append(grp(f"chev{i}", [box("a", [0, 0, .008], [.006, .07, .034], BZD, rotate=[0, 40, 0]), box("b", [0, 0, -.008], [.006, .07, .034], BZD, rotate=[0, -40, 0])], at=R(p), rotate=[0, deg, 0], mode="seam", blend=.005))
        return kids
    a = grp("lying", manilla("a"), at=[-.062, t, .018], rotate=[0, 62, 0])
    b = grp("leaning", [grp("turn", manilla("b"), rotate=[0, -128, 0])], at=[.110, .0435, -.030], rotate=[0, 0, -13])
    about = "Mass: two open bronze rings (torus, gap cut). Added: flared end knobs, raised bands and a diamond boss. Cut: chevron grooves. One lies flat, the other rests with one side on it."
    return about, T("manilla", ["manillas", "bracelet money", "bronze bracelets", "arm ring", "trade currency"], {"Bronze": "bronze"}, mount="surface", scale=3), [L("Bronze", [a, b], .3, .85)]

def collar_beaded():
    RED, NAVY, TEAL, YEL, WHT = "#a52f22", "#27356b", "#1f8a82", "#d9a62c", "#e8e0cc"
    n = 7; br = .0102
    def row(i):
        f = i/(n-1); return .094+.072*f, .222-.052*f         # radius, centre y
    lift = -(row(n-1)[1]-row(n-1)[0])+br+.001
    cols = [RED, RED, NAVY, RED, NAVY, RED, WHT]
    beads = []
    def cut_top(c): return box("open", [0, .40+lift, 0], [.150, .24, .1], c, mode="sub")
    for i in range(n):
        ro, cy = row(i); m = int(2*math.pi*ro/(.0138 if i < n-1 else .0215))
        d = br*2 if i < n-1 else br*2.15
        kids = [grp("beads", [ball("bead", [0, 0, 0], [d*.86, d, d], cols[i])], at=[0, round(cy+lift, 4), 0], repeat=rad(m, round(ro, 4), "z"))]
        if i < n-1:
            kids.append(grp("cord", [cyl("o", [0, 0, 0], ro+.0045, .013, cols[i], axis="z"), cyl("i", [0, 0, 0], ro-.0045, .1, cols[i], axis="z", mode="sub")], at=[0, round(cy+lift, 4), 0]))
        beads.append(grp(f"row{i}", kids+[cut_top(cols[i])]))
    # spacer bars across the rows
    def pt(i, deg):
        ro, cy = row(i); a = math.radians(deg); return (ro*math.cos(a), cy+lift+ro*math.sin(a))
    for k, deg in enumerate((270, 214, 326, 152, 28)):
        a, b = pt(0, deg), pt(n-2, deg)
        ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])); ln = math.dist(a, b)+.018
        mid = ((a[0]+b[0])/2, (a[1]+b[1])/2)
        beads.append(box(f"bar{k}", [round(mid[0], 4), round(mid[1], 4), .006], [round(ln, 4), .024, .019], YEL, rotate=[0, 0, round(ang, 1)], round=.2))
        beads.append(box(f"bar_mid{k}", [round(mid[0], 4), round(mid[1], 4), .009], [round(ln+.004, 4), .010, .018], TEAL, rotate=[0, 0, round(ang, 1)]))
        for j in (-1, 1):
            off = (-math.sin(math.radians(ang))*.012*j, math.cos(math.radians(ang))*.012*j)
            beads.append(grp(f"dots{k}_{j}", [ball("dot", [0, 0, 0], .0115, WHT)], at=[round(mid[0]+off[0], 4), round(mid[1]+off[1], 4), .012], rotate=[0, 0, round(ang, 1)], repeat=lin(3 if ln < .06 else 5, 1, 1, .0145, 0, 0)))
    metal = []
    ends = []
    for s in (-1, 1):
        a = (s*.078, row(0)[1]+lift+math.sqrt(row(0)[0]**2-.078**2)); b = (s*.078, row(n-1)[1]+lift+math.sqrt(row(n-1)[0]**2-.078**2))
        metal.append(rod(f"clasp{s}", (s*.0765, a[1]-.012, 0), (s*.0765, b[1]+.010, 0), .0115, "#8a6d3a"))
        ends.append((a[1]+b[1])/2)
    y = ends[0]
    chain = [(-.078, y), (-.052, y+.020), (-.026, y+.030), (0, y+.033), (.026, y+.030), (.052, y+.020), (.078, y)]
    for i, (p, q) in enumerate(zip(chain, chain[1:])):
        mid = ((p[0]+q[0])/2, (p[1]+q[1])/2); ang = math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))
        metal.append(grp(f"link{i}", [cyl("o", [0, 0, 0], .0105, .009 if i % 2 else .014, "#8a6d3a", axis="z", round=.4), cyl("i", [0, 0, 0], .0042, .1, "#8a6d3a", axis="z", mode="sub")], at=R((*mid, 0)), rotate=[0, 0, round(ang, 1)]))
        metal.append(rod(f"wire{i}", (*p, 0), (*q, 0), .0052, "#8a6d3a"))
    for i in range(4):
        metal.append(ball(f"drop{i}", [0, round(y+.022-i*.017, 4), 0], [.013, .021, .011], "#8a6d3a"))
    metal.append(ball("drop_end", [0, round(y-.048, 4), 0], .022, "#8a6d3a"))
    about = ("Mass: a crescent of seven bead rows (rings of repeated beads, centres stepping down so the collar is widest at the front), open at the top. "
             "Added: five striped spacer bars, an outer row of large white beads, two clasp bars and a chain with a hanging tail.")
    return about, T("necklace", ["beaded collar", "collar", "bead necklace", "maasai necklace", "jewellery"], {"Glass": "clear_glass", "Metal": "bronze"}, mount="surface"), [L("Glass", beads, .3), L("Metal", metal, .35, .8)]

def comb_figure():
    W, WD, WL = "#8a4a2a", "#3f1f10", "#a45e36"
    teeth = []
    for i in range(8):
        x = -.0945+i*.027
        teeth.append(spl(f"tooth{i}", [(x*1.04, .004+.0062, 0, .0062), (x*1.03, .075, 0, .0092), (x, .17, 0, .0102), (x, .235, 0, .0108)], W))
    plate = [box("plate", [0, .292, 0], [.222, .128, .030], W, round=.12),
             cyl("waist", [.135, .294, 0], .040, .2, W, axis="z", mode="sub", mirror="x"),
             box("window", [.050, .298, 0], [.040, .052, .2], WD, mode="sub", round=.25, mirror="x"),
             box("band_low", [0, .246, 0], [.3, .007, .06], WD, mode="seam", blend=.005), box("band_low2", [0, .262, 0], [.3, .007, .06], WD, mode="seam", blend=.005)]
    trim = [box("rail", [0, .228, 0], [.212, .020, .038], WL, round=.35),
            box("top_rail", [0, .352, 0], [.176, .020, .037], WL, round=.4),
            grp("nicks", [box("n", [0, .262+.0, .016], [.012, .012, .012], WD, rotate=[0, 0, 45])], repeat=lin(11, 1, 1, .017, 0, 0), mode="sub") ]
    plate += [trim[2]]
    mid = [box("lozenge", [0, .304, .014], [.030, .030, .010], WL, rotate=[0, 0, 45], mirror=None), box("lozenge_in", [0, .304, .019], [.012, .012, .010], WD, rotate=[0, 0, 45])]
    mid[0].pop("mirror")
    neck = [cyl("neck", [0, .372, 0], .020, .046, W), torus("collar1", [0, .366, 0], .022, .0062, WL), torus("collar2", [0, .381, 0], .021, .0062, WL)]
    head = [ball("skull", [0, .446, -.002], [.108, .128, .090], W),
            ball("jaw", [0, .420, .012], [.072, .068, .066], W, blend=.022),
            ball("socket", [.022, .446, .045], [.040, .028, .026], W, mode="sub", blend=.008, mirror="x"),
            spl("nose", [(0, .456, .042, .0055), (0, .436, .048, .0068), (0, .427, .049, .0092)], W, .006),
            ball("eye", [.022, .443, .032], [.030, .018, .022], WL, mirror="x"),
            ball("lid", [.022, .443, .044], [.028, .0052, .012], WD, mode="sub", mirror="x"),
            spl("brow", [(.004, .459, .043, .0048), (.022, .467, .044, .0052), (.040, .456, .033, .0042)], WL, .003, mirror="x"),
            ball("upper_lip", [0, .4135, .043], [.030, .010, .014], WL), ball("lower_lip", [0, .4040, .042], [.026, .010, .014], WL),
            box("mouth", [0, .4088, .052], [.022, .0042, .022], WD, mode="sub")]
    hair = grp("hair", [ball("cap", [0, .462, -.012], [.122, .110, .096], WD),
                        box("face_cut", [0, .430, .060], [.14, .11, .08], WD, mode="sub", round=.6),
                        grp("rows", [cyl("g", [0, .462, -.012], .0042, .14, "#1f0f08", axis="z")], mode="seam", blend=.0001),
                        *[torus(f"row{i}", [0, .462, -.012], .0, .0, WD) for i in range(0)],
                        box("part", [0, .50, -.012], [.005, .06, .14], "#1f0f08", mode="seam", blend=.005),
                        box("part2", [.022, .49, -.012], [.005, .09, .14], "#1f0f08", mode="seam", blend=.005, mirror="x"),
                        box("part3", [.042, .48, -.012], [.005, .09, .14], "#1f0f08", mode="seam", blend=.005, mirror="x")])
    hair["children"] = [c for c in hair["children"] if c["name"] != "rows"]
    extra = [ball("bun", [0, .515, -.012], [.052, .040, .052], WD), torus("bun_tie", [0, .508, -.012], .021, .0058, WL),
             ball("ear", [.055, .438, .000], [.018, .032, .022], W, mirror="x")]
    about = ("Mass: a carved flat grip between two rails with eight long tapering teeth below. Cut: waisted sides, two windows, incised bands and a row of nicks. "
             "Added: lozenge boss, ringed neck, a carved head (brows, lidded eyes, nose, lips, ears, ridged coiffure with a bun). Mirror x.")
    return about, T("comb", ["figure comb", "hair comb", "carved comb", "ashanti comb", "african comb"], {"Wood": "lumber"}, mount="surface", depicts="person", scale=2), [L("Wood", teeth+plate+trim[:2]+mid+neck+head+[hair]+extra, .45)]

def fly_whisk():
    RED, BLUE, GRN, YEL, WHT, BLK = "#a63a2b", "#2f5f9f", "#2f7d55", "#d9a62c", "#e6dcc4", "#2b2b2b"
    BONE = "#dccfae"
    core = [cyl("grip", [0, .215, 0], .0215, .25, "#5a3320")]
    bone = [lat("knob", [(0, .040), (.018, .043), (.031, .058), (.030, .074), (.022, .086), (0, .090)], BONE), lat("cap", [(0, .336), (.027, .338), (.027, .348), (0, .351)], BONE)]
    beads = []
    for i, c in enumerate((BLUE, RED, YEL, GRN, RED, WHT, BLUE, RED, GRN, YEL, RED, BLUE, WHT, RED, GRN)):
        y = .096+i*.0165
        beads.append(grp(f"beadrow{i}", [ball("bead", [0, 0, 0], .0158, c)], at=[0, round(y, 4), 0], rotate=[0, (i % 2)*18, 0], repeat=rad(10, .0222, "y")))
    loop = [spl("loop", [(-.006, .052, 0, .0075), (-.038, .034, 0, .0075), (-.046, .016, 0, .0075), (-.020, .0078, 0, .0075), (.022, .0078, 0, .0075), (.044, .020, 0, .0075), (.030, .036, 0, .0075), (.008, .046, 0, .0075)], "#6e3f27")]
    wrap = [cyl("collar", [0, .372, 0], .030, .046, "#7a4527", round=.2), torus("tie1", [0, .360, 0], .030, .0065, "#b98d5a"), torus("tie2", [0, .384, 0], .030, .0065, "#b98d5a")]
    H1, H2, H3 = "#e3d2a6", "#cbb07a", "#f0e4c2"
    hair = [spl("plume", [(0, .38, 0, .026), (.006, .45, 0, .040), (.030, .53, 0, .050), (.078, .575, 0, .048), (.130, .570, 0, .038), (.175, .525, 0, .028), (.195, .455, 0, .016), (.195, .400, 0, .008)], H1, .0)]
    import random
    rnd = random.Random(7)
    for i in range(26):
        a = i*2.4; rr = math.sqrt((i+.5)/26)
        u, w = rr*math.cos(a), rr*math.sin(a)        # u: up/out across the plume, w: depth
        drop = rnd.uniform(.0, .12)
        pts = [(u*.018, .385, w*.018, .0085),
               (.004+u*.040-.0, .462+u*.012, w*.046, .0100),
               (.040+u*.012, .548+u*.048, w*.066, .0100),
               (.115+u*.028, .570+u*.062, w*.066, .0095),
               (.185+u*.052, .515+u*.040-drop*.3, w*.058, .0082),
               (.205+u*.070, .430-drop*.9+u*.02, w*.050, .0064)]
        if i % 4 == 0: pts = pts[:5]
        hair.append(spl(f"strand{i}", pts, (H1, H2, H3)[i % 3]))
    for i in range(7):   # short locks standing up at the back of the plume
        a = -1.2+i*.4
        hair.append(spl(f"tuft{i}", [(0, .40, math.sin(a)*.02, .009), (-.022+.006*i % .02, .48, math.sin(a)*.045, .0095), (-.010+.012*i, .575+.012*(i % 3), math.sin(a)*.055, .0062)], (H2, H1, H3)[i % 3]))
    about = ("Mass: a turned grip wrapped in rows of coloured beads, a bone pommel and cap, a leather collar with two ties and a wrist loop. "
             "Added: a long plume of horsehair, a soft core under many tapering locks rising and falling over to one side.")
    return about, T("fly_whisk", ["fly whisk", "whisk", "horsehair whisk", "flywhisk", "ceremonial whisk"], {"Wood": "lumber", "Bone": "bone", "Glass": "clear_glass", "Leather": "leather", "Hair": "horsehair"}, mount="held"), \
        [L("Wood", core, .5), L("Bone", bone, .4), L("Glass", beads, .3), L("Leather", loop+wrap, .7), L("Hair", hair, .85)]

def staff_bird():
    W, WD, WL = "#7a4023", "#371b0c", "#9a5a32"
    shaft = [lat("foot", [(0, 0), (.022, .002), (.026, .022), (.025, .055), (.017, .070), (.020, .085), (0, .09)], W),
             cyl("shaft", [0, .54, 0], .0195, .93, W),
             *[torus(f"ring{i}", [0, y, 0], .0215, .0085, WL) for i, y in enumerate((.085, .262, .292, .322, .975, 1.01))]]
    # twisted section
    twist = [cyl("swell", [0, .655, 0], .0245, .61, W, round=.02)]
    for s in range(3):
        pts = []
        for i in range(41):
            y = .34+i*.0158; a = s*2*math.pi/3+(y-.34)*2*math.pi*1.9/.63*1.0
            pts.append((.0262*math.sin(a), y, .0262*math.cos(a), .0085))
        twist.append(spl(f"groove{s}", pts, WD, .002, mode="sub"))
    shaft.append(grp("twist", twist))
    neck = [lat("neck", [(0, .98), (.028, .99), (.024, 1.04), (.027, 1.09), (.034, 1.13), (0, 1.15)], W)]
    head = [ball("skull", [.004, 1.170, 0], [.118, .112, .082], W),
            ball("throat", [.022, 1.128, 0], [.072, .100, .060], W, blend=.022)]
    beak = [spl("beak_up", [(.040, 1.190, 0, .034), (.092, 1.212, 0, .030), (.142, 1.196, 0, .0255), (.174, 1.152, 0, .020), (.182, 1.098, 0, .0135), (.172, 1.052, 0, .0075)], WL, .008),
            spl("beak_low", [(.040, 1.146, 0, .018), (.086, 1.150, 0, .016), (.122, 1.132, 0, .0125), (.140, 1.098, 0, .0075)], WL),
            spl("gape", [(.046, 1.167, .024, .0048), (.095, 1.178, .022, .0048), (.135, 1.168, .020, .0046), (.160, 1.132, .014, .0042), (.170, 1.090, .010, .004)], WD, .002, mode="sub", mirror="z")]
    crest = [spl("crest", [(.020, 1.210, 0, .022), (-.005, 1.250, 0, .024), (-.045, 1.268, 0, .022), (-.088, 1.252, 0, .016), (-.108, 1.215, 0, .008)], W, .008),
             spl("crest_line", [(.008, 1.248, .024, .0048), (-.035, 1.262, .022, .0048), (-.078, 1.250, .017, .0045), (-.100, 1.224, .010, .004)], WD, .002, mode="sub", mirror="z")]
    eyes = [grp("eye", [cyl("o", [0, 0, 0], .0205, .012, WL, axis="z", round=.35), cyl("i", [0, 0, .006], .0135, .012, WD, axis="z", mode="sub"), ball("pupil", [0, 0, .002], [.017, .017, .014], WD)], at=[.024, 1.186, .040], mirror="z")]
    # carved hanging feathers down the back of the neck
    feathers = []
    for i, (x0, y0, x1, y1, r, z) in enumerate(((-.030, 1.170, -.070, 1.030, .019, 0), (-.012, 1.140, -.048, .995, .016, .022), (-.012, 1.140, -.048, .995, .016, -.022), (.006, 1.120, -.012, 1.000, .013, .030), (.006, 1.120, -.012, 1.000, .013, -.030))):
        feathers.append(spl(f"plume{i}", [(x0, y0, z*.7, r*.9), ((x0+x1)/2-.008, (y0+y1)/2, z, r), (x1, y1, z*.9, .0062)], W if i else WL, .004))
        feathers.append(spl(f"quill{i}", [(x0-.008, y0-.015, z+r*.85*(1 if z >= 0 else -1), .0042), (x1+.002, y1+.022, z*.9+r*.55*(1 if z >= 0 else -1), .0042)], WD, 0, mode="sub", **({"mirror": "z"} if z == 0 else {})))
    about = ("Mass: a turned staff with ringed foot and collars; the middle is a swell cut by three twisting grooves. Added: a generous bird head with a long down-curved beak, "
             "a backswept crest, ringed eyes and carved feathers hanging down the neck. Cut: gape, crest and quill lines.")
    return about, T("staff", ["bird staff", "ceremonial staff", "chief staff", "sceptre", "walking staff"], {"Wood": "lumber"}, mount="held", depicts="bird"), [L("Wood", shaft+neck+head+beak+crest+eyes+feathers, .4)]

class Curved:
    """A shield board curved about an upright axis: front surface at z=0 in the middle, radius Rr."""
    def __init__(s, Rr, t, outline, h): s.R, s.t, s.outline, s.h = Rr, t, outline, h
    def z(s, x, d=0): return -s.R+math.sqrt(max(0, (s.R+d)**2-x*x))
    def shell(s, n, d0, d1, c, grow=0, **k):
        return grp(n, [cyl("o", [0, s.h/2, -s.R], s.R+d1, s.h+.4, c), cyl("i", [0, s.h/2, -s.R], s.R+d0, s.h+.6, c, mode="sub"), s.outline(c, grow),
                       box("front_half", [0, s.h/2, .3], [1.4, s.h+.4, .9], c, mode="intersect")], **k)
    def paint(s, n, art, d, c, grow=0, **k): return grp(n, art+[s.shell("clip", -s.t*.5, d, c, grow, mode="intersect")], **k)
def fr(n, x, y, w, h, c, r=0, **k): return box(n, [x, y, 0], [w, h, .5], c, **({"rotate": [0, 0, r]} if r else {}), **k)
def disc(n, x, y, w, h, c, **k): return S("cylinder", n, [x, y, 0], [w, .5, h], c, axis="z", **k)

def shield_zulu():
    CR, BN, DK = "#e8dcc0", "#8a4d28", "#4a2715"
    a, b, cy = .335, .590, .665
    Rc = (a*a+b*b)/(2*a)
    def outline(c, g): return almond("outline", [0, cy, 0], a, b, .9, c, grow=g, mode="intersect", blend=.004)
    s = Curved(.62, .024, outline, 1.35)
    board = s.shell("board", -.024, 0, CR)
    spots = [  # brown patches of the hide
        grp("top", [disc("t1", .0, 1.245, .20, .13, BN), disc("t2", -.05, 1.19, .10, .09, BN, blend=.02), disc("t3", .045, 1.205, .07, .05, BN, blend=.02)]),
        grp("waist_r", [disc("w1", .335, .70, .36, .30, BN), disc("w2", .18, .64, .20, .16, BN, blend=.04), disc("w3", .23, .80, .14, .13, BN, blend=.04), disc("w4", .105, .665, .12, .09, BN, blend=.035)]),
        grp("waist_l", [disc("w1", -.33, .665, .34, .36, BN), disc("w2", -.19, .72, .20, .17, BN, blend=.04), disc("w3", -.215, .56, .15, .16, BN, blend=.04), disc("w4", -.11, .68, .11, .08, BN, blend=.035)]),
        disc("foot", .02, .105, .15, .12, BN), disc("fleck", -.10, .24, .055, .08, BN), disc("fleck2", .14, 1.06, .06, .075, BN)]
    paint = s.paint("patches", spots, .0045, BN)
    holes = []
    laces = []
    for gy in (.925, .405):
        for x in (-.075, .075):
            holes.append(grp(f"slots{gy}{x}", [fr("slot", 0, 0, .088, .030, DK)], at=[x, gy, 0], repeat=lin(1, 6, 1, 0, .050, 0)))
    lace = s.paint("lacing", holes, .012, DK)
    centre = s.paint("centre", [fr("strap", 0, .665, .030, .17, DK), disc("boss_t", 0, .752, .062, .040, DK), disc("boss_b", 0, .578, .062, .040, DK)], .016, DK)
    edge_pts = []
    for side in (1, -1):
        rng = range(0, 25)
        for i in rng:
            t = -1+2*i/24
            y = b*t*side; x = side*(a-Rc+math.sqrt(Rc*Rc-y*y))
            edge_pts.append((x, cy+y, s.z(x, -.012), .011))
    edge = [spl("edge", edge_pts, "#b98d5a")]
    zs = -.040
    stick = [rod("stick", (0, 0, zs), (0, 1.40, zs), .019, "#9a6434", round=.5),
             grp("wraps", [torus("w", [0, 0, 0], .021, .0125, "#5e3620")], at=[0, 1.33, zs], repeat=lin(1, 4, 1, 0, .030, 0)),
             ball("tip", [0, 1.405, zs], [.060, .075, .060], "#6b3a20"), ball("butt", [0, .022, zs], [.046, .044, .046], "#5e3620")]
    about = ("Mass: a pointed-oval cowhide curved round the upright axis, on a long stick running behind it and out at both ends. Trim: brown hide patches, two columns of dark lacing slots in two groups, a centre strap, "
             "all clipped to the curve. Added: stitched rim, wrapped finial.")
    return about, T("shield", ["zulu shield", "cowhide shield", "isihlangu", "hide shield", "african shield"], {"Hide": "rawhide", "Leather": "leather", "Wood": "lumber"}, mount="held"), \
        [L("Hide", [board, paint], .8), L("Leather", [lace, centre, *edge], .65), L("Wood", stick, .5)]

def shield_maasai():
    RD, BK, WH = "#a32d20", "#1f1a18", "#eadfc8"
    a, b = .325, .545; cy = .562
    def outline(c, g):
        return grp("outline", [disc("oval", 0, cy, 2*a+2*g, 2*b+2*g, c), almond("tips", [0, cy, 0], a+.035, b+.012, .9, c, grow=g, mode="intersect", blend=.02)], mode="intersect", blend=.004)
    s = Curved(.50, .024, outline, 1.15)
    board = s.shell("board", -.024, 0, RD)
    # sides: a white half-moon with teeth, a red half-moon inside, black lines
    side = []
    side_k = [disc("moon_line", .345, cy, .44, .66, BK)]
    side_w = [disc("moon", .345, cy, .39, .60, WH)]
    side_r = [disc("inner", .345, cy, .22, .38, RD)]
    for i in range(11):
        t = math.radians(100+i*16)
        x, y = .345+.110*math.cos(t), cy+.190*math.sin(t)
        side_r.append(fr(f"tooth{i}", round(x, 4), round(y, 4), .044, .044, RD, round(math.degrees(t)+45, 1)))
    l1 = s.paint("lines", side_k, .0030, BK, mirror="x")
    l2 = s.paint("moons", side_w, .0058, WH, mirror="x")
    l3 = s.paint("hearts", side_r, .0086, RD, mirror="x")
    l4 = s.paint("waist", [fr("bar", .25, cy, .22, .030, BK), disc("eye", .275, cy, .07, .07, BK)], .0115, BK, mirror="x")
    mid = s.paint("spine", [fr("band", 0, cy, .150, 1.3, BK)], .0100, BK)
    mid2 = s.paint("spine_red", [fr("band", .044, cy, .030, 1.3, RD)], .0125, RD, mirror="x")
    dia = s.paint("diamonds", [grp("d", [fr("d", 0, 0, .042, .042, WH, 45)], at=[0, cy, 0], repeat=lin(1, 13, 1, 0, .078, 0))], .0150, WH)
    edge_pts = []; stitch = []
    def rim(t):
        x = a*math.cos(t); y = b*math.sin(t)
        lim = math.sqrt(max(0, ((a+.035)**2+(b+.012)**2)**2/(4*(a+.035)**2)-y*y))-(((a+.035)**2+(b+.012)**2)/(2*(a+.035))-(a+.035))
        x = math.copysign(min(abs(x), max(0, lim)), x)
        return x, cy+y
    for i in range(73):
        x, y = rim(2*math.pi*i/72)
        edge_pts.append((x, y, s.z(x, -.012), .0165))
    for i in range(44):
        x, y = rim(2*math.pi*(i+.5)/44)
        stitch.append(ball(f"stitch{i}", R((x*1.012, cy+(y-cy)*1.008, s.z(x, -.004))), .030, "#c49a62" if i % 2 else "#a87c48"))
    edge = [spl("edge", edge_pts, "#7a4a28")]
    zs = -.038
    stick = [rod("stick", (0, 0, zs), (0, 1.135, zs), .017, "#8a5a30"), ball("tip", [0, 1.137, zs], .042, "#5e3620"), ball("butt", [0, .020, zs], .040, "#5e3620")]
    about = ("Mass: a broad oval of hide, strongly curved. Painted as thin stepped relief clipped to the curve: a black spine with red stripes and a ladder of white diamonds, mirrored white half-moons with toothed red hearts and black side bars. "
             "Added: thick rim with pale stitches, the grip stick showing above and below.")
    return about, T("shield", ["maasai shield", "painted shield", "oval shield", "warrior shield", "african shield"], {"Hide": {"material": "rawhide", "finish": ["painted"]}, "Leather": "leather", "Wood": "lumber"}, mount="held"), \
        [L("Hide", [board, l1, l2, l3, l4, mid, mid2, dia], .7), L("Leather", edge+stitch, .7), L("Wood", stick, .5)]

def blade(n, P, t, c, at=(0, 0, 0), Rl=.30, **k):
    """A flat blade with a lens cross-section: outline = turned profile P, thickness t in the middle."""
    return grp(n, [lat("outline", P, c), cyl("face_f", [0, (P[0][1]+P[-1][1])/2, -(Rl-t/2)], Rl, P[-1][1]-P[0][1]+.1, c, mode="intersect"),
                   cyl("face_b", [0, (P[0][1]+P[-1][1])/2, Rl-t/2], Rl, P[-1][1]-P[0][1]+.1, c, mode="intersect")], at=R(at), **k)

def spear_leaf():
    ST, STD, STL = "#a3a8ad", "#55595f", "#c2c6ca"
    wood = [rod("shaft", (0, .06, 0), (0, 1.40, 0), .020, "#8a5530", round=.1)]
    P = [(.022, 1.50), (.026, 1.545), (.072, 1.605), (.100, 1.680), (.096, 1.745), (.070, 1.835), (.040, 1.915), (.016, 1.975), (0, 2.005)]
    iron = [lat("butt", [(0, 0), (.008, .02), (.019, .07), (.026, .085), (.025, .11), (0, .112)], STD),
            lat("socket", [(0, 1.36), (.027, 1.362), (.024, 1.40), (.020, 1.46), (.018, 1.53), (0, 1.56)], STD),
            torus("ring_a", [0, 1.372, 0], .027, .009, ST), torus("ring_b", [0, 1.405, 0], .024, .008, ST),
            blade("blade", P, .034, ST),
            spl("midrib", [(0, 1.50, .012, .012), (0, 1.62, .013, .0105), (0, 1.80, .012, .0085), (0, 1.955, .004, .0045)], STL, .006, mirror="z")]
    bind = [grp("wrap", [torus("w", [0, 0, 0], .022, .0095, "#6e3f27")], at=[0, 1.30, 0], repeat=lin(1, 5, 1, 0, .021, 0))]
    about = "Mass: a long plain shaft. Added: iron butt spike, ringed socket, a broad leaf blade (lens section, widest low) with a raised midrib, a leather binding under the socket."
    return about, T("spear", ["leaf spear", "leaf bladed spear", "assegai", "hunting spear", "lance"], {"Wood": "lumber", "Metal": "iron", "Leather": "leather"}, mount="held"), [L("Wood", wood, .55), L("Metal", iron, .38, .8), L("Leather", bind, .75)]


TYPES = {"pouch_cowrie": "clothing", "gold_weights": "trade", "manillas": "trade", "collar_beaded": "jewellery", "comb_figure": "household",
         "fly_whisk": "ceremonial", "staff_bird": "ceremonial", "shield_zulu": "weapons", "shield_maasai": "weapons", "spear_leaf": "weapons"}
PART1 = list(TYPES)

def main(names):
    memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    items = []
    for t in names:
        d = ROOT / "african/props" / TYPES[t] / t
        (d / "candidates").mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / "candidates" / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / "candidates" / f"{nums[t]}.json", "w"), indent=1)
        items.append(f"{d.relative_to(ROOT).as_posix()}:{nums[t]}")
    json.dump(nums, open(memo, "w"))
    return items

if __name__ == "__main__":
    import subprocess
    items = main(sys.argv[1:] or TYPES)
    for it in items:
        d, c = it.split(":")
        r = subprocess.run([sys.executable, "tools/lib.py", "build", d, c], cwd=ROOT, capture_output=True, text=True)
        out = (r.stdout+r.stderr).strip().splitlines()
        print(d.split("/")[-1], c, "|", " | ".join(out[-3:])[:300])
