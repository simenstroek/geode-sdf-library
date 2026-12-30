"""ev2 batch b34, the small animals (run through ev2_b34.py)."""
import math
from ev2_b03 import *

# ------------------------------------------------------------------ pufferfish (design in decimetres: k = .1)
def pufferfish():
    tn, br, wh, sp, fin, lip = "#d9bd84", "#6e4a26", "#f8f4e8", "#f6efda", "#e8dcae", "#e3b496"
    C = A([0, 1.55, 0]); r = A([1.20, 1.20, 1.30])
    core = [B("body", C, tuple(2*r), tn)]
    belly = patches("belly", core, [B("d", (0, .42, .25), (3.0, 1.9, 2.9), wh), B("chin", (0, .95, 1.0), (2.1, 1.1, 1.0), wh)], wh, .012, blend=.04)
    H = Hide(core)
    def on(az, el):
        a, e = math.radians(az), math.radians(el); d = A([math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)])
        P, N = H.hits([(C+d*4, -d)]); return P[0], N[0]
    spots = []
    for i, (az, el, s) in enumerate(((20, 58, .24), (62, 42, .30), (105, 55, .24), (145, 36, .28), (12, 34, .14), (95, 24, .20), (130, 8, .22), (68, 8, .14), (168, 20, .24), (40, 70, .18), (158, 62, .2), (82, 66, .14),
                                     (48, 22, .11), (78, -2, .12), (100, -4, .10), (55, -6, .09), (118, 34, .12), (36, 46, .11), (172, 46, .14), (90, 44, .10))):
        for sg in (1, -1):
            P, N = on(az*sg, el); spots.append(B(f"sp{i}{sg}", P-N*.04, (s, s, s), br))
    dots = patches("dots", core, spots, br, .022, blend=0)
    spines = []
    for el, n, off in ((82, 5, 36), (65, 10, 0), (48, 14, 13), (31, 17, 0), (13, 18, 10), (-6, 18, 0), (-25, 17, 11), (-43, 14, 0), (-60, 10, 18), (-77, 6, 0)):
        for i in range(n):
            az = (off+360*i/n) % 360; a = az if az <= 180 else 360-az
            if (a < 62 and -22 < el < 40) or (a < 26 and -42 < el < 50) or (78 < a < 122 and -10 < el < 18) or (a > 164 and -30 < el < 25): continue
            P, N = on(az, el); h = .25
            spines.append({"name": f"spine{len(spines)}", "brush": "lathe", "at": R(P+N*(h/2-.05)), "profile": [[.066, -h/2], [.014, h/2]], "color": sp if el < 12 else "#e9d9ac", "blend": 0, "rotate": euler(rot(frame(N, (0, 1, 0) if abs(N[1]) < .9 else (0, 0, 1))) @ rot([90, 0, 0]))})
    foot = [B("rest", (0, .35, 0), (.5, .2, .6), wh, .05)]
    eyes_, socket = [], []
    for sg in (1, -1):
        P, N = on(46*sg, 19); n = unit(N+A([0, 0, .25]))
        socket.append(B(f"orbit{sg}", P-N*.14, .60, "#b99a58", .04))
        eyes_ += [B(f"white{sg}", P+n*.06, .42, "#f4f4ee"), B(f"iris{sg}", P+n*.20, .30, "#15100c"), B(f"glint{sg}", P+n*.33+A([0, .07, .01]), .08, "#ffffff")]
    P, N = on(0, -2)
    z = P[2]
    mouth = [T("lip_up", [(-.33, P[1], z-.02, .09), (-.18, P[1]+.17, z+.12, .13), (0, P[1]+.20, z+.15, .14), (.18, P[1]+.17, z+.12, .13), (.33, P[1], z-.02, .09)], lip, .04),
             T("lip_lo", [(-.33, P[1], z-.02, .09), (-.16, P[1]-.15, z+.10, .12), (0, P[1]-.17, z+.12, .12), (.16, P[1]-.15, z+.10, .12), (.33, P[1], z-.02, .09)], lip, .04),
             B("maw", (0, P[1], z+.03), (.50, .26, .16), "#8a3c34")]
    def fan(n, root, d, l, h, nrm):
        "a round fan fin: three overlapping blades from root, with darker rays between"
        d = unit(d); nrm = unit(nrm); up = unit(np.cross(nrm, d)); out = []
        for i, a in enumerate((-32, 0, 32)):
            e = d*math.cos(math.radians(a))+up*math.sin(math.radians(a))
            out.append(F(f"{n}{i}", A(root), A(root)+e*l*(1 if a == 0 else .88), h, .09, fin, nrm=nrm, long=1.02, blend=.05))
        for i, a in enumerate((-30, -10, 10, 30)):
            e = d*math.cos(math.radians(a))+up*math.sin(math.radians(a))
            out.append(T(f"{n}_ray{i}", [(*(A(root)+e*l*.2+nrm*.04), .018), (*(A(root)+e*l*.86+nrm*.04), .018)], "#b59c64", .0))
            out.append(T(f"{n}_rayb{i}", [(*(A(root)+e*l*.2-nrm*.04), .018), (*(A(root)+e*l*.86-nrm*.04), .018)], "#b59c64", .0))
        return out
    fins = []
    for sg in (1, -1):
        n = "r" if sg > 0 else "l"
        P, N = on(96*sg, 6); fins += fan("pec"+n, P-N*.05, A([sg*.45, .25, -1]), .72, .46, A([sg, 0, .45]))
    fins += fan("tail", C+A([0, .05, -1.33]), (0, .05, -1), .92, .56, (1, 0, 0))
    fins += [T("stalk", [(*(C+A([0, .05, -1.05])), .36), (*(C+A([0, .05, -1.45])), .17)], tn, .12)]
    fins += fan("dorsal", C+A([0, .95, -.70]), (0, .8, -.7), .62, .36, (1, 0, 0)) + fan("anal", C+A([0, -.82, -.80]), (0, -.35, -1), .50, .28, (1, 0, 0))
    make("pufferfish", [("Fish", "fish", meat(core, .10), .6), ("Skin", "skin", [grp("coat", [*core, *socket, belly, dots, *foot]), *spines, *fins, *mouth], .5), ("Eyes", "obsidian", eyes_, .1)],
         ["blowfish", "puffer", "fugu", "porcupine fish", "balloonfish"], "Puffed-up pufferfish: round tan back with brown spots, white belly, short spines all round, big eyes, pouting lips and small fan fins.",
         k=.09, head=((0, 2.45, .35), 2.0), hollow=("Skin",), setting=("harbour",), ground=True)

