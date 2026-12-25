"""REDO 18: bull, bat, spider, ladybird (bug), suit jacket, shorts, boot.
Usage: python tools/designs/redo18.py [name ...]   (writes candidates/c02.json; no name: all)
Small things are drawn larger inside one group with `size` per layer (dm, cm or mm)."""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import rod, basis, spl, unit, V, SDF, save, T, put, bigger, Coat, Tube, snap
from he01 import rot, euler, R, curve
import beasts as B
from he16 import fine
from he04 import inflate
from animal_kit import patches, patch
from redo07 import animal_out, flat, flip, beast_eye, soft
from redo10 import poly
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
AN, CL = "everyday/props/animals/", "everyday/props/clothing/"
def ground(c="#8a8078", y=0): return box("ground", [0, y-5, 0], [40, 10, 40], c, mode="sub")
def eye_pair(*a, **k):
    """beast_eye, its two halves of the opening overlapping, so that no thread of lid stays across the eye."""
    c, e = beast_eye(*a, **k)
    for g in c:
        for x in g["children"]:
            if x["name"] == "opening": h = x["children"][1]["children"][1]; h["at"] = [0, round(h["at"][1]*.93, 5), 0]
    return c, e
def head_spot(d, at, size, front_=None):
    """Where a hat sits: the middle of the head just above the eyes, and its width there."""
    import json
    f = ROOT/d/"candidates/c02.json"; j = json.loads(f.read_text(encoding="utf8")); c = np.zeros(3)
    if front_: c = V(j["layers"][1]["shapes"][0]["at"])      # `finish` has centred the animal
    j["tags"]["sockets"] = {"head": {"takes": "head", "at": R(V(at)+c), "size": round(size, 4), **({"front": R(front_)} if front_ else {})}}; f.write_text(json.dumps(j, indent=1), encoding="utf8")
def by_colour(shapes, cols):
    """The part of a list that is made in these colours: one felt, one layer. A group with an intersect stays whole."""
    out = []
    first = lambda x: first(x["children"][0]) if "children" in x else x["color"]
    for x in shapes:
        if "children" in x and not any(q.get("mode") == "intersect" for q in x["children"]):
            k = by_colour(x["children"], cols)
            if k: out.append({**x, "children": k})
        elif first(x) in cols: out.append(x)
    return out


# ================================================================ bull
def bull():
    from he22 import leg, hleg, gather
    C, D, H, HF, M, SK = "#8a5534", "#4f3325", "#6b4029", "#3f352e", "#cdb79a", "#6b5049"
    body = B.trunk([(1.00, .60, .27), (1.02, .36, .335), (1.02, .04, .345), (1.03, -.28, .325), (1.09, -.58, .285), (1.09, -.80, .19)], [(1.375, .48, .135), (1.335, .18, .110), (1.310, -.12, .105), (1.315, -.46, .115), (1.275, -.80, .095)], C, [(.79, .46, .17), (.76, .10, .17), (.80, -.26, .155), (.90, -.52, .12)])
    neck = [spl("neck", [(0, 1.16, .50, .285), (.01, 1.27, .80, .235), (.025, 1.34, 1.02, .175)], C, .08), spl("crest", [(0, 1.36, .22, .125), (0, 1.465, .50, .150), (.01, 1.475, .80, .135), (.025, 1.43, 1.02, .095)], C, .07),
            ball("brisket", [0, .74, .66], [.30, .34, .36], C, blend=.08), spl("dewlap", [(0, .60, .52, .045), (0, .57, .70, .050), (0, .68, .86, .050), (.01, .87, .955, .046), (.015, 1.06, 1.06, .040), (.02, 1.18, 1.15, .035)], C, .13), B.muscle("web", (0, .74, .72), (.01, 1.08, .98), .10, .22, C, .06, long=1.2)]
    hf = dict(r=.086, h=.095, horn=HF, cloven=True, turn=6)
    fl, fr = (B.foreleg("f"+q, leg((sg*.15, 1.34, .34), (sg*.235, 1.00, .62), (sg*.235, .80, .40), (sg*.195, .45, .455+dz), (sg*.19, .18, .455+dz), (sg*.195, 0, .530+dz)), .112, C, C, hf) for q, sg, dz in (("l", 1, .06), ("r", -1, -.05)))
    hl, hr = (B.hindleg("h"+q, hleg((sg*.17, 1.28, -.48), (sg*.145, 1.08, -.82), (sg*.245, .82, -.40+dz*.3), (sg*.185, .52, -.76+dz), (sg*.18, .20, -.725+dz), (sg*.185, 0, -.645+dz)), .118, C, C, hf) for q, sg, dz in (("l", 1, -.07), ("r", -1, .09)))
    legs, horn = gather(fl, fr, hl, hr)
    for x in legs:
        if "dewclaws" in x["name"]: x["at"][2] += .030; x["blend"] = .008
    hind = [ball(f"croup{sg}", [sg*.15, 1.20, -.52], [.33, .38, .46], C, blend=.07) for sg in (1, -1)]
    h = B.Head(C)
    h.mass(ball("skull", [0, .055, .15], [.50, .44, .54], C), spl("topline", [(0, .10, .02, .165), (0, .115, .28, .150), (0, .060, .56, .120), (0, .010, .80, .105)], C, .06), spl("poll", [(0, .235, -.01, .100), (.12, .225, -.02, .085), (.20, .190, -.02, .070)], C, .05, **m_),
           ball("jowl", [.120, -.130, .190], [.185, .37, .42], C, blend=.05, **m_), spl("jawbone", [(.115, -.235, .22, .060), (.085, -.215, .45, .060), (.055, -.185, .72, .060)], C, .05, **m_), spl("middle", [(0, -.06, .20, .17), (0, -.06, .50, .145), (0, -.065, .80, .130)], C, .06),
           spl("orbit", [(.160, .165, .15, .040), (.182, .185, .25, .038), (.176, .172, .36, .026)], C, .035, **m_), spl("cheekbone", [(.185, .010, .32, .042), (.150, -.020, .50, .032), (.115, -.035, .64, .024)], C, .03, **m_),
           ball("muzzle", [0, -.030, .870], [.385, .265, .280], C, blend=.05), ball("nose_wing", [.095, .015, .900], [.150, .160, .190], C, blend=.04, **m_), ball("lip", [.075, -.105, .895], [.190, .150, .190], C, blend=.03, **m_), ball("chin", [0, -.190, .830], [.240, .120, .250], C, blend=.02))
    mass = list(h.coat); ec, ey = eye_pair(h.F, (.20, .075, .31), 60, 0, .070, .066, .058, 0, "#4a2a18", C, "#1e1410", (.95, .85), .016, face=.35)
    ring_ = patches("muzzle_ring", mass, [ball("r", [0, -.07, .97], [.60, .56, .50], M, rotate=[-12, 0, 0])], M, .008)
    pad = [patches("nose_pad", mass, [ball("p", [0, .040, 1.030], [.40, .25, .32], SK), ball("p2", [0, -.030, 1.05], [.20, .22, .20], SK)], SK, .018)]
    for k, F_ in ((h.coat, 1), (pad, 1)): pass
    nost = lambda c: ball("nostril", [.098, .022, 1.000], [.072, .094, .150], c, mode="sub", blend=.014, rotate=[0, 28, -28], **m_)
    h.coat += [*ec, ring_, nost("#241713")]; h.line("mouth", [(1.03, -.150), (.95, -.160), (.85, -.158), (.74, -.130)], .0165, "#2a1a14", deep=.018)
    pad += [nost("#241713"), spl("philtrum", [(0, -.03, 1.045, .014), (0, -.08, 1.035, .014), (0, -.13, 1.02, .012)], "#3f2d28", .008, mode="sub")]
    h.coat += [B.groove("cheek_edge", h.F, side(), [(.42, -.060), (.55, -.080), (.68, -.080)], [.012, .018, .010], C, .012, blend=.02, **m_), B.groove("jowl_edge", h.F, side(), [(.20, -.300), (.33, -.250), (.40, -.150), (.385, -.060)], [.012, .018, .018, .010], C, .012, blend=.02, **m_)]
    ear = lambda rt: grp("ear", [spl("shell", [(0, -.05, 0, .045), (0, .08, 0, .080), (0, .20, -.012, .078), (0, .34, 0, .016)], C), spl("cup", [(0, .03, .074, .030), (0, .11, .078, .058), (0, .21, .066, .054), (0, .305, .034, .012)], "#8a5a48", .008, mode="sub"), *[spl(f"tuft{i}", [(x, .02, .010, .016), (x*1.4, .10+.03*i, .046, .020), (x*1.8, .20+.02*i, .050, .010)], C, .004) for i, x in enumerate((-.022, .012, .030))]], at=[.205, .145, -.02], rotate=rt, blend=.03)
    h.coat += [ear([10, 14, -104]), flip(ear([18, 6, -98]))]
    # horns: out, forward and up; a rough collar where they leave the hide, dark tips
    hp = [(.17, .235, -.005, .080), (.33, .262, .020, .077), (.50, .295, .110, .066), (.605, .400, .215, .052), (.625, .565, .275, .034), (.595, .720, .275, .012)]
    HC, HT = "#d8cbab", "#3a302a"; cv = curve(hp, 10); tip = [cv[i] for i in np.linspace(int(len(cv)*.74), len(cv)-1, 6).astype(int)]
    h.horn += [spl("horn", hp, HC, **m_), spl("horn_tip", [(*p[:3], p[3]+.0045*min(1, .15+i*.4)) for i, p in enumerate(tip)], HT, **m_), *[spl(f"growth{i}", [cv[j]+np.r_[0, 0, 0, .006], cv[j+2]+np.r_[0, 0, 0, .006]], shade(HC, .86), .006, **m_) for i, j in enumerate((6, 10, 14))]]
    # curls between the horns and down the forehead
    HF_ = B.Hide(mass); v = look((0, .16, .20), 0, 32)
    cr = [patches("forelock", mass, [ball("a", [0, .25, .12], [.40, .30, .40], H), ball("b", [0, .22, .30], [.24, .22, .30], H)], H, .012, blend=.05), *soft("curl", HF_, v, [(-.115, .170, -.075, -.13), (.115, .172, .078, -.13), (-.045, .180, -.035, -.17), (.050, .178, .040, -.17), (-.100, .075, -.045, -.13), (.102, .075, .045, -.13), (.002, .085, -.012, -.19), (-.055, .010, -.030, -.13), (.060, .010, .032, -.13), (.004, -.055, .010, -.14)], .062, H, .25, 1.0)]
    at, ro, ln = (.035, 1.375, 1.045), (30, 13, -2), .59; h.coat += cr; hd = h.place(at, ro, ln, .05); G = lambda n, k: grp(n, k, at=R(at), rotate=list(ro), size=ln)
    coat = [*body, *hind, *neck, *legs]; F = B.Hide(coat+[grp("m", mass, at=R(at), rotate=list(ro), size=ln, blend=.05)]); lay_ = []
    for n, v, d in (("l", side(1), -.07), ("r", side(-1), .09)):
        g = lambda nm, pts, w, dp: B.groove(n+nm, F, v, pts, [w*.7, *[w]*(len(pts)-2), w*.6], C, dp, blend=w*1.3)
        lay_ += [g("_shoulder", [(.40, 1.36), (.56, 1.22), (.68, 1.06), (.69, .90)], .028, .022), g("_blade", [(.17, 1.30), (.13, 1.14), (.17, .96), (.30, .82)], .032, .024), g("_flank", [(-.18, 1.22), (-.13, 1.06), (-.18, .88)], .028, .020), g("_ham", [(-.70, 1.24), (-.68, 1.06), (-.63, .88)], .024, .020), g("_thigh", [(-.34, 1.26), (-.30, 1.10), (-.24, .96)], .024, .016)]
        lay_ += [B.groove(f"{n}_fold{i}", F, v, [(z+.06, 1.40-.05*i), (z+.04, 1.24), (z-.02, 1.08), (z-.10, .95)], [.014, .022, .022, .012], C, .014, blend=.028) for i, z in enumerate((.76, .87))]
    low = lambda q: [x for x in legs if x["name"][:2] == q and not any(k in x["name"] for k in ("blade", "triceps", "point", "thigh", "ham", "dewclaws"))]
    socks = [patches("stocking_"+q, low(q), [box("s", [sx*.18, y-.5, z], [.36, 1.0, .60], D, rotate=[t, 0, 0])], D, .008, blend=0) for q, sx, y, z, t in (("fl", 1, .375, .50, 10), ("fr", -1, .375, .40, 10), ("hl", 1, .415, -.80, -10), ("hr", -1, .415, -.64, -10))]
    # tail
    T_ = [spl("dock", [(0, 1.31, -.78, .060), (0, 1.33, -.90, .050), (0, 1.22, -.965, .040), (.01, .95, -.965, .032), (.03, .70, -.955, .030)], C, .03)]
    for i, (x, z, l, q) in enumerate(((0, .02, .36, .050), (.036, -.01, .42, .042), (-.034, .0, .40, .044), (.012, -.036, .31, .042), (-.018, .035, .46, .036))): T_.append(spl(f"tuft{i}", [(.03+x*.2, .74, -.955, .026), (.035+x, .60, -.955+z, q), (.04+x*1.5, l+.09, -.945+z*1.3, q*.9), (.045+x*.8, l, -.93+z, q*.25)], (D, "#573929")[i % 2], .004))
    Ls = [("Beef", inflate(body, -.05, "#a8443c"), .6), ("Fur_brown", [grp("coat", [*coat, *hd["coat"], *lay_, *T_]), *socks], .8), ("Horn_horns", hd["horn"], .4), ("Skin_muzzle", [G("Muzzle", pad)], .45), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [G("Eyes", ey)], .10)]
    animal_out(AN+"bull", "c02", "Brown bull standing square, the head level and a little turned. Mass: deep barrel, high neck crest and shoulders, brisket and dewlap, croup and thighs as tapered blended masses on real joints; head a broad wedge with jowl, brow and wide muzzle. Cut: lids, ears, nostrils, mouth, soft folds between the big muscles, cloven hooves flat on the ground. Added: horns that sweep out, forward and up with dark tips, curls between them, pale muzzle ring and bare nose pad, dark stockings as proud patches of the leg's own surface, tail with a thick tuft. Mirror: head; legs differ.",
               "bull", ["ox", "steer", "angus"], ["farm"], Ls, {"Beef": "beef", "Fur_brown": {"material": "fur", "hollow": True}, "Horn_horns": "horn", "Skin_muzzle": "skin", "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"})
    w = V(at)+rot(ro)@(V(0, .165, .235)*ln); head_spot(AN+"bull", w, .46*ln, [math.sin(math.radians(ro[1])), 0, math.cos(math.radians(ro[1]))])


