"""Quality redo: gopher, sardine, bandanna, goggles, jersey, suspenders, leprechaun_figure, werewolf_figure.
Usage: python tools/designs/ga_06.py [id ...] [a|b]     a writes candidate c02, b writes c03 (two constructions).
Everything is drawn about 2 to 20 units long and put in a group of its real size, because splines are at least .01 units thick."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from animal_kit import *
from beasts import *
from sdfkit import S
from ga_03 import pelt, flow, pack, spot, pick, near, glint, settle, scatter
from redo18 import Cloth, over_, ovals, poly, button4
from people import Tube, SDF, bigger, rod, basis, put, snap, V, T, Person, skirt, lens
from he01 import curve

M = dict(mirror="x")
def FLOOR(c, y=0): return box("floor", [0, y-5, 0], [40, 10, 40], c, mode="sub")

# ---------------------------------------------------------------- gopher (1 unit = .142 m), sitting up
def gopher(kind):
    C, BK, BE, CR, PAW, CLAW = "#b98d5c", "#946c42", "#d3b384", "#a67c4e", "#b08763", "#4b3a30"
    if kind == "a":
        core = [spl("torso", [(0, .30, -.30, .40), (0, .55, -.30, .56), (0, .92, -.20, .54), (0, 1.28, -.08, .43), (0, 1.52, .02, .36)], C), ball("belly", [0, .62, .02], [.92, .95, .80], C, blend=.15), ball("rump", [0, .36, -.50], [.90, .66, .66], C, blend=.15)]
        at, ro, ln = (.0, 1.76, -.20), (-6, 24, 0), .84
    else:
        core = [ball("torso", [0, .72, -.22], [1.10, 1.42, 1.08], C), ball("chest", [0, 1.20, -.04], [.88, .92, .76], C, blend=.2), ball("rump", [0, .40, -.42], [1.04, .78, .82], C, blend=.18), ball("nape", [0, 1.46, -.06], [.70, .70, .62], C, blend=.18)]
        at, ro, ln = (.0, 1.75, -.22), (-2, -20, 3), .86
    limbs, claws = [], []
    for n, sg in (("l", 1), ("r", -1)):
        limbs += [ball("thigh_"+n, [sg*.43, .40, .02], [.44, .74, .82], C, blend=.10, rotate=[18, 0, -sg*8]), spl("shank_"+n, [(sg*.46, .20, .02, .17), (sg*.45, .10, .28, .105), (sg*.46, .085, .42, .085)], C, .06)]
        a, b = paw_("hind_"+n, A([sg*.49, 0, .56]), dict(w=.25, l=.40, h=.135, toes=5, claw=.055, horn=CLAW, toe=PAW, turn=14), PAW); limbs += a; b[0]["at"][1] = .020; claws += b
        sh, el, wr = ((sg*.36, 1.24, .10), (sg*.50, .90, .24), (sg*.23, .92 if sg > 0 else .98, .56)) if kind == "a" else ((sg*.38, 1.24, .08), (sg*.52, .88, .20), (sg*.19, 1.02, .54))
        limbs += [ball("shoulder_"+n, [sg*.34, 1.17, .08], [.34, .50, .42], C, blend=.10), spl("arm_"+n, [(*sh, .15), (*el, .135), (*mix(el, wr, .55), .112), (*wr, .080)], C, .05)]
        h = A(wr); hand = [ball("palm", R(h+A([-sg*.02, -.055, .055])), [.17, .17, .14], PAW, blend=.04)]
        for i in range(4):          # long digging claws, bent down and in
            u = (i-1.5)*.048; p = h+A([sg*u*1.0-sg*.03, -.09, .085-.012*abs(i-1.5)]); q = p+A([sg*u*.4-sg*.015, -.085, .035]); e = q+A([-sg*.02, -.13-.015*(i in (1, 2)), -.005])
            hand.append(spl(f"finger{i}", [(*p, .036), (*mix(p, q, .5), .034), (*q, .030)], PAW, .012)); claws.append(spl(f"claw_{n}{i}", [(*q, .023), (*mix(q, e, .5), .020), (*e, .010)], CLAW))
        limbs += hand
    tl = [spl("tail", [(0, .22, -.74, .16), (.02, .13, -1.02, .095), (.06, .095, -1.32, .080), (.12, .10, -1.58, .050)], C, .06)]
    h = Head(C)
    h.mass(ball("skull", [0, .03, .36], [.86, .80, .78], C), ball("crown", [0, .20, .40], [.64, .46, .62], C, blend=.10), ball("cheek", [.21, -.13, .46], [.46, .52, .56], C, blend=.10, **M),
           spl("muzzle", [(0, .04, .56, .27), (0, -.01, .76, .205), (0, -.03, .87, .150)], C, .09), ball("lips", [.075, -.115, .83], [.21, .20, .24], BE, blend=.05, **M), ball("chin", [0, -.235, .72], [.20, .15, .26], BE, blend=.05))
    h.line("mouth", [(1.0, -.185), (.90, -.205), (.80, -.205), (.70, -.170)], .015, "#4a3226", deep=.012)
    h.line("philtrum", [(0, -.07), (0, -.12), (0, -.19)], .012, "#5a3c2e", view=front, deep=.012, mirror=None)
    h.eye((.20, .15, .60), 50, .068, .063, 0, iris="#1a100b", el=14, brow=.5, pupil=(.72, .72), rim="#3a281c", sink=-.06, bulge=.58); glint(h, .3, .4, .26)
    h.coat.append(grp("ears", [ball("shell", [.335, .275, .24], [.10, .25, .23], CR, rotate=[0, -24, -24]), ball("cup", [.372, .272, .275], [.07, .15, .14], "#6b4c38", mode="sub", blend=.015, rotate=[0, -24, -24])], blend=.025, **M))
    hd = h.place(at, ro, ln, .08); W = lambda *q: h.world(q, at, ro, ln); wd = lambda *d: rot(ro) @ A(d); inv = lambda q: rot(ro).T @ (A(q)-A(at))/ln
    skin = [grp("Head", [ball("nose", [0, .005, .995], [.165, .115, .11], "#7c5043", blend=0), ball("nostril", [.042, -.004, 1.042], [.036, .030, .04], "#2a1512", mode="sub", blend=.006, **M), box("cleft", [0, -.045, 1.03], [.010, .06, .05], "#3f231d", mode="sub", blend=.004),
                         spl("teeth", [(.026, -.150, .925, .030), (.026, -.215, .930, .026)], "#efe2bd", **M)] if kind == "b" else
                        [ball("nose", [0, .005, .995], [.165, .115, .11], "#7c5043", blend=0), ball("nostril", [.042, -.004, 1.042], [.036, .030, .04], "#2a1512", mode="sub", blend=.006, **M), box("cleft", [0, -.045, 1.03], [.010, .06, .05], "#3f231d", mode="sub", blend=.004)], at=R(at), rotate=list(ro), size=ln)]
    under = [*core, *limbs, *tl]; F = Hide(under+hd["coat"])
    B = [((0, 1.45, .38), (0, -1, .15), .20, .034, .12), ((.25, 1.3, .32), (.1, -1, .1), .22, .036, .12), ((0, .95, .45), (0, -1, .1), .24, .038, .12), ((.25, .65, .45), (.2, -1, .0), .25, .040, .10), ((0, .35, .42), (0, -1, -.2), .20, .036, .08),
         ((.55, 1.0, -.1), (.1, -1, -.25), .24, .038, .10), ((.60, .6, -.3), (.1, -1, -.3), .26, .040, .10), ((.60, .5, .2), (.1, -.9, .4), .22, .036, .08), ((.55, .15, .1), (.1, -.5, .8), .16, .030, .05), ((0, 1.45, -.45), (0, -1, -.35), .24, .038, .10), ((0, 1.0, -.72), (0, -1, -.1), .26, .040, .10), ((.3, .6, -.85), (.1, -1, -.05), .26, .040, .10), ((.2, .25, -.85), (.0, -.6, -.8), .20, .036, .10),
         ((0, .22, -1.0), (0, -.1, -1), .16, .028, .10), ((.07, .15, -1.4), (.12, -.02, -1), .15, .024, .16), ((.50, .95, .15), (.1, -1, .3), .18, .032, .08), ((.35, .92, .45), (-.5, .05, .8), .13, .026, .05)]
    f0 = flow(B); hb = [(R(W(sg*q[0], *q[1:])), R(wd(sg*d[0], *d[1:])), l*ln, r*ln, st) for q, d, l, r, st in (((0, .16, .86), (0, .8, -1), .10, .032, .02), ((.12, -.05, .82), (.9, -.1, -1), .13, .034, .04), ((0, .38, .55), (0, .4, -1), .18, .040, .05), ((.33, -.10, .55), (.5, -.5, -1), .22, .044, .08), ((0, .42, .25), (0, -.2, -1), .22, .044, .06), ((.40, .05, .30), (.2, -.8, -1), .22, .044, .08), ((.10, -.25, .65), (.3, -1, -.6), .18, .040, .08), ((.2, -.32, .4), (.2, -1, -.5), .20, .042, .08)) for sg in (1, -1)]
    from ga_03 import _flow_raw
    f = _flow_raw([*[x for q, d, l, r, s in B for x in ([(q, d, l, r, s)] if q[0] == 0 else [(q, d, l, r, s), ((-q[0], *q[1:]), (-d[0], *d[1:]), l, r, s)])], *hb])
    def tone(q, N, g):
        u = inv(q); u[0] = abs(u[0])
        if q[1] > 1.40 and u[2] > .0 and u[1] > -.42:
            if u[1] > .24 and u[2] < .72: return pick(g, CR, BK, "#9c7449")
            if u[1] < -.08 and u[2] > .58: return pick(g, BE, "#dcc096")
            if u[1] < .0: return pick(g, "#c69e6c", BE, C)
            return pick(g, C, "#c0945f", CR)
        if N[2] > .35 and abs(q[0]) < .42 and q[1] > .15: return pick(g, BE, "#c9a673", "#dabd91")
        if N[2] < -.25 or q[2] < -.55: return pick(g, BK, CR, "#845e39")
        return pick(g, C, "#c39a69", CR)
    eyes_ = [(W(sg*.27, .165, .68), .080) for sg in (1, -1)]; ears_ = [(W(sg*.37, .275, .28), .095) for sg in (1, -1)]
    hands_ = [(A(x["at"]), .17) for x in limbs if x["name"] == "palm"]+[(A([sg*.50, .05, .62]), .30) for sg in (1, -1)]
    skip = lambda P: near(P, *eyes_, *ears_, *hands_, (W(0, .0, .99), .085)) | (P[:, 1] < .05)
    def face(P): u = (P-A(at)) @ rot(ro)/ln; return (u[:, 2] > .0) & (u[:, 1] > -.36) & (P[:, 1] > 1.40)
    if kind == "a": fur = pelt("fur", F, f, tone, 4, .42, lambda P: skip(P) | face(P), jit=9, curl=9, lift=.22)
    else:
        big = lambda P: (lambda d, l, r, s: (d, l*1.2, r*1.35, s*.5))(*f(P)); fur = pelt("fur", F, big, tone, 7, .34, lambda P: skip(P) | face(P), jit=8, curl=6, flat=.40)
    ff = lambda P: (lambda d, l, r, s: (d, l*.8, r*.78, s*.35))(*f(P)); fur += pelt("facefur", F, ff, tone, 5, .20, lambda P: skip(P) | ~face(P) | near(P, (W(0, -.05, .92), .13), *[(W(sg*.10, -.20, .85), .075) for sg in (1, -1)], *[(W(sg*.18, -.19, .74), .06) for sg in (1, -1)]), jit=6, curl=5, flat=.18); print("locks", len(fur))
    about = "Gopher sitting up: pear-shaped body on broad haunches, long hind feet with five clawed toes, forepaws held before the chest with long digging claws, blunt broad head with full cheeks, small round ears set low, dark eyes, short tail laid out behind. Coat: overlapping locks scattered over the skin along the flow of the fur, pale in front, darker on back and crown."
    return pack("gopher", ["gophers", "pocket gopher"], about, [("Meat", "meat", [grp("flesh", [*inflate(core, -.09, "#a8443c"), FLOOR("#a8443c")])], .6, 0), ("Fur", "fur", [grp("coat", [*under, *hd["coat"], *fur, FLOOR(BK)])], .85, 1), ("Skin", "skin", skin, .4, 0), ("Horn", "horn", claws, .4, 0), ("Eyes", "obsidian", hd["eyes"], .1, 0)], .142, "garden",
                spot([grp("Head", h.F.sh, at=R(at), rotate=list(ro), size=ln)], W(0, .27, .38), ro))

# ---------------------------------------------------------------- sardine (1 unit = 1 cm), 20 cm long, upright on belly and fins
def sardine(kind):
    ZN, ZT = 9.2, -6.6                       # tip of the nose, root of the tail
    # z: upper edge, lower edge, half width; the middle of the body is y 0
    tab = [(9.1, .10, -.12, .16), (8.5, .52, -.60, .48), (7.4, .98, -1.10, .74), (6.0, 1.34, -1.50, .92), (4.0, 1.60, -1.84, 1.04), (1.5, 1.66, -1.96, 1.06), (-1.5, 1.42, -1.66, .90), (-4.0, 1.00, -1.10, .62), (-5.8, .72, -.74, .40), (-7.0, .66, -.68, .30)]
    zs = A([t[0] for t in tab])[::-1]; col = lambda i: A([t[i] for t in tab])[::-1]; up = lambda z: np.interp(z, zs, col(1)); lo = lambda z: np.interp(z, zs, col(2)); hw = lambda z: np.interp(z, zs, col(3))
    SIL, SIL2, BLU, BLU2, BLU3, WHI, FIN = "#bccad5", "#d2dbe1", "#1f3f63", "#2f5f8c", "#5b8bb0", "#eef0ee", "#9b9c94"
    def body(d=0, c=SIL):
        out = []
        for i, f in enumerate((0, 1, -1)):  # three cords one above the other: a tall oval section
            out.append(spl(f"body{i}", [(0, (up(z)+lo(z))/2+f*max(0, (up(z)-lo(z))/2-hw(z)*.86), z, max(.02, hw(z)*(1 if f == 0 else .86)+d)) for z in [t[0] for t in tab]], c, .5 if i else 0))
        return out
    if kind == "b":
        def body(d=0, c=SIL): return [spl("body", [(0, (up(z)+lo(z))/2, z, hw(z)+d) for z in [t[0] for t in tab]], c), spl("back", [(0, up(z)-hw(z)*.72, z, hw(z)*.72+d) for z in [t[0] for t in tab]], c, .4), spl("keel", [(0, lo(z)+hw(z)*.60, z, hw(z)*.60+d) for z in [t[0] for t in tab]], c, .5)]
    F = Hide(body()); sd = side(1)
    sd = lambda z, y: (A([6., y, z]), A([-1., 0, 0]))
    GZ = 5.6                                 # hind edge of the gill cover
    # scales: roof tiles from tail to head, colour by height: the border between colours is always the edge of a scale
    pz, py = (.50, .43) if kind == "a" else (.80, .66); sc = []; rays = []; info = []
    n = int((GZ-.1-ZT)/pz)
    for i in range(n):
        z = ZT+.15+pz*i
        for j in range(-7, 8):
            t = (j+(.5 if i % 2 else 0))*py*(.55+.45*np.interp(z, zs, up(zs)-lo(zs))/3.6)
            m = (up(z)+lo(z))/2; H = (up(z)-lo(z))/2
            if abs(t) > H*.95: continue
            rays.append(sd(z, m+t)); info.append((z, t/H, H, i, j))
    P, N = F.hits(rays); g = np.random.default_rng(3)
    for p, nn, (z, t, H, i, j) in zip(P, N, info):
        k = (.55+.45*2*H/3.6); w = py*k*1.55; l = pz*1.75
        c = pick(g, BLU, "#1a3553") if t > .66 else pick(g, BLU2, "#285480") if t > .40 else pick(g, BLU3, "#6d9abb") if t > .20 else pick(g, "#c9cfc4", "#bfc8c6") if t > .04 else pick(g, SIL, SIL2, "#b7c4ce") if t > -.55 else pick(g, WHI, "#d9dfe0")
        fz = A([0, 0, 1.]); u = unit(fz-nn*(fz@nn)); v = np.cross(nn, u); n2 = unit(nn+u*.17); u2 = unit(fz-n2*(fz@n2)); MM = np.column_stack([np.cross(n2, u2), n2, u2])       # local y out of the skin, z to the head, hind edge lifted
        sc.append(ball(f"scale{i}_{j}", R(p-nn*.045+u*.10), R([w, .26, l]), c, rotate=euler(MM), **M))
    top = [spl("back_line", [(0, up(z)-.30, z, .37) for z in np.linspace(5.4, -6.6, 9)], BLU)]; bel = [spl("belly_line", [(0, lo(z)+.10, z, .20) for z in np.linspace(5.2, -6.4, 9)], WHI)]
    # head: smooth plates in steps
    hz = lambda z0, z1: box("zone", [0, 0, (z0+z1)/2], [9, 9, z1-z0], SIL, mode="intersect")
    HD, HD2 = "#b9c3c6", "#8d9ca4"
    gill = grp("gill_cover", [grp("w", [S("cylinder", "disc", [0, -.12, 6.55], [2.75, 9, 2.30], HD, axis="x"), box("fore", [0, 0, 7.4], [9, 9, 1.6], HD)]), *[{**x, "mode": "intersect", "blend": .06} for x in [grp("skin", bigger(body(), .15, HD))]]])
    pre = grp("cheek", [S("cylinder", "disc", [0, -.20, 7.25], [2.2, 9, 1.75], "#c7ced0", axis="x"), grp("skin", bigger(body(), .22, "#c7ced0"), mode="intersect", blend=.05)])
    crown = grp("crown", [box("c", [0, 1.55, 7.2], [3, 1.9, 4.6], BLU, rotate=[13, 0, 0]), grp("skin", bigger(body(), .20, BLU), mode="intersect", blend=.05)])
    F2 = Hide([*body(.16)]); ln_ = lambda nme, pts, w, c, **k: groove(nme, F2, sd, pts, w, c, k.pop("deep", w*.9), **M, **k)
    cuts = [ln_("mouth", [(9.0, -.10), (8.6, -.26), (8.15, -.46)], .06, "#333b40"), *[ln_(f"gill_ray{i}", [(6.9-.05*i, -.55-.16*i), (6.3-.05*i, -.62-.20*i), (5.75, -.45-.30*i)], .035, HD2) for i in range(3)], ln_("operculum", [(5.62, .75), (5.42, .1), (5.52, -.6), (5.95, -1.15)], .055, "#5a6a74")]
    jaw = [spl("lower_jaw", [(0, -.16, 9.05, .14), (0, -.38, 8.6, .20), (0, -.70, 7.9, .24)], "#a9b4b8", .12)]
    e = Hide(body(.18)).hits([sd(7.72, .18)]); ep, en = e[0][0], e[1][0]; EM = euler(basis((0, 1, 0), en)); g_ = lambda nme, r, d, out, c: S("cylinder", nme, R(ep+en*out), [2*r, d, 2*r], c, rotate=euler(basis(en, (0, 1, 0))), round=.35, **M)
    ring_ = [g_("eye_ring", .50, .22, .02, "#d8d6c4"), g_("eye_ring2", .43, .24, .035, "#c8a860")]
    eyes = [ball("eye", R(ep+en*.02), [.66, .66, .42], "#0c0d10", rotate=EM, **M), ball("glint", R(ep+en*.20+A([0, .11, .10])), [.13]*3, "#eef2f4", **M)]
    # fins: fans of rays with a thin web, all in one piece
    def fan(nme, rays_, r0, r1, c, c2, m=3, blend=.10, **k):
        """rays_: (root, tip) corner rays; m rays between each pair."""
        out = []; ks = []
        for (a0, b0), (a1, b1) in zip(rays_, rays_[1:]):
            for i in range(2*m-1): t = i/(2*m-1); ks.append((mix(a0, a1, t), mix(b0, b1, t)))
        ks.append((A(rays_[-1][0]), A(rays_[-1][1])))
        for i, (a, b) in enumerate(ks): out.append(spl(f"ray{i}", [(*a, r0), (*mix(a, b, .5), (r0+r1)/2), (*b, r1)], c if i % 2 else c2, blend if i else 0))
        return grp(nme, out, **k)
    F1, F3 = "#aaaa9c", "#999a90"
    dors = fan("dorsal", [((0, 1.45, 2.2), (0, 3.15, 1.0)), ((0, 1.45, 1.2), (0, 2.75, .10)), ((0, 1.40, .1), (0, 2.05, -1.05)), ((0, 1.35, -.5), (0, 1.70, -1.35))], .13, .10, F1, F3)
    tl = [fan(f"tail{q}", [((0, q*.40, -6.3), (0, q*2.85, -9.9)), ((0, q*.30, -6.4), (0, q*2.05, -9.1)), ((0, q*.15, -6.5), (0, q*1.10, -8.5)), ((0, 0, -6.6), (0, q*.12, -8.1))], .17, .10, F1, F3, 3) for q in (1, -1)]
    anal = fan("anal", [((0, -1.05, -3.1), (0, -1.85, -3.9)), ((0, -.80, -4.6), (0, -1.30, -5.2)), ((0, -.62, -5.6), (0, -.95, -6.1))], .12, .10, F1, F3, 4)
    pel = fan("pelvic", [((.32, -1.70, .4), (1.05, -2.62, -.75)), ((.42, -1.55, -.2), (1.20, -2.35, -1.25)), ((.40, -1.45, -.6), (.95, -2.00, -1.45))], .12, .10, F1, F3, 2, **M)
    pec = fan("pectoral", [((.86, -.95, 5.35), (1.40, -1.25, 3.0)), ((.88, -1.12, 5.30), (1.48, -1.60, 3.1)), ((.80, -1.28, 5.25), (1.34, -1.90, 3.5))], .12, .10, F1, F3, 3, **M)
    skin = [grp("fish", [*[{**x, "color": BLU2} if x["name"] in ("body1", "back") else x for x in body()], *top, *bel, *sc, gill, pre, crown, *jaw, *ring_, *cuts], blend=0), dors, *tl, anal, pel, pec]
    about = "Sardine about 20 cm long: slim compressed body, deepest a third of the way back, narrow tail root and deep forked tail. Blue-black back, pale stripe, silver sides and white belly are laid in rows of overlapping scales, so every colour border is a scale edge; smooth gill cover, cheek and crown plates in steps, large ringed eye, slanting mouth, fins as fans of rays. Rests upright on belly and pelvic fins."
    c, T_, w = spot(body(.15), (0, .72, 7.3), (0, 0, 0))
    lift = 2.83
    out = pack("sardine", ["pilchard", "little fish", "fish"], about, [("Fish", "fish", bigger(body(), -.12, "#c98f86"), .6, 0), ("Skin", "skin", skin, .25, 1), ("Eyes", "obsidian", eyes, .1, 0)], .01, "harbour", (c, T_, w))
    for l in out[2]: l["shapes"][0]["at"][1] = round(lift*.01, 4)
    out[1]["sockets"]["head"]["at"][1] = round((.72+lift)*.01, 4)
    return out

# ---------------------------------------------------------------- clothes: helpers
def out_(is_, aka, about, mats, shapes, setting, size, mount="ground", up=0, clear={}):
    """mats: {layer: material or dict}; shapes: {layer: (shapes, roughness[, metal])}. Drawn in design units, `up` lifts everything."""
    ls = []
    for n, (sh, *rm) in shapes.items():
        l = L(n, [grp(n, sh, at=[0, round(up*size, 5), 0], size=size)], *rm)
        if n in clear: l["transparency"] = clear[n]
        ls.append(l)
    return about, T(is_, aka, mats, mount, setting=list(setting)), ls
def slab_cut(n, p, normal, c, mode="sub", blend=0, B=20):
    """Half space: everything on the side of `normal` beyond point p."""
    N = unit(normal); return box(n, R(V(p)+N*B/2), [B, B, B], c, mode=mode, blend=blend, rotate=euler(basis(N, (0, 0, 1) if abs(N[2]) < .9 else (1, 0, 0))))

# ---------------------------------------------------------------- bandanna (decimetres), tied, as round a neck
def bandanna(kind):
    RED, RED2, DK, WH = "#c4202c", "#a81a25", "#7d121b", "#f1ebe4"
    prof = [[.90, -.30], [1.00, .0], [1.14, .55], [1.20, 1.05], [1.17, 1.55], [1.06, 1.95], [.96, 2.40], [.94, 2.8]]
    if kind == "a":
        def shell(g=0, t=.085, c=RED): return [lathe("cone", [0, 0, 0], [[r+g, y] for r, y in prof], c), lathe("hollow", [0, 0, 0], [[r+g-t, y] for r, y in ([.9, -.4], *prof, [.94, 2.9])], RED2, mode="sub")]
    else:
        rr = lambda y: float(np.interp(y, [q[1] for q in prof], [q[0] for q in prof])); ys = np.linspace(-.05, 2.45, 17)
        def shell(g=0, t=.085, c=RED):      # the sheet as swags: cords that run round the neck and sag in front
            k = []
            for i, y in enumerate(ys):
                w = .05*math.sin(i*1.9)+.02*math.sin(i*3.1); pts = []
                for a in range(0, 390, 30):
                    f = .5+.5*math.cos(math.radians(a)); q = rr(y)+w*(.35+.65*f); yy = y+.10-.20*f; pts.append((q*math.sin(math.radians(a)), yy, q*math.cos(math.radians(a)), .088+g))
                k.append(spl(f"swag{i}", pts, c, .07 if i else 0))
            return k
    rim = lambda blend=.0, dy=0: slab_cut("rim", (0, 1.62+dy, 1.1), (0, 1, .33), RED2, blend=blend)      # low in front, high behind
    low = lambda d=0: [slab_cut(f"vee{q}", (0, d, 0), (q*1.0, -1.02, 0), RED2, blend=.02) for q in (1, -1)]
    front = grp("front", [grp("sheet", shell()), box("half", [0, 1.5, 5-.06], [9, 9, 10], RED, mode="intersect"), *low(.0), rim()])
    under = grp("under_layer", [grp("sheet", shell(-.05, .07, RED2)), box("half", [0, 1.5, 5-.06], [9, 9, 10], RED2, mode="intersect"), slab_cut("v1", (.0, -.10, 0), (1, -1.10, 0), RED2), slab_cut("v2", (.0, -.16, 0), (-1, -.93, 0), RED2), rim(0, -.02), slab_cut("side_end", (0, 1.10, 0), (0, -1, -1.4), RED2), box("tip", [0, -1.09, 0], [9, 2, 9], RED2, mode="sub")])
    band = grp("band", [grp("sheet", shell()), box("half", [0, 1.5, -5+.06], [9, 9, 10], RED, mode="intersect"), slab_cut("low", (0, 1.10, 0), (0, -1, -.74), RED2, blend=.02), rim()])
    C = Cloth([front]); Cb = Cloth([band]); az = C.az((0, 0))
    # rolled neck edge: a soft double fold that follows the cut
    edge = []; ye = lambda z: 1.62-.33*(z-1.1)
    for k_, (dr, dy, r) in enumerate(((-.03, .0, .062), (.02, -.115, .050))):
        pts = []
        for a in range(-165, 170, 15):
            z = 1.1*math.cos(math.radians(a)); y = ye(z)-.02+dy; q = float(np.interp(y, [v[1] for v in prof], [v[0] for v in prof]))+dr; pts.append((q*math.sin(math.radians(a)), y, q*math.cos(math.radians(a)), r*(1-.25*(abs(a)/165)**3)))
        edge.append(spl(f"roll{k_}", pts, RED, .03))
    # ---- the print, laid on the cloth: places are (cm round the neck from the middle, height)
    sa = lambda s: math.degrees(s/1.18); G = lambda n, pts, w=.026, m=4, F=C, **k: F.line(n, lambda s, y: az(sa(s), y), pts, w, WH, w*.10, 0, m, **k)
    vy = lambda s, d: abs(1.18*math.sin(s/1.18))*.98+d
    pr = []
    for j, (d, w) in enumerate(((.20, .022), (.42, .022))): pr += [G(f"border{j}{q}", [(q*s, vy(s, d)) for s in np.linspace(0, 1.15-(d*.55), 7)], w, 3) for q in (1, -1)]
    def dots(n, pts, r, F=C): P, N = F.at(lambda s, y: az(sa(s), y), pts, -r*.35); return [ball(f"{n}{i}", R(p), [2*r]*3, WH) for i, p in enumerate(P)]
    pr += dots("bead", [(q*s, vy(s, .31)) for q in (1, -1) for s in np.arange(.06, 1.0, .125)], .030)
    PA = [(0, -1), (.75, -.75), (1, 0), (.8, .85), (.15, 1.55), (-.75, 1.95), (-1.45, 1.75), (-.85, 1.45), (-.70, .85), (-.95, .2), (-.75, -.65), (0, -1)]
    def paisley(n, s0, y0, z, turn, q, fringe=True):
        a = math.radians(turn); f = lambda x, y, k=1: (s0+q*z*k*(x*math.cos(a)-y*math.sin(a)), y0+z*k*(x*math.sin(a)+y*math.cos(a)))
        o = [G(n+"_out", [f(*p) for p in PA], .024, 3), G(n+"_in", [f(p[0]*.55, p[1]*.55-.12) for p in PA], .019, 3)]
        return o+dots(n+"_eye", [f(-.05, -.15)], .034)+(dots(n+"_fringe", [f(p[0]*1.42+.05, p[1]*1.30-.05) for p in (PA[1], PA[2], PA[3], PA[4], PA[10], PA[9])], .021) if fringe else [])
    for q in (1, -1): pr += paisley(f"big{q}", q*.34, .92, .165, -34, q)+paisley(f"side{q}", q*.90, 1.36, .115, -60, q, False)
    pr += [G("heart", [(0, .60), (.075, .70), (.05, .77), (0, .73), (-.05, .77), (-.075, .70), (0, .60)], .019, 3)]+dots("flower", [(0, 1.25), *[(.085*math.cos(t), 1.25+.085*math.sin(t)) for t in np.linspace(0, 2*math.pi, 6)[:-1]]], .026)
    pr += dots("rim_dot", [(s, ye(1.1*math.cos(s/1.18))-.25) for s in np.arange(-1.45, 1.5, .29)], .030)
    pr += dots("back_dot", [(q*s, ye(1.1*math.cos(s/1.18))-.30) for q in (1, -1) for s in (2.0, 2.35, 2.7, 3.05)], .030, Cb)
    # inside of the band, seen over the front: dots
    si = [math.radians(a) for a in (120, 138, 156, 204, 222, 240)]; O = [(0, ye(1.1*math.cos(a))-.24, 0) for a in si]; Di = [(math.sin(a), 0, math.cos(a)) for a in si]; P, _ = Cb.F.hits(O, Di, 40); pr += [ball(f"in_dot{i}", R(p), [.075]*3, WH) for i, p in enumerate(P)]
    # soft folds that hang from the shoulders
    fold = [C.line(f"fold{q}{i}", lambda s, y: az(sa(s), y), [(q*a, b) for a, b in pts], w, RED, -w*.62, w*.9, 3, fade=True) for q in (1, -1) for i, (pts, w) in enumerate((([(1.55, 1.70), (1.25, 1.22), (.85, .98)], .085), ([(1.35, 1.75), (.95, 1.42), (.45, 1.30)], .070)))] if kind == "a" else []
    # knot and two ears
    K = V(0, 2.02, -1.06)
    knot = [ball("knot", R(K), [.46, .40, .38], RED), spl("wrap", [R(K+V(x, y, z)) + [r] for x, y, z, r in ((-.02, -.20, .10, .07), (-.06, -.10, -.15, .10), (.0, .06, -.19, .11), (.06, .19, -.06, .09), (.05, .16, .12, .07))], RED, .02),
            spl("tuck_l", [R(K+V(x, y, z)) + [r] for x, y, z, r in ((.38, -.05, .16, .13), (.2, .0, .0, .11), (.05, .0, -.05, .08))], RED, .03), spl("tuck_r", [R(K+V(x, y, z)) + [r] for x, y, z, r in ((-.38, -.05, .16, .13), (-.2, .0, .0, .11), (-.05, .0, -.05, .08))], RED, .03),
            *[spl(f"crease{i}", [R(K+V(x, y, z)) + [.022] for x, y, z in pts], DK, .02, mode="sub") for i, pts in enumerate((((-.13, .17, -.10), (-.10, .0, -.20), (-.13, -.16, -.12)), ((.15, .16, -.10), (.13, .0, -.19), (.10, -.16, -.12))))]]
    def ear(q, tip, wd, seed):
        t0 = K+V(q*.10, .06, -.02); t1 = K+V(*tip); d = t1-t0; e = unit(np.cross(d, (0, .15, 1.))); e = e if e[1] > 0 else -e; n = unit(np.cross(d, e)); n = n if n[2] < 0 else -n; k = []
        for i, u in enumerate(np.linspace(-1, 1, 6)):
            wv = .035*(1 if i % 2 else -1); k.append(spl(f"cord{i}", [(*(t0+e*u*.05), .055), (*(t0+d*.35+e*u*wd*.62+n*wv), .062), (*(t0+d*.66+e*(u*wd*(.80 if u > 0 else .62))+n*(wv*1.2)), .054), (*(t1+e*u*.03), .036)], RED if i not in (0, 5) else RED2, .055 if i else 0))
        return grp(f"ear{q}", k)
    ears = [ear(1, (1.02, .74, -.10), .30, 1), ear(-1, (-.98, .80, -.16), .30, 2)]
    hem = [C.line(f"hem{q}", lambda s, y: az(sa(s), y), [(q*s, vy(s, .075)) for s in np.linspace(.02, 1.25, 7)], .016, DK, .004, .01, 3, mode="sub") for q in (1, -1)]
    about = "Red bandanna folded to a triangle and tied, open in the middle as round a neck. Mass: one turned sheet of cloth, hollow. Cut: neck edge low in front and high behind, the two sides of the triangle in front, a band that narrows to the back. Added: rolled neck edge, second layer of the fold showing below, soft folds from the shoulders, a knot with two creased ears. The print, borders, beads and teardrops in white, is raised a little."
    return out_("bandanna", ["bandana", "neckerchief", "kerchief"], about, {"Cotton": {"material": "cotton", "hollow": True}}, {"Cotton": ([grp("cloth", [under, front, *fold, *hem, band, *edge, *knot, *ears, {**shell()[-1], "name": "hollow_again"}] if kind == "a" else [under, front, *hem, band, *edge, *knot, *ears]), *pr], .85)}, ["home", "bedroom"], .1, up=.09)

# ---------------------------------------------------------------- goggles (centimetres), clear safety goggles
def goggles(kind):
    CL, CL2, EDGE, LENS, BLK, RUB, RUB2 = "#c9d3d8", "#aebcc4", "#e4ebee", "#7d97a3", "#24262a", "#4a4038", "#342c26"
    a = kind == "a"; W_, H_, RC = 8.1, 4.1, 3.3; RF, RB = (14., 8.6) if a else (11.5, 8.6); ZF = 3.4
    def outline(n, g, z0, z1, c, **k):
        """The mask outline, g larger all round: rounded box with a nose arch."""
        zc, d = (z0+z1)/2, z1-z0; rc = RC+g; x, y = W_-RC, H_-RC
        kids = [cyl("top", [x, y, zc], rc, d, c, axis="z", **M), cyl("low", [x, -y, zc], rc, d, c, axis="z", **M), box("wide", [0, 0, zc], [2*(W_+g), 2*y, d], c), box("tall", [0, .4, zc], [2*x, 2*(H_+g)-.8, d], c),
                S("cylinder", "nose", [0, -H_-.55, zc], [2*(2.45-g), d+.1, 2*(3.7-g)], c, axis="z", mode="sub", blend=max(0, .9+g))]
        return grp(n, kids, **k)
    zf = lambda r=0, c=EDGE: cyl("front_curve", [0, 0, ZF-RF], RF+r, 30, c, mode="intersect", blend=.12)
    face = lambda r=0: cyl("face_curve", [0, 0, -1.0-RB-.4], RB+r, 30, CL2, mode="sub", blend=.10)
    def tier(n, g0, g1, r0, r1, c, extra=()):
        """A ring of the outline between g0 (inner) and g1, r0..r1 behind the front curve."""
        return grp(n, [outline("o", g1, -8, 4, c), zf(-r0), outline("i", g0, -9, 5, c, mode="sub", blend=.08), cyl("back", [0, 0, ZF-RF], RF-r1, 30, c, mode="sub", blend=.10), *extra])
    walls = grp("walls", [outline("o", -.18, -7.2, 4, CL), zf(-.25), outline("i", -.72, -9, 5, CL2, mode="sub"), face()])
    rim = tier("rim", -.90, .36, 0, .72, EDGE); step = tier("step", -.70, .10, .5, 1.25, CL)
    seal = grp("face_seal", [outline("o", .55, -8, 4, CL2), cyl("f", [0, 0, -1.4-RB], RB+.75, 30, CL2, mode="intersect", blend=.1), outline("i", -1.15, -9, 5, CL2, mode="sub", blend=.1), face()])
    ribs = [grp("waist_groove", [tier("g", .02, 1.2, 2.2, 2.6, CL2)], mode="sub", blend=.08)]
    vents = []
    if a:
        for sg in (1, -1):
            for x in ((2.6, 5.0) if sg > 0 else (5.0,)):
                z = 0.7-(x/8)**2*1.6; vents += [cyl(f"vent{sg}{x}", [x, sg*(H_-.15), z], .62, .85, CL, round=.25, **M), cyl(f"vent_hole{sg}{x}", [x, sg*(H_+.25), z], .32, .5, CL2, mode="sub", **M)]
    else:
        vents = [grp("slots", [box(f"slot{x}", [x, H_-.2, .55-.03*x*x], [.55, 1.6, .9], CL2, round=.5, **M) for x in (.9, 2.1, 3.3, 4.5)], mode="sub"),
                 grp("ridges", [box("ridge", [0, 0, 0], [.35, 3.4, .5], EDGE, round=.4)], at=[7.95, 0, -2.4], repeat=lin(1, 1, 3, 0, 0, .95), **M)]
    bridge = [grp("brow_bar", [tier("bar", -.2, .22, 1.7, 2.1, EDGE)])] if not a else []
    lens = [grp("lens", [outline("o", -.60, -8, 4, LENS), zf(-.42, LENS), cyl("back", [0, 0, ZF-RF], RF-.90, 30, LENS, mode="sub")])]
    # side lugs with the strap clips
    lug = [grp("lug", [box("arm", [8.0, 0, -4.4], [1.0, 3.3, 2.6], CL, round=.35), box("slot", [8.35, 0, -4.9], [.5, 2.6, 1.1], CL2, mode="sub")], **M)]
    clip = [grp("clip", [box("plate", [8.75, 0, -4.6], [.75, 3.5, 2.2], BLK, round=.22), box("window", [9.1, 0, -4.35], [.5, 2.5, .55], "#0f1012", mode="sub", round=.2), box("ridge", [9.12, 0, -5.25], [.22, 3.0, .28], "#3a3d42", round=.4)], **M)]
    # strap: an oval loop behind the head, a second ply that comes back through the slider
    X, Z0, ZB = 8.75, -5.0, (-13.2 if a else -12.4); hz = Z0-ZB
    def loop(n, r0, r1, h, c, dy=0): return grp(n, [S("cylinder", "o", [0, dy, Z0], [2*(X+r1), h, 2*(hz+r1)], c, round=.06), S("cylinder", "i", [0, dy, Z0], [2*(X+r0), h+1, 2*(hz+r0)], c, mode="sub")])
    beh = lambda c: box("behind", [0, 0, Z0-.2-10], [40, 20, 20], c, mode="intersect")
    strap = [grp("strap", [loop("ply", -.22, .22, 2.5, RUB), *[grp(f"line{y}", [loop("l", .12, .5, .16, RUB2, y)], mode="sub") for y in (-.72, 0, .72)], beh(RUB)]),
             grp("second_ply", [loop("ply", .18, .56, 2.4, RUB), *[grp(f"line{y}", [loop("l", .47, .9, .16, RUB2, y)], mode="sub") for y in (-.72, 0, .72)], beh(RUB), box("part", [9.6, 0, -8.6], [8, 9, 8.6], RUB, mode="intersect", rotate=[0, 18, 0])])]
    ang = math.radians(28); sp = V((X+.35)*math.cos(ang), 0, Z0-(hz+.35)*math.sin(ang)); nn = unit((math.cos(ang)/X, 0, -math.sin(ang)/hz)); sm = euler(basis((0, 1, 0), nn))
    slider = [grp("slider", [box("frame", [0, 0, .05], [1.9, 3.5, .95], BLK, round=.25), box("hole_a", [.48, 0, .4], [.45, 2.7, .6], "#0f1012", mode="sub"), box("hole_b", [-.48, 0, .4], [.45, 2.7, .6], "#0f1012", mode="sub")], at=R(sp), rotate=sm)]
    about = "Clear safety goggles standing on their lower rim, the strap open as if worn. Mass: the mask outline, a rounded box with a nose arch, drawn at several sizes. Cut: bored right through, front bowed about an upright axis, back hollowed to a face. Tiers: raised lens rim, step, side walls with a groove, soft face seal. Added: vents above and below, side lugs with black clips, a ribbed elastic strap whose loose end comes back through a slider. The bowed lens is its own layer."
    return out_("goggles", ["safety goggles", "swim goggles", "swimming goggles"], about, {"Plastic": {"material": "plastic", "hollow": True}, "Clear_glass": "clear_glass", "Rubber": "rubber"},
                {"Plastic": ([grp("mask", [seal, walls, step, rim, *bridge, *ribs, *vents[:4 if a else 0], *vents[4 if a else 0:]]), *lug, *clip, *slider], .25), "Clear_glass": (lens, .05), "Rubber": (strap, .8)}, ["bath", "school"], .01, "surface", up=H_+.55, clear={"Clear_glass": .6})

# ---------------------------------------------------------------- jersey (decimetres), empty on a wooden hanger
def jersey(kind):
    B, BD, W, IN, WO, WO2, ST = "#2a55a8", "#1a3672", "#e9ebee", "#1d3f82", "#c08a52", "#9a6a3a", "#b4b8bd"; t = .10; a = kind == "a"
    rows = [(-.6, 2.40, 1.16, 0), (.8, 2.36, 1.14, 0), (2.4, 2.26, 1.08, .02), (4.0, 2.20, 1.06, .04), (5.0, 2.16, 1.06, .04), (5.8, 1.98, .96, .0), (6.3, 1.62, .78, -.05)]
    if not a: rows = [(y, w*.94, d*1.12, z) for y, w, d, z in rows]
    torso = ovals("body", rows, B)
    torso += [spl("shoulder", [(.40, 6.98, -.12, .47), (1.05, 6.74, -.12, .47), (1.78, 6.32, -.10, .50)], B, .28, **M), spl("nape", [(-.42, 6.88, -.45, .44), (0, 6.90, -.55, .46), (.42, 6.88, -.45, .44)], B, .25), ball("chest", [.90, 5.0, .55], [1.7, 1.8, .86], B, blend=.35, **M)]
    C0 = Cloth(torso); fr, bk = C0.fr, C0.bk; g = np.random.default_rng(4)
    fl = [("pit1", fr, [(1.85, 5.05), (1.35, 4.55), (.75, 4.35)], .12), ("pit2", fr, [(1.95, 4.75), (1.60, 4.0), (1.45, 3.1)], .13), ("pit3", fr, [(-1.90, 5.0), (-1.30, 4.6), (-.6, 4.5)], .12), ("pit4", fr, [(-1.95, 4.7), (-1.65, 3.9), (-1.55, 2.9)], .13), ("fall1", fr, [(.62, 4.0), (.70, 2.4), (.66, .3)], .13), ("fall2", fr, [(-.35, 3.9), (-.42, 2.2), (-.36, .3)], .12), ("fall3", fr, [(-1.15, 3.3), (-1.10, 1.8), (-1.16, .3)], .13), ("fall4", fr, [(1.45, 2.7), (1.42, 1.5), (1.50, .3)], .12),
          ("b1", bk, [(1.8, 5.2), (1.1, 4.8), (.4, 4.9)], .13), ("b2", bk, [(-1.8, 5.1), (-1.2, 4.6), (-.5, 4.6)], .13), ("b3", bk, [(.85, 4.0), (.80, 2.2), (.86, .3)], .14), ("b4", bk, [(-.55, 4.2), (-.62, 2.3), (-.55, .3)], .13), ("b5", bk, [(-1.5, 3.2), (-1.46, 1.8), (-1.52, .3)], .12)]
    folds = [C0.line(n, v, q, w, B, -w*.50, w*1.0, 3, fade=True) for n, v, q, w in fl]
    base = [*torso, *folds]; C = Cloth(base)
    TU = {q: Tube([(sg*1.72, 6.12, -.10, .66), (sg*2.22, 5.45, -.06, .74), (sg*2.72, 4.84, .02, .80), (sg*3.08, 4.25, .08, .86)] if a else [(sg*1.74, 6.10, -.10, .66), (sg*2.18, 5.35, -.05, .73), (sg*2.42, 4.55, .05, .77), (sg*2.52, 3.75, .14, .82)]) for q, sg in (("L", 1), ("R", -1))}
    sl, trims, ends = [], [], {}
    for q, sg in (("L", 1), ("R", -1)):
        T_ = TU[q]; k = [T_.shape("sleeve", B), *[T_.ring(f"crease{i}", u, r_, B, a0, a1, lift=-r_*.5, slant=s_, m=6, fade=True, blend=r_) for i, (u, r_, a0, a1, s_) in enumerate(((.22, .10, 60, 250, .06), (.36, .09, 200, 350, -.05), (.46, .08, 90, 240, .05)))]]
        e = T_.at(1); d = T_.dir(1); ends[q] = lambda c, o=0, e=e, d=d: rod("sleeve_end", e[:3]+d*o, e[:3]+d*1.5, 1.4, c, mode="sub", blend=.02); sl.append(grp("Sleeve"+q, [*k, ends[q](BD)], blend=.08))
        for i, (u, w) in enumerate(((.60, .27), (.80, .27))): trims.append(grp(f"sleeve_stripe{q}{i}", [T_.shape("sk", W), rod("slab", T_.at(u)[:3]-T_.dir(u)*w/2, T_.at(u)[:3]+T_.dir(u)*w/2, 1.4, W, mode="intersect", blend=.02)])); trims[-1]["children"][0] = bigger([trims[-1]["children"][0]], .045, W)[0]
        trims.append(T_.ring("hem_stitch"+q, .955, .022, BD, 0, 360, lift=0, m=14, mode="sub", blend=.015)); trims.append(T_.ring("armhole"+q, .06, .026, BD, 0, 360, lift=0, m=14, mode="sub", blend=.015))
    # shoulder yoke, hem stripes: the same cloth, a step higher
    allb = [*base, *sl]
    yk = lambda sg: grp(f"yoke{sg}", [grp("w", [box("above", [0, 0, 0], [3.2, 2.4, 5], W, rotate=[0, 0, -sg*27])], at=[sg*1.86, 7.22, 0]), slab_cut("armhole", TU["L" if sg > 0 else "R"].at(.17)[:3], TU["L" if sg > 0 else "R"].dir(.17), W), {**grp("skin", bigger(allb, .05, W)), "mode": "intersect", "blend": .03}])
    stripes = [over_(f"stripe{i}", base, [box("band", [0, (y0+y1)/2, 0], [9, y1-y0, 6], W)], .045, W, .02) for i, (y0, y1) in enumerate(((.62, 1.02), (1.42, 1.80)))]
    seam = [C.line(f"side_seam{sg}", C.rt if sg > 0 else C.lt, [(0, 4.6), (0, 3.4), (0, 2.0), (0, .1)], .024, BD, .004, .02, 4, mode="sub") for sg in (1, -1)]
    hemst = [box("hem_line", [0, .30, 0], [9, .035, 6], BD, mode="seam", blend=.030)]
    # neck: a V in front, round behind, and a ribbed collar in three stripes
    vee = [poly("v", [(0, 5.52), (.86, 7.02), (.86, 7.9), (-.86, 7.9), (-.86, 7.02)], .0, 4, IN), S("cylinder", "neck_hole", [0, 7.6, -.12], [1.72, 2.0, 1.26], IN)]
    vee = [grp("neck_cut", vee, mode="sub", blend=.02)]
    half = [(0, 5.52, 1.2), (.22, 5.90, 1.15), (.45, 6.31, 1.0), (.68, 6.72, .60), (.84, 7.10, .20), (.86, 7.25, -.12), (.72, 7.28, -.48), (.40, 7.25, -.70), (0, 7.24, -.78)]
    F = SDF(torso); coll = []
    for j, (o, c, r_) in enumerate(((.015, B, .085), (.14, W, .080), (.26, B, .080))):
        pts = []
        for i, q in enumerate(half): d = unit(((.88, -.48, 0) if 0 < i < 4 else (0, -1, 0) if i == 0 else unit((q[0], -.25, q[2]+.12)))); pts.append(V(q)+d*o*(1.9 if i == 0 else 1))
        P = snap(F, pts, .022 if j else .035); path = [*[(-p[0], p[1], p[2], r_) for p in P[:0:-1]], *[(*p, r_) for p in P]]
        i0 = len(P)-1; coll += [spl(f"collar{j}l", path[:i0+1], c, .0), spl(f"collar{j}r", path[i0:], c, .0)]
    back_rows = [over_("back_band", torso, [box("b", [0, 7.0, -1.2], [1.5, .10, 1.5], B)], .03, B, .02)]
    hollow = {**grp("hollow", [*bigger(torso, -t, IN), *[grp("arm", [bigger([TU[q].shape("arm", IN)], -t, IN)[0], ends[q](IN, .03)]) for q in "LR"]]), "mode": "sub"}
    hem = {**cyl("hem_curve", [0, 14, 0], 14, 20, BD, axis="z"), "mode": "intersect", "blend": .02}
    shirt = grp("Jersey", [*base, *sl, yk(1), yk(-1), *stripes, *trims, *seam, *hemst, hollow, *vee, hem], blend=.0)
    for x in shirt["children"]:
        if x["name"].startswith("Sleeve"): x["blend"] = .10
    # hanger
    bar = [spl("arms", [(-1.80, 6.44, -.10, .26), (-1.05, 6.88, -.12, .27), (-.35, 7.18, -.13, .25), (0, 7.26, -.13, .25), (.35, 7.18, -.13, .25), (1.05, 6.88, -.12, .27), (1.80, 6.44, -.10, .26)], WO), *[box(f"flat{q}", [0, 6.8, -.12+q*.60], [9, 4, .8], WO, mode="sub", blend=.03) for q in (1, -1)]]
    hook = [spl("hook", [(0, 7.35, -.12, .062), (0, 7.80, -.12, .062), (.10, 8.02, -.12, .062), (.30, 8.24, -.12, .062), (.24, 8.55, -.12, .062), (-.04, 8.68, -.12, .062), (-.32, 8.52, -.12, .062), (-.37, 8.30, -.12, .062)], ST), ball("tip", [-.37, 8.28, -.12], [.17]*3, ST), cyl("collar", [0, 7.55, -.12], .13, .10, ST, round=.3)]
    about = "Sports jersey, empty but softly filled out, on a wooden hanger. Mass: a torso of rounded-oval section with sloping shoulders and two wide short sleeves. Cut: hollow with the inside showing, V neck, curved hem, seams and hem stitching. Laid on, each the shirt's own surface a step proud so that the colours part at an edge: white shoulder yoke, two stripes round the hem and round each sleeve, three-stripe ribbed collar. Added: drag folds from the armpits, falling folds, the hanger with its steel hook."
    return out_("jersey", ["sports shirt", "team shirt", "football shirt"], about, {"Cotton": {"material": "cotton", "hollow": True}, "Wood": "wood", "Steel": "steel"}, {"Cotton": ([shirt, grp("Collar", coll)], .8), "Wood": ([grp("hanger", bar)], .55), "Steel": (hook, .3, 1)}, ["home", "bedroom"], .098, "wall")

# ---------------------------------------------------------------- suspenders (decimetres), standing open as if worn
def suspenders(kind):
    K, K2, KR, LE, LE2, ST, ST2 = "#3b3b41", "#2b2b30", "#4b4b53", "#3a2c25", "#8a6c54", "#c3c6ca", "#8d9196"; a = kind == "a"
    Wd = .38 if a else .44; r = .062
    nrm = lambda p: unit((0, max(0, p[1]-5.35)*1.2, p[2])) if p[1] > 4 else V(0, 0, 1. if p[2] > 0 else -1.)
    def strap(n, pts, off=0, c=K, w=Wd, dense=5):
        q = curve([(*p, 0) for p in pts], dense)[:, :3]; q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-4]]; tg_ = np.gradient(q, axis=0); m = 5; out = [[] for _ in range(m)]
        for p, d in zip(q, tg_):
            N = nrm(p); x = unit(np.cross(unit(d), N))
            for i in range(m): out[i].append((*(p+N*off+x*(w/2-r)*(2*i/(m-1)-1)), r))
        return grp(n, [spl(f"cord{i}", o, KR if i == 2 else c, .035 if i else 0) for i, o in enumerate(out)])
    ZF, ZB = .98, -.98; shapes, metal, lea = [], [], []
    front = lambda s: [(s*.92, 1.02, ZF), (s*.95, 2.4, ZF+.14), (s*.95, 4.0, ZF+.16), (s*.92, 5.3, ZF-.05), (s*.86, 6.05, .52), (s*.78, 6.32, .0), (s*.66, 6.02, -.52), (s*.46, 5.2, -.92)]
    if a: path = lambda s: front(s)+[(s*.10, 4.05, -1.10+s*.055), (-s*.26, 2.9, -1.14+s*.02), (-s*.60, 1.02, ZB)]
    else: path = lambda s: front(s)+[(s*.16, 4.35, -1.08+s*.03)]
    ends = [(.92, ZF, 1), (-.92, ZF, 1)]+([(.60, ZB, -1), (-.60, ZB, -1)] if a else [(0, ZB-.05, -1)])
    for s in (1, -1):
        shapes.append(strap(f"strap{s}", path(s)))
        shapes.append(strap(f"turned_up{s}", [(s*.92, 1.02, ZF), (s*.945, 1.9, ZF+.10), (s*.95, 2.75, ZF+.15)], .135, K2))
        y = 2.80; o = V(s*.95, y, ZF+.15+.07); metal.append(grp(f"adjuster{s}", [box("frame", [0, 0, 0], [Wd+.20, .34, .30], ST, round=.18), box("slot_up", [0, .085, .1], [Wd+.02, .055, .3], ST2, mode="sub"), box("slot_low", [0, -.085, .1], [Wd+.02, .055, .3], ST2, mode="sub"), box("lever", [0, 0, .15], [Wd+.06, .12, .07], ST, round=.4)], at=R(o), rotate=[-3, 0, 0]))
    if not a: shapes.append(strap("back_strap", [(0, 4.1, -1.08), (0, 2.9, -1.14), (0, 1.02, ZB-.05)]))
    # leather patch over the crossing: a drop with a stitched edge, one outside and one inside
    y0 = 4.02 if a else 4.10
    DR = curve([(x, y, 0, 0) for x, y in ((0, .56), (.20, .50), (.33, .14), (.40, -.14), (.30, -.42), (0, -.55), (-.30, -.42), (-.40, -.14), (-.33, .14), (-.20, .50), (0, .56))], 3)[:, :2]; DR = [tuple(q) for i, q in enumerate(DR) if i % 3 != 2][:-1]
    for n, z, d, o in (("patch_out", -1.24, .13, -1), ("patch_in", -.955, .09, 1)):
        lea.append(grp(n, [poly("body", DR, -d/2, d/2, LE), *[spl("stitch", [(x*.80, y*.82, o*d/2, .020) for x, y in [*DR, DR[0]]], LE2)]], at=[0, y0, z], rotate=[1.5, 0, 0]))
    lea.append(ball("dome", [0, y0+.12, -1.30], [.26, .26, .13], LE, blend=0))
    # clips: a wire loop, a hinged pair of plates with a lever
    def clip(i, x, z, f):
        c = [grp("loop", [box("wire", [0, .98, 0], [Wd+.26, .24, .13], ST, round=.4), box("gap", [0, .985, 0], [Wd+.02, .10, .4], ST2, mode="sub")]), box("neck", [0, .82, 0], [.20, .16, .12], ST, round=.2),
             grp("back_plate", [box("p", [0, .52, -.075], [.36, .60, .085], ST, round=.2), cyl("tongue", [0, .20, -.075], .18, .085, ST, axis="z", round=.2)]),
             grp("front_plate", [grp("lid", [box("p", [0, .44, .085], [.40, .52, .10], ST, round=.25), cyl("tongue", [0, .20, .085], .20, .10, ST, axis="z", round=.25), box("panel", [0, .36, .15], [.22, .34, .06], ST2, mode="sub", round=.3)])]),
             box("jaw_teeth", [0, .06, .0], [.24, .07, .14], ST2, round=.2), cyl("hinge", [0, .72, .06], .085, .44, ST2, axis="x", round=.15), *[box(f"cheek{q}", [q*.195, .66, .0], [.05, .24, .24], ST, round=.2) for q in (1, -1)], box("lever", [0, .86, .15], [.30, .26, .07], ST, round=.3, rotate=[14, 0, 0])]
        return grp(f"clip{i}", c, at=R([x, 0, z]), rotate=[0, 0 if f > 0 else 180, 0])
    metal += [clip(i, *e) for i, e in enumerate(ends)]
    about = "Black elastic suspenders, open as if worn, standing on their clips. Straps: webbing of five cords side by side that runs up the front, over the shoulders and crosses behind; in front the lower end turns up again behind the adjuster. Added: steel adjusters with slots, a stitched leather drop on the crossing, steel clips with wire loop, hinge, lever and jaws."
    return out_("suspenders", ["braces", "trouser braces"], about, {"Cotton": "cotton", "Leather": "leather", "Clips": "steel"}, {"Cotton": (shapes, .85), "Leather": (lea, .5), "Clips": (metal, .3, 1)}, ["home", "bedroom"], .1)

# ---------------------------------------------------------------- figures (1 unit = 100 dots of the reference), painted ceramic on a round base
def base_(r, z, tones, seed=5, count=46, y=.30, avoid=()):
    out = [cyl("disc", [0, .11, z], r, .22, "#1b1a1f", round=.12), cyl("lip", [0, .235, z], r*.93, .08, "#29282e", round=.3), cyl("ground", [0, .25, z], r*.88, .09, "#84694a", round=.2)]
    g = np.random.default_rng(seed)
    for i in range(count):
        a, q = i*2.4, r*.80*math.sqrt((i+.6)/count); x, zz = q*math.cos(a), z+q*math.sin(a)
        out.append(ball(f"pebble{i}", R([x, y-.005, zz]), R([g.uniform(.09, .19), g.uniform(.05, .10), g.uniform(.09, .17)]), tones[i % len(tones)], rotate=[0, float(g.integers(0, 180)), 0]))
    return out
def grow(shapes, d, c):
    return [{**x, "color": c, "profile": [[q+d if q else 0, y*1.03] for q, y in x["profile"]]} if "profile" in x else inflate([x], d, c)[0] for x in shapes]
def figure(who, aka, about, layers, size, head):
    """layers: {suffix: (shapes, roughness)}; everything is painted ceramic, hollow as cast figures are."""
    m = {"material": "ceramic", "finish": ["painted"], "hollow": True}; n_ = lambda k: "Ceramic"+("_"+k if k else "")
    c, w = head; tg = tags("figurine", aka, "ground", {n_(k): dict(m) for k in layers}, setting=["home"], depicts=who, sockets={"head": dict(takes="head", at=R(V(c)*size), size=round(w*size, 4))})
    return about, tg, [L(n_(k), [grp(k or "body", v, size=size)], r) for k, (v, r) in layers.items()]

def leprechaun_figure(kind):
    SK, SK2, LIP, GR, GRD, GRL, VE, VE2 = "#e3a47c", "#c9825c", "#b85a4a", "#2c7a3b", "#1c5429", "#3a9149", "#b98f3a", "#8a6722"; OR, OR2, OR3, BLK, GOLD, BR, BR2, WH = "#c9621f", "#a94c15", "#dd7d33", "#25221f", "#dcae3e", "#6a4228", "#472a19", "#efe9da"
    a = kind == "a"
    tor = [spl("belly", [(0, 1.42, .0, .36), (0, 1.62, .04, .41), (0, 1.88, .02, .40), (0, 2.10, -.02, .32)], VE), ball("shoulders", [0, 2.06, -.04], [1.04, .44, .56], VE, blend=.12)] if a else [lathe("trunk", [0, 1.75, 0], [[.10, -.48], [.38, -.36], [.45, -.12], [.43, .12], [.40, .30], [.24, .46], [.05, .52]], VE), ball("shoulders", [0, 2.04, -.03], [1.04, .44, .56], VE, blend=.12)]
    # breeches, stockings, buckled shoes
    trou, shoes = [ball("seat", [0, 1.38, -.02], [.86, .56, .74], GRD)], []
    for n, sg in (("l", 1), ("r", -1)):
        x = sg*.27; f = V(sg*.36, .30, .10); yaw = sg*28
        trou += [spl(n+"_leg", [(x*.85, 1.40, 0, .28), (x*1.15, 1.18, .05, .265), (x*1.28, .98, .05, .215)], GRD, .08), *[spl(f"{n}_crease{i}", [(x*1.2+dx, y0, .29, .016), (x*1.22+dx*.4, y0-.06, .32, .028), (x*1.25-dx*.6, y0-.09, .30, .014)], "#123c1c", .02, mode="sub") for i, (dx, y0) in enumerate(((.12, 1.30), (-.10, 1.20), (.10, 1.12)))],
                 spl(n+"_band", [(x*1.28, .965, .05, .205), (x*1.28, .925, .05, .205)], GR), box(n+"_tab", [x*1.28+sg*.02, .945, .255], [.15, .13, .07], GOLD, round=.25), box(n+"_tab_hole", [x*1.28+sg*.02, .945, .285], [.075, .06, .05], GRD, round=.1)]
        shoes += [spl(n+"_stocking", [(x*1.28, .95, .05, .150), (x*1.30, .78, .02, .160), (x*1.30, .55, .03, .115)], "#d8d2bf")]
        shoes.append(grp(n+"_shoe", [ball("heel", [0, .14, -.06], [.29, .30, .32], BR), spl("vamp", [(0, .23, .0, .135), (0, .17, .17, .145), (0, .135, .33, .125)], BR, .06), spl("mouth", [(0, .29, -.03, .150), (0, .27, -.03, .150)], BR2), box("tongue", [0, .33, .12], [.20, .20, .07], BR2, round=.3, rotate=[-28, 0, 0]),
                                      box("floor", [0, -.5, 0], [3, 1, 3], BR2, mode="sub"), box("welt", [0, .055, 0], [3, .03, 3], BR2, mode="seam", blend=.018),
                                      grp("buckle", [box("p", [0, 0, 0], [.19, .15, .06], GOLD, round=.2), box("h", [0, 0, .02], [.10, .07, .06], BR2, mode="sub")], at=[0, .315, .19], rotate=[-38, 0, 0])], at=R(f-V(0, .02, 0)), rotate=[0, yaw, 0]))
    # arms: fists on the hips; b holds up a shamrock
    arms, cuffs, hands = [], [], []
    J = {}
    for n, sg in (("l", 1), ("r", -1)):
        sh = V(sg*.44, 2.10, -.03); el, wr = (V(sg*.86, 1.76, -.10), V(sg*.60, 1.55, .20))
        if not a and sg > 0: el, wr = V(.80, 1.72, .10), V(.86, 1.98, .46)
        J[n] = (sh, el, wr); T_ = Tube([(*sh, .205), (*mix(sh, el, .5), .200), (*el, .185), (*mix(el, wr, .5), .185), (*wr, .175)])
        arms += [T_.shape(n+"_sleeve", GR, .07), *[T_.ring(f"{n}_fold{i}", u, .035, GR, a0, a0+170, slant=.04, m=6, fade=True) for i, (u, a0) in enumerate(((.22, 20), (.42, 120), (.50, 60), (.60, 150)))]]
        d = T_.dir(1); cuffs += [rod(n+"_cuff", wr-d*.13, wr+d*.01, .215, GRL, round=.22), ball(n+"_cuff_button", R(T_.on(.93, 90 if sg > 0 else -90, .04)[0]), [.07]*3, GOLD), rod(n+"_shirt", wr-d*.02, wr+d*.045, .165, WH, round=.3)]
        if a or sg < 0:
            h = wr+d*.12+V(-sg*.0, -.02, .02); hands.append(ball(n+"_fist", R(h), [.24, .27, .25], SK, blend=.03))
            for i in range(4): q = h+V(sg*(.075-.012*i), .085-.062*i, .085); hands.append(spl(f"{n}_finger{i}", [R(q+V(sg*.045, 0, -.07))+[.040], R(q+V(sg*.02, -.005, .035))+[.043], R(q+V(-sg*.085, -.01, .035))+[.038]], SK, .010))
            hands.append(spl(n+"_thumb", [R(h+V(sg*.02, .10, .0))+[.05], R(h+V(-sg*.05, .135, .08))+[.043], R(h+V(-sg*.12, .10, .11))+[.034]], SK, .015))
        else:
            h = wr+V(.02, .14, .05); hands.append(ball(n+"_fist", R(h), [.24, .25, .24], SK, blend=.03)); hands += [spl(f"{n}_finger{i}", [R(h+V(.11, .075-.06*i, .02))+[.042], R(h+V(.05, .08-.06*i, .115))+[.043], R(h+V(-.07, .075-.06*i, .115))+[.036]], SK, .01) for i in range(4)]
            top = h+V(-.02, .62, .06); clover = [spl("stem", [R(h+V(.01, -.16, .04))+[.034], R(h+V(0, .2, .05))+[.034], R(top)+[.036]], GRL)]+[grp(f"leaf{i}", [ball("a", [.07, .17, 0], [.19, .24, .08], GRL, rotate=[0, 0, -28]), ball("b", [-.07, .17, 0], [.19, .24, .08], GRL, rotate=[0, 0, 28]), box("vein", [0, .15, .04], [.022, .24, .04], GRD, mode="sub")], at=R(top), rotate=[-8, 0, k]) for i, k in enumerate((0, 118, -118))]
            hands += clover
    # tail coat: the trunk, a size larger, open in front, with skirts that swing out behind
    skirt_ = lathe("skirt", [0, 1.42, -.04], [[.72, -.32], [.64, -.12], [.53, .10], [.47, .30]], GR)
    shell = grow(tor, .075, GR)
    gap = lambda c: grp("open", [poly("wedge", [(-.22, 1.66), (-.27, 2.6), (.27, 2.6), (.22, 1.66)], .0, 2, c), poly("low", [(-.22, 1.68), (.22, 1.68), (.62, .9), (-.62, .9)], .0, 2, c)], mode="sub", blend=.02)
    coat = [grp("coat", [*shell, {**skirt_, "blend": .08}, *[spl(f"pleat{i}", [(.52*math.sin(t_), 1.56, -.04+.52*math.cos(t_), .03), (.66*math.sin(t_), 1.30, -.04+.66*math.cos(t_), .055), (.73*math.sin(t_), 1.06, -.04+.73*math.cos(t_), .05)], GR, .05) for i, t_ in enumerate(np.radians([70, 100, 128, 152, 208, 232, 260, 290]))],
                         lathe("inside", [0, 1.40, -.04], [[.68, -.36], [.62, -.30], [.52, -.10], [.40, .05], [.1, .10]], GRD, mode="sub"), box("hem", [0, .60, 0], [4, 1.0, 4], GRD, mode="sub"), box("vent", [0, 1.18, -.8], [.05, .42, .6], GRD, mode="sub"), gap(GRD)])]
    coat[0]["children"].insert(len(shell)+1, grp("arms", arms, blend=.06))
    Fc = Hide(coat); fz = lambda x, y: Fc.hits([front(x, y)])[0][0]
    def flat_on(n, pts, th, c):       # a stiff cloth shape on the coat front
        P = [fz(x, y) for x, y in pts]; m_ = sum(P)/len(P); return spl(n, [(*q[:3], th) for q in [V(v)+V(0, 0, .015) for v in P]], c, .02)
    for sg in (1, -1):
        coat += [flat_on(f"lapel{sg}", [(sg*x, y) for x, y in ((.25, 1.70), (.29, 1.84), (.32, 1.96), (.31, 2.08))], .055, GRL), flat_on(f"lapel_low{sg}", [(sg*x, y) for x, y in ((.27, 1.76), (.35, 1.88), (.41, 1.99))], .045, GRL),
                 *[ball(f"button{sg}{i}", R(fz(sg*(.36+.05*i), 1.66-.13*i)+V(0, 0, .015)), [.085, .085, .06], GOLD) for i in range(2)]]
        P, N = Fc.hits([side(sg)(.16, 1.42)]); coat.append(ball(f"pocket{sg}", R(P[0]), [.10, .10, .34], GRL, rotate=[0, 0, sg*10]))
    Fv = Hide(tor); vz = lambda x, y: Fv.hits([front(x, y)])[0][0]
    vest = [grp("vest", [*tor, box("bottom", [0, 1.0, 0], [3, .62, 3], VE2, mode="sub"), grp("points", [box("p", [0, 0, 0], [.17, .17, 2], VE2, rotate=[0, 0, 45])], at=[0, 1.30, .5], mode="sub"), spl("front_line", [(*(vz(0, y)+V(0, 0, .004)), .014) for y in (1.36, 1.5, 1.7, 1.9, 2.05)], VE2, .012, mode="sub"),
                         *[spl(f"welt{q}", [(*(vz(q*x, y)+V(0, 0, .002)), .018) for x, y in ((.12, 1.60), (.19, 1.62), (.27, 1.65))], VE2, .012, mode="sub") for q in (1, -1)]]),
            *[ball(f"vest_button{i}", R(vz(.055, 1.45+.13*i)+V(0, 0, .012)), [.070, .070, .05], GOLD) for i in range(5)]]
    # ---- head
    H0 = V(0, 2.58, .06); P = lambda x, y, z: R(H0+V(x, y, z))
    head = [ball("skull", P(0, .10, -.04), [1.02, 1.02, .98], SK), ball("jaw", P(0, -.22, .08), [.86, .56, .78], SK, blend=.14), ball("chin", P(0, -.42, .36), [.28, .22, .24], SK, blend=.08), *[ball(f"cheek{q}", P(q*.25, -.10, .34), [.34, .28, .28], "#e5936f", blend=.05) for q in (1, -1)], spl("neck", [(0, 1.98, -.04, .22), (0, 2.25, .0, .24)], SK, .05)]
    face = [ball(f"socket{q}", P(q*.195, .12, .49), [.29, .19, .20], SK2, mode="sub", blend=.05) for q in (1, -1)]
    nose = [spl("nose", [(*P(0, .14, .43), .055), (*P(0, .02, .50), .068), (*P(0, -.06, .56), .100)], SK, .05), *[ball(f"wing{q}", P(q*.085, -.075, .52), [.13, .12, .14], SK, blend=.03) for q in (1, -1)], *[ball(f"nostril{q}", P(q*.055, -.135, .565), [.055, .04, .07], "#6b2f22", mode="sub", blend=.01) for q in (1, -1)]]
    F1 = Hide(head+nose)
    def on(x, y, off=0): q, n = F1.hits([front(H0[0]+x, H0[1]+y)]); return q[0]+n[0]*off
    MZ = lambda x: -.295+.10*(x/.24)**2; xs = (-.25, -.17, -.09, 0, .09, .17, .25)
    mouth = [spl("mouth", [(*on(x, MZ(x), .0), w) for x, w in zip(xs, (.012, .030, .042, .046, .042, .030, .012))], "#4a1712", .012, mode="sub"), spl("lip_low", [(*on(x, MZ(x)-.062+.02*(x/.25)**2, -.005), w) for x, w in zip(xs, (.012, .022, .028, .031, .028, .022, .012))], LIP, .012),
             spl("lip_up", [(*on(x, MZ(x)+.048-.02*(x/.25)**2, -.007), w) for x, w in zip(xs, (.012, .018, .021, .020, .021, .018, .012))], LIP, .012), *[spl(f"smile{q}", [(*on(q*.16, -.10, .006), .012), (*on(q*.255, -.17, .008), .020), (*on(q*.285, -.26, .006), .012)], SK2, .02, mode="sub") for q in (1, -1)]]
    teeth = [spl("teeth", [(*on(x, MZ(x)+.012, -.030), w) for x, w in zip(xs[1:-1], (.020, .027, .030, .027, .020))], "#f5efdf")]
    eyes = []
    for q in (1, -1):
        e = V(P(q*.195, .125, .345)); d = unit((q*.05, -.03, 1.)); at_ = lambda k, dx=0, dy=0: R(e+d*k+V(dx, dy, 0))
        eyes += [ball(f"white{q}", R(e), [.215, .175, .20], "#f4efe4"), ball(f"iris{q}", at_(.082), [.105, .105, .055], "#2f78b8"), ball(f"pupil{q}", at_(.101), [.052, .055, .032], "#0f0d0d"), ball(f"glint{q}", at_(.112, .022, .026), [.026]*3, "#ffffff"),
                 spl(f"lid_up{q}", [(*P(q*.085, .115, .43), .022), (*P(q*.19, .195, .455), .032), (*P(q*.305, .135, .39), .022)], SK, .02), spl(f"lid_low{q}", [(*P(q*.09, .085, .43), .016), (*P(q*.195, .045, .45), .024), (*P(q*.30, .10, .39), .018)], SK, .02)]
    ears = [grp(f"ear{q}", [spl("rim_up", [(0, .10, 0, .055), (q*.14, .24, -.02, .050), (q*.27, .40, -.05, .016)], SK), spl("rim_low", [(0, -.13, .01, .062), (q*.12, -.02, .0, .055), (q*.27, .39, -.05, .016)], SK, .05), spl("web", [(0, .0, -.03, .10), (q*.10, .10, -.03, .070), (q*.20, .26, -.045, .025)], SK2, .03)], at=P(q*.47, .06, -.02), blend=.05) for q in (1, -1)]
    skin = [grp("head", [*head, *face, *nose, *mouth, *ears], blend=0), *teeth, *eyes, *hands]
    # beard, sideburns, hair under the hat, brows
    bz = [spl("beard_l", [(*P(.46, .22, .06), .09), (*P(.45, -.08, .13), .125), (*P(.36, -.32, .27), .155), (*P(.18, -.48, .37), .165), (*P(0, -.53, .40), .175)], OR2), spl("beard_r", [(*P(-.46, .22, .06), .09), (*P(-.45, -.08, .13), .125), (*P(-.36, -.32, .27), .155), (*P(-.18, -.48, .37), .165), (*P(0, -.53, .40), .175)], OR2, .05), ball("beard_low", P(0, -.58, .28), [.62, .40, .44], OR2, blend=.08),
          ball("hair", P(0, .02, -.16), [1.12, .98, .92], OR2, blend=0)]
    bz.insert(0, bz.pop()); bz.insert(1, box("hairline", P(0, .10, .50), [2, 1.7, .95], OR2, mode="sub")); bz[2]["blend"] = .03
    FB = Hide(bz); Bf = [((.40, .20, .10), (.05, -1, .1), .22, .046, .10), ((.42, -.15, .18), (0, -1, .2), .24, .050, .16), ((.25, -.45, .42), (-.1, -1, .25), .26, .052, .20), ((0, -.55, .55), (0, -1, .25), .26, .052, .22), ((.1, -.75, .3), (0, -1, .1), .22, .050, .20), ((.45, .1, -.3), (.1, -1, -.2), .26, .050, .12), ((0, .1, -.62), (0, -1, -.1), .28, .052, .12), ((.2, -.35, -.5), (.1, -1, -.5), .24, .050, .20)]
    f = flow([(V(P(*q)), d, l, w, st) for q, d, l, w, st in Bf])
    beard = [*bz, *pelt("lock", FB, f, lambda q, N, g: pick(g, OR, OR, OR2, OR3), 3, .46, lambda Q: (Q[:, 1] > H0[1]+.36) | ((Q[:, 2] > H0[2]+.06) & (abs(Q[:, 0]) < .30) & (Q[:, 1] > H0[1]-.36)) | near(Q, (V(P(.52, .10, .0)), .13), (V(P(-.52, .10, .0)), .13)), jit=10, curl=16, lift=.30)]
    beard += [spl(f"brow{q}", [(*P(q*.07, .235, .470), .032), (*P(q*.19, .300, .470), .048), (*P(q*.33, .255, .385), .022)], OR, .01) for q in (1, -1)]
    # top hat
    yb, Rb = 3.00, 1.5; edge = lambda t_: (.73*math.sin(t_), yb+Rb-math.sqrt(Rb*Rb-(.73*math.sin(t_))**2), .04+.68*math.cos(t_))
    hat = [grp("brim", [cyl("under", [0, yb+Rb, .04], Rb+.035, 3, GR, axis="z"), cyl("over", [0, yb+Rb, .04], Rb-.035, 4, GR, axis="z", mode="sub"), S("cylinder", "outline", [0, yb, .04], [1.46, 1.4, 1.36], GR, mode="intersect")]), spl("brim_edge", [(*edge(t_), .058) for t_ in np.linspace(0, 2*math.pi, 21)], GRL),
           lathe("crown", [0, yb+.38, .0], [[.50, -.40], [.475, -.25], [.445, -.02], [.455, .18], [.505, .36], [.500, .41], [.44, .435], [0, .44]], GR), cyl("top_line", [0, yb+.765, 0], .515, .035, GRD, round=.3, mode="add"),
           lathe("band", [0, yb+.15, 0], [[.520, -.13], [.512, -.10], [.490, .09], [.480, .11]], BLK), grp("buckle", [box("plate", [0, 0, 0], [.34, .30, .10], GOLD, round=.18), box("hole", [0, 0, .04], [.19, .15, .12], BLK, mode="sub"), box("pin", [0, 0, .03], [.045, .19, .06], GOLD)], at=[0, yb+.15, .50], rotate=[-4, 0, 0])]
    base = base_(1.09, .06, ("#a08a66", "#6f5c40", "#b59a6c", "#8d7550"))
    about = "Painted leprechaun figurine, hands on the hips" + ("" if a else ", one hand holding up a shamrock") + ": large head with a broad smile, blue eyes, round nose, pointed ears and a full beard of overlapping locks; tall flaring top hat with curled brim, black band and gold buckle; tail coat, the trunk a size larger, hollow and cut open over a gold waistcoat, with lapels, cuffs and buttons; knee breeches, stockings, buckled shoes; round black base with gravel."
    return figure("leprechaun", ["leprechaun", "little green man", "lucky elf"], about, {"": ([grp("skin", skin), grp("base", base), *shoes], .5), "beard": (beard, .7), "hat": (hat, .45), "coat": ([*coat, *cuffs], .5), "trousers": ([*trou, *vest], .55)}, .36, ((0, yb+.02, .02), 1.0))

def werewolf_figure(kind):
    G1, G2, G3, G4, SKN, SKD, CLW, TOO = "#7d7066", "#62574f", "#96897b", "#4d433d", "#8c786a", "#594b43", "#2a2422", "#ece2c8"; a = kind == "a"
    core = [spl("spine", [(0, 1.62, -.10, .32), (0, 1.92, -.06, .30), (0, 2.25, -.04, .40), (0, 2.58, -.08, .46), (0, 2.80, -.04, .36)], G1), ball("ribs", [0, 2.42, -.04], [1.06, .92, .78], G1, blend=.12), *[ball(f"pec{q}", [q*.25, 2.52, .24], [.54, .44, .36], SKN, blend=.05, rotate=[0, 0, q*12]) for q in (1, -1)], *[ball(f"trap{q}", [q*.36, 2.84, -.12], [.62, .44, .50], G1, blend=.12, rotate=[0, 0, -q*18]) for q in (1, -1)],
            *[ball(f"lat{q}", [q*.44, 2.28, -.12], [.34, .74, .52], G1, blend=.10, rotate=[0, 0, -q*12]) for q in (1, -1)], ball("pelvis", [0, 1.62, -.08], [.78, .48, .60], G1, blend=.12)]
    core += [ball(f"abs{i}{q}", [q*.105, 2.16-.155*i, .245-.012*i], [.20, .165, .16], SKN, blend=.035) for i in range(3) for q in (1, -1)]
    joints = {"l": ((.66, 2.80, -.04), (1.02, 2.16, -.02), (1.14, 1.66, .34)), "r": ((-.66, 2.80, -.04), (-1.00, 2.14, -.06), (-1.16, 1.62, .28))} if a else {"l": ((.66, 2.82, -.02), (1.16, 2.34, .10), (1.24, 2.72, .56)), "r": ((-.66, 2.78, -.02), (-1.02, 2.12, -.02), (-1.10, 1.70, .44))}
    limbs, claws = [], []
    for n, sg in (("l", 1), ("r", -1)):
        sh, el, wr = map(V, joints[n]); ax_ = unit(wr-el)
        limbs += [ball("delt_"+n, R(sh), [.54, .56, .54], G1, blend=.08), muscle("upper_"+n, sh+V(0, .02, 0), el, .32, .36, G1, .06, long=1.25), muscle("biceps_"+n, mix(sh, el, .30)+V(0, 0, .10), mix(sh, el, .92)+V(0, 0, .08), .24, .24, G1, .04, long=1.1),
                  muscle("fore_"+n, el-ax_*.05, mix(el, wr, .85), .32, .35, G1, .06, long=1.2), spl("wrist_"+n, [(*mix(el, wr, .5), .14), (*wr, .105)], G1, .05)]
        up_ = not a and sg > 0; dn = unit(ax_*.6+V(-sg*.05, -.8, .25)) if not up_ else unit((.05, .75, .55)); o = unit(np.cross(dn, (0, .2, 1.))); pl = unit(np.cross(o, dn)); pl = pl if pl[2] > 0 else -pl
        pm = wr+dn*.17; M_ = np.column_stack([o, dn, np.cross(o, dn)]); limbs.append(ball("palm_"+n, R(pm), [.30, .36, .19], SKN, blend=.05, rotate=euler(M_)))
        for i in range(4):
            u = (i-1.5)/1.5; b = pm+dn*.12+o*u*.115; k1 = b+dn*.20+o*u*.085+pl*.05; k2 = k1+dn*.15+o*u*.03-pl*(-.02 if up_ else -.02); tip = k2+dn*.17+o*u*(-.01)+pl*.09
            limbs.append(spl(f"finger_{n}{i}", [(*b, .062), (*mix(b, k1, .5), .052), (*k1, .058), (*k2, .043)], SKN, .02)); claws.append(spl(f"claw_{n}{i}", [(*k2, .044), (*mix(k2, tip, .5), .032), (*tip, .010)], CLW))
        s_ = -sg; tb = pm-dn*.06+o*(np.sign((o*V(-sg, 0, 0)).sum()))*.13; td = o*np.sign((o*V(-sg, 0, 0)).sum()); k1 = tb+td*.12+dn*.10+pl*.06; k2 = k1+dn*.13+td*.02+pl*.03; tip = k2+dn*.13+pl*.06
        limbs.append(spl("thumb_"+n, [(*tb, .068), (*k1, .058), (*k2, .042)], SKN, .03)); claws.append(spl("claw_thumb_"+n, [(*k2, .042), (*mix(k2, tip, .5), .030), (*tip, .010)], CLW))
    # legs: a wolf's, on the toes, heel high behind
    for n, sg, kn, hk, ft in (("l", 1, (.62, 1.24, .30), (.62, .78, -.26), (.70, .29, .02)), ("r", -1, (-.60, 1.20, .36), (-.60, .74, -.20), (-.76, .29, .10))):
        hp = V(sg*.27, 1.62, -.06); kn, hk, ft = V(kn), V(hk), V(ft)
        limbs += [muscle("thigh_"+n, hp, kn, .46, .54, G1, .10, long=1.25), muscle("ham_"+n, hp+V(0, -.05, -.14), mix(kn, hk, .25), .32, .34, G1, .08, long=1.1), ball("knee_"+n, R(kn), [.29, .30, .28], G1, blend=.06), muscle("calf_"+n, kn-V(0, .02, .04), mix(kn, hk, .85), .27, .33, G1, .06, long=1.2),
                  spl("shin_"+n, [(*mix(kn, hk, .4), .135), (*hk, .095)], G1, .05), ball("heel_"+n, R(hk+V(0, .02, -.04)), [.19, .22, .22], G1, blend=.05), spl("cannon_"+n, [(*hk, .095), (*mix(hk, ft, .5), .090), (*(ft+V(0, .14, 0)), .115)], G1, .05)]
        A_, B_ = paw_("foot_"+n, A(ft+V(0, .0, .14)), dict(w=.42, l=.60, h=.22, toes=4, claw=.13, horn=CLW, toe=SKN, turn=16), SKN); limbs += A_; claws += B_
    tl = [spl("tail", [(0, 1.66, -.36, .13), (.03, 1.42, -.60, .15), (.08, 1.12, -.66, .17), (.12, .86, -.60, .11), (.14, .66, -.52, .03)], G2, .06)]
    # ---- head: open snarling jaws
    h = Head(G1); at, ro, ln = (0, 3.03, -.05), (6, 8 if a else -12, 0), 1.02
    h.mass(ball("skull", [0, .10, .30], [.70, .62, .72], G1), ball("brow", [0, .19, .50], [.50, .22, .32], G1, blend=.08), ball("cheek", [.21, -.10, .36], [.34, .46, .46], G1, blend=.08, **M), spl("muzzle", [(0, .04, .55, .20), (0, .00, .76, .165), (0, -.01, .92, .135)], SKN, .06), ball("lips", [.085, -.075, .80], [.18, .16, .36], SKN, blend=.04, **M))
    jaw_ = [spl("jaw", [(0, -.28, .32, .20), (0, -.45, .55, .130), (0, -.56, .74, .095)], SKN, .05), ball("jaw_side", [.13, -.30, .40], [.16, .30, .40], G1, blend=.05, rotate=[30, 0, 0], **M)]; h.coat += jaw_; h.F = Hide(h.coat)
    h.coat += [grp("mouth_cut", [spl("gape", [(0, -.235, .40, .080), (0, -.285, .60, .120), (0, -.335, .82, .165), (0, -.36, 1.05, .20)], "#5a1a17"), spl("gape_side", [(.09, -.235, .46, .055), (.10, -.28, .64, .090), (.09, -.31, .88, .13)], "#5a1a17", .02, **M)], mode="sub", blend=.02),
               spl("tongue", [(0, -.36, .46, .070), (0, -.415, .60, .066), (0, -.455, .74, .046)], "#b5483f")]
    h.coat += [spl(f"snarl{i}", [(.045, .125-.035*i, .70+.075*i, .018), (.110, .075-.03*i, .72+.075*i, .022), (.150, .0-.02*i, .70+.075*i, .014)], SKD, .015, mode="sub", **M) for i in range(3)]
    h.eye((.15, .125, .58), 28, .072, .044, 20, iris="#e5a51f", el=6, brow=1.1, pupil=(.42, .42), rim="#241b18", sink=.02, bulge=.5)
    h.coat.append(spl("frown", [(.035, .165, .66, .040), (.12, .235, .60, .052), (.225, .265, .47, .035)], G2, .025, **M))
    h.ear((.235, .32, .20), (-6, 16, -26), .40, .27, G2, "#3a2c28", "leaf")
    nose = [ball("nose", [0, .075, 1.02], [.175, .125, .12], "#1b1716"), ball("nostril", [.046, .062, 1.075], [.045, .040, .05], "#050404", mode="sub", blend=.008, **M)]
    tt = fangs([(.080, -.115, .93, 1.45), (.125, -.115, .78, .72), (.135, -.105, .68, .66), (.030, -.125, .98, .60)], .110, .030, TOO)+fangs([(.062, -.505, .775, 1.2), (.092, -.44, .66, .7), (.100, -.385, .56, .62), (.020, -.525, .80, .55)], .105, .027, TOO, False)
    hd = h.place(at, ro, ln, .08); W = lambda *q: h.world(q, at, ro, ln); wd = lambda *d: rot(ro) @ A(d); inv = lambda q: rot(ro).T @ (A(q)-A(at))/ln
    ruff = [ball("ruff", [0, 2.95, -.18], [.98, 1.0, .78], G1, blend=.10), ball("throat", [0, 2.72, .20], [.50, .50, .34], G1, blend=.08)]
    under = [*core, *ruff, *limbs, *tl]; F = Hide(under+hd["coat"])
    B = [((0, 2.72, .42), (0, -1, .1), .30, .052, .22), ((.28, 2.80, .28), (.3, -1, .15), .32, .056, .22), ((.0, 2.4, .40), (0, -1, 0), .24, .044, .10), ((.0, 2.0, .36), (0, -1, 0), .20, .038, .06), ((.65, 2.95, .0), (.5, -1, .1), .32, .058, .22), ((.45, 3.0, -.35), (.2, -1, -.3), .34, .060, .26), ((0, 2.8, -.55), (0, -1, -.25), .36, .062, .26), ((0, 2.2, -.5), (0, -1, 0), .32, .056, .16), ((.5, 2.2, -.1), (-.1, -1, 0), .28, .050, .12),
         ((.95, 2.4, .0), (.3, -1, 0), .28, .050, .16), ((1.1, 1.9, .15), (.15, -1, .3), .28, .050, .20), ((.35, 1.6, .25), (.2, -1, .1), .28, .052, .16), ((.6, 1.3, .3), (0, -1, -.2), .26, .048, .14), ((.35, 1.4, -.3), (.1, -1, -.2), .30, .054, .20), ((.6, .95, -.05), (0, -1, -.4), .24, .044, .16), ((.62, .6, -.15), (0, -1, .2), .20, .040, .10), ((0, 1.62, .25), (0, -1, 0), .26, .050, .18), ((.03, 1.3, -.65), (.05, -1, -.1), .30, .052, .30), ((.12, .8, -.6), (.05, -1, .2), .24, .044, .20)]
    hb = [(R(W(sg*q[0], *q[1:])), R(wd(sg*d[0], *d[1:])), l*ln, w*ln, st) for q, d, l, w, st in (((0, .24, .70), (0, .4, -1), .14, .036, .06), ((0, .42, .40), (0, .3, -1), .28, .052, .24), ((.20, .30, .25), (.3, .3, -1), .30, .054, .26), ((.34, -.05, .38), (.7, -.5, -.9), .36, .058, .32), ((.30, -.30, .35), (.5, -1, -.4), .34, .056, .30), ((0, -.42, .50), (0, -1, -.3), .28, .050, .24)) for sg in (1, -1)]
    from ga_03 import _flow_raw
    f = _flow_raw([*[x for q, d, l, w, st in B for x in ([(q, d, l, w, st)] if q[0] == 0 else [(q, d, l, w, st), ((-q[0], *q[1:]), (-d[0], *d[1:]), l, w, st)])], *hb])
    if not a: f1 = f; f = lambda P: (lambda d, l, w, st: (d, l*1.25, w*1.35, st*.8))(*f1(P))
    def tone(q, N, g):
        if q[1] > 2.75 and N[2] < .2: return pick(g, G2, G4, G1)
        if N[2] < -.3: return pick(g, G2, G4, G2)
        if q[1] < 1.7: return pick(g, "#6b5548", "#5b483d", G2) if N[2] > -.1 else pick(g, G4, G2)
        return pick(g, G1, G3, G2, G1)
    palms = [(V(x["at"]), .34) for x in limbs if x["name"].startswith("palm_")]; tips = [(V(x["points"][-1][:3]), .20) for x in limbs if x["name"].startswith(("finger_", "thumb_"))]; feet = [((.75, .30, .20), .42), ((-.80, .30, .28), .42)]
    nr = lambda P, prs: np.any([np.linalg.norm(P-V(p), axis=1) < r for p, r in prs], axis=0)
    def skip(P):
        u = (P-A(at)) @ rot(ro)/ln; muz = (u[:, 2] > .60) & (u[:, 1] < .24) & (P[:, 1] > 2.5) | (u[:, 2] > .36) & (abs(u[:, 0]) < .27) & (u[:, 1] < -.05) & (P[:, 1] > 2.6)
        belly = (P[:, 2] > .10) & (abs(P[:, 0]) < .50) & (P[:, 1] > 1.84) & (P[:, 1] < 2.62); eye_ = nr(P, [(W(sg*.16, .125, .60), .115) for sg in (1, -1)]+[(W(sg*x, y, .20), q) for sg in (1, -1) for x, y, q in ((.33, .50, .17), (.42, .72, .20))])
        arm = (P[:, 2] > .0) & (abs(P[:, 0]) > .62) & (P[:, 1] > 2.12) & (P[:, 1] < 2.66); return muz | belly | arm | eye_ | nr(P, palms+tips+feet) | (P[:, 1] < .40)
    fur = pelt("fur", F, f, tone, 6, .48 if a else .42, skip, jit=11, curl=12, lift=.30); print("locks", len(fur))
    F2 = Hide(core); lines = [lay("mid_line", F2, front, [(0, y) for y in (2.66, 2.45, 2.2, 1.95, 1.76)], .020, .008, SKD, .02, mode="sub"), *[lay(f"pec_line{q}", F2, front, [(q*.06, 2.35), (q*.25, 2.30), (q*.46, 2.40)], .020, .008, SKD, .02, mode="sub") for q in (1, -1)]]
    body = [grp("wolf", [*under, *hd["coat"], *lines, *fur]), *claws, *hd["eyes"], grp("Head", [*nose, *tt], at=R(at), rotate=list(ro), size=ln)]
    base = base_(1.24, .06, ("#a08a66", "#6f5c40", "#7d8a45", "#9a7f58", "#5f6e34"), 8, 60)+[ball("moss", [.05, .30, .62], [.42, .10, .30], "#66783a"), ball("moss2", [.20, .30, .55], [.28, .13, .22], "#7d8f48")]
    about = "Painted werewolf figurine, striding on wolf legs: broad shoulders and ribbed chest over a narrow waist, long arms with spread clawed hands, high heels and clawed paws, tail behind; head thrust forward with pricked ears, frown, amber eyes, wrinkled muzzle and open jaws full of teeth. Muscles are blended masses with pressed lines; the fur is overlapping locks along its flow, longest in mane, shoulders and tail, none on belly and upper arms. Round black base with gravel and moss."
    c, T_, w = spot([grp("Head", h.F.sh, at=R(at), rotate=list(ro), size=ln)], W(0, .22, .30), ro)
    out = figure("werewolf", ["werewolf", "wolf man"], about, {"": (body, .6), "base": (base, .55)}, .47, (c, w)); out[1]["sockets"]["head"].update(up=R(T_[:, 1]), front=R(T_[:, 2])); return out

TYPES = {"gopher": ("animals", gopher), "sardine": ("animals", sardine), "bandanna": ("clothing", bandanna), "goggles": ("clothing", goggles), "jersey": ("clothing", jersey), "suspenders": ("clothing", suspenders),
         "leprechaun_figure": ("decor", leprechaun_figure), "werewolf_figure": ("decor", werewolf_figure)}
if __name__ == "__main__":
    a = sys.argv[1:]; ks = [x for x in a if x in ("a", "b")] or ["a", "b"]
    for t in [x for x in a if x not in ("a", "b")] or TYPES:
        for k in ks:
            about, tg, layers = TYPES[t][1](k); d = ROOT/"everyday/props"/TYPES[t][0]/t/"candidates"; d.mkdir(exist_ok=True); c = {"a": "c02", "b": "c03"}[k]
            json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/f"{c}.json", "w"), indent=1, default=float); print(t, c)