# ------------------------------------------------------------------ newt (design in centimetres: k = .01)
def newt():
    ol, ol2, og, dk, ft = "#8a7a34", "#71642c", "#ee8a1e", "#2f3a30", "#e2902c"
    path = [(0, 1.45, 3.4, .95), (0, 1.55, 2.0, 1.15), (0, 1.55, 0, 1.25), (0, 1.45, -2.0, 1.12), (.35, 1.20, -3.7, .80), (1.5, .90, -5.0, .58), (2.9, 1.10, -5.9, .44),
            (4.2, 2.00, -5.6, .32), (4.7, 3.00, -4.4, .22), (4.2, 3.55, -3.4, .12)]
    body = T("body", path, ol)
    neck = T("neck", [(0, 1.45, 3.2, .92), (0, 1.62, 4.4, .80)], ol, .3)
    head = [B("skull", (0, 1.82, 4.9), (2.30, 1.40, 2.20), ol, .45), B("snout", (0, 1.65, 5.75), (1.55, .95, 1.60), ol, .45)]
    core = [body, neck, *head]
    under = T("under", [(x*1.0, y-r*.78, z, r*.92) for x, y, z, r in path[:7]], og)
    bel = patches("belly", core, [under, T("u2", [(x, y-r*.7, z, r*.75) for x, y, z, r in path[6:]], og), B("chin", (0, .95, 5.0), (2.8, 1.2, 3.0), og)], og, .05, blend=.1)
    back_ = patches("back", core, [T("b", [(x, y+r*.95, z, r*.55) for x, y, z, r in path[:7]], ol2)], ol2, .03, blend=0)
    H = Hide(core)
    spots = []
    cur = curve([list(p) for p in path], 24); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cur[:, :3], axis=0), axis=1))]
    def at(u): return np.array([np.interp(u, s, cur[:, j]) for j in range(4)])
    i = 0
    for u in np.arange(.5, s[-1]-1.2, .72):
        p = at(u); t = unit(at(u+.2)[:3]-p[:3]); side_ = unit(np.cross(t, (0, 1, 0))); r_ = p[3]
        for sg, ang in (((1, 52), (-1, 58)) if i % 2 == 0 else ((1, 8), (-1, 14))):
            a = math.radians(ang); d = A([0, 1, 0])*math.cos(a)+side_*sg*math.sin(a)
            sz = min(.66, r_*.95)
            spots.append(B(f"s{i}{sg}", p[:3]+d*r_, sz*(1.0 if i % 3 else .8), dk))
        i += 1
    spots += [B(f"h{j}", q, .40, dk, mirror="x") for j, q in enumerate(((.55, 2.52, 4.55), (.30, 2.42, 5.55)))]
    dots = patches("dots", core, spots, dk, .07, blend=0)
    ridge = T("ridge", [(x, y+r*.97, z, max(.06, r*.13)) for x, y, z, r in path[1:]], "#a88a34", .08)
    mouth = [groove("mouth", H, side(sg), [(6.55, 1.50), (5.75, 1.38), (4.80, 1.55)], .06, "#4a2a10", .06) for sg in (1, -1)]
    nost = [B("nostril", (.28, 1.88, 6.45), (.14, .12, .16), "#2a1a0c", .02, mirror="x")]
    domes = [B("dome", (.82, 2.20, 5.10), .80, ol, .2, mirror="x")]
    E = []
    for sg in (1, -1):
        p = A([sg*1.04, 2.33, 5.24]); n = unit([sg*.8, .35, .5])
        E += [B(f"ring{sg}", p+n*.02, .54, "#d9a032"), B(f"eye{sg}", p+n*.14, .40, "#100c08"), B(f"glint{sg}", p+n*.33+A([0, .09, .02]), .12, "#f8f8f2")]
    legs = []
    for sg, dz in ((1, .45), (-1, -.45)):
        n = "r" if sg > 0 else "l"
        for m, z0, ez, fz in (("f", 2.5, 2.1, 3.0), ("h", -2.0, -1.55, -2.45)):
            z1 = fz+dz
            legs += [T(f"{n}{m}_up", [(sg*.8, 1.30, z0, .55), (sg*2.05, 1.05, (ez+z1-dz)/2+dz*.3, .40)], ol, .25),
                     T(f"{n}{m}_low", [(sg*2.05, 1.05, (ez+z1-dz)/2+dz*.3, .40), (sg*2.35, .30, z1, .30)], ft, .15),
                     B(f"{n}{m}_palm", (sg*2.40, .24, z1+.08), (.75, .40, .75), ft, .08)]
            for j, a in enumerate((-20, 22, 62, 104) if m == "f" else (10, 52, 94, 138)):
                q = math.radians(a); ex, ez_ = sg*(2.40+1.05*math.sin(q)), z1+.08+1.05*math.cos(q)
                legs.append(T(f"{n}{m}_toe{j}", [(sg*2.40, .24, z1+.08, .20), (ex, .14, ez_, .14)], ft, .03))
    make("newt", [("Meat", "meat", meat(core, .18), .6), ("Skin", "skin", [grp("coat", [*core, *domes, bel, back_, dots, ridge, *legs, *mouth, *nost])], .4), ("Eyes", "obsidian", E, .1)],
         ["salamander", "eft", "water lizard"], "Newt standing with its tail curled to one side: olive back with dark round spots and a low crest, bright orange belly, throat and feet, four splayed legs with little toes.",
         k=.01, head=((0, 2.45, 4.9), 2.3), hollow=("Skin",), setting=("forest", "garden"), ground=True)

