"""HE31 Norse showpieces: dragon-head column, coiled dragon column, round stave chapel, carved lychgate, ring palisade, timber gate tower.
Usage: python tools/designs/he31.py [type ...]   (writes candidates/cNN.json; NUM holds the numbers)
`dhead` is a carved dragon head whose jaw opens by an angle; `cone_roof` a round shingled roof; `board_beast` a dragon sawn from a plank;
`log_row` a run of pointed logs; `rounds` a ring of footing stones."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from he30 import *
from beasts import unit
from he27 import eye as carved_eye
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he17 import skirt, gable_roof, dragon, portal, W, WL, WD, G, T1, T2, IV, IR, ST, ST_D
from he12 import poly
from sh05 import stones, beam, M as Mt, tags
from sh07 import clump, GR, walls2
ST_L = "#a5a398"
PINE_ = {"material": "pine", "finish": ["carved"], "hollow": True}; OAKC = {"material": "oak", "finish": ["carved"]}
SHN = {"material": "lumber", "condition": ["weathered"], "hollow": True}; STN = {"material": "granite"}
def out_(n, kids, az, r=0, at=(0, 0, 0), **k):
    """Things made facing +z, set r out from `at` in the direction az (0 front, 90 the +x side)."""
    return grp(n, [grp("out", kids, at=[0, 0, r])] if r else kids, at=list(at), rotate=[0, az, 0], **k)


# ================================================================ dragon head
def dhead(jaw, long=1.0, C=OAK, CL=OAK_L):
    """Looks along +z, skull centre at the origin, about .85 long. Returns (blended masses, details)."""
    g0 = "#3a2316"; zl = lambda z: z if z < .1 else .1+(z-.1)*long; cy, cz = -.105, .115; ja = math.radians(jaw); IVR = "#dcc8a0"
    def J(y, z): dy, dz = y-cy, z-cz; return cy+dy*math.cos(ja)-dz*math.sin(ja), cz+dz*math.cos(ja)+dy*math.sin(ja)
    def jp(pts): return [(x, *J(y, zl(z)), r) for x, y, z, r in pts]
    up = [ball("cranium", [0, 0, 0], [.41, .35, .46], C, blend=.05), spl("snout", [(0, .025, .10, .140), (0, .0, zl(.32), .108), (0, -.005, zl(.52), .098)], C, .05), box("upper_jaw", [0, -.055, zl(.34)], [.25, .12, .44*long], C, round=.6, blend=.04),
          ball("cheek", [.120, -.125, .005], [.20, .33, .32], C, blend=.04, **M)]
    fy, fz = J(-.185, zl(.32))
    low = [spl("jawbone", jp([(.120, -.19, .02, .078), (.100, -.185, .22, .062), (.080, -.175, .40, .052), (.045, -.165, .53, .050)]), C, .03, **M), box("jaw_floor", [0, fy, fz], [.19, .085, .42*long], C, round=.5, blend=.03, rotate=[jaw, 0, 0])]
    nose = [ball("nose", [0, .045, zl(.545)], [.215, .155, .17], C, blend=.025), ball("wing", [.080, .040, zl(.545)], [.125, .125, .15], C, blend=.018, **M)]
    F = Skin2(up+low); Fn = Skin2(up+low+nose); sd = side()
    m = max(1, round(jaw/9)); mouth = grp("mouth", [cyl("corner", [0, cy, cz], .022+.0008*jaw, 1.4, g0, axis="x")]+[grp(f"gape{i}", [box("w", [0, 0, .5], [1.4, .030+.0016*jaw, 1], g0)], at=[0, cy, cz], rotate=[jaw*(i+.5)/m, 0, 0]) for i in range(m)], mode="sub", blend=.010)
    fang = lambda n, p, r: spl(n, [(x, y, z, q) for (x, y, z), q in zip(p, (r, r*.78, .010))], IVR, 0, **M)
    lp = lambda x, y, z: (x, *J(y, zl(z)))
    teeth = [fang("fang_up", [(.088, -.075, zl(.50)), (.096, -.155, zl(.515)), (.092, -.225, zl(.50))], .032), fang("fang_up2", [(.112, -.085, zl(.40)), (.118, -.145, zl(.41)), (.114, -.195, zl(.40))], .025), fang("fang_low", [lp(.092, -.165, .455), lp(.104, -.085, .465), lp(.100, -.020, .455)], .028),
             *[ball(f"molar{i}", [.117+.004*i, -.105, zl(.315-.066*i)], [.040, .070, .055], IVR, **M) for i in range(2)]]
    if jaw > 15: teeth += [fang("fang_low2", [lp(.100, -.155, .35), lp(.108, -.085, .36), lp(.106, -.040, .355)], .024), spl("tongue", [(0, *J(-.13, .12), .052), (0, *J(-.125, zl(.32)), .050), (0, *J(-.09, zl(.47)), .036), (0, *J(-.02, zl(.55)), .014)], "#7a3b2a")]
    lipu = [(0, -.080, zl(.615)), (.070, -.082, zl(.595)), (.115, -.080, zl(.52)), (.128, -.078, zl(.40)), (.140, -.080, zl(.28)), (.172, -.075, .15), (.195, -.105, .060)]
    lipl = [(.195, -.105, .060), (.180, *J(-.140, .14)), (.135, *J(-.145, zl(.26))), (.115, *J(-.140, zl(.42))), (.075, *J(-.135, zl(.54))), (0, *J(-.135, zl(.57)))]
    lip = [spl("lip_up", [(*p, r) for p, r in zip(lipu, (.022, .022, .022, .022, .024, .026, .026))], CL, .008, **M), spl("lip_low", [(*p, r) for p, r in zip(lipl, (.026, .024, .021, .020, .020, .020))], CL, .008, **M)]
    v = look((.155, .045, .115), 64, 10); ec, en = on(F, v, (0, 0)); ang = frame(en, (0, 1, 0)); at = lambda d: R(ec+en*d)
    eyes = [ball("socket", at(.020), [.215, .130, .085], g0, mode="sub", blend=.012, rotate=ang, **M), carved_eye("eye", F, v, (.004, -.006), .078, CL, "#c9a066", g0, tilt=-14, slim=1.05, sink=.10),
            lay("brow", F, v, [(-.150, -.035), (-.095, .030), (-.010, .072), (.080, .078), (.155, .035), (.190, -.040)], [.018, .036, .046, .044, .032, .013], .016, CL, .008, **M)]
    cuts = [*[groove(f"snout_fold{i}", Fn, sd, [(zl(z), .098-.01*i), (zl(z+.022), .050), (zl(z+.004), .010)], .011, g0, .011, **M) for i, z in enumerate((.34, .40))], ball("nostril", [.092, .060, zl(.605)], [.070, .066, .09], g0, mode="sub", blend=.008, **M),
            lay("bridge", Fn, over, [(.0, zl(.47)), (0, zl(.32)), (0, .16), (0, .02)], [.014, .026, .030, .012], .006, CL, .010), volute("cheek_volute", F, sd, (.000, -.115), .082, CL, g0, .05, 1.5, .014, 200, sink=.012, **M)]
    return [*up, *low, *nose], [mouth, *lip, *teeth, *eyes, *cuts]
def lock(n, pts, r, C, w=.013, dirn=(0, 0, 1), **k):
    """Flame of hair through pts with a parting on the side it shows (dirn)."""
    q = [(*p, r*f) for p, f in zip(pts, np.interp(np.linspace(0, 1, len(pts)), (0, .3, .65, 1), (.8, 1.1, .8, .22)))]; d = np.array(dirn, float)
    return [spl(n, q, C, .004, **k), spl(n+"_line", [(*(np.array(p[:3])+d*p[3]*1.04), min(w, p[3]*.5)) for p in q[:-1]], "#3a2316", .002, mode="sub", **k)]


def column_dragon_head():
    C, CL = OAK, OAK_L; R0 = .235
    base = [box("base", [0, .23, 0], [.66, .46, .66], C, bevel=.03), grp("corners", [box("half", [0, 0, .5], [2, 2, 1], CL)], at=[.33, .25, .33], rotate=frame(unit(np.array([1., .95, 1.])), (0, 1, 0)), mirror="xz", mode="sub"),
            grp("base_line", [box("o", [0, .09, 0], [.9, .022, .9], DK), box("i", [0, .09, 0], [.625, 1, .625], DK, mode="sub")], mode="sub")]
    shaft = [lathe("shaft", [0, 0, 0], [[.27, .40], [.27, .46], [.245, .50], [.232, .56], [.232, .84], [.245, .88], [.222, .93], [.212, 1.05], [.205, 1.25], [.205, 1.45], [.212, 1.65], [.225, 1.85], [.235, 2.05], [.235, 2.55]], C),
             *[cyl(f"roll{i}", [0, y, 0], r, .062, CL, round=.7) for i, (y, r) in enumerate(((.515, .280), (.885, .272)))]]
    # a two-strand ring plait right round the shaft
    Rb = .232; U = 2*math.pi*Rb; m = 8; xs = np.linspace(-U/2, U/2, m*7+1); a = .100; f = lambda s: [(x, .70+s*a*math.sin(math.pi*m*(x/U+.5)), .029) for x in xs]
    put = lambda u, v, h: ((Rb-.004+h)*math.sin(u/Rb), v, (Rb-.004+h)*math.cos(u/Rb))
    plait = ribbons("plait", [f(1), f(-1)], put, CL, [cyl("planed", [0, .70, 0], Rb+.024, .5, CL)], gap=.30)
    flutes = [grp("flutes", [spl("f", [(0, 1.02, .222, .010), (0, 1.12, .216, .020), (0, 1.40, .212, .020), (0, 1.62, .222, .010)], DK)], repeat=rad(10, .0001), mode="sub")][:0]
    mass, det = dhead(5, 1.05, C, CL); s = 1.12; pitch = 52; hy, hz = 2.13, .185
    head = grp("Head", [*mass, *det], at=[0, hy, hz], rotate=[pitch, 0, 0], size=[s]*3, blend=.03)
    ca, sa = math.cos(math.radians(pitch)), math.sin(math.radians(pitch)); hp = lambda x, y, z: (s*x, hy+s*(y*ca-z*sa), hz+s*(y*sa+z*ca))
    # mane: three rows of flames that sweep back round the neck and hang down
    mane = []
    for j, (y0, a0, ln, r, m_) in enumerate(((2.42, 96, .72, .058, 4), (2.28, 58, .60, .056, 4), (2.06, 46, .62, .050, 3))):
        for i in range(m_):
            az = a0+i*(26 if j else 24); q = []
            for t in np.linspace(0, 1, 6):
                w = math.radians(az+34*math.sin(t*2.4)+10*t); rr = R0+.030+.045*math.sin(math.pi*min(1, t*1.1))+(.012 if j == 1 else 0); q.append((rr*math.sin(w), y0-ln*(t**1.15)-.03*i*(j > 0), rr*math.cos(w)))
            if az+34 > 178: continue
            w = math.radians(az+22); mane += lock(f"mane{j}_{i}", q, r, C if (i+j) % 2 else CL, .014, (math.sin(w), 0, math.cos(w)), **M)
    mane += lock("mane_back", [(0, 2.45, -.25), (0, 2.25, -.285), (0, 2.0, -.285), (0, 1.78, -.262), (0, 1.60, -.235)], .062, CL, .015, (0, 0, -1))
    # forelock and swept ears against the capital
    ear = grp("ear", [spl("shell", [(.15, 2.24, .16, .055), (.235, 2.36, .13, .062), (.285, 2.47, .07, .045), (.300, 2.575, .01, .014)], C), spl("cup", [(.190, 2.28, .205, .014), (.262, 2.37, .178, .030), (.305, 2.47, .112, .018)], DK, .005, mode="sub")], **M)
    top = lock("forelock", [hp(0, .16, -.10), hp(0, .20, .02), hp(0, .185, .13), hp(0, .150, .22)], .050, CL, .013, (0, .8, .6))+lock("forelock_s", [hp(.075, .16, -.10), hp(.095, .185, .0), hp(.090, .165, .10), hp(.060, .140, .17)], .042, C, .012, (0.3, .75, .6), **M)
    cap = [box("neck_block", [0, 2.50, 0], [.50, .10, .50], C, bevel=.03), box("capital", [0, 2.68, 0], [.70, .28, .70], C, bevel=.035), grp("cap_line", [box("o", [0, 2.60, 0], [.9, .022, .9], DK), box("i", [0, 2.60, 0], [.665, 1, .665], DK, mode="sub")], mode="sub"),
           box("split", [.13, 2.70, .35], [.012, .5, .05], DK, mode="sub"), box("split_side", [.35, 2.70, -.09], [.05, .5, .012], DK, mode="sub", mirror="x")]
    about = ("One tall timber: square foot with its corners hewn off, round shaft, square capital. Mass: the shaft is a lathe that swells into a neck; a dragon's head blends into it below the capital and looks down along its snout. Cut: closed mouth line, eye sockets, nostrils, snout folds, partings in the mane, a line round foot and capital. "
             "Carved: a two-strand plait goes right round the shaft between two rolls, over and under. Mane, ears and head mirrored in x.")
    return about, tags("column", ["dragon column", "carved pillar", "wooden column", "dragon post", "viking pillar"], "ground", {"Wood": OAKC}, depicts="dragon", style=["dragon"], setting=["town", "palace"]), [L("Wood", [*base, *shaft, plait, head, *mane, ear, *top, *cap], .65)]


def column_serpent_coiled():
    C, CL, CD = OAK, OAK_L, OAK_D
    base = [box("base", [0, .19, 0], [.70, .38, .70], CD, bevel=.035), grp("base_line", [box("o", [0, .09, 0], [.9, .022, .9], DK), box("i", [0, .09, 0], [.665, 1, .665], DK, mode="sub")], mode="sub"), cyl("base_roll", [0, .415, 0], .31, .09, CD, round=.6)]
    cap = [box("capital", [0, 2.65, 0], [.74, .30, .74], CD, bevel=.035), box("neck_block", [0, 2.47, 0], [.50, .10, .50], CD, bevel=.04), grp("cap_line", [box("o", [0, 2.565, 0], [.9, .022, .9], DK), box("i", [0, 2.565, 0], [.705, 1, .705], DK, mode="sub")], mode="sub")]
    core = [cyl("core", [0, 1.42, 0], .155, 2.1, CD), cyl("flutes", [0, 1.42, 0], .028, 1.90, DK, mode="sub", repeat=rad(10, .160))]
    # the body winds up the post: tail at the foot, neck in front under the capital
    T0, T1_ = 0., 2.30*360; end = 78; H0, H1 = .53, 1.97; rh = .215
    def P(t):
        t = min(max(t, 0), 1); az = math.radians(end-(1-t)*T1_); y = H0+(H1-H0)*(t*.90+.10*t*t); return np.array([rh*math.sin(az), y, rh*math.cos(az)])
    def rad_(t): return float(np.interp(t, (0, .12, .35, .7, .9, 1), (.034, .070, .118, .138, .130, .120)))
    def fr(t):
        k = unit(P(t+.01)-P(t-.01)); p = P(t); o = unit(np.array([p[0], 0, p[2]])); u = unit(np.cross(k, o)); u = u if u[1] > 0 else -u; o = np.cross(u, k); o = o if o@p > 0 else -o
        return p, k, o, u
    ts = np.linspace(0, 1, 44); body = [spl("body", [(*P(t), rad_(t)) for t in ts], C)]
    def along(t, a, q):  # a: angle on the tube, 0 outward, 90 up
        p, k, o, u = fr(t); a = math.radians(a); return p+(o*math.cos(a)+u*math.sin(a))*q*rad_(t)
    tb = np.linspace(.10, 1, 36)
    lines = [spl("belly_line", [(*along(t, -14, 1.01), .014) for t in tb], DK, .003, mode="sub"), *[spl(f"scute{i}", [(*along(t, a, 1.03), .0115) for a in (-18, -48, -80)], DK, .002, mode="sub") for i, t in enumerate(np.linspace(.15, .98, 30))]]
    fins = []
    for i, t in enumerate(np.linspace(.10, .97, 24)):
        r = rad_(t); a = along(t, 38, .85); b = along(t-.006, 41, 1.22); c = along(t-.020, 48, 1.58); fins.append(spl(f"fin{i}", [(*a, r*.36), (*b, r*.27), (*c, .010)], CL, .004))
    tail = [spl("tail", [(*P(0), .030), (*(P(0)+[.075, .03, -.01]), .030), (*(P(0)+[.13, .10, -.03]), .024)], C, .01)][:0]
    p0 = P(0); az0 = math.degrees(math.atan2(p0[0], p0[2])); tail = [out_("tail_curl", [curl_disc("c", .085, C)], az0-14, .255, at=(0, .565, 0))]
    # head: out over the shoulder of the last coil, jaws wide
    mass, det = dhead(27, .84, C, CL); pe, ke, oe, ue = fr(1.0); hc = np.array([.135*math.sin(math.radians(84)), 2.255, .135*math.cos(math.radians(84))]); s = 1.02; yaw = 84; pit = 8
    neck = [spl("neck", [(*P(.955), rad_(.95)), (*P(1), .110), (*(P(1)+np.array([-.05, .11, .03])), .118), (*(hc+[-.05, -.05, .0]), .125), (*hc, .13)], C, .02)]
    fl = []
    for i, (a, b, c, d, r) in enumerate((((.10, .12, -.02), (.17, .20, -.12), (.20, .22, -.25), (.20, .30, -.36), .046), ((.17, .05, -.06), (.25, .09, -.17), (.27, .07, -.29), (.26, .13, -.40), .048), ((.17, -.05, -.06), (.265, -.05, -.16), (.29, -.09, -.27), (.27, -.05, -.38), .047), ((.15, -.17, -.05), (.235, -.20, -.14), (.26, -.26, -.24), (.24, -.25, -.34), .043))):
        fl += lock(f"flame{i}", [a, b, c, d], r, CL if i % 2 else C, .013, (.75, .2, .62), **M)
    fl += [spl("horn", [(.085, .13, .02, .040), (.125, .205, -.06, .036), (.150, .235, -.17, .028), (.150, .225, -.27, .011)], "#dcc8a0", .006, **M), *[spl(f"beard{i}", [(.075-.02*i, -.235-.055*i, .14+.10*i, .030), (.080-.02*i, -.300-.055*i, .11+.10*i, .024), (.070-.02*i, -.345-.055*i, .05+.10*i, .010)], CL, .005, **M) for i in range(2)]]
    head = grp("Head", [*mass, *det, *fl], at=R(hc), rotate=[pit, yaw, 0], size=[s]*3, blend=.02)
    # two legs grip the post, a small folded wing lies behind each shoulder
    def leg(n, y, az, h):
        pol = lambda a, y, r: (r*math.sin(math.radians(a)), y, r*math.cos(math.radians(a))); out = [spl(n+"_thigh", [(*pol(az, y, .20), .075), (*pol(az+16*h, y-.08, .265), .070), (*pol(az+30*h, y-.19, .270), .048)], C, .015), spl(n+"_shin", [(*pol(az+30*h, y-.19, .270), .046), (*pol(az+14*h, y-.27, .245), .038), (*pol(az+2*h, y-.33, .215), .044)], C, .010)]
        for i, d in enumerate((-17, 0, 17)): out.append(spl(f"{n}_toe{i}", [(*pol(az+2*h, y-.33, .215), .032), (*pol(az+d-4*h, y-.375, .222), .030), (*pol(az+d*1.3-6*h, y-.425, .200), .024), (*pol(az+d*1.35-6*h, y-.455, .175), .010)], CL, .004))
        return out+[spl(f"{n}_line{i}", [(*pol(az+(16+d)*h, y-.01, .335), .010), (*pol(az+(27+d)*h, y-.09, .345), .015), (*pol(az+(33+d)*h, y-.19, .320), .010)], DK, .002, mode="sub") for i, d in enumerate((-9, 3))]
    legs = leg("fore", 1.70, 2, 1)+leg("hind", 1.05, 50, -1)+leg("back", 1.40, 215, 1)
    about = ("A post with a dragon wound round it, carved from one timber. Mass: square foot and capital, a thin fluted core, and one tapering coil that rises two and a third turns from the curled tail to the neck; it stands well free of the core, so that the turns read. The head looks out over the front corner with wide jaws. "
             "Cut: belly line and scutes along the coil, mouth, eyes, partings of the mane. Added: a row of back fins, horns, flame locks, three clawed legs that grip the post. Not symmetric; only the head is mirrored.")
    return about, tags("column", ["dragon column", "serpent column", "carved pillar", "coiled dragon", "snake pillar", "wooden column"], "ground", {"Wood": OAKC}, depicts="dragon", style=["dragon"], setting=["town", "palace"]), [L("Wood", [*base, *cap, *core, *body, *lines, *fins, *tail, *legs, *neck, head], .65)]
def curl_disc(n, r, c, d=.05, turns=1.4, start=0, hand=1, w=None):
    from he01 import curl
    return curl(n, (0, 0, 0), [0, 0, 0], r, d, c, DK, turns=turns, w=w or max(.011, r*.16), start=start, hand=hand)


# ================================================================ building parts
def cone_roof(n, r, h, y0, x=0, z=0, m=7, seg_=22, tip=.03, t=.055, k0=0):
    """Round shingled roof: one lathe per course, its lower lip free, joints as radial seams staggered from course to course."""
    out = []; q = h/m; a = lambda y: tip+(r-tip)*(1-y/h)
    for i in range(m):
        c = T1 if i % 2 else T2; y = i*q; nn = max(6, round(seg_*(a(y)/r)**.6)); lo = a(y)
        crs = [lathe("course", [0, 0, 0], [[max(.01, lo-.16), y-.012], [lo+t-.008, y-.0115], [lo+t, y-.010], [lo+t+.002, y+.024], [lo+t-.004, y+.032], *[[a(y+q)+.010+(lo+t-.012-a(y+q)-.010)*(1-f), y+.036+(q-.016)*f] for f in (.05, .33, .66, 1)]], c),
               grp("joints", [box("j", [0, y+q*.4, 0], [.014, q*1.3, .8], G, repeat=rad(nn, a(y+q*.5)))], rotate=[0, 0 if i % 2 else 180/nn, 0], mode="seam", blend=.018)]
        out.append(grp(f"course{i}", crs))
    return grp(n, out, at=[x, y0, z])
def rounds(n, r, y0, rows, h, m, x=0, z=0, d=.26, seed=1, core=True):
    """Courses of footing stones round a circle; each course is two repeated stones."""
    rng = random.Random(seed); out = [cyl(n+"_core", [0, y0+rows*h/2-.01, 0], r-.03, rows*h-.02, ST_D)] if core else []; w = 2*math.pi*r/m
    for j in range(rows):
        for i in range(2):
            c = (ST, ST_L, ST_D, "#86857a")[(i*2+j+rng.randrange(2)) % 4]
            out.append(grp(f"{n}{j}{i}", [box("stone", [0, y0+h*(j+.5)+rng.uniform(-.008, .008), 0], R([w*(1.12 if i else .84), h*rng.uniform(.93, 1.04), d*rng.uniform(.9, 1.1)]), c, round=.32, repeat=rad(m//2, r))], rotate=R([0, 360/m*(i+.5*(j % 2))+7*j, 0])))
    return grp(n, out, at=[x, 0, z])
def slit(n, w, h, d=.10, c=WL):
    """Small framed window facing +z, its frame half sunk in the wall: dark behind a cross of bars."""
    return grp(n, [box("frame", [0, 0, 0], [w+.13, h+.13, d], c, bevel=.015), box("hole", [0, 0, .03], [w, h, d], "#231711", mode="sub"), box("bar_v", [0, 0, .015], [.028, h, .03], c), box("bar_h", [0, h*.08, .015], [w, .028, .03], c), box("sill", [0, -h/2-.075, .02], [w+.20, .05, d+.04], c)])
def staves(n, r, y0, y1, m, x=0, z=0, c=W): return grp(n, [cyl("wall", [0, (y0+y1)/2, 0], r, y1-y0, c), box("joints", [0, (y0+y1)/2, 0], [.012, y1-y0+.2, .5], G, mode="seam", blend=.024, repeat=rad(m, r))], at=[x, 0, z])


def church_small_round():
    wood, tile, stone = [], [], []
    HW, ZF, Y0, YW, E, H, YE = 1.22, 2.05, .34, 2.55, 1.56, 2.05, 2.28; top = YE+H; A = 1.18; RA = 1.20
    def add(tw, f=lambda x: x): tile.extend(f(tw[0])); wood.extend(f(tw[1]))
    turned = lambda x: [grp("across", x, rotate=[0, 90, 0])]
    zd = ZF+.02; pw, cut, dw, di = portal(zd, Y0, .43, 1.78, .9, .22)
    wood += [grp("nave", [box("walls", [0, (Y0+YW)/2, .35], [2*HW, YW-Y0, 2*(ZF-.35)], W), box("planks", [0, 1.4, 0], [.012, 3, 20], G, mode="seam", blend=.024, repeat=lin(11, 1, 1, .222)), box("planks_side", [0, 1.4, 1.6], [20, 3, .012], G, mode="seam", blend=.024, repeat=lin(1, 1, 4, 0, 0, .222)), cut]),
             cyl("corner_stave", [HW, (Y0+YW)/2, ZF], .105, YW-Y0, WL, mirror="x"), box("sill", [0, Y0+.07, .4], [2*HW+.14, .15, 2*(ZF-.4)+.14], WD), *pw]
    wood += [grp("apse_sides", [staves("apse", RA, Y0, YW, 30, A), cyl("sill", [A, Y0+.07, 0], RA+.06, .15, WD), cyl("plate", [A, YE-.02, 0], RA+.05, .12, WL),
                                *[out_(f"window{i}", [slit("w", .20, .42)], a, RA+.005, at=(A, 1.42, 0)) for i, a in enumerate((45, 128))]], mirror="x"),
             staves("apse_back", RA, Y0, YW, 30, 0, -A), cyl("sill_back", [0, Y0+.07, -A], RA+.06, .15, WD), cyl("plate_back", [0, YE-.02, -A], RA+.05, .12, WL),
             grp("windows_back", [out_("window", [slit("w", .20, .42)], 146, RA+.005, at=(0, 1.42, -A))], mirror="x")]
    add(gable_roof("nave_roof", E, H, YE, -A, ZF+.36, barge=(False, True), crest=False)); add(gable_roof("cross_roof", E, H, YE, -A, A, barge=(False, False), crest=False), turned)
    tile += [grp("cones", [cone_roof("cone", E, H-.02, YE, A)], mirror="x"), cone_roof("cone_back", E, H-.02, YE, 0, -A)]
    wood.append(grp("front_gable", [poly("tri", [(-1.30, 0), (1.30, 0), (0, 1.72)], .14, WD), box("planks", [0, 1, 0], [.010, 4, 1], G, mode="seam", blend=.028, repeat=lin(11, 1, 1, .222)), cyl("oculus_ring", [0, .82, .06], .27, .12, WL, axis="z", round=.2), cyl("oculus", [0, .82, .12], .185, .14, "#231711", axis="z", mode="sub"),
                                    box("rose", [0, .82, .085], [.035, .40, .04], WL), box("rose_h", [0, .82, .085], [.40, .035, .04], WL), box("tie", [0, .10, .08], [2.5, .15, .12], WL, bevel=.02)], at=[0, YW-.02, ZF-.04]))
    # tower and spire over the crossing
    s, y1, y2 = .56, 3.35, 5.45
    wood += [grp("tower", [box("walls", [0, (y1+y2)/2, 0], [2*s, y2-y1, 2*s], W), box("joints", [0, 4.5, 0], [.012, 4, 9], G, mode="seam", blend=.022, repeat=lin(4, 1, 1, .224)), box("joints_side", [0, 4.5, 0], [9, 4, .012], G, mode="seam", blend=.022, repeat=lin(1, 1, 4, 0, 0, .224))]),
             cyl("tower_post", [s, (y1+y2)/2, s], .075, y2-y1, WL, mirror="xz"), box("tower_rail", [0, 4.52, 0], [2*s+.09, .09, 2*s+.09], WL, bevel=.02), *[out_(f"light{i}", [slit("w", .20, .36)], 90*i, s+.005, at=(0, 4.92, 0)) for i in range(4)]]
    add(skirt("spire", .035, .035, 7.05, .86, 5.36, p=.23, w=.23, t=.05))
    wood += [cyl("finial", [0, 7.08, 0], .095, .16, WL, round=.4), box("cross_up", [0, 7.42, 0], [.085, .66, .085], WL, bevel=.015), box("cross_arm", [0, 7.52, 0], [.42, .085, .085], WL, bevel=.015)]
    # dragons look out from the front gable and from both round ends
    wood += [dragon("front_dragon", [0, top+.03, ZF+.30], .92), grp("side_dragons", [out_("d", [dragon("head", [0, 0, 0], .92)], 90, 0, at=(A+.06, top-.02, 0))], mirror="x"), cyl("back_knob", [0, top+.08, -A], .10, .34, WL, round=.5)]
    rng = random.Random(31)
    stone += [grp("ring_sides", [rounds("ring", RA+.06, 0, 2, .17, 26, A, seed=3)], mirror="x"), rounds("ring_back", RA+.06, 0, 2, .17, 26, 0, -A, seed=5), box("foot", [0, .165, .9], [2*HW+.10, .33, 2*(ZF-.9)+.10], ST_D),
              *stones("front", -HW-.12, HW+.12, ZF+.05, 0, 2, .17, rng, w=(.34, .55)), grp("flank", stones("side", 1.15, ZF+.02, HW+.04, 0, 2, .17, rng, face="x"), mirror="x"), box("step", [0, .10, ZF+.38], [1.35, .20, .46], ST, round=.12), box("step2", [.02, .05, ZF+.74], [1.65, .10, .46], ST_L, round=.12)]
    z0 = -.05; sh = lambda l: [grp("chapel", l, at=[0, 0, z0])]
    about = ("A chapel with three round ends: apses left, right and behind, a gabled nave in front with the carved door, a tower with a spire over the crossing. Mass: boxes and drums on a stone footing. The two crossing gable roofs and the three round roofs share one height and one pitch, so each ridge runs out into a cone. Cut: doorway, windows, stave joints as seams. "
             "Repeats: shingles, staves, footing stones. Added: dragon heads on front and sides, plaited door case, cross. Mirrored in x.")
    return about, tags("chapel", ["church", "stave church", "small church", "viking church", "wooden chapel", "round church"], "ground", {"Wood": PINE_, "Shingles": SHN, "Stone": STN, "Wood_door": {"material": "pine"}, "Metal_door": {"material": "iron"}}, style=["dragon"], setting=["church", "town"],
                       parts={"door": {"layers": ["Wood_door", "Metal_door"], "joint": "hinge", "pivot": R([-.43, 0, zd-.085+z0]), "axis": [0, 1, 0]}}), \
        [L("Wood", sh(wood), .75), L("Shingles", sh(tile), .85), L("Stone", sh(stone), .9), L("Wood_door", sh(dw), .75), L("Metal_door", sh(di), .5, 1)]


def board_beast(n, s, T=.10, C=W, CL=WL):
    """Dragon neck and head sawn from a plank in the x-y plane, rising from the origin and looking to +x; s: size."""
    m = lambda nm, pts, c=C, b=.02, **k: spl(nm, [(x*s, y*s, 0, w*s) for x, y, w in pts], c, b, **k)
    body = [m("neck", [(-.16, -.20, .10), (.02, .02, .10), (.17, .22, .095), (.24, .42, .085), (.24, .58, .095)]), m("skull", [(.25, .64, .115), (.35, .66, .095)]), m("snout", [(.36, .67, .085), (.48, .68, .062), (.57, .73, .048), (.59, .81, .026)]), m("jaw", [(.32, .56, .065), (.42, .51, .046), (.52, .50, .036), (.58, .55, .022)]),
            m("ear", [(.22, .70, .060), (.13, .80, .045), (.02, .84, .016)]), m("crest", [(.13, .50, .055), (.02, .56, .036), (-.06, .64, .014)]), m("crest2", [(.07, .28, .055), (-.05, .34, .036), (-.13, .43, .014)])]
    return grp(n, [*body, m("gape", [(.36, .585, .016), (.48, .585, .040), (.66, .62, .065)], DK, .004, mode="sub"), box("faces", [0, 0, 0], [9, 9, T], C, mode="intersect", blend=.012), cyl("eye", [.29*s, .675*s, T/2], .036*s, .05, DK, axis="z", mode="sub", mirror="z"),
                   spl("neck_line", [(.0, -.05*s, T/2+.004, .014), (.15*s, .15*s, T/2+.004, .016), (.225*s, .36*s, T/2+.004, .014)], DK, .002, mode="sub", mirror="z")])


def gatehouse_church():
    wood, tile, stone = [], [], []; J2 = lambda b=.022: dict(mode="seam", blend=b)
    P, BX, BZ, X, SZ, F0 = .95, 1.30, .92, 2.75, .74, .30; YE, HR, EX = 3.55, 2.05, 1.62
    def add(tw, f=lambda x: x): tile.extend(f(tw[0])); wood.extend(f(tw[1]))
    both_ = lambda x: [grp("pair", [grp("turned", x, rotate=[0, 90, 0])], mirror="x")]
    sp = 2.12
    # the high middle: a boarded block with the passage cut through it, corner posts, a carved arch board on both faces
    pas = lambda g, d, c, z=0, **k: archshape("passage", P+g, -.2, sp, d, c, z, **k)
    wood += [grp("middle", [box("block", [0, (F0+3.75)/2, 0], [2*BX, 3.75-F0, 2*BZ], W), box("planks", [0, 2, 0], [.012, 9, 9], G, repeat=lin(11, 1, 1, .236), **J2()), box("planks_side", [0, 2, 0], [9, 9, .012], G, repeat=lin(1, 1, 7, 0, 0, .236), **J2()), pas(0, 5, WD, mode="sub"),
                            grp("side_arch", [archshape("a", .48, .95, 1.60, 1.0, WD, 0)], at=[1.2, 0, 0], rotate=[0, 90, 0], mirror="x", mode="sub")])]
    post = [box("post", [BX-.02, (F0+3.62)/2, BZ], [.24, 3.62-F0, .20], WL, bevel=.025), box("post_foot", [BX-.02, F0+.16, BZ+.01], [.30, .32, .26], WD, bevel=.03), box("post_head", [BX-.02, 2.42, BZ+.01], [.29, .16, .25], WD, bevel=.03)]
    wood.append(grp("posts", post, mirror="xz"))
    # scalloped arch board
    arch = grp("arch_board", [archshape("o", P+.17, F0, sp, .13, WL, BZ+.03), archshape("i", P-.10, -.5, sp, 1, WL, BZ, mode="sub"), cyl("scallops", [0, sp, BZ], .105, 1, WD, axis="z", mode="sub", repeat=rad(18, P-.10)), box("leg_clear", [0, F0+.65, BZ], [2*P-.02, 2.30, 1], WD, mode="sub"),
                              grp("line", [archshape("o", P+.115, -.3, sp, .05, DK, BZ+.10), archshape("i", P+.075, -.5, sp, 1, DK, BZ, mode="sub")], mode="sub")])
    # frieze with a ring chain and volutes in the spandrels
    yf = 3.44; Xf = 1.10; m = 6; w_ = lambda s, t: (-Xf+2*Xf*t, yf+s*.115)
    knots = ribbons("frieze", chain(m, w_, .030, a=.86, rings=[1, 3, 5], ring=.62), lambda u, v, h: (u, v, BZ+.058+h), WL, [box("planed", [0, yf, BZ-.4+.085], [9, 9, .8], WL)], gap=.30)
    from he01 import curl
    sprd = grp("spandrel", [curl("volute", (.98, 2.98, BZ+.02), [0, 0, 0], .155, .13, WL, DK, turns=1.5, w=.021, start=150, hand=-1), curl("volute2", (.70, 3.16, BZ+.02), [0, 0, 0], .085, .12, WL, DK, turns=1.2, w=.015, start=-30, hand=1)], **M)
    wood.append(grp("face", [arch, box("frieze_board", [0, yf, BZ+.01], [2*BX-.1, .34, .11], WD, bevel=.02), box("frieze_cap", [0, yf+.19, BZ+.05], [2*BX+.12, .09, .24], WL, bevel=.02), knots, sprd], mirror="z"))
    # gable: boarded triangle, a slot window in the eye of a three-lobed knot
    yk = .72; th = np.linspace(.2, 2*math.pi+.2, 61); tri_ = [((.40+.145*math.cos(3*(q-math.pi/2)))*math.cos(q), yk+(.40+.145*math.cos(3*(q-math.pi/2)))*math.sin(q), .042) for q in th]; tri_[-1] = tri_[0]
    rg = [(.385*math.cos(q), yk+.385*math.sin(q), .036) for q in np.linspace(.35, 2*math.pi+.35, 31)]; rg[-1] = rg[0]; ZG = BZ+.10
    wood.append(grp("gable", [grp("tri", [poly("t", [(-1.42, 0), (1.42, 0), (0, 1.80)], .20, WD), box("planks", [0, 1, 0], [.010, 4, 1], G, repeat=lin(13, 1, 1, .218), **J2(.024))], at=[0, 0, BZ-.02]),
                              ribbons("knot", [tri_, rg], lambda u, v, h: (u, v, BZ+.075+h), WL, [box("planed", [0, 0, BZ-.4+.115], [9, 9, .8], WL)], gap=.26), box("slot_frame", [0, yk, BZ+.08], [.27, .47, .12], WL, bevel=.02), box("slot", [0, yk, BZ+.14], [.13, .33, .16], "#231711", mode="sub")], at=[0, YE+.10, 0], mirror="z"))
    add(gable_roof("main_roof", EX, HR, YE, -1.32, 1.32, barge=(True, True), crest=False))
    wood.append(grp("beasts", [board_beast("beast", .86, .11)], at=[0, YE+HR+.02, 0]))
    wood[-1] = grp("beasts", [grp("b", [board_beast("beast", .86, .11)], at=[0, YE+HR+.03, 1.32], mirror=None)], mirror="xz"); wood[-1]["children"][0].pop("mirror")
    # side houses: flat boarded ends for the wall, an arched double light front and back, open to the passage
    L0 = X-BX+.1; xc = (X+BX-.1)/2; yt = 2.46; lx = (X+BX)/2; lights = lambda g, d, z, c, **k: grp("lights", [archshape("l", .215+g, 1.10-g, 1.80, d, c, z)], at=[0, 0, 0], repeat=lin(2, 1, 1, .56), **k)
    side_ = [grp("house", [box("block", [xc, (F0+yt)/2, 0], [L0, yt-F0, 2*SZ], W), box("room", [xc-.12, 1.42, 0], [L0-.12, 1.98, 2*SZ-.26], WD, mode="sub"), box("planks", [xc, .5, 0], [.012, 1.0, 9], G, repeat=lin(6, 1, 1, .236), **J2()), box("planks_end", [X, 1.4, 0], [.5, 9, .012], G, repeat=lin(1, 1, 6, 0, 0, .236), **J2()),
                           grp("cut", [lights(0, 4, 0, WD)], at=[lx+.02, 0, 0], mode="sub"), archshape("in", .48, .95, 1.60, .1, WD, 0, rotate=[0, 90, 0], at=[BX+.02, 0, 0], mode="sub")]),
             grp("trim", [grp("frame", [lights(.075, .10, 0, WL), lights(0, 1, 0, WL, mode="sub")], at=[lx+.02, 0, SZ+.02]), box("rail", [lx, 1.0, SZ+.02], [X-BX, .10, .12], WL, bevel=.02), box("sill", [lx, F0+.08, SZ+.02], [X-BX, .16, .10], WD, bevel=.02), box("post", [X-.09, (F0+yt)/2, SZ], [.18, yt-F0, .16], WL, bevel=.02), box("plate", [lx, yt-.07, SZ+.03], [X-BX, .14, .14], WL, bevel=.02), box("mid_bar", [lx+.02, 1.38, SZ-.03], [1.0, .045, .05], WL),
                          ], mirror="z"),
             grp("end_gable", [grp("tri", [poly("t", [(-.95, 0), (.95, 0), (0, 1.12)], .14, WD), box("planks", [0, 1, 0], [.010, 4, 1], G, repeat=lin(8, 1, 1, .218), **J2(.022)), curl("eye", (0, .42, .06), [0, 0, 0], .17, .10, WL, DK, turns=1.6, w=.022)], rotate=[0, 90, 0])], at=[X-.07, yt-.02, 0])]
    wood.append(grp("side_houses", side_, mirror="x"))
    add(gable_roof("side_roof", 1.10, 1.22, 2.42, BX-.1, X+.20, barge=(False, True), crest=False), both_)
    wood.append(grp("side_beasts", [grp("b", [grp("t", [board_beast("beast", .52, .10)], rotate=[0, 0, 0])], at=[X+.10, 2.42+1.24, 0])], mirror="x"))
    # stone footings, flush at the ends; the way through is bare ground
    rng = random.Random(8); ft = [box("core", [(P+X)/2, .14, 0], [X-P-.06, .28, 2*SZ+.10], ST_D), box("core_mid", [(P+BX+.18)/2, .14, 0], [BX+.12-P, .28, 2*BZ+.20], ST_D)]
    for k in (-1, 1): ft += stones(f"f{k}", BX+.18, X, k*(SZ+.05), 0, 2, .15, rng, w=(.36, .6))+stones(f"m{k}", P-.02, BX+.20, k*(BZ+.10), 0, 2, .155, rng, w=(.3, .42), depth=.26)
    ft += stones("in", -BZ, BZ, P+.03, 0, 2, .15, rng, w=(.36, .55), face="x")+stones("end", -SZ, SZ, X-.08, 0, 2, .15, rng, w=(.36, .55), face="x", depth=.18)
    stone.append(grp("footing", [grp("half", [*ft, box("flat_end", [X/2, 1, 0], [X, 3, 9], ST, mode="intersect")])], mirror="x"))
    about = ("A roofed gate on the way to a church: a high middle house with the passage straight through it, two low houses at its sides. Mass: boarded blocks under steep shingled roofs, the middle ridge along the way, the side ridges across it. Cut: arched passage, side arches, hollow side rooms, double arched lights right through. "
             "Carved: scalloped arch board, a ring chain in the frieze, a three-lobed knot round the gable window, spandrel volutes. Added: crossing dragon boards on the ridge ends. Mirrored in x and z. The ends at x +-2.75 are flat to 2.4 m for a wall. No leaves: the passage is open.")
    return about, tags("lychgate", ["church gate", "roofed gate", "gatehouse", "covered gate", "graveyard gate", "carved gate"], "ground", {"Wood": PINE_, "Shingles": SHN, "Stone": STN}, style=["dragon"], setting=["church", "graveyard"], sockets=walls2(X)), [L("Wood", wood, .75), L("Shingles", tile, .85), L("Stone", stone, .9)]


# ================================================================ palisades
BARK, BARK2, BARK3, CUTC = "#7d5334", "#6c472d", "#8b5e3c", "#c99a66"
LOGM = {"material": "log"}
def logprof(r, h, y0=0, tip=.40): return [[r*.97, y0], [r*1.02, y0+.3], [r, h-tip]], [[r, h-tip-.01], [r*.93, h-tip+.07], [.004, h]]
def leaf(s, w, h, y0, z, arch=None, n=4, x0=.012):
    """Gate leaf from x0 to w on side s (-1, 1), ledged and braced, strapped; arch: (spring, radius) rounds its top. Returns (wood, iron)."""
    cx = s*(x0+w)/2; lw = w-x0; clip = [archshape("shape", arch[1], y0, arch[0], 2, WD, z, mode="intersect")] if arch else []; yb = [y0+h*.14, y0+h*.46, y0+(h*.78 if not arch else arch[0]-y0-.04)]
    wd = [grp("leaf", [box("boards", [cx, y0+h/2, z], [lw, h, .09], WD), box("joints", [cx, y0+h/2, z], [.014, h+1, .4], G, mode="seam", blend=.018, repeat=lin(n-1, 1, 1, lw/n)), *clip]), *[box(f"ledge{i}", [cx, y, z+.065], [lw-.06, .12, .05], WL, bevel=.012) for i, y in enumerate(yb)],
          beam("brace", (cx+s*(lw/2-.10), yb[0]+.07, z+.060), (cx-s*(lw/2-.10), yb[1]-.07, z+.060), .085, W), beam("brace2", (cx+s*(lw/2-.10), yb[1]+.07, z+.060), (cx-s*(lw/2-.10), yb[2]-.07, z+.060), .085, W)]
    ir = [*[box(f"strap{i}", [s*(w-lw*.30), y, z+.095], [lw*.62, .095, .030], IR) for i, y in enumerate((yb[0], yb[2]))], *[cyl(f"knuckle{i}", [s*(w-.015), y, z+.085], .055, .22, IRON_D) for i, y in enumerate((yb[0], yb[2]))], *[ball(f"nail{i}", [s*(w-lw*.50), y, z+.11], [.055, .055, .04], IRON_D) for i, y in enumerate((yb[0], yb[2]))],
          grp("ring", [cyl("o", [0, 0, 0], .085, .035, IR, axis="z", round=.3), cyl("i", [0, 0, 0], .05, .3, IR, axis="z", mode="sub")], at=R([s*(x0+.15), yb[1]+.17, z+.075])), ball("boss", R([s*(x0+.15), yb[1]+.255, z+.065]), .07, IRON_D)]
    return wd, ir
def leaves(w, h, y0, z, **k):
    layers, mats, parts = [], {}, {}
    for s, nm in ((-1, "left"), (1, "right")):
        wd, ir = leaf(s, w, h, y0, z, **k); layers += [L(f"Wood_{nm}", wd, .75), L(f"Metal_{nm}", ir, .5, 1)]; mats.update({f"Wood_{nm}": {"material": "oak"}, f"Metal_{nm}": {"material": "iron"}})
        parts[nm+"_leaf"] = {"layers": [f"Wood_{nm}", f"Metal_{nm}"], "joint": "hinge", "pivot": R([s*w, 0, z]), "axis": [0, 1, 0]}
    return layers, mats, parts


def fort_ring():
    RL, N, YB = 3.72, 84, .42; pit = 360/N; gap = 8*pit/2; gw = RL*math.sin(math.radians(gap)); rng = random.Random(31)
    wedge = lambda n, a, c, r=9, **k: grp(n, [grp("w", [box("half", [-10, 0, 0], [20, 9, 40], c)], rotate=[0, a, 0]), grp("w2", [box("half", [10, 0, 0], [20, 9, 40], c)], rotate=[0, -a, 0], mode="intersect"), box("front", [0, 0, 10], [40, 9, 20], c, mode="intersect")], mode="sub", **k)
    logs = []
    for i, (h, c, r) in enumerate(((2.92, BARK, .137), (2.70, BARK2, .142), (3.02, BARK3, .134), (2.80, BARK, .140))):
        logs.append(grp(f"logs{i}", [cyl("log", [0, (h-.40+.15)/2, 0], r, h-.40-.15, c, repeat=rad(N//4, RL)), grp("points", [box("hewn", [0, h-.35, 0], [r*3.3, .70, r*3.3], CUTC, cone=.97, repeat=rad(N//4, RL)), cyl("round", [0, h-.17, 0], r*.99, .48, CUTC, mode="intersect", repeat=rad(N//4, RL))])], rotate=[0, pit*(i+.5), 0]))
    ringb = lambda n, ro, ri, y, h, c: grp(n, [cyl("o", [0, y, 0], ro, h, c, round=0), cyl("i", [0, y, 0], ri, h+1, c, mode="sub")])
    rails = [ringb("rail_in", RL-.10, RL-.24, 2.20, .15, WD), ringb("rail_low", RL-.10, RL-.24, .80, .15, WD)]
    ring_ = grp("ring", [*logs, *rails, wedge("way", gap, WD)])
    # wall walk inside on posts, open at the gate
    ga = gap+9; NP_ = 14
    walk = grp("walk", [ringb("deck", RL-.15, 2.62, 1.52, .09, WL), box("deck_joints", [0, 1.52, 0], [.014, .5, 1.4], G, mode="seam", blend=.02, repeat=rad(56, 3.1)), ringb("beam", 2.86, 2.72, 1.42, .16, WD),
                        cyl("posts", [0, .70, 0], .085, 1.44, W, repeat=rad(NP_, 2.79)), cyl("shoes", [0, .05, 0], .15, .10, ST, repeat=rad(NP_, 2.79)) if False else box("joists", [0, 1.42, 0], [.11, .13, .95], WD, repeat=rad(NP_, 3.12)), wedge("way", ga, WL)])
    steps = [grp("ladder", [beam("stile", (.24, 0, -2.02), (.24, 1.66, -2.64), .10, W, mirror="x"), *[box(f"rung{i}", [0, .30+.32*i, -2.02-.62*(.30+.32*i)/1.66], [.50, .07, .12], WL, round=.2) for i in range(4)]], rotate=[0, -25, 0])]
    zg = RL*math.cos(math.radians(gap))-.02; px = gw-.02
    gatep = [grp("gate_posts", [box("post", [px, 1.50, zg], [.30, 3.0, .32], W, bevel=.03), box("tip", [px, 3.12, zg], [.29, .28, .31], CUTC, cone=.85), beam("prop", (px, 1.3, zg-.10), (px+.05, .02, zg-1.0), .15, WD), box("shoe", [px, .10, zg], [.40, .20, .42], WD, bevel=.03)], **M), box("lintel", [0, 2.56, zg], [2*px+.62, .22, .20], WL, bevel=.03), box("threshold", [0, .035, zg], [2*px, .07, .30], WD), grp("lintel_pegs", [cyl("p", [px, 2.56, zg+.11], .045, .09, WD, axis="z", round=.3)], **M)]
    layers, mats, parts = leaves(px-.145, 2.02, .07, zg+.02, n=4)
    # bank: turf on a ring of field stones
    RS = 4.10; stone = [grp("bank", [ringb("core", RS-.05, RL-.10, .19, .38, ST_D), rounds("wall", RS, 0, 3, .145, 52, d=.30, seed=4, core=False), wedge("way", gap-1.2, ST_D)])]
    grnd = [grp("turf", [lathe("mat", [0, 0, 0], [[RS-.02, .36], [RS+.02, .42], [RS-.10, .50], [RL, .53], [.4, .55]], GR[1]), grp("lumps", [ball("lump", [0, .47, 0], [.62, .17, .34], GR[0], blend=.06, repeat=rad(22, RS-.17))]), grp("lumps2", [ball("lump", [0, .455, 0], [.42, .19, .30], GR[2], blend=.06, repeat=rad(17, RS-.08))], rotate=[0, 6, 0]), cyl("inside", [0, 0, 0], RL-.16, 3, GR[1], mode="sub"), wedge("way", gap-.6, GR[1])])]
    grass = []
    for i in range(20):
        a = math.radians(gap+4+rng.uniform(0, 5)+(352-2*gap)*i/20); r = RS-.10+rng.uniform(-.06, .05); grass.append(clump(f"tuft{i}", [r*math.sin(a), .47, r*math.cos(a)], rng, rng.uniform(.8, 1.15), 3))
    about = ("A round log fort, open to the sky. Mass: 84 pointed logs in four heights, each height one repeated log, set in a turf bank behind a dry stone kerb; eight are left out for the gate. Added inside: a plank wall walk on posts, rails that hold the logs, a ladder. The gate: two posts under a beam, two plank leaves in layers of their own. "
             "Cut: a wedge through every ring for the way in; deck joints as seams.")
    return about, tags("fort", ["ring fort", "palisade", "stockade", "log fort", "viking fort", "round fort"], "ground", {"Logs": LOGM, "Wood": {"material": "oak"}, "Stone": STN, "Turf": {"material": "turf", "hollow": True}, "Grass": {"material": "grass"}, **mats}, style=["military"], setting=["camp", "battlefield"], parts=parts), \
        [L("Logs", [ring_], .8), L("Wood", [walk, *steps, *gatep], .8), L("Stone", stone, .9), L("Turf", grnd, .95), L("Grass", grass, .9), *layers]


def gate_tower_palisade():
    X, BX, BZ, P, sp = 2.75, 1.25, 1.00, .78, 1.42; Y1 = 2.72; wood = []; J2 = lambda b=.022: dict(mode="seam", blend=b); crown = sp+P
    # lower storey with the arched way
    wood += [grp("lower", [box("block", [0, Y1/2, 0], [2*BX, Y1, 2*BZ], W), box("planks", [0, 1.4, 0], [.012, 9, 9], G, repeat=lin(11, 1, 1, .228), **J2()), box("planks_side", [0, 1.4, 0], [9, 9, .012], G, repeat=lin(1, 1, 8, 0, 0, .228), **J2()), archshape("way", P, -.5, sp, 9, WD, mode="sub")]),
             grp("arch_trim", [archshape("o", P+.17, 0, sp, .16, WL, BZ+.03), archshape("i", P-.02, -.5, sp, 1, WL, BZ, mode="sub"), box("joints", [0, sp, BZ+.1], [.016, .5, .4], G, repeat=rad(16, P+.10), **J2(.018)), box("leg_joint", [0, .75, BZ], [9, .016, .4], G, **J2(.018))], mirror="z"),
             box("corner", [BX-.02, 2.30, BZ-.02], [.24, 4.60, .24], WL, mirror="xz", bevel=.025), box("band", [0, Y1-.30, BZ+.02], [2*BX, .13, .12], WD, mirror="z", bevel=.02)]
    # open storey: floor, boarded railing, knee braces
    hollow = lambda n, a, b, y0, y1, t, c, *cuts: grp(n, [box("o", [0, (y0+y1)/2, 0], [2*a, y1-y0, 2*b], c), box("i", [0, (y0+y1)/2, 0], [2*a-2*t, y1-y0+1, 2*b-2*t], WD, mode="sub"), *cuts])
    pl = lambda a, b, y, m, k, st: [box("jx", [0, y, 0], [.014, 3, 9], G, repeat=lin(m, 1, 1, st), **J2()), box("jz", [0, y, 0], [9, 3, .014], G, repeat=lin(1, 1, k, 0, 0, st), **J2())]
    A, B = BX+.17, BZ+.17
    wood += [box("floor", [0, Y1+.09, 0], [2*A+.10, .18, 2*B+.10], WD, bevel=.02), grp("joist_ends", [box("e", [0, Y1-.06, 0], [.13, .14, 2*B+.34], WL, repeat=lin(5, 1, 1, .55), bevel=.02)]),
             hollow("railing", A, B, Y1+.17, Y1+.86, .09, W, *pl(A, B, Y1+.5, 13, 11, .205)), hollow("rail_cap", A+.05, B+.05, Y1+.84, Y1+.95, .19, WL), hollow("rail_low", A+.03, B+.03, Y1+.17, Y1+.29, .14, WL)]
    Y2 = 4.60
    wood += [grp("knees", [beam("kx", (BX-.10, Y2-.62, BZ-.02), (BX-.62, Y2-.02, BZ-.02), .13, WL), beam("kz", (BX-.02, Y2-.62, BZ-.10), (BX-.02, Y2-.02, BZ-.62), .13, WL)], mirror="xz"), grp("mid_posts", [box("p", [0, (Y1+Y2)/2+.4, BZ-.02], [.17, Y2-Y1-.8, .17], WL, mirror="z")])]
    # fighting deck with a boarded parapet, notched
    C_, D_ = A+.06, B+.06; Y3 = 5.85; nx = lambda n, st: lin(n, 1, 1, st)
    merl = [box("notch_x", [0, Y3, 0], [.34, .74, 9], WD, repeat=lin(3, 1, 1, .80), mode="sub"), box("notch_z", [0, Y3, 0], [9, .74, .34], WD, repeat=lin(1, 1, 2, 0, 0, .80), mode="sub")]
    wood += [grp("deck", [box("beam", [0, Y2+.08, 0], [2*C_+.12, .20, 2*D_+.12], WD, bevel=.02), box("hatch", [.55, Y2, -.45], [.62, 1, .62], WD, mode="sub"), box("boards", [0, Y2+.18, 0], [.014, .3, 9], G, repeat=lin(12, 1, 1, .22), **J2(.018))]), grp("deck_ends", [box("e", [0, Y2-.05, 0], [.13, .14, 2*D_+.30], WL, repeat=lin(5, 1, 1, .60), bevel=.02)]),
             hollow("parapet", C_, D_, Y2+.17, Y3, .11, W, *pl(C_, D_, 5.3, 14, 12, .20), *merl), hollow("parapet_band", C_+.045, D_+.045, 5.27, 5.39, .20, WL),
             hollow("merlon_caps", C_+.045, D_+.045, Y3-.02, Y3+.07, .20, WL, box("notch_x", [0, Y3, 0], [.27, .74, 9], WD, repeat=lin(3, 1, 1, .80), mode="sub"), box("notch_z", [0, Y3, 0], [9, .74, .27], WD, repeat=lin(1, 1, 2, 0, 0, .80), mode="sub"))]
    # ladder behind, up to a gap in the railing
    lad = [beam("stile", (.24, 0, -BZ-.95), (.24, Y1+1.05, -B-.12), .10, WL, mirror="x"), *[(lambda y: box(f"rung{i}", R([0, y, -BZ-.95+(BZ+.95-B-.12)*y/(Y1+1.05)]), [.50, .07, .11], W, round=.2))(.32+.36*i) for i in range(9)]]
    wood += [grp("ladder", lad)]
    # palisade wings with a flat end at x = +-X
    logs = []; m = 6; pit = (X-BX)/m
    for i in range(m):
        h = (2.62, 2.44, 2.68, 2.50, 2.60, 2.46)[i]; a, b = logprof(pit/2+.004, h, .10, .38); logs.append(grp(f"log{i}", [lathe("log", [0, 0, 0], a, (BARK, BARK2, BARK3)[i % 3]), lathe("point", [0, 0, 0], b, CUTC)], at=[BX+pit*(i+.5), 0, 0]))
    end = lambda c: box("flat_end", [X/2, 0, 0], [X, 20, 9], c, mode="intersect")
    wing = grp("wings", [grp("half", [*logs, end(BARK)])], mirror="x")
    wood += [grp("wing_rails", [box("rail", [(X+BX)/2, y, -.15], [X-BX, .14, .10], WD, bevel=.02) for y in (1.0, 1.95)], mirror="x")]
    rng = random.Random(12); st = [box("core", [(X+BX)/2, .15, 0], [X-BX, .30, .62], ST_D)]
    for k in (-1, 1): st += stones(f"w{k}", BX+.10, X, k*.34, 0, 2, .17, rng, depth=.24, w=(.28, .46))
    pier = [box("pier_core", [BX-.13, .42, BZ-.0], [.44, .82, .36], ST_D)]
    for j in range(4): pier.append(box(f"pier{j}", R([BX-.13+rng.uniform(-.015, .015), .105+.21*j, BZ+.02]), R([.56-.02*(j % 2), .205, .48-.03*(j % 2)]), (ST, ST_L, "#86857a", ST)[j], round=.22, rotate=R([0, rng.uniform(-3, 3), 0])))
    pier.append(box("pier_joint", [BX-.10, .42, BZ], [.02, .40, 1.2], ST_D, mode="seam", blend=.02))
    stone = [grp("bank", [grp("half", [*st, end(ST)])], mirror="x"), grp("piers", pier, mirror="xz")]
    tf = [box("mat", [(X+BX+.1)/2, .355, 0], [X-BX-.1, .11, .72], GR[1], round=.5)]+[ball(f"lump{s}{i}", R([BX+.30+.42*i, .37+rng.uniform(-.01, .02), s*.27]), R([.52, .17, .26]), GR[(i+s) % 3], blend=.05) for s in (-1, 1) for i in range(4)]
    turf = [grp("turf", [grp("half", [*tf, end(GR[1])])], mirror="x")]
    grass = [grp("tufts", [clump(f"t{i}", [BX+.28+.36*i, .40, (.27, -.26, .29, .26)[i % 4]], rng, .85, 3) for i in range(4)], mirror="x")]
    layers, mats, parts = leaves(P-.02, crown-.05, .03, BZ-.16, arch=(sp, P-.025), n=3)
    about = ("A log gate tower in a palisade. Mass: a boarded block on stone corner piers with an arched way through it, an open storey behind a boarded railing on four posts, a fighting deck with a notched parapet on top. Cut: the way, the notches, a hatch in the deck, board joints as seams. Repeats: joists, notches, logs. "
             "Added: arch trim, knee braces, a ladder behind, two arched plank leaves in layers of their own. Short palisade wings on a turfed stone bank end flat at x +-2.75. Mirrored in x.")
    return about, tags("gate", ["gate tower", "gatehouse", "palisade gate", "wooden watchtower", "fort gate", "castle gate"], "ground", {"Wood": {"material": "oak", "hollow": True}, "Logs": LOGM, "Stone": STN, "Turf": {"material": "turf"}, "Grass": {"material": "grass"}, **mats}, style=["military"], setting=["camp", "castle"], parts=parts, sockets=walls2(X)), \
        [L("Wood", wood, .8), L("Logs", [wing], .8), L("Stone", stone, .9), L("Turf", turf, .95), L("Grass", grass, .9), *layers]


N = "norse/architecture/"
TYPES = {"column_dragon_head": N+"columns", "column_serpent_coiled": N+"columns", "church_small_round": N+"buildings", "gatehouse_church": N+"gates", "fort_ring": N+"buildings", "gate_tower_palisade": N+"gates"}
NUM = {}
if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        about, tg, layers = globals()[t](); d = ROOT/TYPES[t]/t/"candidates"; d.mkdir(exist_ok=True); json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/f"{NUM.get(t, 'c01')}.json", "w"), indent=1, default=float)
        n = lambda x: sum(n(q) for q in x["children"]) if "children" in x else 1
        print(t, NUM.get(t, "c01"), sum(n(x) for l in layers for x in l["shapes"]), "shapes")
