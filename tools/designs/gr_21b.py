"""Grow sheet 21, rows 3-4: holiday things and pet things. python tools/designs/gr_21b.py [id ...]"""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
import gr_16a as D
import gr_16b as E
from animal_kit import inflate, patches
OUT.clear()
E_OUT_BUNNY = E.bunny

def yaw(n, shapes, deg, at=(0, 0, 0), **k): return grp(n, shapes, at=P(*at), rotate=[0, deg, 0], **k)
def dirz(a, r, y): return [r*sn(a), y, r*cs(a)]

# ------------------------------------------------------------------ halloween candy
@piece("halloween_candy")
def halloween_candy():
    # bowl 26 cm across, 9 cm high, heaped with wrapped sweets to 15 cm
    rng = random.Random(4)
    bowl = shell("bowl", [[.062, 0], [.070, .008], [.103, .030], [.123, .058], [.130, .090]], .008, "#c89a76", floor=.012)
    foot = torus("lip", [0, .090, 0], .126, .0048, "#d6ab88")
    cols = ["#e8392f", "#ffc21f", "#a04cc4", "#4cb648", "#ff861c"]
    top = [(.006, .092), (.040, .106), (.070, .116), (.092, .112), (.118, .092)]
    heap = [lathe("bed", [0, 0, 0], [[.05, .014], [.092, .040], [.113, .070], [.105, .095], [.075, .114], [.040, .128], [.006, .134]], "#e07a20")]
    def hgt(r): return float(__import__("numpy").interp(r, [0, .040, .075, .105, .116], [.141, .134, .120, .099, .090]))
    for k in range(52):
        r = .114*math.sqrt((k+.5)/52); a = k*137.508
        c = cols[(k*2) % 5]; lc = ["#ff7a68", "#ffe06a", "#cf8ae8", "#8ee07a", "#ffb458"][(k*2) % 5]
        kids = [ball("sweet", [0, 0, 0], [.031, .025, .025], c)]
        for s_ in (-1, 1):
            kids.append(lathe(f"fan{'p' if s_ > 0 else 'm'}", [s_*.0205, 0, 0], [[.0045, -.0068], [.0125, .0068]] if s_ > 0 else [[.0125, -.0068], [.0045, .0068]], lc, axis="x"))
        heap.append(grp(f"c{k}", kids, at=P(r*sn(a), hgt(r)+rng.uniform(-.004, .004), r*cs(a)), rotate=[round(rng.uniform(-22, 22)), round(rng.uniform(0, 180)), round(rng.uniform(-20, 20))]))
    return "Halloween candy: a clay-brown bowl heaped with wrapped sweets in five colours, each twisted at both ends.", [
        layer("Ceramic", "ceramic", [bowl, foot], finish="glazed"), layer("Sugar", "sugar", heap, rough=.2)], {"mount": "surface", "setting": ["home"]}

# ------------------------------------------------------------------ witch hat pumpkin
@piece("witch_hat_pumpkin")
def witch_hat_pumpkin():
    # pumpkin 34 cm wide, 27 cm high; hat brim 44 cm; 56 cm to the tip
    O, O2, IN = "#e8721a", "#f28322", "#ffc04a"
    lobes = [ball("core", [0, .135, 0], [.32, .26, .32], "#d96612")]
    for i in range(14):
        lobes.append(grp(f"lobe{i}", [ball("l", [0, 0, .093], [.092, .270, .176], O if i % 2 else O2)], at=[0, .135, 0], rotate=[0, round(i*360/14+360/28, 2), 0], blend=.004))
    hole = [ball("room", [0, .135, 0], [.31, .235, .31], IN, mode="sub")]
    def cut(n, pts): return poly(n, pts, .08, .25, IN, mode="sub")
    face = [cut("eye_r", [(.030, .148), (.102, .152), (.080, .198)]), cut("eye_l", [(-.102, .152), (-.030, .148), (-.080, .198)]),
            cut("nose", [(-.022, .116), (.022, .116), (0, .150)]),
            cut("mouth_m", [(-.050, .050), (.050, .050), (.058, .088), (-.058, .088)]),
            cut("mouth_r", [(.044, .054), (.112, .108), (.044, .092)]), cut("mouth_l", [(-.112, .108), (-.044, .054), (-.044, .092)])]
    teeth = [bx(f"tooth{i}", x-.012, x+.012, y0, y1, .09, .150, O) for i, (x, y0, y1) in enumerate(((-.024, .070, .094), (.026, .044, .066)))]
    pk = grp("pumpkin", [*lobes, *hole, *face])
    tk = grp("teeth", [*teeth, ball("keep", [0, .135, 0], [.340, .272, .340], O, mode="intersect")])
    F, F2, B_, G = "#34303a", "#46404e", "#6a4632", "#d9a83a"
    y = .272
    brim = lathe("brim", [0, y, 0], [[.17, -.012], [.205, -.003], [.175, .005], [.10, .016], [.02, .022]], F, round=.003)
    cone_ = spl("crown", [(0, y+.01, 0, .115), (0, y+.10, -.005, .076), (-.004, y+.19, -.01, .046), (.012, y+.255, -.015, .030), (.07, y+.285, -.015, .017), (.105, y+.245, -.012, .007)], F, .008)
    crease = torus("crease", [-.012, y+.185, -.01], .050, .009, F2, rotate=[0, 0, 8], blend=.01)
    hat = [brim, cone_, crease]
    band = [lathe("band", [0, 0, 0], [[.1165, y+.018], [.100, y+.058]], B_), cyl("in", [0, y+.04, 0], .09, .10, B_, mode="sub", round=0)]
    bz = .110
    buckle = [grp("buckle", [bx("o", -.030, .030, y+.012, y+.064, bz-.008, bz+.008, G, round=.003), bx("i", -.016, .016, y+.025, y+.051, bz-.03, bz+.03, G, mode="sub")]),
              bx("pin", -.003, .003, y+.02, y+.056, bz+.001, bz+.007, G)]
    tip_ = lambda n, sh: grp(n, [grp("s", sh, at=[0, -y, 0])], at=[0, y+.006, -.01], rotate=[-13, 0, -5])
    return "Jack-o-lantern with a witch hat: ribbed hollow pumpkin with carved triangle eyes, nose and grin, a tall bent felt hat with band and brass buckle.", [
        layer("Vegetable", "vegetable", [pk, tk], rough=.45), layer("Felt", "felt", [tip_("hat", hat)]),
        layer("Leather", "leather", [tip_("bandg", band)]), layer("Brass", "brass", [tip_("buckleg", buckle)])], {"setting": ["home"], "parts": {"hat": part(["Felt", "Leather", "Brass"], "loose")},
        "sockets": {"flame": {"for": "fire", "at": [0, .04, 0], "size": .05}}}