# ================================================================ bat (drawn in decimetres)
def bat():
    C, C2, CH, SK, BN, WD, WD2, NO = "#a5764a", "#8f623b", "#c9a272", "#8a5f55", "#6e4840", "#b98b56", "#9a6f41", "#4a322c"
    # wing in its own plane, z 0 = the skin; joints as a real hand: wrist high, three long fingers, the thumb a hook
    Sh, El, Wr = (.16, 1.53), (.33, 1.30), (.74, 2.03); J3, T3, J4, T4, J5, T5 = (1.30, 2.10), (1.76, 1.66), (1.16, 1.70), (1.40, 1.02), (.88, 1.45), (.92, .84); Ft = (.17, .72)
    def sheet(n, pts, apex, a, b, sag, c=SK, t=.050, scal=None):
        """One field of skin between two bones: a shell whose axis runs from the apex to the middle of the open edge a-b, hanging back `sag` there; scal = depth of the scallop."""
        a, b, p = V(a), V(b), V(apex); m = (a+b)/2; d = m-p; l = np.linalg.norm(d); w = np.linalg.norm(a-b); Rr = w*w/(8*sag)+sag/2; ang = math.degrees(math.atan2(-d[0], d[1])); q = math.degrees(math.atan2(sag, l))
        shell = put("shell", rot((0, 0, ang)), (*p, 0), [grp("tilt", [cyl("o", [0, 0, Rr], Rr+t/2, 8, c), cyl("i", [0, 0, Rr], Rr-t/2, 9, c, mode="sub"), box("back", [0, 0, -3+Rr*.6], [8, 9, 6], c, mode="intersect")], rotate=[-q, 0, 0])])
        k = [shell, grp("field", poly("f", [tuple(x) for x in pts], -.26, .10, c)["children"], mode="intersect")]
        if scal:
            r = (w*w/4+scal*scal)/(2*scal); u = d-(a-b)/w*((a-b)/w@d); u = u/np.linalg.norm(u); o = m-u*(scal-r); k.append(cyl("scallop", [*R(o), 0], r, 4, c, axis="z", mode="sub"))
        return grp(n, k)
    def ext(a, b, f): return tuple(V(a)+(V(b)-V(a))*f)
    fields = [sheet("hand1", [Wr, J3, T3, T4], Wr, T3, T4, .13, scal=.13), sheet("hand2", [Wr, J4, T4, T5], Wr, T4, T5, .10, scal=.12),
              sheet("arm", [Wr, J5, T5, (.10, .62), (.06, 1.55)], (.45, 1.75), T5, Ft, .11, scal=.12)]
    bone = lambda n, pts, c=BN: spl(n, [(x, y, z, r) for (x, y), z, r in pts], c)
    bones = [bone("finger3", [(Wr, .0, .050), (ext(Wr, J3, .5), .018, .036), (J3, .012, .040), (ext(J3, T3, .55), -.01, .027), (T3, -.04, .016)]), bone("finger4", [(Wr, .0, .046), (ext(Wr, J4, .5), .0, .032), (J4, .0, .038), (ext(J4, T4, .55), -.01, .026), (T4, -.03, .016)]),
             bone("finger5", [(Wr, .0, .046), (ext(Wr, J5, .5), .0, .032), (J5, .0, .038), (ext(J5, T5, .55), -.01, .026), (T5, -.02, .016)]), ball("wrist", [*Wr, 0], [.135, .135, .12], BN, blend=.03), *[ball(f"knuckle{i}", [*j, .004], [.095, .095, .09], BN, blend=.02) for i, j in enumerate((J3, J4, J5))],
             spl("forearm", [(*El, .02, .062), (*ext(El, Wr, .35), .055, .064), (*ext(El, Wr, .72), .085, .056), (*Wr, .02, .052)], BN), spl("thumb", [(*Wr, .02, .040), (.735, 2.12, .055, .034), (.70, 2.175, .10, .026), (.655, 2.185, .125, .012)], NO)]
    wing = lambda sg: grp("Wing"+"LR"[sg < 0], [grp("skin", [*fields, *bones])], at=[0, .05, -.02], rotate=[0, -13, 0], size=.96, **m_)
    # tail skin between the feet
    tail_ = grp("Tail_skin", [sheet("t", [(-.20, .98), (.20, .98), (.22, .74), (0, .52), (-.22, .74)], (0, 1.2), (-.2, .7), (.2, .7), .05), spl("tail", [(0, .95, -.02, .045), (0, .72, -.045, .032), (0, .53, -.045, .018)], BN), spl("spur", [(.19, .75, .0, .026), (.10, .62, -.03, .022), (0, .53, -.045, .016)], BN, .01, **m_)])
    legs = [spl("leg", [(.12, .95, .03, .070), (.20, .84, .05, .050), (.175, .73, .05, .036)], C2, .03, **m_)]
    toes = [spl(f"toe{i}", [(.175+x*.3, .735, .055, .026), (.175+x, .705, .105, .024), (.175+x*1.5, .655, .135, .012)], NO, .008, **m_) for i, x in enumerate((-.045, -.015, .015, .045))]
    body = [spl("trunk", [(0, .96, .00, .165), (0, 1.12, .03, .235), (0, 1.33, .035, .270), (0, 1.50, .03, .225)], C), ball("chest", [0, 1.36, .13], [.50, .46, .36], C, blend=.10), spl("shoulder", [(.12, 1.50, .02, .150), (.25, 1.40, .040, .100), (.325, 1.31, .062, .066)], C, .08, **m_)]
    skull = [ball("cranium", [0, .02, -.02], [.56, .50, .52], C), ball("cheek", [.115, -.075, .09], [.28, .25, .28], C, blend=.07, **m_), spl("snout", [(0, .005, .16, .125), (0, -.035, .29, .100), (0, -.050, .36, .080)], C, .06), ball("jaw", [0, -.125, .20], [.24, .13, .30], C, blend=.05)]
    hF = B.Hide(skull); at, ro = (0, 1.74, .13), (4, 0, 0); H = lambda n, k, **w: grp(n, k, at=list(at), rotate=list(ro), **w)
    ec, ey = eye_pair(hF, (.135, .055, .16), 34, 8, .074, .070, .062, 0, "#4b2a17", C, "#1d120d", (.80, .84), .010, face=.5)
    shell = [(0, -.07, 0, .075), (0, .10, .01, .135), (0, .27, .0, .120), (0, .43, -.02, .060), (0, .50, -.025, .022)]; cup = [(0, .02, .100, .045), (0, .12, .120, .100), (0, .26, .100, .088), (0, .40, .045, .036), (0, .455, .010, .012)]; gr = lambda pts, g: [(*p[:3], max(.010, p[3]+g)) for p in pts]
    ear = lambda k, n, **w: grp(n, k, at=[.175, .165, -.03], rotate=[-4, 20, -27], **m_, **w)
    ears = ear([spl("shell", shell, C2), spl("cup", cup, C2, .010, mode="sub")], "ear", blend=.03); lining = ear([spl("in", gr(cup, .020), "#b98274"), spl("hollow", gr(cup, -.012), "#b98274", mode="sub"), spl("edge", gr(shell, -.012), "#b98274", mode="intersect"), spl("tragus", [(-.045, .02, .06, .030), (-.050, .10, .085, .024), (-.045, .165, .085, .012)], "#a06d60", .01)], "ear_skin")
    nose = [ball("tip", [0, -.018, .425], [.105, .075, .070], NO), *[ball("wing", [.036, -.022, .420], [.060, .065, .065], NO, blend=.012, **m_)], ball("hole", [.030, -.026, .458], [.026, .030, .040], "#1d120d", mode="sub", blend=.006, **m_)]
    smile = [B.groove("smile", hF, front, [(0, -.112), (.045, -.128), (.095, -.115), (.135, -.075)], [.012, .013, .013, .010], "#4a2a1c", .013, **m_), B.groove("lip", hF, front, [(0, -.075), (0, -.112)], [.010, .010], "#4a2a1c", .010)]
    F = B.Hide(body); ruff = [patches("bib", body, [ball("b", [0, 1.42, .30], [.40, .46, .50], CH), ball("b2", [0, 1.20, .28], [.28, .30, .40], CH)], CH, .012, blend=.05), *soft("ruff", F, front, [(-.125, 1.47, -.030, -.21), (.125, 1.47, .030, -.21), (.0, 1.49, .004, -.23), (-.075, 1.30, -.015, -.21), (.078, 1.30, .018, -.21), (.002, 1.22, .006, -.20)], .080, CH, .15, .9)]
    tuft = [{**x, **m_} for x in soft("cheek", hF, side(), [(.05, -.02, -.15, -.09), (.03, -.11, -.13, -.11), (-.06, .06, -.15, -.06)], .055, C, .45, .6)]
    nape = soft("nape", F, back, [(-.11, 1.56, -.02, -.24), (.11, 1.56, .02, -.24), (0, 1.52, 0, -.27)], .095, C, .2, .9)
    stand = [lathe("base", [0, .10, 0], [[.60, -.10], [.62, -.06], [.62, -.01], [.57, .03], [.50, .04], [.47, .07], [.30, .085]], WD), cyl("line", [0, .095, 0], .80, .012, WD2, mode="seam", blend=.018), lathe("collar", [0, .23, -.20], [[.13, -.08], [.135, .0], [.09, .05], [.085, .09]], WD), rod("post", (0, .15, -.20), (0, 1.12, -.20), .058, WD, round=.2), ball("pad", [0, 1.12, -.20], [.20, .20, .16], WD, blend=.02)]
    U = lambda n, k: grp(n, k, size=.1)
    Ls = [("Meat", [U("Meat", inflate(body, -.05, "#a8443c"))], .6), ("Fur_brown", [U("Fur", [*body, *legs, *ruff, *nape, H("Head", [*skull, *ec, ears, *smile, *tuft], blend=.05)])], .85), ("Skin_wings", [U("Skin", [wing(1), tail_, *toes, H("Lining", [lining]), H("Nose", nose)])], .6), ("Obsidian_eyes", [U("Eyes", [H("Eyes", ey)])], .10), ("Wood_stand", [U("Stand", stand)], .6)]
    save(AN+"bat", "c02", "Small brown bat with its wings spread, carried by a turned wooden stand. Drawn in decimetres inside a shrunk group. Mass: plump furry body, round head with short snout and big ears. Wings: thumb hook, wrist, three long jointed fingers and forearm as raised bones; every field of skin between them is a shell of its own that hangs back and is scalloped along the open edge; tail skin between the feet. Cut: ear scoops, lids, nostrils, smile. Added: pale bib and a few large tufts, toes with claws. Mirror x.",
         T("bat", ["fruit bat", "flying fox"], {"Meat": "meat", "Fur_brown": {"material": "fur", "hollow": True}, "Skin_wings": "skin", "Obsidian_eyes": "obsidian", "Wood_stand": "wood"}, setting=["forest"]), [L(n, k, r) for n, k, r in Ls])
    head_spot(AN+"bat", (0, .191, .012), .048)


