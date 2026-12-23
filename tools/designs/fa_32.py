"""Fantasy batch FA32: ham, bread, cheese, garlic, herbs, sausages. python tools/designs/fa_32.py [type ...] writes the next free candidate."""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond
from fantasy_kit import OAK, OAK_L, OAK_D, ROPE, STRAW, BONE, LEAF

MEAT, FAT, SKIN, SKIN_D = "#b9555a", "#ecd9bd", "#9a4a20", "#6e2f14"
CRUST, CRUMB, CRUST_D = "#b0702f", "#e3c28a", "#8a5222"
PASTE, PASTE_L, RIND = "#ffd45a", "#ffe58a", "#c98f2e"
GARLIC, GARLIC_D, ROOTS = "#e6ddc8", "#c9b9a0", "#b59a68"
SAUS, SAUS_D, TWINE = "#a5452a", "#b9805c", "#c9b080"

def spline(n, pts, c, **k): return {"name": n, "points": [[round(v, 4) for v in p] for p in pts], "color": c, "blend": 0, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": [round(v, 4) for v in a], "to": [round(v, 4) for v in b], "radius": r, "color": c, "blend": 0, "round": k.pop("round", 1), **k}
def tags(is_, aka, mount, mats, setting=("kitchen", "tavern")):
    return {"schema": 1, "is": is_, "aka": aka, "setting": list(setting), "mount": mount, "layers": {n: {"material": m} for n, m in mats.items()}}

# ---- ham ----
def ham_platter():
    top = .034
    plate = [lathe("plate", [0, .022, 0], [[.19, -.022], [.215, -.012], [.262, .004], [.272, .016], [.262, .022]], OAK_L),
             cyl("dish", [0, .074, 0], .236, .08, OAK, mode="sub", round=.12),
             cyl("turned", [0, .03, 0], .253, .08, OAK_D, mode="seam", blend=.006),
             cyl("grain", [.6, .03, .15], .62, .08, OAK_D, mode="seam", blend=.003)]
    C = [-.035, .14, -.015]                      # ham group origin, on its axis
    yaw, tilt = 14, 13
    def world(p):
        a, b = math.radians(tilt), math.radians(yaw)
        x, y, z = p[0]*math.cos(a)-p[1]*math.sin(a), p[0]*math.sin(a)+p[1]*math.cos(a), p[2]
        return [C[0]+x*math.cos(b)+z*math.sin(b), C[1]+y, C[2]-x*math.sin(b)+z*math.cos(b)]
    def body(i, c):                              # the leg along local x, shrunk by i for the meat inside the fat
        prof = [[.085-i, -.165], [.108-i, -.11], [.112-i, -.04], [.096-i, .03], [.064-i*.7, .095], [.043-i*.5, .14], [.033-i*.4, .175], [.014, .19]]
        return grp("leg", [lathe("trunk", [0, 0, 0], prof, c, rotate=[0, 0, -90]),
                           ball("thigh", [-.05, -.012, .006], [.2-2*i, .18-2*i, .2-2*i], c, blend=.04)], at=C, rotate=[0, yaw, tilt])
    n_rot = [-14, -24, 0]
    a, b = math.radians(14), math.radians(-24)
    n = [math.cos(a)*math.sin(b), math.sin(a), math.cos(a)*math.cos(b)]
    F = [p-.02*q for p, q in zip(world([-.135, 0, 0]), n)]     # a point of the cut plane
    at = lambda d: [p+d*q for p, q in zip(F, n)]
    score = lambda nm, turn: grp(nm, [box("slab", [0, 0, 0], [.042, .5, .5], SKIN_D, rotate=[0, turn, turn*.8])], at=[.04, .3, -.04], repeat=lin(3, 1, 1, .09), mode="seam", blend=.007, chamfer=True)
    meat = [body(0, SKIN), score("score_a", 38), score("score_b", -38),
            box("cut", at(.25), [.6, .6, .5], FAT, mode="sub", rotate=n_rot),
            grp("meat_face", [box("front", at(.242), [.6, .6, .5], MEAT, rotate=n_rot), {**body(.014, MEAT), "mode": "intersect"}], mode="sub", blend=.003),
            grp("streaks", [box("streak", [0, 0, 0], [.14, .004, .05], FAT, rotate=[0, 0, r]) for r in (25, 95, 150)], at=at(-.008), rotate=n_rot, mode="seam", blend=.005),
            cyl("bone_seat", at(-.01), .024, .05, FAT, mode="sub", rotate=[76, -24, 0])]
    # slices lean one on the next, front right
    for i, (x, z, ry, rz, y) in enumerate([(.075, .15, 20, 4, .045), (.12, .128, 34, 22, .062), (.165, .102, 48, 30, .072)]):
        meat.append(grp(f"slice{i}", [cyl("fat", [0, 0, 0], .5, .02, FAT, round=.3), cyl("lean", [.003, .001, -.002], .5, .023, MEAT, round=.2),
                                      box("fibre", [0, .011, 0], [.06, .008, .004], FAT, mode="sub", rotate=[0, 25, 0])], at=[x, y, z], rotate=[0, ry, rz]))
        s = meat[-1]["children"]; s[0]["size"] = [.11-i*.006, .02, .082]; s[1]["size"] = [.092-i*.006, .023, .064]
    bone_end = world([.265, 0, 0])
    bone = [rod("shank", world([.15, 0, 0]), bone_end, .02, BONE, round=.3),
            grp("knuckle", [ball("k1", [.008, .02, .006], .05, BONE), ball("k2", [.008, -.02, -.006], .046, BONE, blend=.014)], at=bone_end, rotate=[0, yaw, tilt], blend=.016),
            cyl("flare", world([.248, 0, 0]), .024, .03, BONE, rotate=[0, yaw, tilt-90], blend=.02, round=.5),
            grp("round_bone", [cyl("ring", [0, 0, 0], .023, .05, BONE, axis="z", round=.1), cyl("marrow", [0, 0, .026], .01, .016, "#8a5a45", axis="z", mode="sub")], at=at(-.025), rotate=n_rot)]
    leaves = []
    for i, (x, z, turn, l) in enumerate([(-.19, .075, -55, .065), (-.14, .14, -20, .055), (.01, .155, 15, .05), (.15, -.09, 115, .07), (.19, -.01, 80, .055), (-.1, .15, 30, .045)]):
        leaves.append(grp(f"leaf{i}", [almond("blade", [0, 0, 0], l*.55, l, .012, LEAF if i % 2 else "#4c6c30", rotate=[90, 0, 0]),
                                       box("rib", [0, .007, 0], [.005, .008, l*1.6], "#8ca54e", mode="sub"),
                                       cyl("bite", [l*.62, 0, .01], l*.2, .1, LEAF, mode="sub"), cyl("bite2", [-l*.6, 0, -.015], l*.18, .1, LEAF, mode="sub")],
                          at=[x, top+.004+.003*(i % 3), z], rotate=[0, turn, 0]))
    about = ("Mass: a turned oak plate (lathe, dished), a ham leg as one lathe along its axis with a blended thigh. Cut: one oblique plane through the butt leaving a proud fat rim "
             "(second cut clipped to a shrunk copy of the leg), crossed skin scores as repeated seams. Added: round bone in the cut face, shank bone with two knuckles, three leaning slices, leaves.")
    return about, tags("ham", ["roast ham", "meat platter", "roast leg", "feast"], "surface", {"Wood": "oak", "Meat": "meat", "Bone": "bone", "Leaf": "leaf"}), [
        L("Wood", plate, .7), L("Meat", meat, .6), L("Bone", bone, .5), L("Leaf", leaves, .8)]

# ---- bread ----
def bread_loaf():
    K = .035
    E = [((0, .042, 0), (.17, .106, .158)), ((.028, .052, -.016), (.128, .098, .122)),          # dome, lopsided to one side
         ((-.075, .082, .058), (.068, .048, .064)), ((.078, .08, .062), (.058, .046, .062)), ((-.022, .1, -.082), (.078, .044, .054))]   # swells
    def h(x, z):                                   # top surface: the ellipsoids under the same smooth union
        top = None
        for (cx, cy, cz), (a, b, c) in E:
            q = 1-((x-cx)/a)**2-((z-cz)/c)**2
            if q <= 0: continue
            v = cy+b*math.sqrt(q)
            top = v if top is None else max(top, v)+max(K-abs(top-v), 0)**2/(4*K)
        return .02 if top is None else top
    crust = [ball(f"dome{i}", list(c), [2*v for v in r], CRUST, blend=K if i else 0) for i, (c, r) in enumerate(E)]
    ears, cuts, floors = [], [], []
    # (start, bend, end, deepest radius, depth, side of the ear): a curved cross and two short side cuts
    for n, (p0, pc, p1, R, D, side) in enumerate([((-.112, .048), (-.004, -.028), (.11, -.05), .025, .024, -1),
                                                  ((-.03, -.112), (.042, .0), (-.012, .11), .023, .022, 1),
                                                  ((-.118, -.012), (-.09, -.066), (-.046, -.092), .016, .014, -1),
                                                  ((.114, .012), (.096, .066), (.05, .096), .016, .014, -1)]):
        def at(t):
            q = [(1-t)**2*a+2*t*(1-t)*b+t*t*c for a, b, c in zip(p0, pc, p1)]
            d = [2*(1-t)*(b-a)+2*t*(c-b) for a, b, c in zip(p0, pc, p1)]
            l = math.hypot(*d)
            return q, (-d[1]/l*side, d[0]/l*side), max(0, math.sin(math.pi*t))**.9
        cut, ear, floor = [], [], []
        for k in range(9):
            (x, z), (nx, nz), w = at(k/8)
            r = .01+(R-.01)*w
            cut.append([x, h(x, z)+r+.003*(1-w)-D*w, z, r])
            ex, ez = x+nx*(.004+R*.72*w), z+nz*(.004+R*.72*w); er = .01+.004*w
            ear.append([ex, h(ex, ez)-er+.019*w-.003, ez, er])
            (x, z), _, w = at(.1+.8*k/8)
            r = .01+.6*(R-.01)*w
            floor.append([x, h(x, z)-D*w+.012*w-.003-r, z, r])
        ears.append(spline(f"ear{n}", ear, "#c98a40", blend=.012))
        cuts.append(spline(f"slash{n}", cut, CRUMB, mode="sub", blend=.004))
        floors.append(spline(f"crumb{n}", floor, "#ecd09a", blend=.009))
    foot = [box("foot", [0, 0, 0], [.5, .058, .5], "#6a3812", mode="paint", blend=.016),
            box("base_cut", [0, -.06, 0], [.5, .12, .5], CRUST_D, mode="sub", blend=.006)]
    about = ("Mass: one lopsided dome of blended ellipsoids with soft swells between the cuts. Cut: a curved cross and two short side slashes as tapering splines "
             "(deepest in the middle, running out at both ends), flat darker foot. Added: a thin ear along one lip and a bulging crumb floor.")
    return about, tags("bread", ["loaf", "bread loaf", "bun", "food"], "surface", {"Bread": "bread"}), [L("Bread", crust+ears+cuts+floors+foot, .85)]

# ---- cheese ----
def cheese_board():
    t = .028
    board = [box("board", [-.02, t/2, 0], [.28, t, .26], OAK_L, round=.18, bevel=.25),
             box("neck", [.15, t/2, -.03], [.08, t, .06], OAK_L, round=.1),
             cyl("grip", [.198, t/2, -.03], .045, t, OAK_L, round=.3),
             cyl("hole", [.206, t/2, -.03], .016, .1, OAK_D, mode="sub"),
             box("grain", [-.05, t, .045], [.38, .02, .09], OAK_D, mode="seam", blend=.003),
             box("nick", [-.165, t, .115], [.05, .012, .006], OAK_D, mode="sub", rotate=[0, 35, 0])]
    H, R, span = .115, .228, 40
    y = t+H/2-.001
    wedge = [grp("wedge", [cyl("rind", [0, 0, 0], R, H, RIND, round=.05), cyl("paste", [0, 0, 0], R-.011, H+.004, PASTE_L),
                           box("front_face", [0, 0, -.5], [1, 1, 1], PASTE, mode="intersect"),
                           grp("back_face", [box("half", [0, 0, .5], [1, 1, 1], PASTE)], rotate=[0, -span, 0], mode="intersect")], at=[.11, y, .045])]
    # holes on the cut face (z .045), across its edges, and on top; x measured from the tip
    for i, (x, yy, z, d) in enumerate([(-.055, .066, .048, .03), (-.11, .11, .046, .042), (-.15, .054, .047, .022), (-.2, .085, .05, .034), (-.085, .033, .046, .016),
                                       (-.13, y+H/2+.004, .0, .034), (-.19, y+H/2+.002, .045, .03), (-.012, .085, .045, .026)]):
        wedge.append(ball(f"hole{i}", [.11+x, yy if yy < .2 else yy, z], d, "#d9a73c", mode="sub", blend=.002))
    wedge = [grp("turned", [grp("back", wedge, at=[.05, 0, -.005])], at=[-.055, 0, -.015], rotate=[0, 36, 0])]
    crumb = grp("crumb", [ball("lump", [0, .012, 0], [.052, .034, .042], PASTE_L), box("break", [.03, .02, 0], [.025, .05, .06], PASTE, mode="sub", rotate=[0, 20, 22]),
                          box("break2", [-.005, .042, 0], [.07, .03, .06], PASTE, mode="sub", rotate=[8, 0, -14]), ball("pit", [-.014, .022, .016], .014, "#d9a73c", mode="sub")],
                at=[.08, t-.003, .085], rotate=[0, 25, 0])
    about = ("Mass: a sector of a cheese drum (rind cylinder, paste cylinder a touch proud, two clipping planes) on an oak board with a neck and round grip. Cut: eight round holes "
             "on the cut face, its edges and the top; hanging hole in the grip. Added: one broken-off piece.")
    return about, tags("cheese", ["cheese wedge", "cheese board", "swiss cheese", "food"], "surface", {"Wood": "oak", "Cheese": "cheese"}), [
        L("Wood", board, .7), L("Cheese", wedge+[crumb], .55)]

# ---- garlic ----
def garlic_string():
    r = random.Random(5)
    bulbs, ties = [], []
    spec = [(-.052, .36, .02, .043), (.056, .33, .016, .046), (-.02, .275, .056, .049), (.062, .215, .042, .044),
            (-.058, .205, .032, .047), (.004, .14, .056, .048), (-.044, .082, .034, .042), (.046, .098, .024, .045)]
    for i, (x, y, z, R) in enumerate(spec):
        R *= 1.13; x *= .86
        lean = -x*520+r.uniform(-7, 7); fwd = -z*260+r.uniform(-5, 5)          # neck toward the braid
        c = GARLIC if i % 3 else "#ded0bc"
        k = [lathe("bulb", [0, 0, 0], [[.3*R, -.8*R], [.7*R, -.62*R], [.9*R, -.1*R], [.78*R, .38*R], [.4*R, .74*R], [.2*R, 1.08*R], [.14*R, 1.45*R]], c),
             grp("cloves", [ball("clove", [0, 0, 0], [.9*R, 1.55*R, .9*R], c)], at=[0, -.08*R, 0], repeat=rad(7, .57*R), blend=.05*R),
             cyl("root_plate", [0, -.83*R, 0], .26*R, .2*R, ROOTS, round=.5),
             grp("roots", [rod("root", [.1*R, -.82*R, 0], [.42*R, -1.14*R, 0], .0042, ROOTS)], repeat=rad(6, 0))]
        bulbs.append(grp(f"garlic{i}", k, at=[x, y, z], rotate=[fwd, r.uniform(0, 50), lean]))
        a = math.radians(lean); h = 1.3*R
        neck = [x-math.sin(a)*h, y+math.cos(a)*h*.95, z*.55]
        ties.append(rod(f"stalk{i}", neck, [neck[0]*.15, neck[1]+.035, .004], .0095, STRAW))
    braid = []
    for k in range(3):
        pts = []
        for i in range(37):
            yy = .1+i*.0103; th = i*.0103/.085*2*math.pi+k*2*math.pi/3
            pts.append([.019*math.sin(th), yy, .012*math.sin(2*th), .0115])
        braid.append(spline(f"strand{k}", pts, STRAW if k != 1 else "#b3924a"))
    ends = [rod(f"end{i}", [x*.25, .47, z*.4], [x, t, z], .0105, STRAW, round=.3) for i, (x, t, z) in enumerate([(-.036, .545, .0), (-.014, .57, .008), (.01, .556, -.008), (.035, .537, .006)])]
    wrap = [grp("wrap", [cyl("turn", [0, 0, 0], .029, .0125, ROPE, round=.8)], at=[0, .48, 0], repeat=lin(ny=3, sy=.012)),
            grp("loop", [cyl("o", [0, 0, 0], .036, .016, ROPE, axis="z", round=.8), cyl("i", [0, 0, 0], .019, .1, ROPE, axis="z", mode="sub")], at=[0, .527, -.022])]
    about = ("Mass: eight garlic bulbs (lathe with a pointed neck, seven clove grooves as one radial cut, root tuft) on a real three-strand braid. Added: stalks into the braid, "
             "cut ends above a three-turn twine wrap with a hanging loop. Back near z 0.")
    z0 = lambda n, sh: grp(n, sh, at=[0, -.0187, .037])
    bulbs, braid_all, wrap = [z0("bulbs", bulbs)], [z0("braid", braid+ties+ends)], [z0("cord", wrap)]
    return about, tags("garlic", ["garlic string", "garlic braid", "bulbs", "vampire ward"], "wall", {"Garlic": "vegetable", "Straw": "straw", "Rope": "rope"}), [
        L("Garlic", bulbs, .6), L("Straw", braid_all, .9), L("Rope", wrap, .95)]

# ---- herbs ----
def herb_bundle():
    r = random.Random(3)
    Y = .385
    def leaf(a, b, c, roll):
        # one leaf of an opposite pair, stalk end at the origin, pointing out and down; the group mirrors it
        return grp("leaf", [almond("blade", [0, -b*.92, 0], a, b, .011, c), box("fold", [0, -b*.92, .006], [.0042, b*1.5, .006], "#a9bd6a", mode="sub")], rotate=[0, roll, 40])
    stems, leaves = [], []
    # (end x, end y, end z, kind)
    plan = [(-.15, .13, .0, 2), (-.115, .075, .035, 1), (-.075, .035, -.01, 0), (-.04, .07, .06, 0), (.0, .015, .02, 0), (.04, .06, .058, 0), (.078, .03, -.008, 0),
            (.118, .085, .03, 1), (.152, .135, .0, 2), (-.05, .15, .066, 0), (.052, .14, .07, 1), (.004, .105, .074, 0)]
    for i, (x, y, z, kind) in enumerate(plan):
        nx, nz = x*.14, z*.3+r.uniform(-.008, .008)
        top = [-x*.3+r.uniform(-.008, .008), .475+r.uniform(-.015, .025), nz*.5]
        mid = [x*.6, (Y+y)/2-.01, z*.85]
        stems.append(spline(f"stem{i}", [top+[.0105], [nx, Y, nz, .0105], mid+[.01], [x, y+.03, z, .01]], "#77813f" if i % 2 else "#8c8a4a"))
        col = ["#66813a", "#55732f", "#7e8a4c"][i % 3]
        a, b = [(.025, .048), (.014, .035), (.0085, .031)][kind]
        n, t0 = (3, .25) if kind == 2 else (2, .2)
        end = [x, y+.03, z]
        d = [e-m for e, m in zip(end, mid)]
        p = [m+v*(1+t0)/2 for m, v in zip(mid, d)]
        step = math.hypot(d[0], d[1])*(1-t0)/(n-1)
        leaves.append(grp(f"pairs{i}", [leaf(a, b, col, r.uniform(-30, 30))], at=p,
                          rotate=[0, 0, math.degrees(math.atan2(d[0], -d[1]))], repeat=lin(ny=n, sy=step), mirror="x"))
        leaves.append(almond(f"tip{i}", [x*1.02, y-b*.45+.035, z+.004], a*.9, b*.9, .011, col, rotate=[0, r.uniform(-25, 25), x*180]))
    cord = [grp("turns", [cyl("turn", [0, 0, 0], .041, .013, ROPE, round=.8)], at=[0, Y, .006], repeat=lin(ny=4, sy=.0122)),
            ball("knot", [.012, Y+.004, .047], [.026, .024, .02], ROPE),
            rod("tail", [.012, Y, .05], [.03, Y-.055, .058], .0055, ROPE), rod("tail2", [.01, Y, .05], [-.006, Y-.07, .056], .0055, ROPE),
            grp("loop", [cyl("o", [0, 0, 0], .034, .012, ROPE, axis="z", round=.8), cyl("i", [0, 0, 0], .021, .1, ROPE, axis="z", mode="sub")], at=[-.028, Y+.045, -.02], rotate=[0, 0, 40])]
    about = ("Mass: twelve stems pinched at one neck, cut ends above, fanning below. Added: leaves in mirrored opposite pairs (almond with a centre fold) in three sizes, "
             "a four-turn cord with knot, tails and hanging loop. Back near z 0.")
    up = lambda n, sh: grp(n, sh, at=[0, .0247, .037])
    stems, leaves, cord = [up("sprigs", stems+leaves)], [], [up("binding", cord)]
    return about, tags("herbs", ["herb bundle", "dried herbs", "bay leaves", "bunch of herbs", "sage"], "wall", {"Herb": "herb", "Rope": "rope"}), [
        L("Herb", stems+leaves, .85), L("Rope", cord, .95)]

# ---- sausages ----
def sausage_links():
    r = random.Random(9)
    def path(u):                                      # flat spiral, outer end first
        th = math.radians(100+u); R = .178-.078*min(u, 440)/360
        return R*math.cos(th), -R*math.sin(th)*.9
    fine = [path(u*1.0) for u in range(0, 560)]
    s = [0]
    for a, b in zip(fine, fine[1:]): s.append(s[-1]+math.dist(a, b))
    def at(d):
        i = next((i for i, v in enumerate(s) if v >= d), len(s)-1); return fine[i], i
    links, joints = [], []
    d = 0.0; n = 0; ends = []
    while d < s[-1]-.1:
        ln = r.uniform(.118, .145); rr = r.uniform(.029, .034)
        ln = min(ln, s[-1]-d)
        pts = []
        for f, k in ((.04, .33), (.14, .84), (.3, .99), (.5, 1.03), (.7, 1.0), (.86, .86), (.96, .34)):
            (x, z), u = at(d+f*ln)
            lift = max(0, min(1, (u-425)/60))*.056       # the inner end climbs and rests on the turn before it
            pts.append([x, rr+lift, z, rr*k])
        links.append(spline(f"link{n}", pts, SAUS if n % 2 else "#9c4429"))
        ends.append((pts[0], pts[-1])); d += ln+.026; n += 1
    for i, (p, q) in enumerate(zip(ends, ends[1:])):
        a, b = p[1], q[0]
        joints += [rod(f"neck{i}", a[:3], b[:3], .0095, SAUS_D),
                   ball(f"twist{i}", [(a[0]+b[0])/2, (a[1]+b[1])/2+.001, (a[2]+b[2])/2], [.021+.001*(i % 3), .027-.001*(i % 4), .021+.001*(i % 2)], "#a9754f")]
    e = ends[0][0]; g = .0095
    tx, tz = path(-12); ux, uz = path(-24)
    cord = [rod("tie", e[:3], [tx, .022, tz], g, SAUS_D),
            cyl("whip", [tx, .022, tz], .014, .016, TWINE, rotate=[0, -8, 90], round=.5),
            spline("string", [[tx, .022, tz, .01], [ux+.01, .01, uz-.012, .01], [ux+.07, .01, uz-.04, .01], [ux+.075, .01, uz+.01, .01], [ux+.03, .01, uz+.005, .01], [ux+.01, .01, uz-.05, .01]], TWINE)]
    about = ("Mass: a flat spiral coil of plump curved links (splines swelling in the middle, no two alike), the inner end climbing to rest on the turn before. "
             "Added: pinched twisted joints, a twine whip and loop at the outer end.")
    return about, tags("sausages", ["sausage links", "sausage coil", "bangers", "meat"], "surface", {"Meat": "meat", "Rope": "rope"}), [
        L("Meat", links+joints+cord[:1], .5), L("Rope", cord[1:], .95)]

TYPES = ["ham_platter", "bread_loaf", "cheese_board", "garlic_string", "herb_bundle", "sausage_links"]
if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        about, tg, layers = globals()[t]()
        d = ROOT / "fantasy/props/food" / t / "candidates"
        d.mkdir(exist_ok=True)
        n = next(i for i in range(1, 99) if not (d / f"c{i:02d}.json").exists())
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"c{n:02d}.json", "w"), indent=1)
        print(t, f"c{n:02d}")