# ------------------------------------------------------------------ santa hat snowman
@piece("santa_hat_snowman")
def santa_hat_snowman():
    # 1.3 m to the top of the hat
    W, K, R, FUR = "#f5f8fc", "#3a2a24", "#c8262c", "#fbfaf6"
    snow = [ball("base", [0, .31, 0], [.70, .62, .66], W), ball("mid", [0, .66, 0], [.48, .42, .45], W, blend=.015), ball("head", [0, .945, 0], [.37, .34, .35], W, blend=.01)]
    puddle = [ball(f"drift{i}", [x, .03, z], [d, .085, d*.85], W, blend=.04) for i, (x, z, d) in enumerate(((0, 0, .75), (.28, .12, .42), (-.30, .08, .38), (.14, -.22, .46), (-.18, -.16, .42), (-.1, .26, .36), (.2, .25, .30)))]
    puddle.append(bx("flat", -1, 1, -.2, 0, -1, 1, W, mode="sub"))
    coal = [ball("eye", [.062, .995, .158], .042, K, mirror="x")]
    coal += [ball(f"mouth{i}", [x, y, z], .022, K) for i, (x, y, z) in enumerate(((-.083, .920, .153), (-.047, .896, .165), (0, .886, .170), (.047, .896, .165), (.083, .920, .153)))]
    coal += [ball(f"button{i}", [0, y, z], .058, "#4a2e22") for i, (y, z) in enumerate(((.715, .222), (.595, .220), (.445, .318)))]
    nose = [grp("nose", [lathe("carrot", [0, 0, 0], [[.030, -.06], [.022, .01], [.004, .075]], "#ee7420")], at=[0, .945, .225], rotate=[90, 0, 0])]
    S1, S2, S3 = "#9a6b45", "#d8c19a", "#6e4530"
    scarf = [torus("wrap", [0, .815, 0], .145, .038, S1), torus("stripe", [0, .815, 0], .174, .011, S2)]
    tail = [bx("cloth", -.052, .052, -.30, 0, -.018, .018, S1, round=.012)]
    for i, (yy, c) in enumerate(((-.07, S2), (-.13, S3), (-.19, S2), (-.25, S3))): tail.append(bx(f"band{i}", -.054, .054, yy-.014, yy+.014, -.020, .020, c, round=.004))
    tail += [bx(f"fr{i}", x-.008, x+.008, -.345, -.29, -.010, .010, S1, round=.004) for i, x in enumerate((-.036, -.012, .012, .036))]
    scarf.append(grp("tail", tail, at=[.10, .815, .185], rotate=[-16, 0, 6]))
    hat = [spl("cone", [(0, 1.075, -.005, .140), (.005, 1.17, -.01, .095), (.05, 1.235, -.01, .056), (.135, 1.225, 0, .034), (.19, 1.15, .01, .022)], R, .02),
           bx("cut", -.5, .5, .6, 1.062, -.5, .5, R, mode="sub")]
    trim = [torus("brim", [0, 1.075, -.005], .143, .034, FUR, rotate=[-6, 0, -4]), ball("pom", [.195, 1.125, .012], .088, FUR)]
    arms = []
    for s in (-1, 1):
        a, b = [s*.19, .68, 0], [s*.50, .84, .02]
        arms += [rod(f"arm{s}", a, b, .017, "#7a5434"), rod(f"f1{s}", [s*.42, .80, .016], [s*.52, .785, .03], .012, "#7a5434", .4), rod(f"f2{s}", [s*.41, .793, .015], [s*.45, .91, .02], .012, "#7a5434", .4),
                 rod(f"f3{s}", [s*.49, .835, .02], [s*.56, .895, .02], .011, "#7a5434", .4)]
    return "Snowman with a Santa hat: three snow balls, coal eyes and smile, carrot nose, knitted scarf, brown buttons, stick arms, on a small drift of snow.", [
        layer("Snow", "snow", [grp("body", snow), grp("drifts", puddle)]), layer("Coal", "stone", coal, rough=.4), layer("Vegetable", "vegetable", nose),
        layer("Wool", "wool", scarf), layer("Felt", "felt", hat), layer("Fur", "fur", trim), layer("Wood", "wood", arms)], {"setting": ["garden"], "parts": {"hat": part(["Felt", "Fur"], "loose")}}