# ================================================================ spider (a soft toy, drawn in decimetres)
def spider():
    K, K2, TN, TD, TH, PK = "#66503f", "#745c49", "#c98f5c", "#a87344", "#e0b888", "#c9786c"
    head = [ball("shell", [0, .80, .34], [.92, .56, .98], K), ball("brow", [0, .90, .56], [.60, .40, .50], K, blend=.10)]
    abd = [ball("abdomen", [0, .98, -.72], [1.14, 1.02, 1.36], K), ball("rump", [0, 1.02, -.42], [.80, .76, .70], K, blend=.12)]; waist = [ball("waist", [0, .80, -.12], [.36, .34, .40], K2, blend=.03)]
    F, A_ = B.Hide(head), B.Hide(abd); out, tan = [], []
    # carapace: a lighter felt plate sewn on, with radial creases; a ring of tan felt round it
    out += [patches("carapace", head, [ball("p", [0, 1.10, .28], [.74, .62, .80], TN)], TN, .018), *[B.groove(f"ray{i}", F, over, [(.09*math.sin(a), .24+.09*math.cos(a)), (.20*math.sin(a), .24+.20*math.cos(a)), (.30*math.sin(a), .24+.30*math.cos(a))], [.018, .020, .012], TD, .012, blend=.014, **m_) for i, a in enumerate(np.radians((50, 95, 140)))], ball("dimple", [0, 1.13, .22], [.13, .13, .16], TD, mode="sub", blend=.04)]
    # abdomen: four seams of a sewn ball, a row of stitches on the back seam, big soft tufts at the end
    out += [B.groove("seam", A_, wrap([(0, .96, -.20), (0, .96, -1.30)]), [(t, 0) for t in np.linspace(.02, .98, 7)], .020, K2, .020, blend=.012), *[B.groove("side_seam", A_, wrap([(0, .96, -.20), (0, .96, -1.30)]), [(t, a) for t in np.linspace(.02, .98, 7)], .020, K2, .020, blend=.012, **m_) for a in (72, 144)]]
    W_ = wrap([(0, .96, -.10), (0, .96, -1.36)]); out += [B.lay(f"stitch{i}", A_, W_, [(t, -7), (t, 0), (t, 7)], [.014, .017, .014], [.0, .012, .0], TH) for i, t in enumerate(np.linspace(.22, .84, 8))]
    tuft = soft("tuft", A_, W_, [(t, a, .15, (a-180 if a > 180 else a)*.02) for t, As in ((.80, (28, 70, 112, 150, 210, 248, 290, 332)), (.62, (50, 95, 265, 310))) for a in As], .125, K, .15, .9)
    spin = [spl("spinneret", [(.07, .80, -1.33, .055), (.08, .78, -1.44, .042), (.075, .775, -1.49, .026)], TN, .01, **m_)]
    # legs: seven padded pieces each, pinched where they are sewn together; knee high, foot flat on the ground
    legs = []
    for i, (az, reach, kn, z0) in enumerate(((28, 1.32, 1.42, .62), (66, 1.22, 1.50, .44), (112, 1.20, 1.50, .22), (150, 1.44, 1.46, .04))):
        a = math.radians(az); d = V(math.sin(a), 0, math.cos(a)); r0 = V(.30 if i in (0, 3) else .38, .74, z0); f = lambda u, y: r0*[1, 0, 1]+d*u+V(0, y, 0)
        h0, h1, k0, k1, t1, m1, ft = f(0, .72), f(.20, .84), f(.50, kn-.06), f(.70, kn-.04), f(.98, .74), f(1.14, .30), f(reach-.06, .10)
        seg = lambda n, a, b, ra, rm, rb, c, bow=0: spl(n, [(*a, ra), (*(a+(b-a)*.35+V(0, bow, 0)), rm), (*(a+(b-a)*.72+V(0, bow, 0)), rm*.96), (*b, rb)], c)
        k = [seg("hip", h0, h1, .115, .125, .100, K2), seg("thigh", h1, k0, .105, .148, .112, K, .02), seg("knee", k0, k1, .118, .152, .112, TN, .035), seg("shin", k1, t1, .105, .136, .100, K), seg("ankle", t1+(t1-k1)*.0, f(1.03, .58), .110, .122, .105, TN), seg("foot", f(1.03, .58), m1, .100, .112, .092, K), ball("pad", R(ft), [.27, .20, .27], TN, blend=.02)]
        k += [spl("toe", [(*m1, .092), (*(m1*.4+ft*.6), .098), (*ft, .095)], K)]
        for j, (p, q) in enumerate(((k0, k1),)):
            u = unit(q-p); n_ = unit(V(0, 1, 0)-u*u[1]); sd = np.cross(u, n_)
            for g, (w, l0, h_) in enumerate(((-.075, .02, .050), (.0, .05, .075), (.075, .015, .050))): b = p+(q-p)*.5+u*l0+n_*.085+sd*w; k.append(spl(f"hair{g}", [(*(b-u*.14), .055), (*(b+n_*.020), .070), (*(b+u*.09+n_*h_*.3+sd*w*.3), .050), (*(b+u*.165+n_*h_*.55+sd*w*.5), .020)], TN, .02))
        legs.append(grp(f"leg{i}", k, **m_))
    # feelers beside the mouth, two soft fangs, a stitched smile
    palp = [grp("feeler", [spl("a", [(.20, .70, .72, .080), (.25, .78, .92, .092), (.27, .74, 1.05, .078)], K), spl("b", [(.27, .74, 1.05, .080), (.275, .56, 1.16, .092), (.265, .40, 1.19, .074)], TN), spl("c", [(.265, .41, 1.19, .074), (.25, .26, 1.18, .092), (.245, .20, 1.175, .080)], K)], **m_)]
    jaw = [spl("jaw", [(.095, .76, .72, .105), (.100, .66, .88, .115), (.098, .54, .93, .088)], K2, .02, **m_), spl("fang", [(.098, .52, .945, .044), (.092, .44, .945, .034), (.080, .385, .915, .014)], TH, .0, **m_)]
    eyes, rims = [], []; v = look((0, .92, .40), 0, 14)
    for j, (x, y, rr) in enumerate(((.150, .015, .125), (.335, .050, .070), (.085, .185, .055), (.255, .190, .048))):
        P, N = F.hits([v(x, y)]); p, n = P[0], N[0]; rims.append(ball(f"rim{j}", R(p-n*rr*.62), [2.50*rr]*3, TH if j == 0 else K2, blend=.012, **m_)); M = basis((0, 1, 0), n)
        eyes.append(ball(f"eye{j}", R(p+n*rr*.18), [2*rr]*3, "#16110f", **m_))
        for sg in (1, -1): q = p*[sg, 1, 1]+n*[sg, 1, 1]*rr*.18; dd = unit(V(-.30, .55, .85)); eyes.append(ball(f"light{j}{sg}", R(q+dd*rr*.80), [rr*.52]*3, "#f5f1e8"))
    U = lambda n, k: [grp(n, k, size=.1)]
    felt = [grp("Head", [*head, *rims, *out[:5]]), grp("Abdomen", [*abd, *out[5:], *tuft, *spin]), *waist, *legs, *palp, *jaw]
    Ls = [L("Felt_black", U("Dark", by_colour(felt, (K, K2))), .9), L("Felt_brown", U("Tan", by_colour(felt, (TN, TD, TH))), .9), L("Plastic_eyes", U("Eyes", eyes), .1)]
    save(AN+"spider", "c02", "Plush tarantula. Drawn in decimetres inside a shrunk group. Mass: round abdomen and a flatter fore body with a narrow waist. Legs: four pairs, each of padded felt pieces that pinch where they are sewn together: hip, thigh, knee, shin, ankle, foot; knees high, feet flat, so that they carry the body. Added: tan bands and foot pads, sewn-on back plate, feelers, soft fangs, bright eyes with felt rims, a few large tufts at the abdomen and on the knees. Cut: seams, creases of the back plate. Mirror x.",
         T("spider", ["tarantula", "toy spider", "plush spider"], {"Felt_black": {"material": "felt", "hollow": True}, "Felt_brown": {"material": "felt", "hollow": True}, "Plastic_eyes": "plastic"}, setting=["home"]), Ls)
    head_spot(AN+"spider", (0, .114, .036), .056)


