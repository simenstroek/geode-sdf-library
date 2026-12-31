"""Grow sheet 33, rows 1-2: sports things and string instruments, grand piano, keyboard.
  python tools/designs/gr_33a.py [id ...]"""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

# ---------------------------------------------------------------- outlines and string-instrument parts
def curve(pts, m=3):
    """Smooth (y, halfwidth ...) rows through control rows (Catmull-Rom, m steps per span)."""
    q = [[2*a-b for a, b in zip(pts[0], pts[1])], *pts, [2*a-b for a, b in zip(pts[-1], pts[-2])]]; out = []
    for i in range(1, len(q)-2):
        a, b, c, d = q[i-1:i+3]
        for k in range(m):
            t = k/m
            out.append([.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in range(len(b))])
    return out+[list(pts[-1])]
def strip(n, rows, z0, z1, c, eps=.0008, **k):
    """Plate of any outline that has one left and one right edge per height: rows [(y, xl, xr)], y rising."""
    kids = []
    for i, ((y0, l0, r0), (y1, l1, r1)) in enumerate(zip(rows, rows[1:])):
        h = y1-y0
        if h < 1e-5: continue
        f = min(eps/h, .2)
        kids.append(poly(f"s{i}", [(l0-(l1-l0)*f, y0-h*f), (r0-(r1-r0)*f, y0-h*f), (r1+(r1-r0)*f, y1+h*f), (l1+(l1-l0)*f, y1+h*f)], z0, z1, c))
    return grp(n, kids, **k)
def rows_of(sections, L, W, y0, grow=0, m=3):
    """Symmetric body rows from sections of (height fraction, width fraction); sharp corners between sections."""
    out = []
    for s in sections:
        for y, w in curve(s, m):
            yy = min(max(y0+y*L, y0-grow), y0+L+grow); ww = max(w*W+grow, .004)
            out.append((yy, -ww, ww))
    out = [(y0-grow, out[0][1], out[0][2])]+out[1:-1]+[(y0+L+grow, out[-1][1], out[-1][2])]
    keep = [out[0]]
    for r in out[1:]:
        if r[0] > keep[-1][0]+1e-4: keep.append(r)
    return keep
def hollow_body(sec, L, W, y0, d, wall, side, top, dark="#2a170c", arch=0, m=3):
    """Ribs, back and top of a hollow body from z=-d to +d; top plate in its own colour, edges a little proud."""
    o = rows_of(sec, L, W, y0, m=m); inner = rows_of(sec, L-2*wall, W-wall, y0+wall, m=1 if m < 3 else 2)
    g = [strip("ribs", o, -d, d-.004, side), strip("plate", rows_of(sec, L, W, y0, grow=.0025, m=m), d-.006, d, top),
         strip("back_edge", rows_of(sec, L, W, y0, grow=.0025, m=m), -d-.002, -d+.006, side)]
    g += [strip("cavity", inner, -d+wall, d-.008, dark, mode="sub")]
    if arch:
        g.append(grp("arch", [strip("a", rows_of(sec, L*.86, W*.82, y0+L*.07, m=2), d-.002, d+arch, top),
                              ball("dome", [0, y0+L*.47, d-.002], [W*2.1, L*1.04, arch*2.1], top, mode="intersect")]))
    return grp("body", g)
def strings(n, pts, r, c):
    """Strings: each a list of points; straight runs."""
    return grp(n, [rod(f"st{i}_{j}", a, b, r, c, round_=1) for i, p in enumerate(pts) for j, (a, b) in enumerate(zip(p, p[1:]))])
def spread(k, w): return [(-.5+i/(k-1))*w for i in range(k)]
def fretboard(y0, y1, w0, w1, z0, z1, scale_top, scale, nfret, board, wire, th):
    """Board from y0 to y1 (width w0 to w1) with frets placed from the nut at scale_top."""
    fb = strip("board", [(y0, -w0/2, w0/2), (y1, -w1/2, w1/2)], z0, z1, board)
    frets = []
    for i in range(1, nfret+1):
        y = scale_top-scale*(1-2**(-i/12))
        if y < y0+th: break
        w = w0+(w1-w0)*(y-y0)/(y1-y0)
        frets.append(bx(f"fret{i}", -w/2, w/2, y-th/2, y+th/2, z1-.001, z1+.0016, wire))
    return fb, frets
def head_flat(y0, h, w0, w1, z0, z1, c, pegs, side, knob, L, corner=.012):
    """Flat headstock with tuners: pegs per side ("both") or all on the left."""
    hd = strip("head", [(y0, -w0/2, w0/2), (y0+h*.25, -w1*.5, w1*.5), (y0+h*.85, -w1*.55, w1*.55), (y0+h, -w1*.35, w1*.35)], z0, z1, c)
    posts, keys = [], []
    n = pegs if side == "left" else pegs//2
    for s in ((-1,) if side == "left" else (-1, 1)):
        for i in range(n):
            y = y0+h*(.3+.55*i/max(n-1, 1))
            posts += [rod(f"shaft{s}{i}", (s*w1*.3, y, (z0+z1)/2), (s*(w1*.5+L*.022), y, (z0+z1)/2), L*.0055, knob),
                      ball(f"key{s}{i}", [s*(w1*.5+L*.028), y, (z0+z1)/2], [L*.02, L*.026, L*.014], knob),
                      cyl(f"post{s}{i}", [s*w1*.25, y, z1+.002], L*.006, .012, knob, axis="z", round=.3)]
    return hd, posts
def rosette(y, r, z, dark, ringc):
    return (cyl("hole", [0, y, z], r, .03, dark, axis="z", mode="sub"), torus("rose", [0, y, z+.0005], r*1.22, r*.11, ringc, axis="z"))