# ------------------------------------------------------------------ igloo with penguin
@piece("igloo_with_penguin")
def igloo_with_penguin():
    # dome 2.7 m across and 1.5 m high, penguin 85 cm
    W, BL, GR = "#eef5fb", "#cfe3f2", "#6d97bd"
    R = 1.35; ys = (0, .36, .70, 1.00, 1.24)
    cuts = []
    for i, y in enumerate(ys[1:]):
        r = math.sqrt(R*R-y*y)
        cuts.append(grp(f"bed{i}", [cyl("o", [0, y+.2, 0], r+.3, .05, GR), cyl("i", [0, y+.2, 0], r-.06, .08, GR, mode="sub")], mode="sub"))
    for i, (y0, y1) in enumerate(zip(ys, ys[1:])):
        y = (y0+y1)/2; r = math.sqrt(R*R-y*y); m = max(5, round(2*math.pi*r/.66))
        cuts += [box(f"head{i}_{j}", P(*dirz(j*360/m+i*23, r+.03, y+.2)), P(.05, y1-y0, .18), GR, rotate=[0, round(j*360/m+i*23, 2), 0], mode="sub") for j in range(m)]
    A = -28
    dome = grp("dome", [ball("d", [0, .2, 0], 2*R, W), *cuts,
                        yaw("hollow_way", [cyl("a", [0, .50, 1.2], .30, 1.6, GR, axis="z"), bx("b", -.30, .30, .10, .50, .4, 2.0, GR)], A, mode="sub"),
                        bx("under", -3, 3, -3, .08, -3, 3, W, mode="sub")])
    tun = [cyl("a", [0, .50, 1.47], .50, .72, W, axis="z"), bx("b", -.50, .50, .08, .50, 1.11, 1.83, W),
           grp("j1", [cyl("o", [0, .50, 1.47], .6, .028, GR, axis="z"), cyl("i", [0, .50, 1.47], .465, .1, GR, axis="z", mode="sub")], mode="sub"),
           *[grp(f"jt{i}", [bx("l", -.016, .016, .46, .62, 1.0, 1.9, GR)], at=[0, .50, 0], rotate=[0, 0, a], mode="sub") if False else
             box(f"jt{i}", P(.50*sn(a), .50+.50*cs(a), 1.62), [.03, .09, .40], GR, rotate=[0, 0, -a], mode="sub") for i, a in enumerate((-55, 0, 55))],
           cyl("way", [0, .50, 1.5], .30, 1.6, GR, axis="z", mode="sub"), bx("way2", -.30, .30, .10, .50, .7, 2.3, GR, mode="sub"),
           ball("room", [0, .2, 0], 2*R-.24, W, mode="sub")]
    inner = ball("hollow", [0, .2, 0], 2*R-.30, GR, mode="sub")
    dome["children"].insert(-1, inner)
    ground = [ball(f"patch{i}", [x, .03, z], [d, .18, d*.8], W, blend=.12) for i, (x, z, d) in enumerate(((0, 0, 3.4), (-.8, 1.25, 1.7), (.95, 1.25, 1.6), (1.35, 0, 1.2), (-1.4, .1, 1.1), (.2, -.8, 2.2), (.2, 1.6, 1.2)))]
    ground.append(bx("flat", -4, 4, -1, 0, -4, 4, W, mode="sub"))
    # penguin, built at the origin then placed
    BK, WH, OR, YE = "#23262e", "#f6f4ee", "#f29a22", "#f4c23a"
    body = [spl("torso", [(0, .24, -.01, .150), (0, .36, 0, .168), (0, .52, 0, .135), (0, .66, .005, .095)], BK), ball("skull", [0, .725, .02], [.19, .18, .20], BK, blend=.05)]
    belly = patches("belly", body[:1], [ball("a", [0, .33, .14], [.27, .46, .22], WH), ball("b", [0, .53, .12], [.20, .24, .20], WH)], WH, .006, blend=.05)
    neck = patches("neck", body, [ball("y", [.062, .655, .075], [.075, .09, .09], YE, mirror="x")], YE, .010, blend=0)
    flips = [grp("flip", [ball("f", [0, 0, 0], [.045, .34, .11], BK)], at=[.172, .40, -.005], rotate=[0, 0, 13], mirror="x", blend=.02)]
    beak = [spl("beak", [(0, .718, .10, .036), (0, .712, .165, .020), (0, .698, .215, .006)], "#3a3230"), spl("beak_low", [(0, .697, .11, .022), (0, .692, .175, .007)], OR)]
    eyes = [ball("eye", [.062, .748, .098], .032, "#0c0a0a", mirror="x"), ball("glint", [.067, .755, .112], .010, "#f8f8f4", mirror="x")]
    rim = [ball("eyering", [.060, .747, .090], .044, WH, mirror="x")]
    feet = []
    for s in (1, -1):
        feet.append(spl(f"leg{s}", [(s*.07, .20, 0, .045), (s*.08, .10, .02, .032)], OR))
        for i, a in enumerate((-.045, 0, .045)): feet.append(spl(f"toe{s}{i}", [(s*.08, .104, .02, .030), (s*(.085)+a, .092, .15-abs(a)*.4, .016)], OR))
    pos, turn = (1.05, 0, 1.55), 10
    pg = lambda n, sh, lift=0: yaw(n, [grp("s", sh, size=1.35)], turn, (pos[0], lift, pos[2]))
    return "Igloo of snow blocks with a tunnel entrance and a penguin standing beside it on the snow.", [
        layer("Snow", "snow", [dome, yaw("tunnel", [grp("t", tun)], A), grp("ground", ground)], hollow=True),
        layer("Feather", "feather", [pg("coat", [grp("c", [*body, *flips, belly, neck]), *rim], .02)], rough=.7),
        layer("Skin", "skin", [pg("feet", feet+beak, .02)]), layer("Eyes", "obsidian", [pg("eyes", eyes, .02)])], {"setting": ["home"], "depicts": "penguin",
        "sockets": {"head": {"takes": "head", "at": [pos[0], 1.04, pos[2]+.03], "size": .26}}}

# ------------------------------------------------------------------ bunny in basket
@piece("bunny_in_basket")
def bunny_in_basket():
    # willow basket 38 cm across, 42 cm to the top of the handle, with a rabbit
    W1, W2, W3 = "#c5915a", "#a8723f", "#d4a66c"
    prof = [[.125, 0], [.150, .035], [.175, .100], [.185, .150]]
    basket = [shell("wall", prof, .016, W1, floor=.02)]
    for i, (y, r) in enumerate(((.028, .147), (.055, .158), (.082, .170), (.108, .1765), (.130, .181))):
        basket.append(torus(f"row{i}", [0, y, 0], r, .0075, W2 if i % 2 else W3))
    for i in range(24):
        a = i*15
        basket.append(rod(f"stake{i}", dirz(a, .134, .008), dirz(a, .190, .148), .0055, W1, .4))
    basket += [torus("foot", [0, .011, 0], .128, .011, W2), torus("rim", [0, .150, 0], .185, .013, W1)]
    basket += [ball(f"braid{i}", P(*dirz(i*10, .186, .150)), [.022, .032, .034], W3, rotate=[35, i*10+90, 0]) for i in range(36)]
    arc = [(.186*math.cos(t), .148+.255*math.sin(t)) for t in (math.pi*i/12 for i in range(13))]
    handle = [bent("handle", [(x, y, -.02) for x, y in arc], .013, W1, f=.03)]
    for i in range(1, 12):
        (x0, y0), (x1, y1) = arc[i-1], arc[i+1]
        d = math.degrees(math.atan2(y1-y0, x1-x0))
        handle.append(grp(f"wrap{i}", [ball("w", [0, 0, 0], [.012, .036, .036], W2)], at=P(arc[i][0], arc[i][1], -.02), rotate=[0, 0, round(d+30, 1)]))
    handle += [bent(f"end{s}", [(s*.182, .08, -.02), (s*.186, .148, -.02)], .013, W1) for s in (-1, 1)]
    hay = [ball("bed", [0, .055, 0], [.31, .12, .31], "#c9b060")]
    hay += [rod(f"straw{i}", dirz(i*51+7, .06, .09), dirz(i*51+32, .150, .112), .0045, "#d8c274", .5) for i in range(7)]
    about, layers, tg = E_OUT_BUNNY()
    k = 1.34; y0 = .075
    rab = [{**l, "shapes": [grp("p_"+l["name"], [grp("s", l["shapes"], size=k)], at=[-.005, y0, .012], rotate=[0, 32, 0])]} for l in layers]
    sk = tg["sockets"]["head"]; hx, hy, hz = [q*k for q in sk["at"]]
    head = {"takes": "head", "at": P(-.005+hx*cs(32)+hz*sn(32), y0+hy, .012-hx*sn(32)+hz*cs(32)), "size": round(sk["size"]*k, 3)}
    return "Rabbit sitting in a round willow basket with a braided rim and a tall wrapped handle, on a bed of hay.", [
        layer("Wicker", "wicker", basket+handle, rough=.8), layer("Straw", "straw", hay), *rab], {"setting": ["home", "garden"], "depicts": "rabbit", "sockets": {"head": head}}