# ================================================================ ladybird (true size, drawn in millimetres)
def bug():
    RD, RL, K, K2, W = "#cf3423", "#a32316", "#2e2b2c", "#3d393a", "#efe8d8"
    dome = [ball("dome", [0, 1.30, -.95], [6.0, 6.3, 7.5], RD), ball("shoulder", [1.75, 1.90, 1.05], [2.0, 1.9, 2.3], RD, blend=.8, **m_)]; lip = S("cylinder", "lip", [0, 1.32, -.95], [6.5, .34, 8.0], RD, round=.9, blend=.35)
    F = B.Hide(dome); v = wrap([(0, 1.6, 2.3), (0, 1.6, -4.4)])
    clip = [box("under", [0, 1.15-5, 0], [20, 10, 20], RL, mode="sub", blend=.06), ball("neck_cut", [0, 1.55, 3.05], [5.1, 4.2, 3.1], RL, mode="sub", blend=.08)]
    seam = [B.lay("seam", F, over, [(0, z) for z in (2.0, 1.2, .2, -.9, -2.0, -3.0, -3.8)], .15, .05, RL, .10, mode="sub"), B.lay("seam_end", F, back, [(0, y) for y in (3.4, 2.7, 1.9, 1.0)], .15, .05, RL, .10, mode="sub")]
    wings = [grp("Wing_cases", [*dome, lip, *clip, *seam])]
    def spot(n, p, vv, d):
        P, N = F.hits([vv(*p)]); M = basis((0, 1, 0) if abs(N[0][1]) < .9 else (0, 0, 1), N[0]) if False else rot(B.frame(N[0], (0, 0, 1)))
        return ball(n, R(P[0]), [d[0], d[1], 1.6], K, rotate=euler(M))
    s1 = lambda x, z: over(x, z); sp = [spot("mid", (1.50, -.15), over, (1.50, 1.65)), spot("side", (2.35, -1.75), over, (1.25, 1.50)), spot("rear", (1.10, -2.55), over, (1.45, 1.40))]
    sp += [flip(x) for x in sp]; first = ball("shared", [0, 4.0, 1.42], [1.9, 2.6, 1.5], K)
    skin = [*dome]; inlay = [grp("spots", [grp("on", [*sp, first]), grp("skin", inflate(skin, .055, K), mode="intersect"), ball("neck_cut", [0, 1.55, 3.05], [5.1, 4.2, 3.1], K, mode="sub"), box("gap", [0, 5, 0], [.10, 20, 20], K, mode="sub", blend=.05)])]
    # black body: belly with rings, the shield behind the head, the head itself
    belly = [ball("belly", [0, 1.28, -.95], [5.5, 1.7, 7.0], K), *[box(f"ring{i}", [0, .4, z], [9, 3, .10], "#191718", mode="seam", blend=.09) for i, z in enumerate((-3.2, -2.3, -1.4))], ball("breast", [0, 1.35, 1.6], [3.9, 1.7, 3.0], K, blend=.3)]
    shield = [ball("shield", [0, 1.75, 2.62], [4.75, 2.9, 2.75], K), ball("front", [0, 1.55, 3.15], [3.3, 2.1, 1.9], K, blend=.4)]; shield_c = [*shield, ball("head_cut", [0, 1.35, 4.62], [2.7, 2.4, 1.6], K, mode="sub", blend=.12), box("under", [0, .75-5, 2.6], [9, 10, 9], K, mode="sub", blend=.2)]
    SF = B.Hide(shield); white = [patches("cheek", shield, [ball("w", [2.05, 1.55, 3.35], [1.45, 2.0, 1.5], W, rotate=[0, 20, 0], **m_)], W, .06), patches("rim", shield, [ball("w", [.62, 2.75, 3.72], [.62, .60, .70], W, **m_)], W, .06)]
    hd = [ball("head", [0, 1.42, 3.95], [2.35, 1.85, 1.75], K), ball("snout", [0, 1.10, 4.55], [1.30, .95, .95], K2, blend=.25), spl("feeler_mouth", [(.42, .95, 4.70, .13), (.62, .72, 4.98, .15), (.60, .60, 5.16, .12)], K2, .05, **m_)]; HF = B.Hide(hd)
    hd += [B.groove("lip", HF, front, [(-.42, 1.00), (0, .93), (.42, 1.00)], [.05, .07, .05], "#151314", .06)]
    white += [patches("brow", hd[:2], [ball("w", [.52, 2.02, 4.55], [.60, .62, .70], W, **m_)], W, .055)]
    fe = [spl("feeler", [(.60, 1.15, 4.66, .13), (1.00, 1.08, 5.10, .13), (1.48, 1.18, 5.45, .13), (1.84, 1.28, 5.62, .15)], K2, .05, **m_), ball("club", [2.02, 1.30, 5.70], [.46, .40, .62], K2, blend=.08, rotate=[8, 50, 0], **m_), *[ball(f"joint{i}", p, [.34]*3, K2, blend=.03, **m_) for i, p in enumerate(([1.0, 1.08, 5.10], [1.48, 1.18, 5.45]))]]
    legs = []
    for i, (h, k, a, t) in enumerate((((1.30, 1.32, 2.35), (2.95, 1.12, 3.20), (3.65, .40, 3.95), (4.25, .14, 4.65)), ((1.80, 1.36, .35), (3.75, 1.28, .25), (4.60, .40, .05), (5.40, .14, .05)), ((1.60, 1.36, -1.55), (3.60, 1.24, -2.95), (4.30, .40, -3.85), (4.90, .14, -4.60)))):
        h, k, a, t = map(V, (h, k, a, t)); m = lambda p, q, f: p+(q-p)*f; up_ = V(0, 1, 0)
        q = [spl("thigh", [(*h, .30), (*(m(h, k, .5)+up_*.10), .36), (*k, .24)], K), ball("knee", R(k), [.56]*3, K, blend=.04), spl("shin", [(*k, .22), (*(m(k, a, .5)+unit((a-k)*[1, 0, 1])*.08), .27), (*a, .19)], K), ball("ankle", R(a), [.42]*3, K, blend=.03)]
        q += [spl(f"toe{j}", [(*m(a, t, f0), .15), (*m(a, t, f1), .20)], K2, .02) for j, (f0, f1) in enumerate(((.05, .30), (.42, .62), (.74, .95)))]
        u = unit((t-a)*[1, 0, 1]); w = np.cross(up_, u); q += [spl(f"claw{g}", [(*(t-u*.02), .11), (*(t+u*.24+w*g*.16+up_*.02), .09), (*(t+u*.42+w*g*.22-up_*.03), .05)], K2) for g in (1, -1)]
        legs.append(grp(f"leg{i}", q, **m_))
    eyes = [ball("eye", [.98, 1.66, 4.42], [.72, .76, .72], "#120f10", **m_), *[ball(f"light{sg}", [sg*1.02+.10, 1.88, 4.74], [.20]*3, "#f5f1e8") for sg in (1, -1)]]; rim = [ball("eye_ring", [.93, 1.62, 4.36], [.86, .90, .74], K2, blend=.05, **m_)]
    up_b = lambda k: [grp("Body", k, at=[0, .50, 0])]      # the body rides on its legs, clear of the ground
    U = lambda n, k: [grp(n, [*k, ground()] if n == "Black" else k, at=[0, 0, 0], size=.001)]
    save(AN+"bug", "c02", "Ladybird at its true size, about one centimetre long, drawn in millimetres inside a shrunk group. Mass: high domed wing cases with shoulders and a turned-out rim, flat black belly, neck shield, small head. Cut: the seam between the wing cases, cut out for the shield, rings of the belly, mouth. Inlaid: seven black spots and the white patches are the shell's own surface a hair proud. Added: feelers with clubs, eyes, six legs with thigh, shin, jointed foot and two claws. Mirror x.",
         T("ladybird", ["insect", "beetle", "ladybug", "bug"], {"Enamel_red": {"material": "enamel", "hollow": True}, "Enamel_black": {"material": "enamel", "hollow": True}, "Enamel_white": "enamel", "Obsidian_eyes": "obsidian"}, setting=["garden"]),
         [L("Enamel_red", U("Red", up_b(wings)), .25), L("Enamel_black", U("Black", [*up_b([*belly, grp("Shield", shield_c), grp("Head", [*hd, *rim]), *fe, *inlay]), *legs]), .3), L("Enamel_white", U("White", up_b(white)), .3), L("Obsidian_eyes", U("Eyes", up_b(eyes)), .1)])
    head_spot(AN+"bug", (0, .0026, .0040), .0019)