def fhole(n, pts, z, r, c="#1c0d05"):
    g = [rod(f"f{i}", (a[0], a[1], z), (b[0], b[1], z), r*.62, c, round_=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    g += [cyl("eye_a", [*pts[0], z], r*1.25, r*2, c, axis="z"), cyl("eye_b", [*pts[-1], z], r*1.45, r*2, c, axis="z")]
    return grp(n, g)

# ---------------------------------------------------------------- bowed instruments
VIOL = [[(0, .25), (.025, .62), (.09, .91), (.19, 1.0), (.29, .95), (.355, .86)],
        [(.355, .90), (.385, .70), (.45, .60), (.53, .60), (.59, .67), (.635, .85)],
        [(.635, .76), (.70, .80), (.80, .83), (.89, .76), (.955, .55), (1.0, .2)]]
BASS = [[(0, .34), (.035, .70), (.11, .93), (.19, 1.0), (.28, .96), (.36, .84)],
        [(.36, .88), (.40, .65), (.47, .57), (.55, .58), (.615, .80)],
        [(.615, .74), (.70, .75), (.79, .68), (.88, .55), (.95, .40), (1.0, .2)]]

def scroll(y, z, R, c, dk):
    return grp("scroll", [cyl("disc", [0, y, z], R, R*1.25, c, axis="x", round=.3),
                          grp("turn", [torus("g", [R*.64, y, z], R*.6, R*.13, dk, axis="x")], mode="sub", mirror="x"),
                          cyl("eye", [0, y, z], R*.3, R*1.7, c, axis="x", round=.5)])

def bowed(sec, y0, L, W, d, total, side, top, dk, pin, gears):
    """Body, neck, pegbox and scroll, f-holes, fingerboard, tailpiece, bridge and four strings."""
    u = L/.41; byb = y0+L*.43; top_y = y0+L
    nut = top_y+L*.40; sy = total-L*.043
    wood = [hollow_body(sec, L, W, y0, d, .008*u, side, top, arch=0 if gears else .014*u, m=2 if gears else 3)]
    fx, fz = W*.50, d+(.001 if gears else .008*u)
    for s in (-1, 1):
        wood.append(fhole(f"fhole{s}", [(s*fx*.72, y0+L*.54), (s*fx*.93, y0+L*.50), (s*fx*.96, y0+L*.43), (s*fx*1.12, y0+L*.37), (s*fx*1.36, y0+L*.36)], fz, (.0085 if gears else .0068)*u) | {"mode": "sub"})
    wn = .034*u
    wood += [rod("neck", (0, top_y-.02*u, d*.55), (0, nut, d+.012*u), .016*u, side),
             strip("neck_slab", [(top_y-.035*u, -wn*.55, wn*.55), (nut, -wn*.42, wn*.42)], d*.5, d+.02*u, side),
             bx("heel", -wn*.55, wn*.55, top_y-.045*u, top_y+.012*u, -d, d, side, round=.2),
             grp("pegbox", [strip("b", [(nut, -wn*.45, wn*.45), (sy-.015*u, -wn*.4, wn*.4)], d-.012*u, d+.024*u, side),
                            strip("slot", [(nut+.012*u, -wn*.17, wn*.17), (sy-.035*u, -wn*.15, wn*.15)], d+.004*u, d+.06*u, "#2a1409", mode="sub")]),
             scroll(sy+.004*u, d+.004*u, L*.043, side, dk)]
    zt = d+.014*u
    zfn, zf0 = d+.031*u, d+.047*u
    fb_y0 = y0+L*.56
    dark = [poly("fingerboard", [(-wn*.72, fb_y0), (wn*.72, fb_y0), (wn*.45, nut), (-wn*.45, nut)], zfn-.007*u, zf0-.012*u, "#1f1a19"),
            bx("board_root", -wn*.3, wn*.3, top_y-.02*u, nut, d+.015*u, zfn-.004*u, "#1f1a19"),
            bx("board_foot", -wn*.3, wn*.3, fb_y0+.01*u, top_y, d, zfn-.004*u, "#14100f"),
            bx("nut", -wn*.48, wn*.48, nut-.004*u, nut+.006*u, d+.02*u, zf0-.008*u, "#14100f"),
            poly("tail", [(-.012*u, y0+L*.10), (.012*u, y0+L*.10), (.029*u, y0+L*.30), (-.029*u, y0+L*.30)], zt, zt+.012*u, "#1f1a19"),
            rod("tail_gut", (0, y0+L*.11, zt+.004*u), (0, y0+.004*u, d+.006*u), .005*u, "#14100f"),
            bx("saddle", -.022*u, .022*u, y0-.004*u, y0+.012*u, d*.4, d+.006*u, "#14100f")]
    bz = zf0+.012*u
    ivory = [grp("bridge", [poly("b", [(-wn*.85, byb-.005*u), (wn*.85, byb-.005*u), (wn*.85, byb+.005*u), (-wn*.85, byb+.005*u)], d, bz, "#e2c48c"),
                            cyl("heart", [0, byb, d+.026*u], .007*u, .03*u, "#e2c48c", axis="y", mode="sub")])]
    st = []
    for i, x in enumerate(spread(4, 1)):
        st.append([(x*.046*u, y0+L*.29, zt+.015*u), (x*.05*u, byb, bz+.002*u-abs(x)*.008*u), (x*.022*u, nut, zf0-.006*u), (x*.014*u, nut+.02*u+i*.012*u, d+.01*u)])
    steel = [strings("strings", st, .0027*total*.95, "#dfe3e8")]
    pegs = []
    for i, (s, t) in enumerate(((1, .14), (-1, .34), (1, .56), (-1, .76))):
        y = nut+(sy-.04*u-nut)*t+.006*u; z = d+.008*u
        if gears:
            steel += [bx(f"plate{i}", s*wn*.35, s*wn*.55, y-.016*u, y+.016*u, z-.010*u, z+.012*u, "#b9a06a")] if s > 0 else [bx(f"plate{i}", -wn*.55, -wn*.35, y-.016*u, y+.016*u, z-.010*u, z+.012*u, "#b9a06a")]
            steel += [rod(f"shaft{i}", (0, y, z), (s*.052*u, y, z), .0042*u, "#c9ccd0"), ball(f"key{i}", [s*.058*u, y, z], [.02*u, .028*u, .01*u], "#c9ccd0")]
        else:
            pegs += [rod(f"shaft{i}", (0, y, z), (s*.046*u, y, z), .0055*u, "#1f1a19"), ball(f"head{i}", [s*.054*u, y, z], [.019*u, .030*u, .019*u], "#1f1a19")]
    steel.append(grp("tuners", [bx("t", x-.0032*u, x+.0032*u, y0+L*.262, y0+L*.29, zt+.008*u, zt+.019*u, "#d5d9de", round=.3) for x in spread(4, .034*u)]))
    return wood, dark+pegs, ivory, steel

@piece("viola")
def viola():
    # viola 66 cm: body 41 cm, stands on its end button; chin rest on the lower left, deep ribs
    wood, dark, ivory, steel = bowed(VIOL, .016, .41, .122, .022, .66, "#ad5a24", "#d07c34", "#8a3f14", False, False)
    dark += [cyl("endpin", [0, .012, 0], .011, .026, "#1f1a19", round=.3),
             grp("chin", [ball("pad", [-.058, .062, .040], [.085, .056, .03], "#1f1a19"), ball("dish", [-.058, .066, .060], [.062, .038, .024], "#14100f", mode="sub")]),
             bx("clamp", -.074, -.052, .022, .06, -.028, .04, "#1f1a19", round=.3)]
    return "Viola 66 cm standing on its end button: waisted body with corners, arched top, f-holes, bridge, four strings, ebony fingerboard, pegbox, scroll and chin rest", [
        layer("Wood", "wood", wood+ivory, finish="varnished", hollow=True), layer("Wood_dark", "wood", dark, rough=.4, finish="polished"), layer("Steel", "steel", steel)]

@piece("double_bass")
def double_bass():
    # double bass 1.82 m: body 1.12 m with sloping shoulders, long end pin, machine tuners
    wood, dark, ivory, steel = bowed(BASS, .19, 1.10, .335, .098, 1.82, "#a44d1e", "#c4682a", "#7a3410", True, True)
    dark += [cyl("socket", [0, .175, 0], .032, .05, "#1f1a19", round=.3)]
    steel += [rod("pin", (0, .02, 0), (0, .17, 0), .012, "#c9ccd0"), lathe("tip", [0, .025, 0], [[.004, -.025], [.022, .0], [.018, .012]], "#2a2a2c")]
    return "Double bass 1.8 m on its end pin: sloping shoulders, corners, deep ribs, f-holes, tall bridge, four strings, scroll with machine tuners", [
        layer("Wood", "wood", wood+ivory, finish="varnished", hollow=True), layer("Wood_dark", "wood", dark, rough=.4), layer("Steel", "steel", steel)]

# ---------------------------------------------------------------- plucked instruments
UKE = [[(0, .35), (.04, .72), (.12, .94), (.24, 1.0), (.37, .92), (.48, .75), (.57, .66), (.66, .69), (.76, .77), (.86, .76), (.94, .64), (.98, .45), (1.0, .28)]]

@piece("ukulele")
def ukulele():
    # soprano/concert ukulele 56 cm: figure eight body 25 cm, round sound hole, 4 strings
    L, W, y0, d = .25, .09, 0, .032; C, T, D = "#a85c2e", "#cf8246", "#5a3018"
    body = hollow_body(UKE, L, W, y0, d, .006, C, T); hole, rose = rosette(.163, .027, d, "#22120a", "#e3c690")
    body["children"].append(hole)
    top = .445
    wood = [body, rose, strip("neck", [(.232, -.021, .021), (top, -.017, .017)], d-.018, d+.006, C), bx("heel", -.02, .02, .222, .262, -d*.8, d, C, round=.25)]
    hd, pegs = head_flat(top-.004, .112, .034, .056, d-.008, d+.008, C, 4, "both", "#e8e4da", .56)
    wood.append(hd)
    fb, frets = fretboard(.195, top, .046, .034, d+.004, d+.011, top, .36, 14, D, "#cfd2d6", .0032)
    dark = [fb, bx("bridge", -.045, .045, .062, .084, d-.001, d+.010, D, round=.2), bx("saddle", -.028, .028, .073, .079, d+.008, d+.016, "#eee6d2"), bx("nut", -.018, .018, top-.003, top+.005, d+.008, d+.015, "#eee6d2")]
    st = [[(x*.04, .072, d+.016), (x*.027, top+.001, d+.016), (x*.040, top+.035+(.028 if abs(x) < .3 else 0), d+.012)] for x in spread(4, 1)]
    return "Ukulele 56 cm: small waisted hollow body, rosette sound hole, bridge, fretted neck, flat headstock with four white tuners", [
        layer("Wood", "wood", wood, finish="varnished", hollow=True), layer("Wood_dark", "wood", dark+frets, rough=.45),
        layer("Steel", "steel", [strings("strings", st, .0017, "#e8e6e0"), grp("tuners", pegs)])]

MANDO = [[(0, .28), (.04, .66), (.13, .92), (.27, 1.0), (.42, .96), (.56, .82), (.70, .62), (.83, .43), (.93, .30), (1.0, .22)]]

@piece("mandolin")
def mandolin():
    # A-style mandolin 68 cm: teardrop body 32 cm, oval hole and f-holes, 8 strings in pairs
    L, W, y0, d = .32, .135, 0, .026; C, T, D = "#a85a24", "#eaaa50", "#5a3018"
    body = hollow_body(MANDO, L, W, y0, d, .007, C, T, arch=.009)
    body["children"] += [cyl("hole", [0, .208, d], .033, .06, "#22120a", axis="z", mode="sub"),
                         fhole("f_l", [(-.052, .226), (-.07, .213), (-.078, .185), (-.096, .158), (-.106, .146)], d+.008, .0052) | {"mode": "sub"},
                         fhole("f_r", [(.104, .146), (.09, .132), (.082, .11), (.066, .09)], d+.008, .0052) | {"mode": "sub"}]
    # amber rim shading
    rim = grp("rim", [strip("o", rows_of(MANDO, L, W, y0, grow=.001), d-.005, d+.002, "#9d551f"), strip("i", rows_of(MANDO, L-.028, W-.014, .014), d-.02, d+.02, "#9d551f", mode="sub")])
    top = .545
    wood = [body, rim, torus("rose", [0, .208, d+.0085], .040, .004, "#efe0b8", axis="z"),
            strip("neck", [(.30, -.024, .024), (top, -.019, .019)], d-.016, d+.009, C), bx("heel", -.022, .022, .285, .325, -d, d, C, round=.2)]
    hd, pegs = head_flat(top-.004, .135, .038, .068, d-.006, d+.012, D, 8, "both", "#eeeae0", .68)
    wood.append(hd)
    fb, frets = fretboard(.245, top, .050, .038, d+.008, d+.017, top, .36, 17, D, "#cfd2d6", .0034)
    dark = [fb, bx("bridge_foot", -.05, .05, .104, .116, d+.004, d+.014, "#201512", round=.2), bx("bridge", -.026, .026, .106, .114, d+.01, d+.022, "#201512"),
            bx("nut", -.021, .021, top-.003, top+.005, d+.014, d+.022, "#eee6d2")]
    guard = [poly("guard", [(.036, .128), (.092, .14), (.098, .19), (.066, .215), (.042, .19)], d+.009, d+.014, "#7a2a20")]
    st = [[(x*.040+s*.0024, .036, d+.022), (x*.04+s*.0024, .110, d+.025), (x*.03+s*.0019, top, d+.022), (x*.04+s*.003, top+.04+.022*(1.5-abs(x*3))+s*.006, d+.015)] for x in spread(4, 1) for s in (-1, 1)]
    steel = [strings("strings", st, .0011, "#d8dade"), poly("tailpiece", [(-.016, .012), (.016, .012), (.032, .060), (-.032, .060)], d+.005, d+.02, "#c5c9ce"), grp("tuners", pegs)]
    return "Mandolin 68 cm: teardrop arched hollow body with oval hole and f-holes, pickguard, bridge, tailpiece, eight strings, eight tuners", [
        layer("Wood", "wood", wood, finish="varnished", hollow=True), layer("Wood_dark", "wood", dark+frets, rough=.45), layer("Plastic", "plastic", guard), layer("Steel", "steel", steel)]

@piece("balalaika")
def balalaika():
    # prima balalaika 69 cm: triangular body 44 cm wide, 3 strings, small round hole
    d = .036; C, T, D = "#9c4a22", "#eaa84a", "#4e2a15"; H = .37
    tri = lambda g: [(0+g*0, -.22+g*1.9, .22-g*1.9), (.012, -.222+g*1.7, .222-g*1.7), (H-.01, -.027+g*.5, .027-g*.5), (H, -.022+g*.4, .022-g*.4)]
    body = [strip("ribs", tri(0), -d*.6, d-.004, C), strip("top", tri(0), d-.006, d, T),
            strip("cavity", [(.012, -.19, .19), (H-.05, -.035, .035)], -d*.6+.008, d-.008, "#2a170c", mode="sub"),
            cyl("hole", [0, .185, d], .024, .04, "#22120a", axis="z", mode="sub")]
    back = [poly("keel", [(-.15, .03), (.15, .03), (.02, .28), (-.02, .28)], -d, -d*.55, "#8f421c")]
    wings = grp("wings", [poly("wing_l", [(-.221, 0), (-.155, 0), (-.175, .085)], d-.003, d+.0018, C), poly("wing_r", [(.155, 0), (.221, 0), (.175, .085)], d-.003, d+.0018, C)])
    top = .575
    wood = [grp("body", body), grp("back", back), wings, torus("rose", [0, .185, d+.0005], .031, .0035, D, axis="z"),
            strip("neck", [(H-.03, -.023, .023), (top, -.018, .018)], d-.020, d+.008, C)]
    hd, pegs = head_flat(top-.004, .118, .036, .058, d-.006, d+.010, C, 6, "both", "#e8e4da", .69)
    wood.append(hd)
    fb, frets = fretboard(.225, top, .047, .036, d+.006, d+.014, top, .43, 17, D, "#cfd2d6", .0032)
    dark = [fb, bx("bridge", -.038, .038, .079, .089, d-.001, d+.018, "#201512"), bx("saddle", -.03, .03, .012, .03, d-.002, d+.008, D),
            bx("nut", -.02, .02, top-.003, top+.005, d+.012, d+.02, "#eee6d2")]
    st = [[(x*.022, .022, d+.01), (x*.03, .084, d+.021), (x*.022, top, d+.019), (x*.04, top+.05+.02*abs(x), d+.012)] for x in spread(3, 1)]
    return "Balalaika 69 cm: triangular body with darker corner wings, round sound hole, bridge, three strings, fretted neck and headstock", [
        layer("Wood", "wood", wood, finish="varnished", hollow=True), layer("Wood_dark", "wood", dark+frets, rough=.45),
        layer("Steel", "steel", [strings("strings", st, .0021, "#dfe3e8"), grp("tuners", pegs)])]

PEAR = [(0, .045), (.012, .085), (.045, .125), (.10, .153), (.16, .162), (.22, .152), (.29, .122), (.36, .083), (.42, .052), (.455, .040)]

@piece("lute")
def lute():
    # renaissance lute 75 cm: pear top, deep half round back of staves, rose, bent back pegbox
    C, T, D, B = "#b06a36", "#ecca8a", "#5a341c", "#8a4a26"; top = .645
    prof = [P(r, y) for y, r in PEAR]
    inner = [P(max(r-.008, .004), y) for y, r in [(.012, .085), *PEAR[2:-1], (.44, .042)]]
    bowl = grp("bowl", [lathe("back", [0, 0, 0], prof, C),
                        grp("staves", [bx("line", -.0012, .0012, -.02, .5, -.3, -.02, B)], mode="seam", blend=.003),
                        grp("staves2", [grp("a", [bx("line", -.0012, .0012, -.02, .5, -.3, -.02, B)], rotate=[0, a, 0]) for a in (-52, -26, 26, 52)], mode="seam", blend=.003),
                        bx("front_cut", -.3, .3, -.05, .6, -.3, 0, T, mode="intersect"),
                        lathe("cavity", [0, 0, 0], inner, "#2a170c", mode="sub"),
                        ])
    face = grp("face", [lathe("plate", [0, 0, 0], prof, T), bx("slab", -.3, .3, -.05, .6, -.004, .006, T, mode="intersect"),
                        cyl("rose_hole", [0, .225, 0], .043, .05, "#22120a", axis="z", mode="sub")])
    rose = grp("rose", [torus("r1", [0, .225, .006], .048, .0038, D, axis="z"), torus("r2", [0, .225, .003], .024, .0034, "#b98a4e", axis="z"),
                        grp("spokes", [bx("s", -.0024, .0024, -.045, .045, -.002, .004, "#b98a4e")], at=[0, .225, 0]),
                        grp("spokes2", [bx("s", -.0024, .0024, -.045, .045, -.002, .004, "#b98a4e")], at=[0, .225, 0], rotate=[0, 0, 60]),
                        grp("spokes3", [bx("s", -.0024, .0024, -.045, .045, -.002, .004, "#b98a4e")], at=[0, .225, 0], rotate=[0, 0, -60])])
    wood = [bowl, face, rose, strip("neck", [(.42, -.048, .048), (top, -.040, .040)], -.028, .008, C)]
    # pegbox bent back from the nut
    box_ = grp("pegbox", [bx("cheeks", -.030, .030, -.012, .014, -.155, .012, C, round=.15), bx("slot", -.015, .015, -.03, .03, -.14, -.01, "#2a170c", mode="sub"),
                          bx("tip", -.033, .033, -.015, .017, -.17, -.145, D, round=.25)], at=[0, top+.004, -.006], rotate=[14, 0, 0])
    wood.append(box_)
    pegs = grp("pegs", [grp(f"peg{i}{s}", [rod("shaft", (0, 0, 0), (s*.056, 0, 0), .0048, D), ball("head", [s*.062, 0, 0], [.014, .026, .016], D)], at=[0, 0, -.026-i*.025-(s > 0)*.012]) for i in range(5) for s in (-1, 1)],
               at=[0, top+.004, -.006], rotate=[14, 0, 0])
    fb, frets = fretboard(.415, top, .086, .070, .002, .013, top, .57, 9, D, "#d8c9a8", .0042)
    dark = [fb, bx("bridge", -.075, .075, .078, .094, .003, .017, D, round=.3), bx("nut", -.037, .037, top-.003, top+.006, .008, .02, "#eee6d2"), pegs]
    st = [[(x*.062, .086, .020), (x*.056, top, .019), (x*.04, top+.002, -.02-.02*i)] for i, x in enumerate(spread(8, 1))]
    return "Lute 76 cm: pear shaped top with a fretwork rose, deep round back of staves, wide fretted neck, pegbox bent back with ten pegs, eight strings", [
        layer("Wood", "wood", wood, finish="varnished", hollow=True), layer("Wood_dark", "wood", dark+frets, rough=.45), layer("Rope", "rope", [strings("strings", st, .0021, "#efe8d6")])]

@piece("sitar")
def sitar():
    # sitar 1.22 m: round gourd body 36 cm, wide long hollow neck, upper gourd behind, arched frets, side pegs
    C, T, D, I = "#aa5e2e", "#c2753a", "#6e381a", "#f2e8cc"
    prof = [[.04, .0], [.11, .02], [.160, .065], [.180, .135], [.170, .205], [.135, .265], [.085, .315], [.052, .36], [.048, .39]]
    gourd = grp("gourd", [lathe("back", [0, 0, 0], prof, C), bx("cut", -.3, .3, -.05, .5, -.14, .045, T, mode="intersect"),
                          lathe("cavity", [0, 0, 0], [[max(r-.012, .004), min(max(y, .014), .376)] for r, y in prof], "#2a170c", mode="sub")])
    face = grp("face", [lathe("plate", [0, 0, 0], prof, T), bx("slab", -.3, .3, -.05, .5, .040, .052, T, mode="intersect")])
    rim = grp("rim", [lathe("o", [0, 0, 0], prof, I), bx("slab", -.3, .3, -.05, .5, .038, .048, I, mode="intersect"),
                      lathe("i", [0, 0, 0], [[max(r-.010, .002), y+.008] for r, y in prof], I, mode="sub")])
    def flower(n, x, y, r): return grp(n, [ball("petal", [0, 0, 0], [r*.8, r*.8, .008], I, repeat=rad(5, r*.62, "z")), ball("eye", [0, 0, 0], [r*.6, r*.6, .01], D)], at=[x, y, .053])
    inlay = [flower("fl1", -.105, .15, .026), flower("fl2", .105, .15, .026), flower("fl3", -.07, .065, .02), flower("fl4", .07, .065, .02), flower("fl5", 0, .29, .018)]
    neck = [grp("neck", [bx("n", -.047, .047, .33, 1.13, -.035, .06, C, round=.35), bx("plate_", -.041, .041, .33, 1.12, .052, .064, D)]),
            bx("edge", .040, .047, .33, 1.13, .052, .066, I, mirror="x"),
            grp("head", [bx("h", -.05, .05, 1.12, 1.215, -.03, .055, C, round=.3), bx("cap", -.038, .038, 1.195, 1.222, -.036, .061, D, round=.3),
                         bx("slot", -.022, .022, 1.13, 1.19, .02, .1, "#2a170c", mode="sub")]),
            bx("collar", -.052, .052, 1.105, 1.125, -.04, .07, I, round=.2)]
    top_gourd = [ball("toomba", [0, 1.02, -.115], [.20, .19, .17], C), cyl("stem", [0, 1.02, -.04], .03, .06, D, axis="z")]
    frets = [torus(f"fret{i}", [0, .0, 0], .05, .0055, "#d9d5c8", axis="y") for i in range(0)]
    for i in range(1, 19):
        y = 1.09-.90*(1-2**(-i/12.6))
        if y < .40: break
        frets.append(bent(f"fret{i}", [(-.046, y, .058), (-.03, y, .082), (.03, y, .082), (.046, y, .058)], .0055, "#d9d5c8", f=.02, seg=2))
    pegs = []
    for i in range(8):
        y = .60+i*.062
        pegs += [rod(f"side{i}", (-.035, y, .02), (-.092, y, .02), .0065, D), ball(f"knob{i}", [-.098, y, .02], [.022, .026, .026], D)]
    for i, (s, y) in enumerate(((1, 1.14), (-1, 1.16), (1, 1.19))):
        pegs += [rod(f"main{i}", (0, y, .015), (s*.092, y, .015), .0085, D), ball(f"mknob{i}", [s*.10, y, .015], [.028, .034, .034], D)]
    bridge = [bx("bridge", -.045, .045, .125, .150, .046, .09, I, round=.2), bx("tail", -.022, .022, .018, .05, .044, .064, I, round=.3)]
    st = [[(x*.04, .035, .066), (x*.066, .14, .094), (x*.066, 1.108, .092), (x*.03, 1.135+.008*i, .045)] for i, x in enumerate(spread(5, 1))]
    return "Sitar 1.22 m: gourd body with flower inlays, wide neck with arched metal frets, small second gourd behind the top, eight side pegs and three main pegs, five strings", [
        layer("Wood", "wood", [gourd, face, *neck, *top_gourd, *pegs], finish="varnished", hollow=True), layer("Bone", "bone", [rim, *inlay, *bridge], rough=.4),
        layer("Steel", "steel", [strings("strings", st, .0016, "#dfe3e8"), grp("frets", frets)])]

@piece("bass_guitar")
def bass_guitar():
    # electric bass 1.16 m: offset solid body with two horns, sunburst, cream guard, 4 strings, 4 tuners on the left
    d = .022; EDGE, AMB, NK, FB, CR, CH = "#4a1d0c", "#c8772a", "#d9ab66", "#5a3420", "#efe8d2", "#d3d7dc"
    def parts_of(g, z0, z1, c, n):
        lower = curve([(0.0+g, -.06+g, .05-g), (.012+g, -.125+g, .11-g), (.05+g, -.162+g, .15-g), (.11+g, -.165+g, .163-g), (.165, -.14+g, .150-g), (.215, -.118+g, .118-g), (.26, -.122+g, .112-g), (.30, -.135+g, .122-g), (.335-g, -.138+g, .128-g)], 2)
        horn_l = curve([(.33-g, -.138+g, -.03), (.375, -.137+g, -.062-g), (.42, -.130+g, -.082-g), (.458-g*1.5, -.108+g*.5, -.096-g*.3)], 3)
        horn_r = curve([(.33-g, .025, .128-g), (.355, .046+g, .124-g), (.385-g, .082+g, .112-g), (.40-g, .098, .104-g*.5)], 3)
        return grp(n, [strip("lower", lower, z0, z1, c), strip("horn_l", horn_l, z0, z1, c), strip("horn_r", horn_r, z0, z1, c)])
    body = [parts_of(0, -d, d-.002, EDGE, "slab"), parts_of(.016, d-.006, d+.001, "#96461a", "burst_mid"), parts_of(.032, d-.006, d+.002, AMB, "burst")]
    top = .99
    neck = [strip("neck", [(.29, -.033, .033), (top, -.022, .022)], -.006, d+.012, NK)]
    hy = top-.004
    head = strip("head", [(hy, -.022, .022), (hy+.04, -.044, .030), (hy+.10, -.040, .040), (hy+.135, -.026, .050), (hy+.17, -.004, .048)], d-.012, d+.012, NK)
    neck.append(head)
    fb, frets = fretboard(.33, top, .064, .044, d+.010, d+.020, top, .86, 20, FB, "#d8dade", .006)
    dots = grp("dots", [cyl(f"dot{i}", [0, top-.86*((1-2**(-(i-1)/12))+(1-2**(-i/12)))/2, d+.02], .007, .003, CR, axis="z") for i in (3, 5, 7, 9, 12)])
    guard = [grp("guard", [poly("g1", [(-.10, .11), (.035, .075), (.052, .24), (-.078, .27)], d, d+.006, CR), poly("g2", [(-.078, .25), (-.034, .25), (-.034, .345), (-.105, .405)], d, d+.006, CR),
                           poly("g3", [(.02, .08), (.115, .085), (.085, .155), (.035, .20)], d, d+.006, CR)])]
    black = [bx("pickup_a", -.055, .004, .192, .220, d+.004, d+.018, "#1c1a1b", round=.35), bx("pickup_b", -.006, .053, .166, .194, d+.004, d+.018, "#1c1a1b", round=.35),
             grp("knobs", [cyl("k", [0, 0, d+.013], .016, .018, "#1c1a1b", axis="z", round=.25)], at=[.072, .105, 0]),
             cyl("k2", [.100, .083, d+.013], .016, .018, "#1c1a1b", axis="z", round=.25), cyl("k3", [.124, .061, d+.013], .016, .018, "#1c1a1b", axis="z", round=.25)]
    chrome = [bx("bridge", -.046, .046, .060, .108, d, d+.012, CH, round=.2), grp("saddles", [bx("s", x-.007, x+.007, .085, .103, d+.008, d+.026, CH, round=.3) for x in spread(4, .066)]),
              ball("strap", [0, .004, 0], [.018, .018, .018], CH)]
    for i in range(4):
        y = hy+.055+i*.031; x = -.040+i*.006
        chrome += [rod(f"shaft{i}", (x+.02, y, d), (x-.028, y, d), .007, CH), ball(f"key{i}", [x-.035, y, d], [.022, .026, .016], CH), cyl(f"post{i}", [x+.02, y, d+.016], .008, .016, CH, axis="z", round=.3)]
    st = [[(x*.066, .068, d+.028), (x*.064, .094, d+.033), (x*.034, top, d+.028), (-.02+i*.006, hy+.055+i*.031, d+.022)] for i, x in enumerate(spread(4, 1))]
    return "Electric bass 1.16 m: offset solid body with long upper horn, sunburst top, cream pickguard, split pickup, chrome bridge, maple neck, four strings and four tuners in a row", [
        layer("Wood", "wood", body+neck, finish="varnished"), layer("Wood_dark", "wood", [fb], rough=.45), layer("Plastic", "plastic", guard+black+[dots]),
        layer("Steel", "stainless_steel", [strings("strings", st, .0031, "#e4e7ea"), grp("hardware", chrome), grp("fretwire", frets)])]

# ---------------------------------------------------------------- harp and pianos
@piece("harp_golden")
def harp_golden():
    # gilded concert harp 1.80 m: fluted column, slanted soundbox, S curved neck, strings, pedestal with pedals
    G, G2, S_, SB = "#d9a93c", "#b5862a", "#e8bd58", "#dcae6a"
    base = [bx("plinth", -.50, -.02, .03, .10, -.19, .19, G, round=.15), bx("step", -.47, -.06, .095, .17, -.15, .15, G2, round=.2), bx("toe", -.10, .06, .06, .14, -.11, .11, G, round=.3),
            grp("feet", [ball("f", [0, .03, .15], [.075, .06, .075], G2)], at=[-.45, 0, 0], mirror="z"), grp("feet2", [ball("f", [0, .03, .15], [.075, .06, .075], G2)], at=[-.07, 0, 0], mirror="z")]
    pedals = [grp("pedals", [rod("arm", (-.47, .065, 0), (-.57, .045, 0), .011, "#c59a40"), bx("pad", -.60, -.55, .03, .05, -.022, .022, "#c59a40", round=.3)], at=[0, 0, z]) for z in (-.11, 0, .11)]
    cx = -.38
    column = [lathe("shaft", [cx, 0, 0], [[.052, .16], [.046, .45], [.038, 1.62]], G),
              grp("flutes", [cyl("fl", [0, 1.03, 0], .009, 1.02, G2, repeat=rad(10, .046))], at=[cx, 0, 0]),
              lathe("foot_ring", [cx, 0, 0], [[.072, .165], [.082, .20], [.058, .235], [.066, .30], [.052, .50], [.060, .52], [.046, .55]], G),
              lathe("capital", [cx, 0, 0], [[.042, 1.55], [.056, 1.585], [.044, 1.61], [.050, 1.66], [.072, 1.715], [.066, 1.73], [.080, 1.745], [.080, 1.775], [.05, 1.80]], G),
              grp("leaves", [ball("leaf", [0, 1.665, 0], [.028, .09, .028], G2, repeat=rad(8, .056))], at=[cx, 0, 0])]
    # soundbox: a tapering box from the base up to the neck's end
    a, b = (-.11, .12), (.385, 1.40); ang = math.degrees(math.atan2(-(b[0]-a[0]), b[1]-a[1])); ln = math.dist(a, b)
    mid = [(a[0]+b[0])/2, (a[1]+b[1])/2, 0]
    sbox = grp("soundbox", [box("body", [0, 0, 0], [.17, ln, .30], SB, cone=.55, round=.2)], at=mid, rotate=[0, 0, round(ang, 3)])
    ux, uy = (b[0]-a[0])/ln, (b[1]-a[1])/ln; nx, ny = -uy, ux
    strip_ = rod("rib", (a[0]+nx*.078, a[1]+ny*.078+.03, 0), (b[0]+nx*.046, b[1]+ny*.046, 0), .013, "#8a5a28")
    trim = [rod("trim", (a[0]+nx*.07, a[1]+ny*.07, .135), (b[0]+nx*.04, b[1]+ny*.04, .072), .012, G), rod("trim_b", (a[0]+nx*.07, a[1]+ny*.07, -.135), (b[0]+nx*.04, b[1]+ny*.04, -.072), .012, G)]
    upper = curve([(-.40, 1.765), (-.27, 1.71), (-.13, 1.575), (.02, 1.475), (.15, 1.455), (.27, 1.505), (.36, 1.535), (.43, 1.49), (.445, 1.43)], 3)
    lower = curve([(-.40, 1.63), (-.27, 1.555), (-.13, 1.44), (.02, 1.355), (.15, 1.325), (.27, 1.345), (.34, 1.365), (.37, 1.36), (.39, 1.355)], 3)
    neck = [poly(f"n{i}", [lower[i], lower[i+1], upper[i+1], upper[i]], -.033, .033, G) for i in range(len(upper)-1)]
    edges = [bent("edge_top", [(x, y, 0) for x, y in upper[::2]], .026, G, f=.05, seg=2), bent("edge_low", [(x, y+.008, 0) for x, y in lower[::2]], .019, G2, f=.05, seg=2)]
    vol = [cyl("volute", [.40, 1.46, 0], .062, .085, G, axis="z", round=.3), torus("vol_ring", [.40, 1.46, .043], .036, .009, G2, axis="z"), torus("vol_ring_b", [.40, 1.46, -.043], .036, .009, G2, axis="z")]
    def at_x(c, x):
        for p, q in zip(c, c[1:]):
            if p[0] <= x <= q[0]: return p[1]+(q[1]-p[1])*(x-p[0])/max(q[0]-p[0], 1e-9)
        return c[-1][1]
    st = []
    for i in range(21):
        x = -.31+i*.032
        # where the string meets the slanted face of the soundbox
        foot = a[1]+ny*.06+(x-a[0]-nx*.06)*uy/ux
        head = at_x(lower, x)+.02
        foot = max(foot, .155)
        if head-foot > .08: st.append([(x, foot-.012, 0), (x, head, 0)])
    pins = grp("pins", [cyl("pin", [-.31+i*.032, at_x(lower, -.31+i*.032)+.055, 0], .010, .095, "#8a6a22", axis="z", round=.3) for i in range(21)])
    feet_bar = bx("heel", -.20, -.02, .09, .17, -.10, .10, G, round=.3)
    return "Gilded concert harp 1.8 m: fluted column with leaf capital, slanting soundboard, swan curved neck with pins, twenty strings, footed pedestal with pedals", [
        layer("Wood", "wood", [sbox, strip_], finish="varnished", hollow=True),
        layer("Gold", "gold", [*base, *pedals, *column, *trim, *neck, *edges, *vol, pins, feet_bar], finish="gilded", hollow=True),
        layer("Rope", "rope", [strings("strings", st, .0048, "#8f2f26")])]

def whites(x0, n, pitch, y0, y1, z0, z1, c):
    return grp("whites", [bx("key", 0, pitch*.88, y0, y1, z0, z1, c)], at=[x0+pitch*(.06+(n-1)/2), 0, 0], repeat=lin(n, 1, 1, pitch, 0, 0))
def blacks(x0, n, pitch, y0, y1, z0, z1, c):
    out = []
    for j, o in enumerate((1, 2, 4, 5, 6)):
        xs = [x0+pitch*(o+7*k) for k in range((n//7)+1) if o+7*k < n]
        out.append(grp(f"black{j}", [bx("key", -pitch*.29, pitch*.29, y0, y1, z0, z1, c, round=.15)], at=[(xs[0]+xs[-1])/2, 0, 0], repeat=lin(len(xs), 1, 1, 7*pitch, 0, 0)))
    return grp("blacks", out)

@piece("grand_piano")
def grand_piano():
    # baby grand 1.50 m wide, 2.0 m long, rim top at 1.00 m, lid propped open
    BK, BK2, GOLD, IV = "#4a4952", "#63626c", "#c9a04c", "#f2eee2"
    Z0 = .70   # front of the case (behind the keys)
    plan = curve([(0, .75), (.30, .75), (.55, .72), (.80, .55), (1.00, .36), (1.22, .27), (1.45, .245), (1.62, .17), (1.70, .06)], 2)
    def plate(n, m, y0, y1, c, d0=None, d1=None, **k):
        rows = [(y, -.75+m, max(r-m, -.75+m+.05)) for y, r in plan]
        rows = [r for r in rows if m*.7 < r[0] < 1.70-m*.7]
        first = (m*1.0 if d0 is None else d0, -.75+m, .75-m); rows = [first]+rows+[(1.70-m, -.75+m, .06-m) if d1 is None else d1]
        g = strip(n, rows, y0, y1, c)
        return grp(n+"_at", [g], at=[0, 0, Z0], rotate=[-90, 0, 0], **k)
    rim = grp("rim", [plate("outer", 0, .68, 1.0, BK), plate("inner", .055, .76, 1.2, "#8a6a38", mode="sub")])
    lip = grp("lip", [plate("o", -.012, .66, .70, BK2)])
    keybed = [bx("bed", -.75, .75, .66, .74, Z0-.02, .94, BK, round=.08), bx("cheek", .645, .75, .73, .82, Z0-.02, .94, BK, round=.25, mirror="x"),
              bx("slip", -.66, .66, .72, .762, .915, .945, BK), bx("fall", -.66, .66, .75, .86, Z0-.01, .765, BK, round=.1), bx("shelf", -.70, .70, .985, 1.012, .48, Z0+.02, BK)]
    desk = grp("desk", [bx("board", -.34, .34, 0, .25, -.012, .012, BK, round=.1), bx("ledge", -.36, .36, -.008, .02, 0, .05, BK2)], at=[0, 1.01, .56], rotate=[-14, 0, 0])
    leg = lambda n, x, z: grp(n, [bx("top", -.062, .062, .60, .69, -.062, .062, BK, round=.15), box("shaft", [0, .355, 0], [.078, .53, .078], BK, rotate=[180, 0, 0], cone=.3, round=.1)], at=[x, 0, z])
    legs = [leg("leg_l", -.66, .76), leg("leg_r", .66, .76), leg("leg_tail", -.45, -.78)]
    lyre = [bx("post", .075, .11, .14, .68, .66, .70, BK, mirror="x", round=.2), bx("box", -.17, .17, .095, .17, .63, .72, BK, round=.15), rod("brace", (0, .15, .65), (0, .67, .48), .014, BK)]
    brass = [grp("pedals", [bx("p", x-.019, x+.019, .105, .128, .70, .81, GOLD, round=.35) for x in (-.085, 0, .085)]),
             grp("casters", [cyl("wheel", [x, .04, z], .040, .045, GOLD, axis="x", round=.3) for x, z in ((-.66, .76), (.66, .76), (-.45, -.78))]),
             grp("ferrules", [bx("f", x-.033, x+.033, .065, .11, z-.033, z+.033, GOLD, round=.2) for x, z in ((-.66, .76), (.66, .76), (-.45, -.78))])]
    frame = [grp("plate", [plate("iron", .048, .80, .855, "#b58c3c"),
                           grp("holes", [cyl("h", [x, .83, z], r, .2, "#6e4f20") for x, z, r in ((-.45, .25, .12), (-.12, .28, .10), (-.50, -.25, .11), (.22, .33, .09), (-.44, -.62, .07), (.45, .42, .06))], mode="sub")]),
             grp("pins", [cyl("pin", [0, .885, .46], .010, .07, "#d9d9dc")], repeat=lin(30, 1, 1, .042, 0, 0))]
    wires = []
    for i in range(16):
        x = -.62+i*.078
        xr = 0
        for (d0, r0), (d1, r1) in zip(plan, plan[1:]):
            if min(r0, r1) <= x+.10 <= max(r0, r1) and r0 != r1: xr = d0+(d1-d0)*(x+.10-r0)/(r1-r0); break
        d_end = xr if xr else 1.55
        wires.append([(x, .892, Z0-.20), (x, .892, Z0-d_end)])
    keys = [whites(-.645, 43, .030, .74, .772, .77, .915, IV)]
    black = [blacks(-.645, 43, .030, .765, .795, .77, .862, "#161517")]
    # lid: hinged on the straight left side, raised on the right
    lid_g = [grp("lid", [grp("shift", [plate("top", -.012, 0, .030, BK, d0=.22)], at=[.75, 0, 0])], at=[-.75, 1.004, 0], rotate=[0, 0, 33])]
    a = math.radians(33); px = .62
    prop = rod("prop", (px, .99, .28), (-.75+(px+.66)*math.cos(a), 1.004+(px+.66)*math.sin(a), .28), .013, BK2)
    case = [rim, lip, *keybed, desk, *legs, *lyre, prop, *black]
    return "Grand piano 2 m: curved black case on three legs with casters, gilt iron frame and strings, lid propped open, music desk, white and black keys, pedal lyre", [
        layer("Wood", "wood", case, rough=.18, finish="polished", hollow=True), layer("Wood_lid", "wood", lid_g, rough=.18, finish="polished"),
        layer("Brass", "brass", brass), layer("Cast_iron", "cast_iron", frame, rough=.35, metal=.7, hollow=True), layer("Steel", "steel", [strings("strings", wires, .006, "#e6e3da")]), layer("Plastic", "plastic", keys, rough=.25)], {
        "parts": {"lid": part(["Wood_lid"], "hinge", [-.75, 1.004, 0], [0, 0, 1])}}

@piece("electric_keyboard")
def electric_keyboard():
    # synthesizer 1.0 m wide, 36 cm deep, 11 cm high
    B, B2, IV, DK = "#3b3d43", "#55585f", "#f1efe8", "#18181a"
    case = [bx("base", -.50, .50, 0, .045, -.18, .18, B, round=.2), bx("back", -.50, .50, .03, .098, -.18, -.025, B, round=.15),
            bx("cheek", .462, .50, .03, .080, -.04, .18, B, round=.25, mirror="x"),
            bx("recess", -.475, .475, .09, .2, -.165, -.04, "#2b2c31", mode="sub")]
    case[1:2] = [grp("panel", [case[1], case[3]])]; case.pop()
    keys = [whites(-.458, 36, .02545, .040, .064, -.028, .165, IV)]
    black = [blacks(-.458, 36, .02545, .060, .080, -.028, .085, DK)]
    screen = [bx("frame", -.075, .075, .085, .102, -.15, -.055, DK, round=.1), bx("screen", -.062, .062, .09, .1045, -.14, -.065, "#4fa6d8")]
    ctl = [grp("knobs", [cyl("k", [0, .10, 0], .016, .028, B2, round=.25)], at=[-.345, 0, -.128], repeat=lin(4, 1, 1, .05, 0, 0)),
           grp("pads", [bx("p", -.017, .017, .085, .100, -.014, .014, "#9a9ea6", round=.25)], at=[-.3075, 0, -.07], repeat=lin(6, 1, 1, .045, 0, 0)),
           grp("buttons", [bx("b", -.014, .014, .085, .100, -.011, .011, "#c9ccd2", round=.25)], at=[.22, 0, -.102], repeat=lin(5, 1, 3, .045, 0, .038)),
           grp("grille", [bx("s", -.004, .004, .085, .096, -.145, -.06, DK)], at=[.4225, 0, 0], repeat=lin(6, 1, 1, .015, 0, 0))]
    return "Electric keyboard 1 m: dark case with a raised control panel, blue screen, knobs, pads and speaker slots, three octaves of white and black keys", [
        layer("Plastic", "plastic", case+screen+ctl+black), layer("Plastic_keys", "plastic", keys, rough=.25)], {"mount": "surface"}

# ---------------------------------------------------------------- sports
@piece("bow_compound")
def bow_compound():
    # compound bow 95 cm, standing in the x-y plane; the string side at +x, the grip curving to -x
    OL, OL2, BK, ST = "#b8955e", "#96754a", "#3c3b40", "#b0322a"
    def half(n, s):
        def p(x, y): return (x, .475+s*y, 0)
        outer = [(-.115, 0), (-.075, .05), (-.075, .12), (-.115, .19), (-.125, .25), (-.09, .30)]
        g = [bent("back", [p(*q) for q in outer], .013, OL, f=.05, seg=3),
             bent("front", [p(*q) for q in ((-.075, 0), (-.033, .055), (-.033, .12), (-.072, .19), (-.082, .245), (-.075, .30))], .009, OL2, f=.05, seg=3),
             grp("webs", [rod(f"w{i}", p(a, y), p(b, y+.012), .007, OL) for i, (a, b, y) in enumerate(((-.076, -.036, .055), (-.078, -.034, .10), (-.105, -.052, .155), (-.12, -.077, .205), (-.122, -.08, .255)))]),
             rod("pocket", p(-.085, .29), p(-.055, .335), .022, BK)]
        limb = grp("limb", [bent("l", [p(*q) for q in ((-.070, .31), (-.02, .385), (.035, .427), (.088, .442))], .011, OL2, f=.06, seg=3)])
        return grp(n, g+[limb])
    riser = [half("upper", 1), half("lower", -1)]
    grip = [rod("grip", (-.108, .425, 0), (-.108, .525, 0), .021, BK, round_=.6), rod("shelf", (-.11, .53, 0), (-.05, .535, 0), .007, BK)]
    def cam(n, y):
        g = [torus("rim", [0, 0, 0], .044, .008, BK, axis="z"), cyl("hub", [0, 0, 0], .013, .035, "#9a9ea4", axis="z", round=.3),
             grp("spokes", [bx("s", -.0055, .0055, 0, .044, -.006, .006, BK)], repeat=rad(5, 0, "z"))]
        g[2] = grp("spokes", [grp(f"sp{i}", [bx("s", -.0055, .0055, 0, .043, -.006, .006, BK)], rotate=[0, 0, i*72]) for i in range(5)])
        return grp(n, g, at=[.092, y, 0])
    yt, yb = .917, .033
    strings_ = [strings("string", [[(.136, yt, 0), (.136, yb, 0)]], .0048, "#4a4440"), strings("cables", [[(.080, yt-.01, .012), (.104, yb+.0, .012)], [(.104, yt, -.012), (.080, yb+.01, -.012)]], .0048, "#4a4440"),
                bx("nock", .130, .143, .50, .515, -.008, .008, ST)]
    gear = [rod("stabiliser", (-.11, .365, 0), (-.305, .365, 0), .010, BK), cyl("weight", [-.30, .365, 0], .018, .05, BK, axis="x", round=.3),
            rod("guard", (-.09, .605, 0), (.122, .605, 0), .007, BK), rod("guard_stop", (.122, .605, -.018), (.122, .605, .018), .008, BK),
            rod("sight_arm", (-.11, .655, 0), (-.20, .66, 0), .008, BK), torus("sight", [-.215, .66, 0], .028, .007, BK, axis="x"),
            rod("pin", (-.215, .633, 0), (-.215, .66, 0), .0048, "#7fbf4a"), rod("sight_bar", (-.19, .625, 0), (-.19, .70, 0), .007, BK)]
    return "Compound bow 95 cm: cut-out riser with grip, two limbs, two cam wheels, string and cables, stabiliser, sight and string guard", [
        layer("Aluminium", "aluminium", riser, finish="painted"), layer("Rubber", "rubber", grip), layer("Steel", "steel", gear+[cam("cam_top", yt-.012+.0)], rough=.5),
        layer("Steel_wheel_2", "steel", [cam("cam_low", yb+.022)], rough=.5), layer("Rope", "rope", strings_)], {
        "mount": "held", "parts": {"wheel_2": part(["Steel_wheel_2"], "spin", [.092, yb+.022, 0], [0, 0, 1])}}

@piece("fencing_foil")
def fencing_foil():
    # fencing foil 1.10 m upright on its pommel: blade, bell guard, red grip
    SV, SV2, RD = "#c9ced4", "#9aa0a8", "#8e2f28"
    pommel = [lathe("pommel", [0, 0, 0], [[.013, 0], [.020, .006], [.020, .035], [.014, .05]], SV2), cyl("cap", [0, .052, 0], .015, .012, SV, round=.3)]
    grip = [lathe("grip", [0, 0, 0], [[.015, .055], [.019, .08], [.017, .13], [.020, .185], [.018, .20]], RD),
            grp("wraps", [torus("w", [0, .128, 0], .019, .0022, RD)], mode="seam", blend=.0025, repeat=lin(1, 8, 1, 0, .015, 0))]
    bell = grp("bell", [lathe("cup", [0, 0, 0], [[.078, .205], [.075, .225], [.061, .251], [.038, .266], [.008, .272]], SV),
                        lathe("in", [0, 0, 0], [[.072, .19], [.069, .224], [.056, .246], [.035, .259], [.008, .264]], SV2, mode="sub")])
    blade = [cyl("pad", [0, .212, 0], .030, .012, SV2, round=.3), cyl("tang", [0, .235, 0], .010, .08, SV), rod("collar", (0, .258, 0), (0, .30, 0), .0095, SV2),
             box("blade", [0, .69, 0], [.0125, .80, .0105], SV, cone=.12), ball("button", [0, 1.094, 0], [.016, .018, .016], SV2)]
    return "Fencing foil 1.1 m: slim square blade with a button tip, round bell guard, red wrapped grip and pommel", [
        layer("Steel", "steel", blade+[bell]+pommel, rough=.28, metal=.85), layer("Leather", "leather", grip)], {"mount": "held"}

@piece("fencing_mask")
def fencing_mask():
    # fencing mask 34 cm high: wire mesh face, black rim, white padded bib and side flaps, stands on the bib
    W, W2, BK, MS = "#eeeade", "#d8d3c6", "#2c2c30", "#8d929a"
    cy, cz = .215, -.005
    def egg(n, g, c, **k): return ball(n, [0, cy, cz], [.222+2*g, .262+2*g, .250+2*g], c, **k)
    wires = grp("wires", [bx("v", -.0022, .0022, cy-.16, cy+.16, cz-.2, cz+.2, MS, repeat=lin(17, 1, 1, .0142, 0, 0)),
                          bx("h", -.13, .13, cy-.0022, cy+.0022, cz-.2, cz+.2, MS, repeat=lin(1, 19, 1, 0, .0145, 0))], mode="intersect")
    mesh = grp("mesh", [egg("o", 0, MS), egg("i", -.0055, MS, mode="sub"), wires, bx("front", -.2, .2, .085, .5, -.028, .2, MS, mode="intersect")])
    crown = grp("crown", [egg("o", 0, "#55585f"), egg("i", -.0055, "#3a3c42", mode="sub"), bx("back", -.2, .2, .245, .5, -.2, -.022, BK, mode="intersect")])
    rim = grp("rim", [egg("o", .006, BK), egg("i", -.008, BK, mode="sub"), bx("slab", -.2, .2, .09, .5, -.036, -.012, BK, mode="intersect")])
    chin = grp("chin_rim", [egg("o", .005, BK), egg("i", -.008, BK, mode="sub"), bx("slab", -.2, .2, .082, .100, -.036, .2, BK, mode="intersect")])
    sides = grp("side", [egg("o", .001, W), egg("i", -.010, W2, mode="sub"), bx("zone", -.2, .2, .09, .235, -.2, -.03, W, mode="intersect")])
    def pod(n, g, c, **k): return ball(n, [0, .125, .002], [.238+2*g, .200+2*g, .262+2*g], c, **k)
    bib = grp("bib", [pod("o", 0, W), grp("under", [pod("i", -.012, W2), bx("low", -.2, .2, -.1, .09, -.2, .2, W2, mode="intersect")], mode="sub"), egg("face", -.004, W2, mode="sub"),
                      bx("top", -.2, .2, .133, .5, -.2, .2, W, mode="sub"), bx("neck_hole", -.075, .075, -.1, .2, -.2, .035, W2, mode="sub"),
                      grp("stitch", [bx("s", -.2, .2, .082, .087, -.2, .2, W2)], mode="seam", blend=.004)])
    brass = [ball("rivet_%d" % i, [s*.108, y, -.028], [.014, .014, .014], "#b9bcc2") for i, (s, y) in enumerate(((1, .19), (-1, .19), (1, .24), (-1, .24)))]
    strap = [grp("strap", [egg("o", .004, BK), egg("i", -.01, BK, mode="sub"), bx("band", -.015, .015, .15, .5, -.2, -.02, BK, mode="intersect")]),
             grp("band", [egg("o", .003, BK), egg("i", -.01, BK, mode="sub"), bx("slab", -.2, .2, .215, .24, -.2, -.02, BK, mode="intersect")])]
    return "Fencing mask 34 cm: rounded wire mesh face with a black rim, white padded bib, white side flaps and back straps", [
        layer("Steel", "steel", [mesh, crown]+brass, rough=.4, metal=.7), layer("Leather", "leather", [rim, chin]+strap), layer("Canvas", "canvas", [bib, sides])], {
        "mount": "surface", "sockets": {"worn": {"fits": "head", "at": [0, .14, -.02], "size": .19}}}

@piece("karate_belt")
def karate_belt():
    # tied black belt lying as a loop, 52 cm across; band 4.5 cm high, 1 cm thick
    C, C2, W = "#3c3c45", "#4d4d57", "#efece4"
    loop = grp("loop", [S("cylinder", "o", [0, .025, 0], [.46, .048, .32], C, round=.15), S("cylinder", "i", [0, .025, 0], [.420, .2, .280], C, mode="sub"),
                        grp("stitch", [bx("line", -.3, .3, .0225, .0275, -.2, .2, C2)], mode="seam", blend=.004)])
    knot = grp("knot", [bx("core", -.036, .036, .004, .052, .138, .186, C, round=.45),
                        box("cross", [0, .031, .180], [.085, .024, .022], C2, rotate=[0, 0, 32], round=.45),
                        box("under", [-.004, .026, .178], [.09, .020, .018], C, rotate=[0, 0, -28], round=.45),
                        box("loop_l", [-.036, .026, .162], [.026, .048, .042], C, rotate=[0, 25, 0], round=.45), box("loop_r", [.036, .026, .162], [.026, .048, .042], C, rotate=[0, -25, 0], round=.45)])
    knot = grp("knot_big", [grp("knot_shift", [knot], at=[0, -.028, -.165])], at=[0, .040, .172], size=1.6)
    def tail(n, x1, z1, stripe):
        x0, z0 = 0, .172; ln = math.hypot(x1-x0, z1-z0); a = math.degrees(math.atan2(x1-x0, z1-z0))
        k = [bx("t", -.027, .027, 0, .014, 0, ln, C, round=.3)]
        return grp(n, k, at=[x0, 0, z0], rotate=[0, round(a, 3), 0]), grp(n+"_bar", [bx("bar", -.028, .028, -.0005, .0155, ln-.075, ln-.03, W, round=.15)], at=[x0, 0, z0], rotate=[0, round(a, 3), 0])
    tl, bl = tail("tail_l", -.19, .295, True); tr, _ = tail("tail_r", .17, .315, False)
    drop = [rod("drop_l", (-.012, .03, .182), (-.055, .007, .215), .010, C), rod("drop_r", (.012, .03, .182), (.052, .007, .22), .010, C)]
    return "Black karate belt laid as a loop, tied in a flat knot at the front, two tails with a white grade bar", [
        layer("Cotton", "cotton", [loop, knot, tl, tr, *drop]), layer("Cotton_bar", "cotton", [bl])], {"mount": "surface"}

@piece("skate_park")
def skate_park():
    # skate park 7.6 x 3.6 m on one concrete slab: quarter pipe left, bank with deck right, grind rail between
    CON, SIDE, WOOD, ST = "#a9a8a3", "#60656c", "#d6a967", "#aeb4bb"
    slab = [bx("slab", -3.8, 3.8, 0, .10, -1.8, 1.8, CON, round=.02), grp("joints", [bx("j", -.01, .01, -.1, .3, -2, 2, "#8e8d88")], at=[0, 0, 0], mode="seam", blend=.025, repeat=lin(3, 1, 1, 1.9, 0, 0))]
    R, H, xe = 1.7, 1.25, -1.35; run = math.sqrt(R*R-(R-H)**2); xl = xe-run
    def qp(n, c, r0, extra=()):
        return grp(n, [bx("block", -3.65, xe, .08, .10+H, -1.3, .9, c), cyl("curve", [xe, .10+R, -.2], r0, 3, c, axis="z", mode="sub"), *extra])
    # the riding skin is a thin curved sheet on the block
    body_l = qp("qp_body", SIDE, R+.045)
    skin_l = grp("qp_skin", [cyl("o", [xe, .10+R, -.2], R+.05, 2.16, WOOD, axis="z"), cyl("i", [xe, .10+R, -.2], R, 3, WOOD, axis="z", mode="sub"),
                             bx("zone", xl-.02, xe, .09, .10+H, -1.3, .9, WOOD, mode="intersect"),
                             grp("seams", [bx("s", -3, 0, .0, 2, -.007, .007, "#b98c4e")], at=[0, 0, -.2], mode="seam", blend=.012, repeat=lin(1, 1, 3, 0, 0, .36))])
    deck_l = bx("deck", -3.65, xl+.02, .08+H, .14+H, -1.3, .9, WOOD)
    cope_l = rod("coping", (xl+.02, .12+H, -1.3), (xl+.02, .12+H, .9), .045, ST)
    # right: bank with a flat deck
    hh, x1, x2 = .85, 1.0, 2.5
    bank = grp("bank", [poly("wedge", [(x1, .09), (3.65, .09), (3.65, .10+hh), (x2, .10+hh)], -1.3, .9, SIDE)])
    ang = math.degrees(math.atan2(hh, x2-x1)); ln = math.hypot(hh, x2-x1)
    skin_r = [box("ramp", [(x1+x2)/2-.012*math.sin(math.radians(ang)), .10+hh/2+.012*math.cos(math.radians(ang)), -.2], [ln, .045, 2.16], WOOD, rotate=[0, 0, round(ang, 3)]),
              bx("deck_r", x2-.02, 3.65, .08+hh, .135+hh, -1.3, .9, WOOD)]
    lip = [rod("cope_r", (x2, .13+hh, -1.3), (x2, .13+hh, .9), .035, ST), bx("toe_r", x1-.08, x1+.12, .095, .125, -1.28, .88, ST), bx("toe_l", xe-.14, xe+.08, .095, .112, -1.28, .88, ST)]
    def guard(x, y, n):
        g = [rod(f"post{i}", (x, y, z), (x, y+.75, z), .032, ST) for i, z in enumerate((-1.22, -.2, .82))]
        g += [rod("top", (x, y+.75, -1.22), (x, y+.75, .82), .036, ST), rod("mid", (x, y+.42, -1.22), (x, y+.42, .82), .028, ST)]
        return grp(n, g)
    rails = [guard(-3.57, .12+H, "guard_l"), guard(3.57, .12+hh, "guard_r"),
             bent("grind", [(-.85, .08, 1.35), (-.85, .48, 1.35), (1.15, .48, 1.35), (1.15, .08, 1.35)], .042, ST, f=.1),
             rod("grind_mid", (.15, .08, 1.35), (.15, .48, 1.35), .035, ST)]
    funbox = [bx("ledge", -.65, .45, .08, .38, -.65, .05, SIDE, round=.02)]
    top = [bx("ledge_top", -.68, .48, .37, .42, -.68, .08, WOOD, round=.02), rod("ledge_edge", (-.68, .41, .08), (.48, .41, .08), .028, ST)]
    return "Skate park on one concrete slab: quarter pipe with deck and coping, a bank ramp with deck and guard rails, a low ledge box and a grind rail", [
        layer("Concrete", "concrete", slab), layer("Lumber", "lumber", [body_l, bank, *funbox], finish="painted", hollow=True),
        layer("Plywood", "plywood", [skin_l, deck_l, *skin_r, top[0]]), layer("Steel", "steel", [cope_l, *lip, *rails, top[1]], finish="painted", hollow=True)], {"setting": ["street"]}

run(__file__)