# ------------------------------------------------------------------ pet collar
@piece("pet_collar")
def pet_collar():
    # dog collar 17 cm across, strap 3 cm high, round brass tag
    RD, ST, BR = "#a82c2a", "#e0a088", "#c9a457"
    R = .085
    strap_ = [cyl("o", [0, .017, 0], R, .032, RD, round=.0025), cyl("i", [0, .017, 0], R-.007, .08, RD, mode="sub", round=0)]
    stitch = []
    for i in range(48):
        a = i*7.5
        if abs((a+180) % 360-180) < 34: continue
        for j, y in enumerate((.0065, .0275)):
            stitch.append(box(f"st{i}_{j}", P(*dirz(a, R, y)), [.0075, .0022, .0028], ST, rotate=[0, a, 0]))
    tip = [grp("tip", [cyl("o", [0, .017, 0], R+.0045, .032, RD, round=.002), cyl("i", [0, .017, 0], R-.002, .08, RD, mode="sub", round=0),
                       poly("keep", [(-.052, -.01), (-.012, -.01), (-.012, .05), (-.052, .05)], 0, .2, RD, mode="intersect")])]
    keeper = [grp("keeper", [box("o", [0, .017, 0], [.012, .039, .019], "#8c2220", round=.002), box("i", [0, .017, 0], [.02, .028, .006], RD, mode="sub")], at=P(*dirz(17, R-.001, 0)), rotate=[0, 17, 0])]
    holes = [rod(f"hole{i}", dirz(a, R-.004, .017), dirz(a, R+.0012, .017), .0032, "#4a1010") for i, a in enumerate((-48, -59))]
    bk = [grp("frame", [bx("o", -.023, .023, -.003, .037, -.0045, .0045, BR, round=.003), bx("i", -.015, .015, .004, .030, -.02, .02, BR, mode="sub")], at=P(*dirz(-14, R+.004, 0)), rotate=[0, -14, 0]),
          rod("prong", dirz(-24, R+.004, .017), dirz(-8, R+.009, .017), .0028, BR, .5),
          torus("dring", dirz(34, R+.004, .017), .017, .0033, BR, axis="z", rotate=[90, 34, 0]) if False else
          grp("dring", [torus("r", [0, 0, 0], .016, .0034, BR, axis="z")], at=P(*dirz(33, R+.0045, .017)), rotate=[0, 33, 0])]
    z = R+.022
    tag = [grp("disc", [cyl("d", [0, 0, 0], .022, .0045, BR, round=.0015), cyl("rim", [0, .003, 0], .017, .002, "#b08c42", mode="sub", round=0),
                        cyl("boss", [0, .0012, 0], .012, .0025, BR)], at=[0, .0125, z+.012], rotate=[33, 0, 0]),
           grp("link", [torus("r", [0, 0, 0], .0085, .0022, BR, axis="x")], at=[0, .022, z-.010]),
           grp("link2", [torus("r", [0, 0, 0], .0065, .0022, BR, axis="z")], at=[0, .014, z-.017])]
    tag.append(rod("hang", [0, .012, R-.003], [0, .016, z-.016], .0028, BR, .5))
    return "Dog collar: red leather band with two rows of stitching, brass buckle and D ring, keeper loop, holes and a round brass name tag.", [
        layer("Leather", "leather", [grp("band", strap_), *stitch, *tip, *keeper, *holes]), layer("Brass", "brass", bk), layer("Brass_tag", "brass", tag)], {"mount": "surface", "setting": ["home"]}

# ------------------------------------------------------------------ dog treat
@piece("dog_treat")
def dog_treat():
    # bone biscuits 9 cm long, heaped
    cols = ["#d9994f", "#e8b068", "#c28038"]
    def bone(n, x, y, z, a, k, tx=0, tz=0):
        c = cols[k % 3]
        sh = [bx("bar", -.028, .028, -.008, .008, -.0105, .0105, c, round=.006)]
        sh += [cyl(f"knob{i}", [sx*.031, 0, sz*.0105], .0142, .017, c, round=.006, blend=.004) for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))]
        sh += [cyl(f"hole{i}", [hx, .009, 0], .0032, .008, "#8a5a2a", mode="sub", round=0) for i, hx in enumerate((-.018, 0, .018))]
        return grp(n, sh, at=[x, y, z], rotate=[tx, a, tz])
    spots = [(-.088, .0087, .048, 18), (.010, .0087, .085, -10), (.096, .0087, .030, 62), (-.092, .0087, -.040, -48), (-.005, .0087, -.072, 8), (.084, .0087, -.062, -28), (.004, .0087, .006, -66),
             (-.046, .0252, .024, -24), (.044, .0252, .030, 38), (.022, .0252, -.040, -12),
             (.000, .0418, .000, 20)]
    sh = [bone(f"b{i}", x, y, z, a, i) for i, (x, y, z, a) in enumerate(spots)]
    return "Dog biscuits: a small heap of golden bone-shaped treats, each with three pricked holes.", [layer("Bread", "bread", sh, rough=.8)], {"mount": "surface", "setting": ["home"]}