# ================================================================ clothes: drawn in decimetres, each a skin of cloth round an empty form
class Cloth:
    """The surface of some masses; a view turns (a, b) into a ray, lines are laid along it."""
    def __init__(s, shapes): s.F = SDF(shapes)
    @staticmethod
    def fr(x, y): return (x, y, 9), (0, 0, -1)
    @staticmethod
    def bk(x, y): return (x, y, -9), (0, 0, 1)
    @staticmethod
    def rt(z, y): return (9, y, z), (-1, 0, 0)
    @staticmethod
    def lt(z, y): return (-9, y, z), (1, 0, 0)
    @staticmethod
    def dn(x, z): return (x, 12, z), (0, -1, 0)
    @staticmethod
    def az(c):
        """Rays towards the upright axis through (x, z) = c: (azimuth, y)."""
        return lambda a, y: ((c[0]+9*math.sin(math.radians(a)), y, c[1]+9*math.cos(math.radians(a))), (-math.sin(math.radians(a)), 0, -math.cos(math.radians(a))))
    @staticmethod
    def el(c, e, a=0):
        f = look(c, a, e); return lambda x, y: (lambda o, d: (o-d*6, d))(*f(x, y))
    def at(s, v, pts, lift=0):
        q = [v(*p) for p in pts]; P, N = s.F.hits([o for o, _ in q], [d for _, d in q], 40); return P+N*np.reshape(lift, (-1, 1)), N
    def frame(s, v, p, lift=0, up_=(0, 1, 0)):
        P, N = s.at(v, [p], lift); M = basis((0, 0, 1), N[0]) if abs(N[0]@unit(up_)) > .98 else None
        z = N[0]; u = unit(V(up_)-z*(z@V(up_))); return R(P[0]), euler(np.column_stack([np.cross(u, z), u, z]))
    def line(s, n, v, pts, w, c, lift=0, blend=None, m=4, fade=False, **k):
        """A cord along the surface, its middle `lift` above it (mode sub: a groove). fade: thin and sunk away at both ends."""
        q = curve([(*p, 0) for p in pts], m)[:, :2] if m > 1 else np.array(pts, float); q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-6]]; t = np.linspace(0, 1, len(q)); f = np.sin(math.pi*(t*.92+.04)) if fade else np.ones(len(q))
        P, _ = s.at(v, q, [lift-(1-x)*w*.9*(-1 if k.get("mode") == "sub" else 1) for x in f]); return spl(n, np.column_stack([P, np.maximum(.010, w*(.4+.6*f))]), c, w*.3 if blend is None else blend, **k)
    def sew(s, n, v, pts, c, w=.016, l=.085, gap=.045, lift=.004, **k):
        """A row of separate stitches."""
        q = curve([(*p, 0) for p in pts], 10)[:, :2]; q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-6]]; P, _ = s.at(v, q, lift); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = lambda x: [float(np.interp(x, d, P[:, i])) for i in range(3)]; m = max(1, int(d[-1]/(l+gap)))
        return grp(n, [rod(f"s{i}", g((i+.5)*d[-1]/m-l/2), g((i+.5)*d[-1]/m+l/2), w, c, round=1) for i in range(m)], **k)
def over_(n, base, region, rise, c, edge=.03, cuts=(), **k):
    """Cloth on cloth: the surface of `base`, `rise` proud, where `region` passes through it; its edges a little round."""
    return grp(n, [grp("where", region), {**grp("skin", bigger(base, rise, c)), "mode": "intersect", "blend": edge}, *cuts], **k)
def button4(n, at, ro, rr, c, th=None, **k):
    """Sewn button: dished, four holes, a cross of thread. -> (button, thread)."""
    b = grp(n, [lathe("disc", [0, 0, 0], [[rr*.86, -rr*.30], [rr, -rr*.12], [rr, rr*.14], [rr*.90, rr*.28]], c, rotate=[90, 0, 0]), S("cylinder", "dish", [0, 0, rr*.34], [rr*1.42, rr*.34, rr*1.42], c, axis="z", mode="sub", round=.25), *[cyl(f"hole{i}", [x*rr*.26, y*rr*.26, 0], rr*.13, rr*3, "#15161a", axis="z", mode="sub") for i, (x, y) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]], at=at, rotate=ro, **k)
    return b, grp(n+"_thread", [box("a", [0, 0, rr*.20], [rr*.86, rr*.16, rr*.14], th or c, rotate=[0, 0, 45], round=.4), box("b", [0, 0, rr*.21], [rr*.86, rr*.16, rr*.14], th or c, rotate=[0, 0, -45], round=.4), rod("shank", (0, 0, -rr*.5), (0, 0, rr*.1), rr*.3, th or c)], at=at, rotate=ro, **k)
def ovals(n, rows, c, blend=.5):
    """A body of rounded-oval section: rows (y, half width, half depth, z middle), top or bottom first. Three upright columns that melt together."""
    out = []
    for i, f in enumerate((0, 1, -1)): out.append(spl(f"{n}{i}", [(f*max(0, a-b*.98), y, z, b*(1 if f == 0 else .98)) for y, a, b, z in rows], c, blend if i else 0))
    return out