# ------------------------------------------------------------------ praying mantis (design in centimetres: k = .01)
def praying_mantis():
    g, gl, gd, ab, abd, yl, br = "#7cc232", "#a0d848", "#5a9a22", "#c9bc72", "#8f7c3c", "#e3a822", "#9a6a20"
    abdomen = [T("abdomen", [(0, 2.75, -.3, .40), (0, 2.55, -1.7, .66), (0, 2.25, -3.1, .58), (0, 2.02, -4.3, .14)], ab)]
    bands = patches("seg", abdomen, [box(f"b{i}", [0, 2.3, -1.05-.55*i], [2, 2, .09], abd, rotate=[-14, 0, 0]) for i in range(6)], abd, .03, blend=0)
    thorax = [T("thorax", [(0, 2.60, -.6, .48), (0, 2.90, .20, .42), (0, 3.70, 1.05, .28), (0, 4.60, 1.85, .25), (0, 4.95, 2.15, .24)], g, .1)]
    head = [B("face", (0, 5.08, 2.36), (1.02, .76, .64), g, .12), B("chin", (0, 4.68, 2.52), (.46, .66, .46), gl, .16), B("mouth", (0, 4.36, 2.60), (.26, .24, .26), yl, .06)]
    E = []
    for sg in (1, -1):
        p = A([sg*.66, 5.24, 2.36]); n = unit([sg*.55, .15, .8])
        E += [B(f"eye{sg}", p, .74, "#b6d840"), B(f"pupil{sg}", p+n*.33, .20, "#1c2408"), B(f"glint{sg}", p+n*.40+A([-.04, .12, 0]), .09, "#fbfbf4")]
    ocelli = [B("oc", (0, 5.42, 2.62), .13, "#6a8a1c"), B("lipline", (0, 4.52, 2.80), (.24, .05, .1), "#6a5010", mode="sub")]
    ant = [T("antenna", [(.20, 5.38, 2.50, .10), (.62, 6.45, 2.72, .09), (1.45, 7.25, 2.55, .085)], br, .02, mirror="x")]
    wings = []
    for sg in (1, -1):
        wings += [F(f"wing{sg}", (sg*.20, 3.38, -.10), (sg*.34, 2.62, -4.75), 1.05, .20, g, nrm=(sg*.55, 1, 0), long=1.06),
                  F(f"wing_low{sg}", (sg*.46, 2.98, -.30), (sg*.56, 2.36, -4.00), .62, .18, gd, nrm=(sg, .4, 0), long=1.02)]
    veins = [T("vein", [(.06, 3.54, -.35, .075), (.14, 3.34, -2.2, .065), (.30, 2.76, -4.55, .05)], gl, .02, mirror="x")]
    legs = []
    for sg in (1, -1):
        n = "r" if sg > 0 else "l"; P = lambda x, y, z, r: (sg*x, y, z, r)
        # raptorial forelegs: coxa forward-down, broad femur back-up-forward, tibia hanging with a hooked end
        dz = .16*sg
        cox, hip, knee, tib, tip = P(.25, 4.05, 1.45, .22), P(.55, 2.80, 2.05+dz, .19), P(.62, 3.75, 3.35+dz, .22), P(.58, 2.75, 3.75+dz, .15), P(.52, 1.95, 3.60+dz, .075)
        legs += [T(n+"_coxa", [cox, hip], g, .08), T(n+"_femur", [hip, P(.66, 3.15, 2.75+dz, .34), knee], g, .08),
                 T(n+"_tibia", [knee, P(.60, 3.45, 3.80+dz, .20), tib], yl, .06), T(n+"_hook", [tib, P(.55, 2.30, 3.85+dz, .11), tip], br, .02)]
        for i in range(4):
            u = .18+.2*i; q = mix(hip[:3], knee[:3], u)+A([0, -.26, .05])
            legs.append(T(f"{n}_tooth{i}", [(*q, .09), (q[0], q[1]-.24, q[2]+.08, .045)], yl, .02))
        # middle and hind legs: up to a high knee, down to a flat foot
        for m, root, knee_, ankle, foot in (("m", (.36, 2.80, .10), (1.75, 3.00, .55+dz), (2.30, .55, 1.15+dz*2), (2.62, .13, 1.75+dz*2)),
                                            ("h", (.36, 2.70, -.55), (2.05, 3.55, -1.90-dz), (2.70, .60, -3.10-dz*2), (2.95, .13, -3.90-dz*2))):
            legs += [T(f"{n}{m}_femur", [P(*root, .24), P(*knee_, .17)], g, .08), T(f"{n}{m}_tibia", [P(*knee_, .16), P(*ankle, .125)], gd, .05),
                     T(f"{n}{m}_tarsus", [P(*ankle, .125), P((ankle[0]+foot[0])/2, .14, (ankle[2]+foot[2])/2, .11), P(*foot, .10)], br, .03)]
    make("praying_mantis", [("Meat", "meat", meat([*abdomen, *thorax], .10), .6), ("Skin", "skin", [grp("coat", [*abdomen, bands, *thorax, *head, *legs, *ant, *ocelli]), *wings, *veins], .4), ("Eyes", "obsidian", E, .15)],
         ["mantis", "praying mantid", "mantid"], "Praying mantis: long rising thorax, triangular head with big bulging eyes and two antennae, folded spiny forelegs, four thin walking legs, leaf-like green wings over a banded tan abdomen.",
         k=.01, head=((0, 5.45, 2.4), 1.7), hollow=("Skin",), setting=("garden", "forest"), ground=True)

