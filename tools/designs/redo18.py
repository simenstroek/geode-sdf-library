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
def rib(n, x): return {**x, "name": n}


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
           spl("orbit", [(.175, .120, .22, .058), (.196, .130, .32, .058), (.160, .095, .44, .045)], C, .035, **m_), spl("cheekbone", [(.185, .010, .32, .042), (.150, -.020, .50, .032), (.115, -.035, .64, .024)], C, .03, **m_),
           ball("muzzle", [0, -.030, .870], [.385, .265, .280], C, blend=.05), ball("nose_wing", [.095, .015, .900], [.150, .160, .190], C, blend=.04, **m_), ball("lip", [.075, -.105, .895], [.190, .150, .190], C, blend=.03, **m_), ball("chin", [0, -.190, .830], [.240, .120, .250], C, blend=.02))
    mass = list(h.coat); ec, ey = beast_eye(h.F, (.19, .085, .33), 62, 4, .070, .056, .040, -2, "#4a2a18", C, "#1e1410", (.95, .85), .016)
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
    HF_ = B.Hide(h.coat[:len(mass)]); cr = []; v = look((0, .16, .20), 0, 32)
    for i, (x, y, dx, dy, r) in enumerate(((-.115, .170, -.050, -.13, .050), (.115, .172, .052, -.13, .050), (.0, .185, .018, -.17, .056), (-.060, .100, -.040, -.15, .050), (.068, .098, .040, -.15, .050), (.004, .030, -.022, -.16, .046))):
        s_ = 1 if dx > 0 else -1; pts = [(x, y+.03), (x+dx*.7, y+dy*.25), (x+dx, y+dy*.65), (x+dx*.35, y+dy), (x-dx*.25, y+dy*.86)]
        cr.append(B.lay(f"curl{i}", HF_, v, pts, [r*.8, r, r*.92, r*.62, r*.25], [-r*.45, -r*.25, -r*.22, -r*.05, r*.1], H if i % 2 else shade(H, .88), .010))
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
             spl("forearm", [(*El, .02, .062), (*ext(El, Wr, .35), .03, .060), (*ext(El, Wr, .75), .02, .046), (*Wr, 0, .048)], BN), spl("thumb", [(*Wr, .02, .040), (.735, 2.12, .055, .034), (.70, 2.175, .10, .026), (.655, 2.185, .125, .012)], NO)]
    wing = lambda sg: grp("Wing"+"LR"[sg < 0], [grp("skin", [*fields, *bones])], at=[0, 0, -.02], rotate=[0, -13, 0], **m_)
    # tail skin between the feet
    tail_ = grp("Tail_skin", [sheet("t", [(-.20, .98), (.20, .98), (.22, .74), (0, .52), (-.22, .74)], (0, 1.2), (-.2, .7), (.2, .7), .05), spl("tail", [(0, .95, -.02, .045), (0, .72, -.045, .032), (0, .53, -.045, .018)], BN), spl("spur", [(.19, .75, .0, .026), (.10, .62, -.03, .022), (0, .53, -.045, .016)], BN, .01, **m_)])
    legs = [spl("leg", [(.12, .95, .03, .070), (.20, .84, .05, .050), (.175, .73, .05, .036)], C2, .03, **m_)]
    toes = [spl(f"toe{i}", [(.175+x*.3, .735, .055, .026), (.175+x, .705, .105, .024), (.175+x*1.5, .655, .135, .012)], NO, .008, **m_) for i, x in enumerate((-.045, -.015, .015, .045))]
    body = [spl("trunk", [(0, .96, .00, .165), (0, 1.12, .03, .235), (0, 1.33, .035, .270), (0, 1.50, .03, .225)], C), ball("chest", [0, 1.36, .13], [.50, .46, .36], C, blend=.10), spl("shoulder", [(.12, 1.50, .02, .150), (.25, 1.40, .040, .100), (.325, 1.31, .062, .066)], C, .08, **m_)]
    skull = [ball("cranium", [0, .02, -.02], [.56, .50, .52], C), ball("cheek", [.115, -.075, .09], [.28, .25, .28], C, blend=.07, **m_), spl("snout", [(0, .005, .16, .125), (0, -.035, .29, .100), (0, -.050, .36, .080)], C, .06), ball("jaw", [0, -.125, .20], [.24, .13, .30], C, blend=.05)]
    hF = B.Hide(skull); at, ro = (0, 1.74, .13), (4, 0, 0); H = lambda n, k, **w: grp(n, k, at=list(at), rotate=list(ro), **w)
    ec, ey = beast_eye(hF, (.135, .055, .16), 34, 8, .074, .070, .062, 0, "#4b2a17", C, "#1d120d", (.80, .84), .010, face=.5)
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