def suit_jacket():
    N, ND, NL, LI, LD, BT = "#3b4a72", "#273251", "#46568a", "#8d7b66", "#6f604f", "#2d2320"; t = .105
    rows = [(-.6, 2.22, 1.24, -.02), (.6, 2.20, 1.24, -.02), (1.9, 2.14, 1.22, .0), (3.55, 1.90, 1.10, .04), (4.9, 2.10, 1.22, .06), (5.75, 2.02, 1.10, .0), (6.25, 1.62, .86, -.05)]
    torso = [*ovals("body", rows, N), spl("shoulder", [(.35, 6.86, -.12, .50), (1.05, 6.66, -.12, .50), (1.76, 6.34, -.12, .49)], N, .30, **m_), spl("nape", [(-.42, 6.78, -.50, .46), (0, 6.80, -.62, .48), (.42, 6.78, -.50, .46)], N, .25), ball("blade", [.95, 5.2, -.62], [1.7, 1.9, 1.2], N, blend=.35, **m_), ball("chest", [.95, 4.95, .70], [1.5, 1.7, 1.0], N, blend=.35, **m_)]
    TU = {q: Tube([(sg*1.98, 6.08, -.11, .615), (sg*2.38, 5.05, -.10, .665), (sg*2.62, 3.72, .02+dz*.4, .615), (sg*2.70, 2.45, .36+dz, .555), (sg*2.70, 1.05, .70+dz, .505)]) for q, sg, dz in (("L", 1, .06), ("R", -1, -.06))}
    end = lambda T_, c, g=.0: rod("end", T_.at(1)[:3]-T_.dir(1)*.10*g, T_.at(1)[:3]+T_.dir(1)*1.5, 1.0, c, mode="sub", blend=.02)
    F = Cloth(torso); fr, bk = F.fr, F.bk
    # the front: V down to the button, neck hole, fronts that curve away below it
    vee = grp("vee", [*poly("v", [(-.05, 3.72), (.05, 3.72), (.92, 7.6), (-.92, 7.6)], .0, 4, LD)["children"]], mode="sub", blend=.03)
    neck = lambda c, g=0: S("cylinder", "neck_hole", [0, 7.72, -.17], [1.50-2*g, 2.5, 1.32-2*g], c, mode="sub", blend=.03)
    away = grp("cutaway", [box("gap", [0, .55, 1.8], [1.96, 2.7, 3.2], N), *[S("cylinder", f"round{sg}", [sg*(1.00+off), 1.90, 1.8], [2.0, 9, 3.84], N, axis="z", mode="sub") for sg, off in ((1, -.10), (-1, -.02))]], mode="sub", blend=.03)
    hollow = {**grp("hollow", [*bigger(torso, -t, LI), *[bigger([TU[q].shape("arm", LI)], -t, LI)[0] for q in "LR"]]), "mode": "sub"}
    hem = box("hem_cut", [0, -5, 0], [20, 10, 20], N, mode="sub", blend=.02)
    sleeves, seams, bts, thr = [], [], [], []
    for q, sg in (("L", 1), ("R", -1)):
        T_ = TU[q]; sleeves += [grp("Sleeve"+q, [T_.shape("sleeve", N), *[T_.ring(f"crease{i}", u, rr, N, a0, a1, lift=-rr*.55, slant=sl, m=6, fade=True, blend=rr*1.1) for i, (u, rr, a0, a1, sl) in enumerate(((.42, .10, 95, 265, .020), (.50, .12, 100, 260, -.030), (.585, .10, 90, 250, .035), (.20, .11, 200*(1 if sg > 0 else 1), 330, .05), (.80, .085, 110, 290, -.03)))], end(T_, N)], blend=.09)]
        # button placket at the back of the cuff: a slit and three buttons
        a_ = 150*sg+(0 if sg > 0 else 0); seams.append(spl("cuff_slit"+q, [(*T_.on(u, a_+7*sg, -.004)[0], .022) for u in (.875, .92, .96, 1.0)], ND, .015, mode="sub"))
        for i, u in enumerate((.965, .925, .885)):
            p, nn = T_.on(u, a_-8*sg, .016); M = np.column_stack([np.cross(unit(-T_.dir(u)), nn), unit(-T_.dir(u)), nn]); b, h = button4(f"cuff_button{q}{i}", R(p), euler(M), .085, BT, ND); bts.append(b); thr.append(h)
    # lapels and collar: a second cloth, folded back
    under = lambda k, g=.105: over_("roll", torso, k, g, NL, .05)
    lapel = grp("Lapels", [grp("lapel", [poly("sheet", [(-.12, 3.70), (.44, 4.18), (.92, 4.74), (1.48, 5.80), (.88, 6.08), (.30, 6.10)], .0, 3, NL), {**grp("skin", bigger(torso, .125, NL)), "mode": "intersect", "blend": .05}], **m_)])
    cring = [S("cylinder", "fall", [0, 7.42, -.34], [2.42, 2.0, 2.10], NL, rotate=[4, 0, 0])]
    collar = grp("Collar", [grp("where", [grp("front", [poly("sheet", [(.30, 6.18), (.84, 6.17), (1.19, 6.56), (1.18, 7.6), (.3, 7.6)], -.5, 3, NL)], **m_), grp("rear", [*cring, box("behind", [0, 7, -1.45], [4, 3, 2.3], NL, mode="intersect")], blend=.05)]), {**grp("skin", bigger(torso, .150, NL)), "mode": "intersect", "blend": .05}])
    Fl = Cloth(bigger(torso, .11)); roll = []
    for sg in (1, -1):
        e = lambda y: (y-3.72)*.87/3.88+.05
        roll.append(Fl.line(f"roll{sg}", fr, [(sg*(e(y)+.035), y) for y in (3.80, 4.3, 5.0, 5.7, 6.25)], .066, NL, -.030, .05, 3))
    ho = S("cylinder", "h", [0, 0, 0], [1, 1, 1], N); ang = np.radians(np.linspace(78, 282, 11)); Nk = Cloth(torso); stand = []
    pts = []
    for a in ang:
        x, z = .80*math.sin(a), -.18+.72*math.cos(a); P, _ = Nk.at(Nk.dn, [(x, z)], .125); pts.append((*P[0], .085))
    stand = [spl("collar_roll", pts, NL, .04)]
    # soft folds: from the button, across the back, over the pockets
    fold = [F.line(n, v, p, w, N, -w*.62, w*.9, 3, fade=True) for n, v, p, w in (("pull1", fr, [(.30, 3.58), (.85, 3.76), (1.55, 4.15)], .13), ("pull2", fr, [(-.35, 3.56), (-.95, 3.72), (-1.55, 4.08)], .13), ("pull3", fr, [(.35, 3.30), (.95, 3.12), (1.6, 3.10)], .12), ("pull4", fr, [(-.35, 3.28), (-.90, 3.08), (-1.6, 3.02)], .12),
        ("back1", bk, [(-1.2, 3.95), (-.5, 3.78), (.3, 3.86)], .15), ("back2", bk, [(1.25, 3.60), (.6, 3.42), (-.1, 3.50)], .14), ("back3", bk, [(-1.35, 6.0), (-1.05, 5.3), (-1.02, 4.7)], .15), ("back4", bk, [(1.35, 6.0), (1.05, 5.3), (1.02, 4.7)], .15))]
    F0 = F; F = Cloth([*torso, *fold])      # seams, darts, overlap of the fronts, vent
    seams += [F.line("front_edge", fr, [(-.17, 3.66), (-.17, 3.0), (-.17, 2.3), (-.15, 1.75)], .040, ND, .006, .02, 4, mode="sub"), *[F.line(f"dart{sg}", fr, [(sg*.98, 4.45), (sg*1.00, 4.0), (sg*1.02, 3.6), (sg*1.04, 3.2), (sg*1.06, 2.75)], .024, ND, .004, .02, 4, mode="sub") for sg in (1, -1)],
              F.line("back_seam", bk, [(0, 6.55), (0, 5.6), (0, 4.4), (0, 3.4), (0, 2.1)], .026, ND, .004, .02, 4, mode="sub"), *[F.line(f"side_seam{sg}", F.rt if sg > 0 else F.lt, [(-.25, 4.6), (-.25, 3.5), (-.30, 2.0), (-.30, .1)], .026, ND, .004, .02, 4, mode="sub") for sg in (1, -1)],
              *[F.line(f"back_panel{sg}", bk, [(sg*1.75, 5.1), (sg*1.38, 4.4), (sg*1.28, 3.4), (sg*1.42, 2.0), (sg*1.46, .1)], .024, ND, .004, .02, 4, mode="sub") for sg in (1, -1)]]
    vent = [box("vent", [.04, .95, -1.4], [.060, 2.1, 1.0], ND, mode="sub", rotate=[0, 0, 1.2])]
    # pockets
    def flap(sg): return over_(f"Pocket_flap{sg}", torso, [grp("shape", [box("f", [0, 0, 0], [1.36, .52, 3], N, round=.30)], at=[sg*1.24, 2.20, 1.2], rotate=[0, 0, sg*3])], .095, N, .04)
    pk = [flap(1), flap(-1), over_("Breast_welt", torso, [box("w", [1.34, 5.02, 1.4], [.92, .22, 2], N, rotate=[0, 0, 7])], .075, NL, .03)]
    for sg in (1, -1): seams.append(F.line(f"jet{sg}", fr, [(sg*(.52+.0), 2.475-.0), (sg*1.24, 2.51), (sg*1.93, 2.55)], .034, ND, .0, .015, 3, mode="sub"))
    Fk = Cloth(bigger(torso, .095)); 
    # buttons with their holes
    for i, y in enumerate((3.50, 2.62)):
        o, e = F.frame(fr, (.06, y), .028); b, h = button4(f"button{i}", o, e, .130, BT, ND); bts.append(b); thr.append(h); seams.append(F.line(f"buttonhole{i}", fr, [(.06, y), (-.02, y), (-.10, y)], .018, ND, .006, .01, 2, mode="sub"))
    o, e = Cloth(bigger(torso, .125)).frame(fr, (.98, 5.72), 0); seams_l = [F.line("lapel_hole", fr, [(.90, 5.66), (1.10, 5.70)], .018, ND, .135, .01, 2, mode="sub")]
    body = grp("Jacket", [grp("torso", [*torso, *fold]), *sleeves, *seams, *pk, *vent[:1], hollow, vee, neck(LI), away, hem], blend=.04)
    fin = grp("Collar_and_lapels", [lapel, collar, *roll, *stand, *seams_l, grp("vee", poly("v", [(-.05, 3.80), (.05, 3.80), (.84, 7.6), (-.84, 7.6)], .0, 4, NL)["children"], mode="sub", blend=.05), neck(NL, .04), {**hollow, "name": "hollow2"}])
    U = lambda n, k: [grp(n, k, size=.1)]
    save(CL+"suit_jacket", "c02", "Navy suit jacket, empty but filled out as if worn, drawn in decimetres. Mass: a torso of rounded-oval section with padded shoulders, chest and shoulder blades, sleeves with a natural bend. Cut: hollow with the lining inside, V and neck hole, fronts that curve away, back vent, cuff slits, seams and darts. Laid on: lapels with a notch and a collar as a second cloth folded back, flap pockets and breast welt, all the jacket's own surface a little proud. Added: a few soft folds, buttons with holes and thread. Not quite symmetric: one front laps over the other.",
         T("suit_jacket", ["suit", "blazer"], {"Wool": {"material": "wool", "hollow": True}, "Plastic_buttons": "plastic"}, setting=["home", "shop"]), [L("Wool", U("Jacket", [body, fin, *thr]), .8), L("Plastic_buttons", U("Buttons", bts), .35)])