# ------------------------------------------------------------------ firefly (design in millimetres: k = .001)
def firefly():
    br, dk, og, red, wg, wgd, gl, gl2, leg = "#8a5a22", "#2a1c14", "#e8702c", "#b8401c", "#6e6258", "#4a403a", "#ffe866", "#d9b23a", "#8a5c24"
    under = [T("thorax", [(0, 6.4, 4.4, 1.7), (0, 6.2, 1.0, 2.2), (0, 5.9, -1.0, 2.2)], dk)]
    lamp = [T("lantern", [(0, 5.55, -1.3, 2.15), (0, 5.00, -4.6, 2.30), (0, 4.45, -7.4, 1.85), (0, 4.25, -9.3, .75)], gl)]
    rings_ = patches("segments", lamp, [box(f"r{i}", [0, 5, -2.9-1.75*i], [6, 6, .42], gl2, rotate=[-10, 0, 0]) for i in range(4)], gl2, .06, blend=0)
    head = [B("head", (0, 6.5, 5.6), (3.3, 2.9, 2.6), br, .3), B("palps", (0, 5.35, 6.4), (1.4, 1.1, 1.2), br, .25)]
    shield = [B("shield", (0, 7.35, 3.25), (4.9, 2.9, 3.9), og, .15)]
    spot_ = patches("shield_dark", shield, [B("c", (0, 8.9, 2.8), (2.0, 1.6, 3.2), "#7a2a18")], "#7a2a18", .08, blend=0)
    E = []
    for sg in (1, -1):
        p = A([sg*1.45, 6.75, 6.0]); n = unit([sg*.7, .2, .7])
        E += [B(f"eye{sg}", p, 1.95, "#160e0a"), B(f"glint{sg}", p+n*.95+A([0, .3, 0]), .45, "#f8f4ee")]
    wings = []
    for sg in (1, -1):
        wings += [F(f"elytron{sg}", (sg*1.05, 8.35, 2.2), (sg*2.05, 6.30, -10.6), 3.2, .80, wg, nrm=(sg*.35, 1, .05), long=1.05),
                  T(f"edge{sg}", [(sg*.45, 8.85, 1.7, .28), (sg*1.0, 8.50, -2.5, .28), (sg*1.6, 7.45, -7.0, .25), (sg*1.95, 6.45, -10.3, .18)], wgd, .1),
                  T(f"rim{sg}", [(sg*2.55, 7.75, 1.3, .34), (sg*3.0, 7.1, -3.0, .30), (sg*3.0, 6.45, -7.5, .26), (sg*2.3, 6.2, -10.3, .2)], "#e09a50", .1)]
    ant = [T("antenna", [(.75, 7.6, 6.4, .28), (2.4, 10.4, 8.0, .24), (3.0, 12.2, 10.6, .22)], dk, .1, mirror="x")]
    legs = []
    for sg in (1, -1):
        n = "r" if sg > 0 else "l"; P = lambda x, y, z, r: (sg*x, y, z, r); dz = .5*sg
        for m, root, knee, ankle, foot in (("f", (1.0, 5.2, 4.2), (3.4, 4.6, 5.9+dz), (3.8, 1.4, 6.6+dz), (4.3, .36, 8.0+dz)),
                                           ("m", (1.2, 4.7, 1.6), (4.6, 5.0, 1.6+dz), (4.9, 1.5, 2.6+dz), (5.5, .36, 3.8+dz)),
                                           ("h", (1.2, 4.5, -.4), (4.6, 5.4, -3.0-dz), (5.0, 1.6, -4.8-dz), (5.6, .36, -6.6-dz))):
            legs += [T(f"{n}{m}_femur", [P(*root, .52), P(*knee, .40)], leg, .2), B(f"{n}{m}_knee", (sg*knee[0], knee[1], knee[2]), .80, dk, .15),
                     T(f"{n}{m}_tibia", [P(*knee, .36), P(*ankle, .29)], leg, .15), T(f"{n}{m}_tarsus", [P(*ankle, .30), P((ankle[0]+foot[0])/2, .45, (ankle[2]+foot[2])/2, .29), P(*foot, .29)], br, .1)]
    make("firefly", [("Meat", "meat", meat(under, .35), .6), ("Skin", "skin", [grp("coat", [*under, *head, *shield, spot_, *legs, *ant])], .35),
                     ("Lamp", "lamp", [grp("glow", [*lamp, rings_])], .4), ("Horn_wings", "horn", wings, .3), ("Eyes", "obsidian", E, .08)],
         ["lightning bug", "glow bug", "glowworm", "glowing insect"], "Firefly: round brown head with big black eyes and long antennae, orange shield behind it, two long grey wing cases over a glowing banded yellow tail, six jointed legs.",
         k=.001, head=((0, 7.9, 5.6), 3.3), hollow=("Skin",), setting=("forest", "garden"), ground=True)

ALL = [pufferfish, newt, praying_mantis, firefly]
