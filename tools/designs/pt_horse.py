"""Horse and foal on one skeleton (2 January 2027): real proportions, the legs as long as the chest is deep, full hindquarters.
Usage: python tools/designs/pt_horse.py [horse] [foal]"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from redo13 import *


def equine(foal):
    """Metres, a horse of 1.55 m at the withers; `at_` makes a foal of it: longer legs, a small short body."""
    C, K, WH, M, Hn, H, H2 = ("#c2763c", "#8a4a22", "#f1e8da", "#5d3a30", "#5a4a3e", "#7c3f1d", "#925026") if foal else ("#8d4a26", "#6f3a1e", "#efe6d6", "#35261f", "#5a4c3f", "#241c19", "#352a24")
    LEG = C
    leg, high = (1.20, .69) if foal else (1.07, .96)
    up = lambda y: y*leg if y < .90 else .90*leg+(y-.90)*high
    wide, long = (.74, .71) if foal else (1, 1)
    at_ = lambda p: (p[0]*wide, up(p[1]), p[2]*long)
    thin = lambda y: (.84 if y < .85 else .75) if foal else (.95 if y < .85 else 1)
    s = lambda n, pts, c=C, b=.05, **k: spl(n, [(*at_(p[:3]), p[3]*thin(p[1])) for p in pts], c, b, **k)
    o = lambda n, p, size, b=.07, c=C, **k: ball(n, list(at_(p)), [size[0]*wide, size[1]*high, size[2]*long], c, blend=b, **k)
    body = [o("barrel", (0, 1.165, -.06), (.58, .62, 1.08), 0, rotate=[5, 0, 0]), o("chest", (0, 1.19, .32), (.50, .70, .70), .10), o("loin", (0, 1.27, -.44), (.47, .48, .62), .09),
            o("croup", (0, 1.285, -.63), (.50, .46, .54), .08), o("withers", (0, 1.43, .24), (.17, .24, .62), .09), o("rump", (0, 1.33, -.74), (.26, .24, .34), .06)]
    coat = [*body, o("breast", (.095, 1.13, .60), (.23, .36, .24), .05, mirror="x"),
            s("neck", [(0, 1.26, .46, .175), (0, 1.54, .68, .122), (0, 1.80, .86, .094)], b=.09), s("crest", [(0, 1.44, .34, .088), (0, 1.69, .57, .068), (0, 1.93, .80, .066)], b=.07),
            s("throat", [(0, 1.10, .56, .130), (0, 1.40, .79, .090), (0, 1.67, .91, .078)], b=.07)]
    horn = []
    for sg, q in ((1, "l"), (-1, "r")):
        # A relaxed stand: one foreleg a little ahead, one hind foot a little under the body.
        d, e = (.03, -.03) if sg > 0 else (-.04, .09); x = lambda v: sg*v
        coat += [o(f"blade{q}", (x(.150), 1.20, .37), (.19, .58, .36), .06, rotate=[-18, 0, 0]), s(f"arm{q}", [(x(.165), 1.02, .47, .095), (x(.165), .88, .37+d*.3, .084), (x(.150), .66, .385+d*.7, .057), (x(.145), .50, .395+d, .045)], b=.04),
                 s(f"knee{q}", [(x(.145), .505, .402+d, .050), (x(.145), .445, .402+d, .046)], LEG, .05), s(f"cannon{q}", [(x(.145), .45, .392+d, .037), (x(.145), .30, .390+d, .031), (x(.145), .19, .392+d, .033)], LEG, .02),
                 o(f"fetlock{q}", (x(.145), .165, .392+d), (.078, .088, .090), .02, LEG), s(f"pastern{q}", [(x(.145), .155, .400+d, .034), (x(.145), .085, .448+d, .034)], LEG, .015)]
        coat += [o(f"thigh{q}", (x(.145), 1.10, -.60), (.25, .62, .54), .07, rotate=[8, 0, 0]), o(f"ham{q}", (x(.110), 1.14, -.78), (.20, .48, .26), .06), o(f"stifle{q}", (x(.165), .94, -.42+e*.3), (.17, .24, .22), .06),
                 s(f"gaskin{q}", [(x(.160), .96, -.52+e*.2, .105), (x(.152), .76, -.66+e*.6, .070), (x(.145), .60, -.775+e, .050)], b=.06), s(f"tendon{q}", [(x(.145), .84, -.80+e*.5, .040), (x(.145), .625, -.835+e, .030)], b=.05),
                 s(f"hock{q}", [(x(.145), .615, -.800+e, .050), (x(.145), .52, -.775+e, .046)], LEG, .05), s(f"hcannon{q}", [(x(.145), .53, -.775+e, .041), (x(.145), .34, -.765+e, .034), (x(.145), .19, -.755+e, .035)], LEG, .02),
                 o(f"hfetlock{q}", (x(.145), .165, -.752+e), (.080, .090, .092), .02, LEG), s(f"hpastern{q}", [(x(.145), .155, -.745+e, .035), (x(.145), .085, -.700+e, .035)], LEG, .015)]
        for n, z in (("f", .470+d), ("h", -.678+e)):
            px, _, pz = at_((x(.145), 0, z)); k = .86 if foal else 1
            horn.append(grp(f"hoof{n}{q}", [lathe("wall", [0, .045, .012], [[.068, -.045], [.064, -.02], [.055, .025], [.048, .050]], Hn, rotate=[-14, 0, 0]), ball("heel", [0, .03, -.035], [.095, .09, .075], Hn), box("floor", [0, -.1, 0], [.4, .2, .4], Hn, mode="sub")], at=R((px, 0, pz)), size=k))
    if foal:
        for y in coat:
            if any(w in y["name"] for w in ("pastern", "fetlock")):
                y["color"] = WH
    h = B.Head(C)
    h.mass(spl("topline", [(0, .08, -.02, .115), (0, .100, .20, .125), (0, .055, .50, .088), (0, .015, .80, .070), (0, -.02, .93, .062)], C), spl("middle", [(0, -.05, .10, .13), (0, -.05, .35, .115), (0, -.055, .62, .078), (0, -.06, .88, .076)], C, .05),
           ball("jowl", [.074, -.095, .150], [.135, .36, .37], C, blend=.035, **m_), spl("jawbone", [(.070, -.215, .20, .045), (.050, -.165, .42, .042), (.032, -.130, .68, .036), (.018, -.125, .84, .036)], C, .03, **m_),
           spl("orbit", [(.105, .130, .16, .042), (.120, .145, .25, .044), (.100, .108, .35, .036)], C, .03, **m_), spl("cheekbone", [(.122, .020, .24, .036), (.100, .000, .42, .026), (.070, -.012, .60, .018)], C, .025, **m_),
           ball("muzzle", [0, -.050, .900], [.200, .190, .200], C, blend=.05), ball("chin", [0, -.140, .865], [.110, .080, .130], C, blend=.02), ball("lip", [0, -.085, .955], [.155, .095, .110], C, blend=.03), ball("nose_wing", [.066, -.012, .945], [.075, .110, .105], C, blend=.03, rotate=[0, 0, 25], **m_))
    mass = list(h.coat); ec, ey = beast_eye(h.F, (.13, .088, .26), 66, 8, .060, .042, .035, -13, "#3a2114", C, "#1a120e", (1.25, .82), .010); h.coat += ec
    h.coat += [patches("muzzle_dark", mass, [ball("d", [0, -.10, 1.00], [.50, .50, .46], M, rotate=[-24, 0, 0])], M, .009), patches("blaze", mass[:1], [spl("b", [(0, .30, .13, .050), (0, .24, .25, .070), (0, .17, .42, .040), (0, .12, .62, .034), (0, .08, .76, .020)], WH)], WH, .010)]
    h.nostril((.074, -.008, .960), 50, (.038, .066), -28, rim=M); h.line("mouth", [(1.0, -.100), (.94, -.106), (.86, -.104), (.77, -.088)], .0165, "#140d0a", deep=.016)
    h.coat += [grp("ear", [spl("shell", [(0, -.03, 0, .040), (0, .07, 0, .060), (0, .17, -.010, .046), (0, .27, -.004, .010)], C), spl("cup", [(0, .035, .056, .026), (0, .09, .054, .046), (0, .17, .036, .032), (0, .245, .020, .008)], "#3f2a20", .006, mode="sub")], at=[.078, .190, -.005], rotate=ra, blend=.03) for ra in ([-4, 26, -12],)]
    h.coat += [{**flip(h.coat[-1]), "rotate": [-10, -12, 12]}]
    # the cheek bone's edge and a vein: soft
    h.coat += [B.groove("cheek_edge", h.F, side(), [(.33, -.030), (.46, -.052), (.60, -.060)], [.010, .014, .009], K, .009, blend=.014, **m_), B.groove("jowl_edge", h.F, side(), [(.17, -.265), (.30, -.215), (.345, -.120), (.325, -.030)], [.010, .014, .014, .008], K, .008, blend=.014, **m_)]
    ln, ro = (.43, (38, 0, 0)) if foal else (.60, (44, 10, 0))
    at = (0, up(1.90)+.045, .905*long) if foal else (.0, up(1.885), .915)
    hd = h.place(at, ro, ln); HB = lambda p: h.world(p, at, ro, ln); F = B.Hide(coat+hd["coat"])
    if not foal:
        for q, sx in (("l", 1), ("r", -1)):
            for n, top, z, t in (("f", .61, .39, 12), ("h", .585, -.74, -12)):
                low = [y for y in coat if y["name"] in [w+q for w in (("arm", "knee", "cannon", "fetlock", "pastern") if n == "f" else ("gaskin", "tendon", "hock", "hcannon", "hfetlock", "hpastern"))]]
                coat.append(patches(f"stocking_{n}{q}", low, [box("s", [sx*.145, top-.5, z], [.26, 1.0, .70], H2, rotate=[t, 0, 0])], H2, .003, blend=0))
    mane = []
    if foal:
        # Short and upright, a brush.
        mane = [s("mane", [(0, 2.03, .79, .034), (0, 1.84, .60, .046), (0, 1.62, .40, .044), (0, 1.52, .25, .022)], H, .0), spl("forelock", [(*HB((0, .20, -.05)), .030), (*HB((0, .235, .12)), .020), (*HB((.01, .215, .27)), .007)], H, .004)]
        tail = [s("dock", [(0, 1.41, -.84, .045), (0, 1.34, -.94, .056), (0, 1.12, -1.02, .064), (0, .90, -1.01, .050), (0, .74, -.985, .014)], H, .01), s("dock2", [(.02, 1.20, -1.00, .045), (.035, .95, -1.03, .042), (.03, .80, -1.02, .012)], H2, .004)]
    else:
        nk = wrap([(0, up(y), z) for y, z in ((1.36, .34), (1.60, .58), (1.80, .76), (1.93, .90))]); mane = [B.lay("mane_root", F, nk, [(t, -3) for t in (.0, .25, .5, .75, 1)], [.020, .034, .038, .036, .030], .010, H)]
        # Long locks that lie on one another down the side of the neck.
        for i in range(9):
            t = .04+.104*i; w = (.070, .062, .074)[i % 3]*(1 if i < 7 else .72); e = (132, 118, 126)[i % 3]
            mane.append(B.lock(f"mane{i}", F, nk, [(t, 2), (t-.020, 36), (t-.055, 78), (t-.100, e)], [w*.85, w, w*.95, w*.35], (H, H2)[i % 2], .16, .002, .002))
        for i, (x0, x1, l) in enumerate(((-.030, -.055, .30), (.030, .060, .33), (.0, .005, .40))):
            mane.append(spl(f"forelock{i}", [(*HB((x0*.6, .205, -.06)), .024), (*HB((x0, .245, .06)), .028), (*HB((x1, .228, .06+l*.55)), .021), (*HB((x1*1.2, .185, .06+l)), .007)], (H, H2, H)[i], .003))
        tail = [spl("dock", [(0, up(1.43), -.84, .048), (0, up(1.40), -.95, .052), (0, up(1.24), -1.03, .058)], H, .01)]
        for i, (x, z, l, q) in enumerate(((0, .01, .42, .066), (.045, -.005, .50, .050), (-.045, .0, .46, .050), (.028, -.045, .58, .046), (-.030, -.048, .66, .046), (0, .045, .54, .046))):
            tail.append(spl(f"tail{i}", [(x*.4, up(1.38), -.94+z*.4, q*.7), (x, up(1.14), -1.045+z, q), (x*1.5, up(.82), -1.06+z*1.4, q*1.05), (x*.9+.02, up(l), -1.01+z, q*.22)], (H, H2)[i % 2], .004))
    Ls = [("Meat", inflate(body, -.045, "#a8443c"), .6), ("Fur_bay", [grp("coat", [*coat, *hd["coat"]])], .7), ("Hair_black_mane_tail", [*mane, *tail], .75), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [grp("Eyes", ey, at=R(at), rotate=list(ro), size=ln)], .10)]
    mats = {"Meat": "meat", "Fur_bay": {"material": "fur", "hollow": True}, "Hair_black_mane_tail": "hair", "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"}
    if foal:
        animal_out("everyday/props/animals/foal", "c02", "Foal standing: chestnut, the legs nearly as long as its mother's under a small short body, a short head with a white blaze, white feet, an upright brush of a mane and a short curly tail.", "foal", ["baby horse", "colt", "filly", "young horse"], ["farm"], Ls, mats, size=.66)
    else:
        animal_out("everyday/props/animals/horse", "c04", "Bay horse standing at rest: deep chest, tucked flank, full hindquarters, legs as long as the chest is deep with real joints, black points that run into the coat; head a long wedge with jowl, cheek bone and soft dark muzzle, white blaze; mane, forelock and tail as thick locks.", "horse", ["pony", "mare", "stallion", "steed"], ["farm"], Ls, mats)


for name in sys.argv[1:] or ["horse", "foal"]:
    equine(name == "foal")
    # The spot for hats: on the poll between the ears, where the head came to stand when the model was centred.
    import json
    d, cand, size = ("foal", "c02", .13) if name == "foal" else ("horse", "c04", .18)
    f = ROOT / f"everyday/props/animals/{d}/candidates/{cand}.json"; j = json.loads(f.read_text())
    find = lambda s: s if s.get("name") == "Eyes" and "rotate" in s and "size" in s else next((q for q in map(find, s.get("children", [])) if q), None)
    eyes = next(q for l in j["layers"] for q in map(find, l["shapes"]) if q)
    top = next(l["shapes"][0] for l in j["layers"] if l["name"] == "Obsidian_eyes"); k = top.get("size", 1) if top is not eyes else 1; k = k if isinstance(k, (int, float)) else 1
    o = V(top["at"]) if top is not eyes and "at" in top else V(0, 0, 0)
    p = o+(V(eyes["at"])+rot(eyes["rotate"])@(V(0, .185, .02)*eyes["size"]))*k
    j["tags"]["sockets"] = {"head": {"takes": "head", "at": R(p), "size": size, **({} if d == "foal" else {"front": [.17, 0, 1]})}}
    f.write_text(json.dumps(j, indent=1)); print("head", R(p))