def shorts():
    K, KD, KL, IN, CD, BT = "#b89a6b", "#8a7048", "#c3a678", "#9c8158", "#ece3d0", "#5a4431"; t = .105
    hip = ovals("hip", [(5.2, 1.74, 1.02, -.02), (4.3, 1.76, 1.04, -.02), (3.6, 1.92, 1.12, -.05), (2.75, 2.02, 1.18, -.05)], K, .45)
    legs = [spl("leg"+q, [(sg*1.00, 2.75, -.02, 1.04), (sg*1.14, 1.60, .02+dz*.4, 1.05), (sg*1.24, .50, .05+dz, 1.07), (sg*1.28, -.5, .06+dz, 1.08)], K, .22) for q, sg, dz in (("L", 1, .05), ("R", -1, -.05))]
    seat = [ball("seat", [.82, 2.95, -.62], [1.55, 1.7, 1.25], K, blend=.3, **m_)]; base = [*hip, *legs, *seat]; F = Cloth(base); fr, bk, rt, lt = F.fr, F.bk, F.rt, F.lt; top = 4.42
    band = over_("Waistband", hip, [box("b", [0, top-.20, 0], [9, .40, 9], K)], .060, KL, .05)
    hollow = {**grp("hollow", bigger(base, -t, IN)), "mode": "sub"}; cut = [box("top_cut", [0, top+5, 0], [20, 10, 20], K, mode="sub", blend=.04), box("hem_cut", [0, -5, 0], [20, 10, 20], K, mode="sub", blend=.03)]
    hem = over_("Hems", legs, [box("h", [0, .16, 0], [9, .36, 9], K)], .030, K, .03, [box("line", [0, .265, 0], [9, .012, 9], KD, mode="seam", blend=.018)]); sd = lambda sg: rt if sg > 0 else lt
    sm = [F.line("fly_seam", fr, [(0, 4.05), (0, 3.4), (0, 2.75), (0, 2.25)], .030, KD, .004, .02, mode="sub"), F.line("fly_stitch", fr, [(.40, 4.02), (.41, 3.5), (.36, 3.10), (.20, 2.82), (.02, 2.70)], .018, KD, .004, .01, 5, mode="sub"), F.line("seat_seam", bk, [(0, 4.05), (0, 3.4), (0, 2.8), (0, 2.25)], .030, KD, .004, .02, mode="sub")]
    fo, po = [], []
    for sg in (1, -1):
        sm += [F.line(f"side_seam{sg}", sd(sg), [(-.10, 4.05), (-.12, 3.2), (-.05, 1.6), (0, .02)], .028, KD, .004, .02, mode="sub"), F.line(f"yoke{sg}", bk, [(sg*.03, 3.42), (sg*.8, 3.60), (sg*1.6, 3.80)], .026, KD, .004, .02, mode="sub")]
        # slanted front pocket: the mouth stands a little open
        sm += [F.line(f"pocket_mouth{sg}", fr, [(sg*1.08, 4.03), (sg*1.30, 3.55), (sg*1.62, 3.02), (sg*1.78, 2.86)], .070, KD, .020, .02, 5, mode="sub")]; fo += [F.line(f"pocket_lip{sg}", fr, [(sg*1.00, 4.03), (sg*1.20, 3.52), (sg*1.52, 2.99), (sg*1.70, 2.80)], .070, KL, -.020, .04, 5)]
        sm += [F.line(f"lip_stitch{sg}", fr, [(sg*.86, 4.02), (sg*1.06, 3.48), (sg*1.36, 2.92), (sg*1.50, 2.72)], .016, KD, .004, .01, 5, mode="sub")]
        # bellows pocket on the side seam, its flap and button
        z0 = .02; reg = lambda y0, y1, d, g=0: [box("r", [sg*2.3, (y0+y1)/2, z0], [2.2, y1-y0, d], K, round=.06, rotate=[0, 0, 0])]
        po += [over_(f"Bellows{sg}", legs[:1] if sg > 0 else legs[1:], reg(.62, 1.78, 1.24), .115, K, .06, [box("pleat", [sg*2.4, 1.1, z0], [2, 1.5, .20], KD, mode="sub", blend=.05)] if False else []), over_(f"Flap{sg}", legs[:1] if sg > 0 else legs[1:], [*reg(1.62, 2.08, 1.34)], .175, KL, .05)]
        G = Cloth(bigger(legs[:1] if sg > 0 else legs[1:], .115)); po += [G.line(f"box_pleat{sg}{i}", sd(sg), [(z0+x, .66), (z0+x, 1.1), (z0+x, 1.60)], .030, KD, .008, .02, 3, mode="sub") for i, x in enumerate((-.16, .16))]
        G2 = Cloth(bigger(legs[:1] if sg > 0 else legs[1:], .175)); po += [G2.line(f"flap_stitch{sg}", sd(sg), [(z0-.57, 2.02), (z0-.575, 1.72), (z0-.50, 1.69), (z0, 1.69), (z0+.50, 1.69), (z0+.575, 1.72), (z0+.57, 2.02)], .015, KD, .004, .01, 3, mode="sub")]
        # back pocket with a flap
        po += [over_(f"Back_flap{sg}", [*hip, *seat], [grp("p", [box("f", [0, .10, 0], [.96, .42, 2], K), S("cylinder", "c", [0, .62, 0], [1.5, 3, 1.5], K, axis="z", mode="intersect", blend=.03)], at=[sg*1.02, 3.28, -1.2], rotate=[0, 0, sg*3])], .070, KL, .03)]
    fold = [F.line(n, v, p, w, K, -w*.74, w*1.0, 3, fade=True) for n, v, p, w in (("f1", fr, [(.10, 2.42), (.62, 2.74), (1.30, 2.90)], .13), ("f2", fr, [(-.12, 2.36), (-.70, 2.62), (-1.40, 2.70)], .13), ("f3", fr, [(.20, 2.00), (.75, 2.14), (1.45, 2.06)], .11), ("f4", fr, [(-.22, 1.96), (-.75, 2.06), (-1.3, 1.92)], .11),
        ("f5", fr, [(.72, 1.6), (.80, 1.05), (.72, .55)], .12), ("f6", fr, [(-1.50, 1.6), (-1.42, 1.05), (-1.52, .55)], .12), ("b1", bk, [(.12, 2.25), (.8, 2.10), (1.5, 2.28)], .13), ("b2", bk, [(-.12, 2.22), (-.8, 2.02), (-1.5, 2.16)], .13), ("b3", bk, [(.55, 1.6), (.62, 1.0), (.50, .5)], .12), ("b4", bk, [(-1.2, 1.6), (-1.1, 1.0), (-1.2, .5)], .12))]
    # belt loops, drawstring out of two eyelets, tied in a bow
    Bn = Cloth(bigger(hip, .060)); loops = []
    for a in (38, -38, 90, -90, 145, -145, 180): o, e = Bn.frame(Bn.az((0, -.02)), (a, top-.215), .0); e = [0, e[1] if abs(e[0]) < 90 else 180-e[1], 0]; loops.append(grp(f"loop{a}", [box("strap", [0, 0, 0], [.17, .45, .135], K, round=.35), box("lines", [0, 0, .05], [.016, .44, .05], KD, mode="sub", mirror="x") if False else box("line", [0, 0, .070], [.03, .60, .03], KD, mode="sub", blend=.01)], at=o, rotate=e))
    ey, holes = [], []
    for sg in (1, -1):
        o, e = Bn.frame(fr, (sg*.40, top-.20), .0); ey.append(grp(f"eyelet{sg}", [lathe("ring", [0, 0, 0], [[.105, -.03], [.115, .0], [.105, .028], [.085, .035]], "#8f7a55", rotate=[90, 0, 0]), cyl("hole", [0, 0, 0], .058, 1, KD, axis="z", mode="sub")], at=o, rotate=e))
    kz = float(Bn.at(fr, [(0, top-.26)])[0][0, 2]); cr = .046; k0 = V(0, top-.30, kz+.075)
    def surf(x, y, l): return Bn.at(fr, [(x, y)], l)[0][0]
    cz = lambda x, y, l=.055: float(F.at(fr, [(x, y)], l)[0][0, 2]); cord = []
    for sg in (1, -1):
        cord += [spl(f"cord{sg}", [(sg*.40, top-.20, kz-.07, cr), (sg*.36, top-.205, kz+.055, cr), (sg*.14, top-.25, kz+.085, cr), (0, top-.30, kz+.080, cr)], CD), spl(f"bow{sg}", [(0, top-.30, kz+.09, cr), (sg*.20, top-.20, kz+.14, cr), (sg*.42, top-.32, kz+.12, cr), (sg*.47, top-.52, kz+.095, cr), (sg*.33, top-.61, kz+.095, cr), (sg*.16, top-.42, kz+.11, cr), (0, top-.31, kz+.10, cr)], CD),
                 spl(f"end{sg}", [(0, top-.32, kz+.075, cr)]+[(sg*x, y, max(cz(sg*x, y, .06), 0), cr) for x, y in ((.07, 3.88), (.15, 3.50+(.10 if sg > 0 else 0)), (.13, 3.10+(.16 if sg > 0 else 0)))], CD), ball(f"tip{sg}", [sg*.13, 3.06+(.16 if sg > 0 else 0), cz(sg*.13, 3.06+(.16 if sg > 0 else 0), .06)], [.15, .17, .15], CD, blend=.01)]
    cord.append(ball("knot", [0, top-.31, kz+.115], [.20, .17, .16], CD, blend=.02)); bts, thr = [], []
    for sg in (1, -1):
        G2 = Cloth(bigger(legs[:1] if sg > 0 else legs[1:], .175)); o, e = G2.frame(sd(sg), (z0, 1.80), .014); b, h = button4(f"flap_button{sg}", o, e, .090, BT, KD); bts.append(b); thr.append(h); o, e = Cloth(bigger([*hip, *seat], .070)).frame(bk, (sg*1.02, 3.26), .012); b, h = button4(f"back_button{sg}", o, e, .080, BT, KD); bts.append(b); thr.append(h)
    body = grp("Shorts", [grp("cloth", [*base, *fold]), band, hem, *fo, *sm, *po, hollow, *cut], blend=.03)
    U = lambda n, k: [grp(n, k, size=.1)]
    save(CL+"shorts", "c02", "Khaki shorts, empty but filled out as if worn, standing on their hems; drawn in decimetres. Mass: hips and seat of rounded-oval section, two wide legs. Cut: hollow at waist and legs, fly, side and seat seams, slanted pocket mouths. Laid on: waistband, hems, bellows pockets with flaps, back flaps, all the cloth's own surface a little proud. Added: belt loops, eyelets with a drawstring tied in a bow, buttons, a few big soft folds. Legs a little apart in step, folds differ.",
         T("shorts", ["short pants", "swim shorts"], {"Cotton": {"material": "cotton", "hollow": True}, "Plastic_buttons": "plastic"}, setting=["home", "shop"]), [L("Cotton", U("Shorts", [body, *loops, *ey, *cord, *thr]), .85), L("Plastic_buttons", U("Buttons", bts), .4)])