# ------------------------------------------------------------------ bag of dog food
@piece("bag_of_dog_food")
def bag_of_dog_food():
    # kraft paper sack 30 x 46 x 15 cm
    K, K2, BR, CR = "#c79a66", "#b88a56", "#6e4228", "#f0dcb8"
    def sack(n, gx, gz, c):
        side = poly("side", [(-.070-gz, 0), (.070+gz, 0), (.075+gz, .03), (.075+gz, .34), (.018+gz, .43), (-.018-gz, .43), (-.075-gz, .34), (-.075-gz, .03)], -.4, .4, c)
        front = poly("front", [(-.135-gx, 0), (.135+gx, 0), (.142+gx, .03), (.135+gx, .43), (-.135-gx, .43), (-.142-gx, .03)], -.2, .2, c, mode="intersect")
        return grp(n, [grp("s", [side], rotate=[0, 90, 0]), front])
    body = [sack("bag", 0, 0, K)]
    body += [bx("seal", -.136, .136, .420, .470, -.011, .011, K, round=.004)]
    body += [bx(f"crimp{i}", -.14, .14, y-.0025, y+.0025, .0085, .02, K2, mode="sub") for i, y in enumerate((.437, .451))]
    body += [rod("corner", [.139, .02, .070], [.134, .42, .010], .0042, K2, .5, mirror="x"), rod("corner_b", [.139, .02, -.070], [.134, .42, -.010], .0042, K2, .5, mirror="x"),
             bx("foot_f", -.138, .138, .0, .010, .066, .076, K2, round=.003, mirror="z")]
    z = .0765
    label = [bx("band", -.105, .105, .050, .108, .070, z+.002, BR, round=.002)]
    bone = [bx("bar", -.045, .045, -.014, .014, z-.006, z+.002, BR, round=.002)]
    bone += [cyl(f"k{i}", [sx*.047, sy*.015, z-.002], .020, .008, BR, axis="z", round=.001) for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))]
    paw_ = [ball("pad", [0, -.014, z-.001], [.070, .052, .009], BR)]
    paw_ += [ball(f"toe{i}", [x, y, z-.001], [.027, .034, .009], BR, rotate=[0, 0, -x*500]) for i, (x, y) in enumerate(((-.043, .020), (-.016, .040), (.016, .040), (.043, .020)))]
    mark = [grp("paw", paw_, at=[0, .235, 0]), grp("bone", bone, at=[0, .150, 0], size=.95)]
    cream = [grp("bone_label", [bx("bar", -.030, .030, -.006, .006, z, z+.004, CR)]+[cyl(f"k{i}", [sx*.032, sy*.0075, z+.002], .0095, .004, CR, axis="z", round=0) for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))], at=[0, .079, .001])]
    food_ = [sack("kibble", -.02, -.016, "#8a5a30")]
    food_[0]["children"].append(bx("top", -1, 1, .34, 1, -1, 1, K, mode="sub"))
    food_[0]["children"].append(bx("bottom", -1, 1, -1, .012, -1, 1, K, mode="sub"))
    return "Bag of dog food: standing kraft paper sack with gusset folds and a crimped sealed top, a paw and bone printed on the front.", [
        layer("Paper", "paper", body, hollow=True), layer("Paper_print", "paper", label+mark+cream, finish="printed"), layer("Bread", "bread", food_)], {"setting": ["home"]}

# ------------------------------------------------------------------ bowl of cat food
@piece("bowl_of_cat_food")
def bowl_of_cat_food():
    # ceramic bowl 16 cm on a rubber mat ring 20 cm
    rng = random.Random(2)
    mat = [lathe("mat", [0, 0, 0], [[.100, 0], [.103, .004], [.097, .009], [.080, .0095]], "#4a4644", round=.001)]
    bowl = shell("bowl", [[.083, .008], [.086, .016], [.072, .052], [.069, .058]], .009, "#e8dfce", floor=.012)
    rim = torus("lip", [0, .058, 0], .0645, .0052, "#efe7d8")
    cols = ["#a8682f", "#bd7c3c", "#935726"]
    food_ = [lathe("bed", [0, 0, 0], [[.050, .026], [.058, .046], [.050, .058], [.025, .068], [.004, .071]], "#86502a")]
    k = 0
    for r, y, n in ((0, .072, 1), (.014, .071, 6), (.028, .067, 12), (.041, .061, 17), (.054, .053, 23)):
        for i in range(n):
            a = i*360/n+r*900
            food_.append(ball(f"k{k}", P(*dirz(a+rng.uniform(-6, 6), r, y+rng.uniform(-.002, .003))), [.0145, .011, .0145], cols[rng.randrange(3)], rotate=[rng.randrange(-20, 20), rng.randrange(180), rng.randrange(-20, 20)])); k += 1
    return "Cat food: a cream ceramic bowl full of brown kibble, standing on a dark rubber mat.", [
        layer("Rubber", "rubber", mat), layer("Ceramic", "ceramic", [bowl, rim], finish="glazed"), layer("Bread", "bread", food_)], {"mount": "surface", "setting": ["home", "kitchen"]}

# ------------------------------------------------------------------ hamster wheel
def wheel(cy, R, half, c, rr, n):
    sh = [torus("rim_f", [0, cy, half], R, rr*1.6, c, axis="z"), torus("rim_b", [0, cy, -half], R, rr*1.6, c, axis="z")]
    sh += [rod(f"rung{i}", [R*sn(i*360/n), cy+R*cs(i*360/n), -half], [R*sn(i*360/n), cy+R*cs(i*360/n), half], rr, c) for i in range(n)]
    return sh

@piece("hamster_wheel")
def hamster_wheel():
    # wheel 22 cm across, 8 cm deep, on a wire stand, 26 cm high
    C, C2 = "#b4b8bc", "#9aa0a6"
    cy, R, h = .143, .110, .040
    wh = wheel(cy, R, h, C, .0028, 40)
    for i, a in enumerate((35, -35)):
        wh.append(grp(f"spoke{i}", [bx("s", -.0085, .0085, -R, R, -.002, .002, C2, round=.001)], at=[0, cy, h+.003], rotate=[0, 0, a]))
    wh += [cyl("hub", [0, cy, h+.004], .017, .012, C2, axis="z"), cyl("cap", [0, cy, h+.012], .008, .008, "#d5d8da", axis="z")]
    wh += [rod(f"back{i}", [0, cy, -h], [R*sn(a), cy+R*cs(a), -h], .0038, C2) for i, a in enumerate((60, 180, 300))]
    wh.append(cyl("hub_b", [0, cy, -h], .012, .010, C2, axis="z"))
    stand = [rod("axle", [0, cy, -.064], [0, cy, h+.004], .0055, C2),
             bent("base", [(-.095, .006, .062), (.095, .006, .062), (.095, .006, -.070), (-.095, .006, -.070), (-.095, .006, .062)], .006, C, f=.02),
             bent("legs", [(-.070, .006, -.070), (-.008, cy, -.062), (.008, cy, -.062), (.070, .006, -.070)], .006, C, f=.012)]
    return "Hamster wheel: empty wire running wheel with flat crossed spokes on a bent wire stand.", [
        layer("Steel_wheel", "steel", wh, finish="painted"), layer("Steel", "steel", stand, finish="painted")], {"mount": "surface", "setting": ["home"], "parts": {"wheel": part(["Steel_wheel"], "spin", [0, cy, 0], [0, 0, 1])}}

# ------------------------------------------------------------------ cages
def tray(W, D, H, c, c2):
    t = [box("tub", [0, H*.40, 0], [W*.93, H*.80, D*.90], c, round=H*.18),
         box("lip", [0, H*.82, 0], [W, H*.32, D], c2, round=H*.10)]
    t.append(box("hollow", [0, H*.92, 0], [W*.88, H*1.50, D*.84], c, mode="sub", round=H*.1))
    return [grp("tray", t)]