# ================================================================ spider (a soft toy, drawn in decimetres)
def spider():
    K, K2, TN, TD, TH, PK = "#5d4a40", "#6b564a", "#c98f5c", "#a87344", "#e0b888", "#c9786c"
    head = [ball("shell", [0, .80, .34], [.92, .56, .98], K), ball("brow", [0, .90, .56], [.60, .40, .50], K, blend=.10)]
    abd = [ball("abdomen", [0, .98, -.72], [1.14, 1.02, 1.36], K), ball("rump", [0, 1.02, -.42], [.80, .76, .70], K, blend=.12)]; waist = [ball("waist", [0, .80, -.12], [.36, .34, .40], K2, blend=.03)]
    F, A_ = B.Hide(head), B.Hide(abd); out, tan = [], []
    # carapace: a lighter felt plate sewn on, with radial creases; a ring of tan felt round it
    out += [patches("carapace", head, [ball("p", [0, 1.10, .28], [.74, .62, .80], TN)], TN, .018), *[B.groove(f"ray{i}", F, over, [(.09*math.sin(a), .24+.09*math.cos(a)), (.20*math.sin(a), .24+.20*math.cos(a)), (.30*math.sin(a), .24+.30*math.cos(a))], [.018, .020, .012], TD, .012, blend=.014, **m_) for i, a in enumerate(np.radians((50, 95, 140)))], ball("dimple", [0, 1.13, .22], [.13, .13, .16], TD, mode="sub", blend=.04)]
    # abdomen: four seams of a sewn ball, a row of stitches on the back seam, big soft tufts at the end
    out += [B.groove("seam", A_, wrap([(0, .96, -.20), (0, .96, -1.30)]), [(t, 0) for t in np.linspace(.02, .98, 7)], .020, K2, .020, blend=.012), *[B.groove("side_seam", A_, wrap([(0, .96, -.20), (0, .96, -1.30)]), [(t, a) for t in np.linspace(.02, .98, 7)], .020, K2, .020, blend=.012, **m_) for a in (72, 144)]]
    W_ = wrap([(0, .96, -.10), (0, .96, -1.36)]); out += [B.lay(f"stitch{i}", A_, W_, [(t, -7), (t, 0), (t, 7)], [.014, .017, .014], [.0, .012, .0], TH) for i, t in enumerate(np.linspace(.22, .84, 8))]
    tuft = soft("tuft", A_, W_, [(t, a, .15, (a-180 if a > 180 else a)*.02) for t, As in ((.80, (28, 70, 112, 150, 210, 248, 290, 332)), (.62, (50, 95, 265, 310))) for a in As], .100, K2, .45, .7)
    spin = [spl("spinneret", [(.07, .80, -1.33, .055), (.08, .78, -1.44, .042), (.075, .775, -1.49, .026)], TN, .01, **m_)]
    # legs: seven padded pieces each, pinched where they are sewn together; knee high, foot flat on the ground
    legs = []
    for i, (az, reach, kn, z0) in enumerate(((28, 1.32, 1.42, .62), (66, 1.22, 1.50, .44), (112, 1.20, 1.50, .22), (150, 1.44, 1.46, .04))):
        a = math.radians(az); d = V(math.sin(a), 0, math.cos(a)); r0 = V(.30 if i in (0, 3) else .38, .74, z0); f = lambda u, y: r0*[1, 0, 1]+d*u+V(0, y, 0)
        h0, h1, k0, k1, t1, m1, ft = f(0, .72), f(.20, .84), f(.50, kn-.06), f(.70, kn-.04), f(.98, .74), f(1.14, .30), f(reach-.06, .10)
        seg = lambda n, a, b, ra, rm, rb, c, bow=0: spl(n, [(*a, ra), (*(a+(b-a)*.35+V(0, bow, 0)), rm), (*(a+(b-a)*.72+V(0, bow, 0)), rm*.96), (*b, rb)], c)
        k = [seg("hip", h0, h1, .115, .125, .100, K2), seg("thigh", h1, k0, .105, .148, .112, K, .02), seg("knee", k0, k1, .118, .152, .112, TN, .035), seg("shin", k1, t1, .105, .136, .100, K), seg("ankle", t1+(t1-k1)*.0, f(1.03, .58), .110, .122, .105, TN), seg("foot", f(1.03, .58), m1, .100, .112, .092, K), ball("pad", R(ft+V(0, -.005, 0)), [.27, .20, .27], TN, blend=.02)]
        k += [spl("toe", [(*m1, .092), (*(m1*.4+ft*.6), .098), (*ft, .095)], K)]
        for j, (p, q) in enumerate(((k0, k1), (h1, k0), (k1, t1))):
            u = unit(q-p); up_ = V(0, 1, 0); n_ = unit(up_-u*(up_@u)); b = p+(q-p)*(.45, .55, .30)[j]+n_*(.150, .110, .100)[j]; tuft_c = (TN, K, K)[j]; k += [spl(f"hair{j}{g}", [(*(b-u*.09+np.cross(u, n_)*w), .050), (*(b+n_*.050+u*.01+np.cross(u, n_)*w), .042), (*(b+n_*.105+u*.09+np.cross(u, n_)*w*1.5), .014)], tuft_c, .012) for g, w in enumerate((-.055, .055))]
        legs.append(grp(f"leg{i}", k, **m_))
    # feelers beside the mouth, two soft fangs, a stitched smile
    palp = [grp("feeler", [spl("a", [(.20, .70, .72, .080), (.25, .78, .92, .092), (.27, .74, 1.05, .078)], K), spl("b", [(.27, .74, 1.05, .080), (.275, .56, 1.16, .092), (.265, .40, 1.19, .074)], TN), spl("c", [(.265, .41, 1.19, .074), (.25, .26, 1.18, .092), (.245, .20, 1.175, .080)], K)], **m_)]
    jaw = [spl("jaw", [(.095, .76, .72, .105), (.100, .66, .88, .115), (.098, .54, .93, .088)], K2, .02, **m_), spl("fang", [(.098, .52, .945, .044), (.092, .44, .945, .034), (.080, .385, .915, .014)], TH, .0, **m_)]
    eyes, rims = [], []; v = look((0, .92, .40), 0, 14)
    for j, (x, y, rr) in enumerate(((.150, .015, .125), (.335, .050, .070), (.085, .185, .055), (.255, .190, .048))):
        P, N = F.hits([v(x, y)]); p, n = P[0], N[0]; rims.append(ball(f"rim{j}", R(p-n*rr*.35), [2.45*rr]*3, TH if j == 0 else K2, blend=.012, **m_)); M = basis((0, 1, 0), n)
        eyes.append(ball(f"eye{j}", R(p+n*rr*.18), [2*rr]*3, "#16110f", **m_))
        for sg in (1, -1): q = p*[sg, 1, 1]+n*[sg, 1, 1]*rr*.18; dd = unit(V(-.30, .55, .85)); eyes.append(ball(f"light{j}{sg}", R(q+dd*rr*.80), [rr*.52]*3, "#f5f1e8"))
    U = lambda n, k: [grp(n, k, size=.1)]
    Ls = [L("Felt_black", U("Body", [grp("Head", [*head, *rims, *out[:5]]), grp("Abdomen", [*abd, *out[5:], *tuft, *spin]), *waist, *legs, *palp, *jaw]), .9), L("Plastic_eyes", U("Eyes", eyes), .1)]
    # tan felt in a layer of its own is only colour, so all the felt stays together
    save(AN+"spider", "c02", "Plush tarantula. Drawn in decimetres inside a shrunk group. Mass: round abdomen and a flatter fore body with a narrow waist. Legs: four pairs, each of padded felt pieces that pinch where they are sewn together: hip, thigh, knee, shin, ankle, foot; knees high, feet flat, so that they carry the body. Added: tan bands and foot pads, sewn-on back plate, feelers, soft fangs, bright eyes with felt rims, a few large tufts at the abdomen and on the knees. Cut: seams, creases of the back plate. Mirror x.",
         T("spider", ["tarantula", "toy spider", "plush spider"], {"Felt_black": {"material": "felt", "hollow": True}, "Plastic_eyes": "plastic"}, setting=["home"]), Ls)


ONE = {k: v for k, v in list(globals().items()) if k in ("bull", "bat", "spider", "bug", "suit_jacket", "shorts", "boot")}
if __name__ == "__main__":
    for n in sys.argv[1:] or list(ONE): ONE[n]()