def boot():
    LT, LD, LL, IN, WL, RB, RD, LC, ST, MT = "#a5653a", "#6b3d22", "#b87647", "#c9a27c", "#c79a62", "#4a3a30", "#382c25", "#5a3c26", "#dcb98a", "#b9b4a8"; t = .095
    # upper: an upright shaft of oval section that turns into the foot, a round full toe
    shaft = [spl("shaft_back", [(0, 2.62, -.86, .50), (0, 1.95, -.82, .47), (0, 1.25, -.86, .455), (0, .62, -.92, .46)], LT), spl("shaft_front", [(0, 2.62, -.30, .49), (0, 1.95, -.26, .465), (0, 1.35, -.14, .48), (0, .95, .15, .50)], LT, .35)]
    foot = [spl("vamp", [(0, 1.10, -.15, .50), (0, .86, .30, .485), (0, .68, .74, .470), (.01, .62, 1.10, .465)], LT, .30), ball("toe", [.02, .64, 1.08], [1.08, .86, 1.12], LT, blend=.20), ball("tread", [.02, .48, .80], [1.17, .72, 1.70], LT, blend=.20), box("waist", [0, .66, -.30], [.94, .92, 1.50], LT, round=.75, blend=.20), ball("heel", [0, .62, -.95], [.96, 1.10, .96], LT, blend=.20)]
    base = [*shaft, *foot]; F = Cloth(base); rt, lt, fr, bk = F.rt, F.lt, F.fr, F.bk; sd = lambda sg: rt if sg > 0 else lt; y0 = .42; tp = 2.72
    up_ = F.el((0, 1.75, 0), 40)              # looks down on the instep from the front
    collar = grp("Collar", [over_("pad", shaft, [box("b", [0, tp-.17, -2.04], [3, .34, 4], LD)], .055, LD, .10), box("quilt", [0, tp-.20, -2.04], [4, .02, 4], "#4f2c18", mode="seam", blend=.022)])
    # panels, each a second leather on the last: toe cap, heel counter, eyestay
    cap_ = over_("Toe_cap", foot, [S("cylinder", "c", [0, .9, 1.62], [2.6, 3, 1.80], LL)], .040, LL, .025); count = over_("Counter", base, [grp("k", [S("cylinder", "c", [0, .55, -1.45], [1.62, 4, 1.62], LL, axis="x"), box("low", [0, .2, -1.55], [4, .9, 1.9], LL)])], .040, LL, .025)
    I = [(1.40, None)]; ins = [(.30, None)]
    # the opening down the instep and the tongue in it
    slot = F.line("slot", up_, [(0, 1.05), (0, .60), (0, .15), (0, -.28), (0, -.52)], .185, LD, .03, .02, 3, mode="sub")
    stay = over_("Eyestay", base, [F.line("s", up_, [(0, 1.10), (0, .60), (0, .15), (0, -.28), (0, -.56)], .46, LL, .0, 0, 3)], .042, LL, .025)
    tongue = grp("Tongue", [spl("t", [(0, 2.92, .16, .10), (0, 2.70, .115, .11), (0, 2.2, .135, .11), (0, 1.72, .245, .11), (0, 1.38, .46, .11), (0, 1.18, .72, .10)], LL), *[spl(f"wing{sg}", [(sg*.17, 2.91, .10, .095), (sg*.19, 2.70, .055, .10), (sg*.19, 2.2, .070, .10), (sg*.17, 1.72, .185, .10), (sg*.13, 1.38, .42, .10), (sg*.08, 1.2, .66, .09)], LL, .09) for sg in (1, -1)], spl("rim", [(-.20, 2.97, .09, .055), (0, 3.00, .16, .055), (.20, 2.97, .09, .055)], LD, .02)])
    hollow = {**grp("hollow", [*bigger(base, -t, IN), box("floor", [0, 0, 0], [8, 1.16, 8], IN, mode="sub")]), "mode": "sub"}; mouth = box("mouth", [0, tp+2, -.6], [6, 4, 6], LT, mode="sub", blend=.05); low = box("low", [0, y0-2, 0], [8, 4, 8], LT, mode="sub")
    keep = lambda k: grp("cut", k)
    # seams with their stitches
    G = Cloth(bigger(base, .040)); sew = []
    for sg in (1, -1):
        v = sd(sg); sew += [G.sew(f"counter_sew{sg}", v, [(-.70, .55), (-.66, .75), (-.72, 1.00), (-.90, 1.22), (-1.12, 1.29)], ST, .013, .07, .045), F.line(f"quarter{sg}", v, [(.04, .50), (.07, .72), (.20, .96), (.42, 1.13)], .026, LD, .004, .01, 4, mode="sub"), F.sew(f"quarter_sew{sg}", v, [(-.04, .52), (-.01, .74), (.11, 1.01), (.32, 1.20)], ST, .013, .07, .045),
                G.sew(f"stay_sew{sg}", up_, [(sg*.385, .66), (sg*.385, .40), (sg*.385, .12), (sg*.375, -.25), (sg*.30, -.58), (sg*.13, -.80)], ST, .013, .07, .05)]
    sew += [G.sew("cap_sew", F.dn, [(-.44, .97), (-.30, .87), (0, .785), (.30, .87), (.44, .97)], ST, .013, .07, .045), F.sew("cap_sew2", F.dn, [(-.42, .83), (-.28, .74), (0, .665), (.28, .74), (.42, .83)], ST, .013, .07, .045)]
    creases = [F.line(f"crease{i}", F.dn, p, w, LT, w*.45, w*1.2, 3, mode="sub", fade=True) for i, (p, w) in enumerate((([(-.36, .52), (0, .47), (.36, .53)], .045), ([(-.34, .36), (0, .33), (.30, .38)], .035)))]+[F.line(f"ankle{sg}{i}", sd(sg), p, .06, LT, .035, .09, 3, mode="sub", fade=True) for sg in (1, -1) for i, p in enumerate(([(-.95, 1.52), (-.62, 1.44), (-.30, 1.52)], [(-.90, 1.74), (-.55, 1.70), (-.28, 1.80)]))]
    back = over_("Back_strip", base, [box("b", [0, 1.8, -1.6], [.30, 1.75, 1.4], LL)], .062, LL, .02); bs = Cloth(bigger(base, .062)); sew += [bs.sew(f"strip_sew{sg}", bk, [(sg*.10, 1.02), (sg*.10, 1.8), (sg*.10, 2.36)], ST, .013, .07, .045) for sg in (1, -1)]
    zb = float(F.at(bk, [(0, 2.5)])[0][0, 2]); tab = grp("Pull_tab", [box("o", [0, 2.68, zb-.045], [.22, .58, .19], LD, round=.45), box("i", [0, 2.76, zb-.045], [.5, .28, .075], LD, mode="sub", round=.5)])
    # eyelets, laces
    ys = (.545, .325, .10, -.12, -.33, -.53); xw = (.285, .29, .295, .29, .275, .245); G3 = Cloth(bigger(base, .042)); eye, hole = [], []; E = {}
    for i, (y, x) in enumerate(zip(ys, xw)):
        for sg in (1, -1):
            o, e = G3.frame(up_, (sg*x, y), .0); M = rot(e); E[i, sg] = V(o), M[:, 2]
            eye.append(grp(f"eyelet{i}{sg}", [lathe("ring", [0, 0, 0], [[.092, -.05], [.098, .0], [.088, .022], [.066, .034]], MT, rotate=[90, 0, 0]), cyl("bore", [0, 0, 0], .046, 1, "#2a201b", axis="z", mode="sub")], at=o, rotate=e))
    cr = .040; lace = []
    for i in range(5):
        for sg in (1, -1):
            a, na = E[i+1, sg]; b, nb = E[i, -sg]; m = (a+b)/2; nm = unit(na+nb); mz = V(0, 0, 0); hi = .115 if sg > 0 else .035
            q = lambda f, l: a+(b-a)*f+nm*l
            lace.append(spl(f"lace{i}{sg}", [(*(a-na*.045), cr), (*(a+na*.050+(b-a)*.06), cr), (*q(.30, .075+hi*.35), cr), (*q(.5, .065+hi), cr), (*q(.70, .075+hi*.35), cr), (*(b+nb*.045-(b-a)*.07), cr), (*(b-nb*.06), cr)], LC))
    a, na = E[5, 1]; b, nb = E[5, -1]; nm = unit(na+nb); lace.append(spl("lace_low", [(*(a-na*.05), cr), (*(a+na*.055-(a-b)*.1), cr), (*((a+b)/2+nm*.075), cr), (*(b+nb*.055+(a-b)*.1), cr), (*(b-nb*.05), cr)], LC))
    # the bow over the top eyelets
    a, na = E[0, 1]; b, nb = E[0, -1]; nm = unit(na+nb); k = (a+b)/2+nm*.17+V(0, -.02, 0); dn_ = unit(np.cross(V(1, 0, 0), nm)); dn_ = dn_ if dn_[1] < 0 else -dn_; on = lambda x, d, h: k+V(1, 0, 0)*x+dn_*d+nm*h
    for sg, (p, n_) in ((1, (a, na)), (-1, (b, nb))):
        lace += [spl(f"tie{sg}", [(*(p-n_*.05), cr), (*(p+n_*.055-V(sg*.03, 0, 0)), cr), (*on(sg*.12, -.01, -.04), cr), (*k, cr)], LC), spl(f"loop{sg}", [(*on(0, 0, .02), cr), (*on(sg*.18, -.10, .09), cr), (*on(sg*.42, -.04, .09), cr), (*on(sg*.56, .15, .01), cr), (*on(sg*.42, .26, .0), cr), (*on(sg*.20, .13, .05), cr), (*on(0, .02, .03), cr)], LC)]
        g = [(0, .02), (sg*.13, .20), (sg*.30, .42), (sg*(.41 if sg > 0 else .37), .66 if sg > 0 else .58)]; pt = [on(*g[0], .02), on(*g[1], .06)]
        for x, d in g[2:]: w = k+V(x, 0, 0)+dn_*d; P, N = Cloth(bigger(base, .042)).F.hits([w+nm*2], [-nm], 9); pt.append(P[0]+N[0]*(cr+.035))
        lace += [spl(f"end{sg}", [(*q, cr) for q in pt], LC), rod(f"aglet{sg}", pt[-1], pt[-1]+unit(pt[-1]-pt[-2])*.13, .040, "#2b1d14", round=.4)]
    lace.append(ball("knot", R(k+nm*.02), [.17, .15, .15], LC, blend=.02))
    # sole: outline of the foot, welt with stitches, rubber with a heel and lugs
    def plan(n, g, y0_, y1_, c, **k):
        h = y1_-y0_; m = (y0_+y1_)/2; return grp(n, [S("cylinder", "ball_", [.03, m, .82], [2*(.62+g), h, 2*(.93+g)], c), box("waist", [0, m, -.15], [2*(.47+g), h, 1.7], c, blend=.22), S("cylinder", "heel_", [0, m, -.88], [2*(.505+g), h, 2*(.585+g)], c, blend=.10), *[box(f"trim{i}", [0, m+sg*(h/2+1), 0], [6, 2, 6], c, mode="sub", blend=.025) for i, sg in enumerate((1, -1))]], **k)
    welt = [plan("Welt", .075, .335, .455, WL), grp("Upper_edge", [plan("bead", .030, .40, .52, LD)])]; ring_ = []; W = SDF([plan("w", .030, .2, .6, WL)]); m = 46
    from scipy.interpolate import interp1d
    pa = np.linspace(0, 2*math.pi, 400); O = np.column_stack([np.sin(pa)*4, 0*pa+.4, np.cos(pa)*4]); P, _ = W.hits(O, np.column_stack([-np.sin(pa), 0*pa, -np.cos(pa)]), 9); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at = interp1d(d, P, axis=0)
    for i in range(m): c0 = d[-1]*i/m; p, q = at(min(c0, d[-1])), at(min(c0+.085, d[-1])); p, q = p.copy(), q.copy(); p[1] = q[1] = .458; ring_.append(rod(f"welt_stitch{i}", p, q, .018, ST, round=1))
    lug = [box("lug", [.52, .06, 0], [.50, .24, .115], RD, mode="sub", blend=.015) for _ in (0,)]
    cuts = [grp(f"lug{i}{sg}", [box("g", [sg*.62, .05, z], [.62, .26, .11], RD, rotate=[0, sg*-14, 0])], mode="sub", blend=.015) for i, z in enumerate((1.28, 1.00, .72, .44, .16, -.68, -.98)) for sg in (1, -1)]+[box("groove", [0, .0, .62], [.10, .20, 1.7], RD, mode="sub", blend=.015), *[box(f"front{i}", [x, .05, 1.70], [.11, .26, .40], RD, mode="sub", rotate=[0, x*40, 0], blend=.015) for i, x in enumerate((-.24, 0, .24))], box("heel_back", [0, .05, -1.45], [.11, .26, .5], RD, mode="sub", blend=.015)]
    arch = box("arch", [0, -.02, -.205], [3, .27, .42], RD, mode="sub", blend=.05); spring = box("toe_spring", [0, -.955, 1.75], [4, 2, 1.6], RD, mode="sub", rotate=[-7, 0, 0], blend=.10)
    sole = grp("Sole", [plan("rubber", .085, .0, .345, RB), box("line", [0, .235, 0], [6, .02, 6], RD, mode="seam", blend=.018), arch, spring, *cuts, box("ground", [0, -1, 0], [8, 2, 8], RD, mode="sub")])
    upper = grp("Upper", [*base, *creases, cap_, count, stay, back, collar, *[x for x in sew if x.get("mode") == "sub"], slot, hollow, mouth, low], blend=.03)
    U = lambda n, k: [grp(n, k, at=[0, 0, -.012], size=.1)]
    save(CL+"boot", "c02", "Brown lace-up work boot, drawn in decimetres. Mass: a shaft of oval section turning into a full round toe. Cut: hollow down to an insole, opening down the instep, creases over the toes and at the ankle; heel arch and lugs in the sole. Laid on: toe cap, heel counter, eyestay, back strip and padded collar, all the last's own surface a little proud, with real stitches. Added: tongue, pull tab, twelve eyelets, laces that cross and end in a bow, stitched welt, chunky rubber sole.",
         T("boot", ["boots", "wellington", "work boot", "shoe"], {"Leather": "leather", "Rubber_sole": "rubber", "Cotton_laces": "cotton", "Steel_eyelets": "steel"}, setting=["home"]), [L("Leather", U("Upper", [upper, *[x for x in sew if x.get("mode") != "sub"], tongue, tab, *welt, *ring_]), .55), L("Rubber_sole", U("Sole", [sole]), .8), L("Cotton_laces", U("Laces", lace), .85), L("Steel_eyelets", U("Eyelets", eye), .3, 1)])


ONE = {k: v for k, v in list(globals().items()) if k in ("bull", "bat", "spider", "bug", "suit_jacket", "shorts", "boot")}
if __name__ == "__main__":
    for n in sys.argv[1:] or list(ONE): ONE[n]()