def cage_wire(W, D, y0, y1, r, nx, nz, c, door=None):
    """Bars on four walls and the roof, each set one repeated bar."""
    x, z = W/2, D/2
    sx, sz = W/nx, D/nz
    sh = [grp("front_back", [rod("bar", [0, y0, z], [0, y1, z], r, c, mirror="z")], repeat=lin(nx+1, 1, 1, sx)),
          grp("sides", [rod("bar", [x, y0, 0], [x, y1, 0], r, c, mirror="x")], repeat=lin(1, 1, nz-1, 0, 0, sz)),
          grp("roof", [rod("bar", [0, y1, -z], [0, y1, z], r, c)], repeat=lin(nx//2+1, 1, 1, sx*2))]
    for i, y in enumerate((y0+(y1-y0)*.12, y0+(y1-y0)*.55, y1)):
        rr = r*1.35 if i == 2 else r
        sh += [rod(f"rail_f{i}", [-x, y, z], [x, y, z], rr, c, .5, mirror="z"), rod(f"rail_s{i}", [x, y, -z], [x, y, z], rr, c, .5, mirror="x")]
    for i, q in enumerate((-.5, -1/6, 1/6, .5)):
        sh.append(bent(f"arch{i}", [(q*W, y0, z), (q*W, y1, z), (q*W, y1, -z), (q*W, y0, -z)], r*1.7, c, f=r*5))
    sh.append(rod("roof_mid", [-x, y1, 0], [x, y1, 0], r*1.2, c))
    return sh

def bottle(x, y, z, k):
    """Empty drinking bottle outside the bars at +z."""
    bt = [shell("bottle", [[.012, 0], [.028, .018], [.029, .105], [.022, .118], [.012, .124]], .0045, "#dbe8ee")]
    cap = [lathe("cap", [0, 0, 0], [[.014, -.022], [.018, -.018], [.018, .004], [.013, .008]], "#2f7ac0"), rod("spout", [0, -.018, 0], [0, -.030, -.028], .0055, "#b8bcc0", .6),
           torus("clip", [0, .070, 0], .0295, .0045, "#2f7ac0"), rod("hold", [0, .070, -.028], [0, .070, -.040], .005, "#2f7ac0")]
    return grp("bottle_g", bt, at=[x, y, z], size=k), grp("cap_g", cap, at=[x, y, z], size=k)

@piece("hamster_cage")
def hamster_cage():
    # 46 x 30 x 33 cm
    BE, BE2, ST = "#d8c7a4", "#e6d8ba", "#c3c7ca"
    W, D, H = .46, .30, .095
    t = tray(W, D, H, BE, BE2)
    wires = cage_wire(.425, .262, .080, .325, .0025, 24, 14, ST)
    bt, cap = bottle(.130, .140, .163, 1.0)
    cap["children"].append(rod("arm", [0, .070, -.030], [0, .070, -.034], .006, "#2f7ac0"))
    cy = .150
    wh = wheel(cy, .068, .024, "#e8a93a", .0034, 22)
    wh += [rod(f"sp{i}", [0, cy, -.024], [.068*sn(a), cy+.068*cs(a), -.024], .005, "#c88a28") for i, a in enumerate((0, 120, 240))]
    wh = [grp("wheel", wh, at=[-.100, 0, .040])]
    st = [rod("axle", [-.100, cy, -.135], [-.100, cy, .018], .006, "#9aa0a6"), rod("post", [-.100, .085, -.131], [-.100, cy, -.131], .0055, "#9aa0a6")]
    floor = [bx("floorboard", -.19, .19, .016, .026, -.11, .11, "#c9a878", round=.003), rod("stand", [-.100, .02, -.131], [-.100, .09, -.131], .006, "#c9a878")]
    return "Hamster cage: beige plastic tray with a wire cage on arched ribs, a small running wheel inside and an empty drinking bottle on the front.", [
        layer("Plastic", "plastic", t+floor), layer("Steel", "steel", wires+st), layer("Steel_wheel", "steel", wh, finish="painted"), layer("Plastic_bottle", "plastic", [bt], rough=.1), layer("Plastic_cap", "plastic", [cap])], {
        "mount": "surface", "setting": ["home"], "parts": {"top": part(["Steel", "Plastic_bottle", "Plastic_cap"], "loose"), "wheel": part(["Steel_wheel"], "spin", [-.100, cy, .040], [0, 0, 1])}}

@piece("rabbit_cage")
def rabbit_cage():
    # indoor hutch 100 x 58 x 64 cm
    GY, GY2, ST = "#bdb6a8", "#d3cdc0", "#c3c7ca"
    W, D, H = 1.00, .58, .19
    t = tray(W, D, H, GY, GY2)
    wires = cage_wire(.93, .52, .160, .630, .0052, 24, 13, ST)
    bt, cap = bottle(.31, .29, .318, 1.7)
    hz = .285
    rack = [bx("top", -.405, -.225, .405, .430, hz-.01, hz+.055, "#8f969c", round=.006), bx("bottom", -.375, -.255, .205, .230, hz-.01, hz+.020, "#8f969c", round=.006)]
    rack += [rod(f"slat{i}", [-.390+i*.030, .418, hz+.046], [-.360+i*.018, .218, hz+.010], .0065, "#8f969c") for i in range(6)]
    rack += [rod("side", [-.398, .418, hz+.046], [-.370, .218, hz+.010], .009, "#8f969c"), rod("side2", [-.232, .418, hz+.046], [-.260, .218, hz+.010], .009, "#8f969c")]
    clips = [box(f"clip{i}", [x, .175, .288], [.035, .075, .022], "#8f969c", round=.007) for i, x in enumerate((-.14, .14))]
    floor = [bx("floorboard", -.42, .42, .034, .054, -.23, .23, "#cfc4ac", round=.006)]
    return "Rabbit cage: large grey plastic tray with a tall wire cage, an empty hay rack and an empty drinking bottle on the front.", [
        layer("Plastic", "plastic", t+floor+clips), layer("Steel", "steel", wires), layer("Plastic_rack", "plastic", rack), layer("Plastic_bottle", "plastic", [bt], rough=.1), layer("Plastic_cap", "plastic", [cap])], {
        "mount": "ground", "setting": ["home"], "parts": {"top": part(["Steel", "Plastic_rack", "Plastic_bottle", "Plastic_cap"], "loose")}}

# ------------------------------------------------------------------ bird perch
@piece("bird_perch")
def bird_perch():
    # table stand 36 x 28 cm, perch 36 cm wide, 42 cm high
    WD, WD2, FL, ST = "#d9ab73", "#c8975e", "#e8dcc4", "#c6cacd"
    base = [grp("tray", [bx("frame", -.18, .18, 0, .040, -.14, .14, WD, round=.004), bx("well", -.160, .160, .016, .1, -.120, .120, WD, mode="sub")]),
            bx("floor", -.162, .162, .012, .022, -.122, .122, FL)]
    post = [cyl("post", [0, .215, 0], .016, .40, WD, round=.003), cyl("collar", [0, .026, 0], .026, .014, WD2, round=.003),
            cyl("perch", [0, .405, .012], .0175, .36, WD, axis="x", round=.005),
            rod("arm", [-.125, .215, 0], [.125, .235, 0], .0085, WD2, .2)]
    cups = []
    for i, (x, y) in enumerate(((-.115, .180), (.115, .205))):
        cups.append(shell(f"cup{i}", [[.038, 0], [.045, .006], [.049, .050]], .0048, ST, at=(x, y, .020)))
        cups.append(torus(f"lip{i}", [x, y+.050, .020], .0485, .0042, ST))
        cups.append(rod(f"hang{i}", [x, y+.028, -.024], [x, y+.032, 0], .0055, ST))
    chain = [grp(f"link{i}", [torus("r", [0, 0, 0], .0135, .0032, ST, axis="z" if i % 2 == 0 else "x")], at=[-.055, .378-i*.0225, .012]) for i in range(4)]
    chain += [ball("bead", [-.055, .287, .012], .028, ST)]
    return "Bird perch: a wooden stand with a tray base, a post with a T perch, two steel feed cups and a hanging chain toy.", [
        layer("Wood", "lumber", base+post), layer("Steel", "stainless_steel", cups+chain)], {"mount": "surface", "setting": ["home"]}

# ------------------------------------------------------------------ litter box
@piece("litter_box")
def litter_box():
    # 50 x 38 x 14 cm, with its scoop
    BE, BE2, SC = "#cfc3b0", "#ece4d6", "#b7a692"
    def rr(n, w, d, y0, y1, r, c, **k):
        return grp(n, [bx("a", -w/2+r, w/2-r, y0, y1, -d/2, d/2, c), bx("b", -w/2, w/2, y0, y1, -d/2+r, d/2-r, c),
                       *[cyl(f"c{i}", [sx*(w/2-r), (y0+y1)/2, sz*(d/2-r)], r, y1-y0, c, round=0) for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))]], **k)
    def taper(n, w, d, y0, y1, r, c, grow, **k):
        g = rr(n, w, d, y0, y1, r, c)
        a = math.degrees(math.atan2(grow, y1-y0))
        for i, (at, rot) in enumerate((([w/2-grow, y0, 0], [0, 0, -a]), ([-w/2+grow, y0, 0], [0, 0, a]), ([0, y0, d/2-grow], [a, 0, 0]), ([0, y0, -d/2+grow], [-a, 0, 0]))):
            off = ([-.5, 0, 0], [.5, 0, 0], [0, 0, -.5], [0, 0, .5])[i]
            g["children"].append(grp(f"cut{i}", [box("s", off, [1, 1, 1], c)], at=P(*at), rotate=P(*rot), mode="intersect"))
        return grp(n, [g], **k)
    pan = [grp("pan", [taper("outer", .47, .35, 0, .125, .07, BE, .028), rr("rim", .50, .38, .112, .138, .085, BE2, blend=.008),
                       taper("inner", .444, .324, .016, .16, .062, BE, .028, mode="sub")])]
    # the scoop leans from the floor over the back right rim
    sc = [grp("blade", [bx("plate", -.052, .052, -.005, .005, -.07, .07, SC, round=.004),
                        bx("wall_l", -.056, -.046, -.004, .030, -.05, .07, SC, round=.004), bx("wall_r", .046, .056, -.004, .030, -.05, .07, SC, round=.004), bx("back", -.056, .056, -.004, .030, .062, .072, SC, round=.004),
                        *[bx(f"slot{i}", x-.006, x+.006, -.02, .02, -.052, .030, "#8c7c6a", mode="sub") for i, x in enumerate((-.027, 0, .027))]]),
          rod("neck", [0, .012, .066], [0, .030, .11], .012, SC, .8),
          grp("handle", [bx("h", -.018, .018, -.008, .008, -.07, .07, SC, round=.008), bx("eye", -.007, .007, -.03, .03, .030, .055, SC, mode="sub", round=.006)], at=[0, .030, .17])]
    tilt = 33
    z0 = .07*cs(tilt); y0 = .020+.07*sn(tilt)
    scoop = [grp("scoop", sc, at=[.085, round(y0, 4), .03], rotate=[-tilt, 150, 0])]
    return "Litter box: empty beige plastic pan with sloping sides and a wide rolled rim, its slotted scoop leaning inside.", [
        layer("Plastic", "plastic", pan), layer("Plastic_scoop", "plastic", scoop, rough=.45)], {"setting": ["home"], "parts": {"scoop": part(["Plastic_scoop"], "loose")}}

# ------------------------------------------------------------------ dog sweater
@piece("dog_sweater")
def dog_sweater():
    # for a small dog: 36 cm long, as it would sit on the dog: chest raised, two short sleeves
    RD, RD2, CR, GN = "#b0262c", "#8e1b22", "#efe3c8", "#47604a"
    a, b = (0, .120, -.135), (0, .175, .095)
    ang = math.degrees(math.atan2(b[1]-a[1], b[2]-a[2])); L_ = math.dist(a, b)
    def tube(n, prof, c, thick=.009, **k):
        inner = [[max(r-thick, .01), h] for r, h in prof]
        inner = [[inner[0][0], inner[0][1]-.04], *inner, [inner[-1][0], inner[-1][1]+.04]]
        return grp(n, [lathe("o", [0, 0, 0], prof, c), lathe("i", [0, 0, 0], inner, c, mode="sub")], **k)
    body = [tube("body", [[.092, -.004], [.100, .03], [.105, .11], [.108, .18], [.090, .235], [.064, .262]], RD),
            tube("hem", [[.096, -.014], [.100, .022]], RD2, .013)]
    rib = [bx(f"rib{i}", -.0035, .0035, -.03, .016, .086, .13, RD, mode="sub") for i in range(1)]
    body[1]["children"] += [grp(f"r{i}", [bx("s", -.0035, .0035, -.03, .03, .097, .13, RD)], rotate=[0, i*20, 0], mode="sub", blend=.003) for i in range(18)]
    def band(n, y0, y1, r0, r1, c): return tube(n, [[r0+.0025, y0], [r1+.0025, y1]], c, .008)
    body += [band("b1", .055, .072, .102, .1035, CR), band("b2", .085, .128, .1042, .1056, GN), band("b3", .141, .158, .1064, .1072, CR)]
    body += [grp(f"dia{i}", [box("d", [0, .1065, .108], [.019, .019, .008], CR, rotate=[0, 0, 45])], rotate=[0, i*30, 0]) for i in range(12)]
    collar = [tube("collar", [[.068, .252], [.063, .28], [.066, .315]], RD2, .012), torus("fold", [0, .312, 0], .063, .010, RD)]
    collar += [grp(f"cr{i}", [bx("s", -.0032, .0032, .26, .33, .0665, .09, RD)], rotate=[0, i*20, 0], mode="sub", blend=.003) for i in range(18)]
    collar = [grp("neck_g", collar)]
    trunk = grp("trunk", body+collar, at=P(*a), rotate=[round(90-ang, 2), 0, 0])
    sleeves = []
    for s in (-1, 1):
        top = (s*.055, .125, .045); end = (s*.070, .022, .085)
        d = [end[i]-top[i] for i in range(3)]; l = math.hypot(*d); u = [q/l for q in d]
        at_ = lambda t: [top[i]+u[i]*t for i in range(3)]
        sleeves.append(grp(f"sleeve{s}", [rod("o", at_(-.02), at_(l), .040, RD, .1), rod("cuff", at_(l-.028), at_(l+.008), .043, RD2, .15),
                                          rod("band", at_(l-.062), at_(l-.042), .042, CR, .1), rod("i", at_(-.06), at_(l+.05), .031, RD2, mode="sub")]))
    # the body's room is cut from the sleeves so they open into it
    hole = grp("room", [rod("core", [0, .120-.0, -.19], [0, .120+(.175-.120)*1.0, .095], .094, RD2)], mode="sub")
    sl = grp("sleeves", [*sleeves, hole], blend=.012)
    whole = [trunk, sl, bx("floor", -1, 1, -1, 0, -1, 1, RD, mode="sub")]
    return "Dog sweater: red knitted tube shaped as on a small dog, ribbed turtle collar and hem, two short sleeves with cuffs, broad cream and green bands with diamonds.", [
        layer("Wool", "wool", [yaw("turned", [grp("sweater", whole)], -38)], hollow=True)], {"setting": ["home"]}

# ------------------------------------------------------------------ dog in a sweater
@piece("dog_in_a_sweater")
def dog_in_a_sweater():
    # small terrier sitting, 42 cm to the ear tips
    tan, lt, dk, BLU, BLU2 = "#c99a62", "#ead3ac", "#8a5c36", "#3f6e9c", "#2f567e"
    core, cl, paws = D.sit(tan, w=1.0, hipw=.95, fr=1.05, pc=lt, neck=(4.55, .55, .95))
    hc = (0, 6.05, 1.0)
    head, face, eyes, P_ = D.dhead(tan, hc, s=1.30, m=.62, mr=(.55, .36), cheek=1.12, ez=27, el=11, er=.17, iris="#4a2a12")
    ears = D.flap("head_ear", P_(.62, .68, -.15), P_(1.17, .20, .50), .80, .22, dk, mid=P_(1.00, .96, .10))
    beard = [D.B("head_whisk", P_(.30, -.55, .98), (.68, .60, .66), lt, .28, mirror="x"),
             D.B("head_beard", P_(0, -.82, .82), (.82, .62, .72), lt, .3),
             D.T("head_brow", [(*P_(.20, .40, .80), .12), (*P_(.46, .46, .74), .11), (*P_(.68, .38, .62), .06)], "#dcb882", .16, mirror="x"),
             D.T("head_tuft", [(*P_(0, .76, .15), .34), (*P_(.06, .98, .32), .17)], tan, .3)]
    muz = patches("muzzle", head, [D.B("m", P_(0, -.55, 1.05), (1.55, 1.05, 1.35), lt)], lt, .02, blend=.08, only=["head_m", "head_j", "head_ch"])
    tail = [D.T("tail", [(0, 1.1, -2.3, .45), (.9, .60, -2.9, .50), (1.9, .50, -2.6, .34), (2.5, .60, -2.0, .10)], lt, .2)]
    chest = patches("socks", cl, [box("s", [0, .55, 1.4], [5, 1.7, 2.2], lt, round=.3)], lt, .025, blend=.15, only=["leg_f"])
    # the sweater: the skin of trunk and upper forelegs, grown, between the neck and the haunches
    trunk = [core[1], core[2]]
    front_legs = [x for x in cl if x["name"].startswith("leg_f")]
    skin_ = inflate(trunk+front_legs, .17, BLU)
    cut = [box("keep", [0, 3.85, .6], [6, 3.1, 4.6], BLU, rotate=[-14, 0, 0], round=.25)]
    coat_ = grp("sweater", [grp("skin", skin_), grp("cut", cut, mode="intersect")])
    ribs = [grp(f"ribs{i}", [box("r", [0, 0, 0], [.07, .80, 6], BLU2)], at=[x, 2.55, 0], mode="sub", blend=.05) for i, x in enumerate((-1.2, -.72, -.24, .24, .72, 1.2))]
    hem = grp("hem", [grp("skin", inflate(trunk, .23, BLU2)), grp("cut", [box("b", [0, 2.45, -.2], [6, .42, 5], BLU2, rotate=[-14, 0, 0], round=.1)], mode="intersect")])
    cuffs = [torus(f"cuff{s}", [s*.77, 2.35, 1.22], .52, .17, BLU2, rotate=[-22, 0, 0]) for s in (-1, 1)]
    neck = [torus("collar", [0, 4.70, .62], .98, .30, BLU, rotate=[18, 0, 0]), torus("collar2", [0, 4.98, .70], .90, .22, BLU, rotate=[18, 0, 0])]
    neck += [grp(f"nr{i}", [box("s", [0, 4.85, .66], [.07, .75, 3], BLU2)], mode="sub", blend=.05) for i in range(0)]
    about, out, tg = D.done("Small terrier sitting in a blue knitted sweater: folded ears, pale muzzle whiskers, brow tufts, bright eyes and a feathered tail.",
                            .42/8.0, core+head, [*core, *cl, *head, *beard, ears, *tail, muz, chest, *paws], P_(0, .66, 0), 2.4, skin=face, eyes=eyes,
                            extra=[("Wool", "wool", [coat_, hem, *cuffs, *neck], .95)])
    tg["depicts"] = "dog"
    return about, out, tg

run(__file__)
