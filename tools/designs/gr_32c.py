"""Grow sheet 32, rows 5 and 6: snacks. Heaps are settled by a small drop rule (heap), so every piece rests on another."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
import numpy as np

SURF = {"mount": "surface", "setting": ["kitchen"]}


def mat(rx, ry):
    a, b = math.radians(rx), math.radians(ry)
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    return Y @ X


def heap(items, sink=.002, w=.3, reach=.06, squash=.8):
    """items: (cloud [[x,y,z,r]...] in the piece's frame, x, z, yaw, [tilts]). Each is let fall at many places in an oval of
    half width reach and takes the one where it lies lowest and nearest the middle (w: how much nearness counts; more = a
    taller heap), always touching a piece already there. Returns [(at, rotate)]."""
    there = np.zeros((0, 4)); out = []
    for k, (cloud, x, z, yaw, tilts) in enumerate(items):
        c = np.array(cloud, float); best = None
        places = [(0, 0)] if not k else [(x, z), *[(reach*math.sqrt((i+.5)/90)*math.cos(i*2.4+k), reach*squash*math.sqrt((i+.5)/90)*math.sin(i*2.4+k)) for i in range(90)]]
        for t in tilts:
            p = c[:, :3] @ mat(t, yaw).T; r = c[:, 3]; floor = float((r-p[:, 1]).max())
            for px, pz in places:
                y = floor; touch = not len(there)
                if len(there):
                    h2 = (p[:, None, 0]+px-there[None, :, 0])**2+(p[:, None, 2]+pz-there[None, :, 2])**2; s = r[:, None]+there[None, :, 3]; m = h2 < s*s
                    if m.any():
                        need = float(np.where(m, there[None, :, 1]+np.sqrt(np.maximum(s*s-h2, 0))-p[:, None, 1], -1e9).max())
                        y = max(floor, need-sink); touch = need > floor+sink*.2
                if not touch: continue
                score = y+float(p[:, 1].mean())+w*math.hypot(px, pz/squash)
                if best is None or score < best[0]: best = (score, [px, y, pz], t, p, r)
        _, at, t, p, r = best; out.append((at, [t, yaw, 0]))
        there = np.vstack([there, np.column_stack([p+at, r])])
    return out


def put(n, kids, pose, **k): return grp(n, kids, at=P(*pose[0]), rotate=[round(q, 2) for q in pose[1]], **k)


def spots(n, rx, rz, rng):
    """n places filling an oval, middle first."""
    return [(rx*math.sqrt((i+.4)/n)*math.cos(i*2.4), rz*math.sqrt((i+.4)/n)*math.sin(i*2.4)) for i in range(n)]


@piece("onion_rings")
def onion_rings():
    # rings 8 cm across, 1.8 cm thick; heap 18 cm
    rng = random.Random(4); R, t = .032, .0092
    cloud = [[R*math.cos(a), 0, R*math.sin(a), t] for a in np.linspace(0, 2*math.pi, 28)[:-1]]
    pl = [(-.042, -.022), (.04, -.026), (.0, .012), (-.04, .03), (.043, .028), (.004, -.012)]
    items = [(cloud, x, z, rng.uniform(0, 360), [0] if i < 3 else [-30, -22, 22, 30]) for i, (x, z) in enumerate(pl)]
    kids = []
    for i, pose in enumerate(heap(items, .003, w=.22, reach=.062)):
        C = ["#e79a32", "#efa63c", "#dd8c2a"][i % 3]; k = R*(1+rng.uniform(-.07, .08))
        ring_ = torus("ring", [0, 0, 0], k, t, C)
        lumps = [ball("crumb", [0, t*.72, 0], .0062, C, repeat=rad(13, k*1.04), blend=.002), ball("crumb_out", [0, .001, 0], .0062, C, repeat=rad(15, k+t*.78), blend=.002), ball("crumb_in", [0, t*.5, 0], .005, C, repeat=rad(9, k-t*.6), blend=.002)]
        kids.append(put(f"onion_ring{i}", [ring_, *lumps], pose))
    return "Six battered onion rings heaped, each 8 cm across with a rough crumb coat", [layer("Bread", "bread", kids, rough=.75)], SURF


@piece("curly_fries")
def curly_fries():
    # coils 3.4 cm across, tube 8 mm, 4 to 7 cm long; heap 18 cm
    rng = random.Random(7); tube = .0047
    specs = []
    for i in range(15):
        turns = rng.choice([1.5, 2.5, 2.5, 3, 3.5]); R = rng.uniform(.0135, .017); pitch = rng.uniform(.0125, .016)
        n = int(turns*10)
        pts = [(R*math.cos(2*math.pi*j/10), R*math.sin(2*math.pi*j/10), pitch*(j/10-turns/2)) for j in range(n+1)]
        specs.append(pts)
    pl = spots(15, .062, .045, rng)
    items = [([[*p, tube] for p in pts]+[[*((np.array(a)+b)/2), tube] for a, b in zip(pts, pts[1:])], x, z, rng.uniform(-80, 80)+(90 if i % 3 else 0), [-20, -10, 0, 10, 20]) for i, (pts, (x, z)) in enumerate(zip(specs, pl))]
    kids = []
    for i, (pts, pose) in enumerate(zip(specs, heap(items, .0025, w=.32, reach=.07))):
        C = ["#e49a2e", "#eeaa3a", "#d98a24"][i % 3]
        kids.append(put(f"fry{i}", [rod(f"c{j}", a, b, tube, C, round_=1, blend=.0016) for j, (a, b) in enumerate(zip(pts, pts[1:]))], pose))
    return "A heap of spiral-cut curly fries", [layer("Vegetable", "vegetable", kids, rough=.65)], SURF


@piece("tater_tots")
def tater_tots():
    # barrels 4.4 cm long, 3 cm thick; heap 16 cm
    rng = random.Random(2); L, r = .044, .0152
    cloud = [[0, 0, z, r] for z in (-.007, 0, .007)]
    pl = [(-.048, .026), (.0, .036), (.048, .022), (-.052, -.012), (-.004, -.004), (.048, -.018), (-.024, -.038), (.024, -.036), (-.024, .006), (.022, .004), (.0, -.022), (.0, .012)]
    yaws = [70, 100, 40, 20, -60, 80, 95, 60, -40, 35, 90, 60]
    items = [(cloud, x, z, y, [-20, -10, 0, 10, 20]) for (x, z), y in zip(pl, yaws)]
    kids = []
    for i, pose in enumerate(heap(items, .0035, w=.5, reach=.065)):
        C = ["#e7a63a", "#f0b449", "#dd9a32"][i % 3]
        body = [cyl("body", [0, 0, 0], r, L, C, axis="z", round=.35)]
        for j in range(3):
            z = -.012+.012*j
            body.append(grp(f"bits{j}", [ball("bit", [0, 0, 0], .0075, C, repeat=rad(9, r*.87, "z"), blend=.0018)], at=[0, 0, z], rotate=[0, 0, j*19+i*7], blend=.0018))
        body.append(ball("end_bit", [0, 0, L/2-.0015], .007, C, repeat=rad(6, r*.5, "z"), blend=.0018))
        kids.append(put(f"tot{i}", body, pose))
    return "A pile of golden tater tots", [layer("Vegetable", "vegetable", kids, rough=.7)], SURF


@piece("sweet_potato_fries")
def sweet_potato_fries():
    # sticks 9 mm square, 7 to 11 cm; heap 15 cm
    rng = random.Random(11); w = .0095
    lens = [rng.uniform(.075, .108) for _ in range(24)]; pl = spots(24, .034, .03, rng)
    items = []
    for i, (l, (x, z)) in enumerate(zip(lens, pl)):
        cloud = [[0, 0, s, w*.55] for s in np.linspace(-l/2+.004, l/2-.004, 18)]
        yaw = (62 if i % 2 else -55)+rng.uniform(-28, 28)
        items.append((cloud, x, z, yaw, list(range(-24, 25, 4))))
    kids = []
    for i, (l, pose) in enumerate(zip(lens, heap(items, .0012, w=.11, reach=.04))):
        C = ["#e2671b", "#ee7a22", "#d65a17"][i % 3]
        kids.append(put(f"fry{i}", [bx("stick", -w/2, w/2, -w/2, w/2, -l/2, l/2, C, round=.3), bx("crisp_end", -w*.52, w*.52, -w*.52, w*.52, l/2-.006, l/2+.0008, "#98400f", round=.35),
                                    bx("crisp_tail", -w*.4, w*.4, -w*.4, w*.4, -l/2-.002, -l/2+.004, "#a84a12", round=.4)], pose))
    return "A heap of square-cut sweet potato fries with browned ends", [layer("Vegetable", "vegetable", kids, rough=.65)], SURF


@piece("potato_salad")
def potato_salad():
    # bowl 18 cm across, 7 cm high
    rng = random.Random(5); B, C = "#d9d3c4", "#f0e6b4"
    bowl = shell("bowl", [[.045, 0], [.052, .006], [.075, .022], [.087, .045], [.090, .070]], .006, B, floor=.01)
    rim = torus("lip", [0, .070, 0], .0868, .0036, "#a99f8c")
    fill = [lathe("cream", [0, 0, 0], [[.04, .012], [.076, .032], [.0835, .056], [.076, .068], [.052, .078], [.022, .084], [.002, .085]], C)]
    def top(r): return float(np.interp(r, [0, .022, .052, .076], [.085, .084, .078, .068]))
    for i, (x, z) in enumerate(spots(34, .070, .070, rng)):
        r = math.hypot(x, z); s = rng.uniform(.016, .025)
        col = ["#f3e7a8", "#f5edc4", "#eeda8c"][i % 3]
        fill.append(box(f"chunk{i}", P(x, top(r)-.002, z), P(s, s*.75, s*.9), col, round=.7, blend=.0065, rotate=[round(rng.uniform(-30, 30)), round(rng.uniform(0, 90)), round(rng.uniform(-30, 30))]))
    herbs, red = [], []
    for i, (x, z) in enumerate(spots(17, .060, .060, rng)):
        x, z = x*math.cos(1.1)-z*math.sin(1.1), x*math.sin(1.1)+z*math.cos(1.1); y = top(math.hypot(x, z))+.0058
        (herbs if i % 3 else red).append(box("leaf" if i % 3 else "fleck", P(x, y, z), [.0085, .004, .004] if i % 3 else [.0055, .004, .0055], "#5f7d33" if i % 3 else "#c0492a", round=.4, rotate=[0, i*47, 0]))
    stems = [rod(f"stem{i}", [*h["at"]], [h["at"][0], h["at"][1]-.009, h["at"][2]], .0016, "#5f7d33") for i, h in enumerate(herbs)]
    stems += [rod(f"rstem{i}", [*h["at"]], [h["at"][0], h["at"][1]-.009, h["at"][2]], .0018, "#c0492a") for i, h in enumerate(red)]
    return "Bowl of creamy potato salad with chunks, parsley and paprika", [layer("Ceramic", "ceramic", [bowl, rim], finish="glazed"), layer("Vegetable", "vegetable", fill, rough=.55),
                                                                        layer("Herb", "herb", herbs+red+stems)], SURF


@piece("potato_chips")
def potato_chips():
    # ridged chips about 6.5 x 5 cm, 5 mm thick at the ridges; heap 17 cm
    rng = random.Random(8); r = .0029; xs = [-.028+.0051*j for j in range(12)]
    def shape(bend, k):
        rows = []
        for j, x in enumerate(xs):
            half = k*.026*math.sqrt(max(1-(x/.0325)**2, .05))
            rows.append((x*k, bend*(x/.028)**2+(.0011 if j % 2 else 0), half))
        return rows
    specs = [shape(rng.choice([.006, .009, -.006, .007]), rng.uniform(.9, 1.08)) for _ in range(17)]
    pl = spots(17, .058, .042, rng)
    items = [([[x, y, z, r] for x, y, h in s for z in np.linspace(-h+r, h-r, 9)], px, pz, rng.uniform(-60, 60), list(range(-20, 21, 5))) for s, (px, pz) in zip(specs, pl)]
    kids = []
    for i, (s, pose) in enumerate(zip(specs, heap(items, .0016, w=.28, reach=.062))):
        C = ["#f0cc62", "#f5d674", "#e9c052"][i % 3]
        rows = []
        for j, (x, y, h) in enumerate(s):
            rows.append(rod(f"ridge{j}", [x, y, -h+r], [x, y, h-r], r, "#d9a640" if j in (0, 11) else C, round_=1, blend=.0024))
        kids.append(put(f"chip{i}", rows, pose))
    return "A heap of ridged potato chips", [layer("Vegetable", "vegetable", kids, rough=.6)], SURF


@piece("tortilla_chips_and_salsa")
def tortilla_chips_and_salsa():
    # bowl 11 cm across, 4.6 cm high; triangle chips 7.5 cm; 26 cm over all
    rng = random.Random(3); T, S1 = "#a4592f", "#b92f1c"
    bowl = shell("bowl", [[.034, 0], [.042, .004], [.052, .018], [.056, .034], [.057, .046]], .0055, T, floor=.008)
    lip = torus("lip", [0, .046, 0], .0545, .0034, "#8c4825")
    salsa = [lathe("salsa", [0, 0, 0], [[.036, .007], [.048, .022], [.0525, .037], [.044, .041], [.002, .043]], S1)]
    for i, (x, z) in enumerate(spots(26, .044, .044, rng)):
        salsa.append(ball(f"chunk{i}", P(x, .0415+rng.uniform(-.001, .0018), z), rng.uniform(.0075, .012), ["#c8361f", "#a82616", "#d2482a", "#c8361f", "#d8a23c", "#7d8a32"][i % 6] , blend=.0025))
    def chip(n, col, side=.078):
        h = side*.866
        pts = [(-side/2, -h/3), (side/2, -h/3), (0, 2*h/3)]
        dots = [ball(f"blister{j}", P(x, y, .0019), [.006, .006, .003], col, blend=.0015) for j, (x, y) in enumerate([(-.012, -.008), (.011, -.011), (.001, .012)])]
        return grp(n, [poly("flat", pts, -.0022, .0022, col, soft=.002), *dots])
    chips = []
    for i in range(12):
        a = i*30+rng.uniform(-6, 6); d = .078+rng.uniform(-.004, .007); col = ["#e8bc50", "#efc862", "#dfae44"][i % 3]
        # tip points outward: the flat triangle lies with +y of its outline along -z, then is yawed
        tri = grp("lay", [chip("chip", col)], rotate=[-90, 0, 0])
        chips.append(grp(f"c{i}", [grp("tilt", [tri], rotate=[-4-(i % 2)*3, 0, 0])], at=P(d*math.sin(math.radians(a)), .0062+(i % 2)*.0045, d*math.cos(math.radians(a))), rotate=[0, round(a+180, 1), 0]))
    dip = grp("dipped", [chip("chip", "#efc862", .082)], at=[.026, .068, -.012], rotate=[-10, -8, -38])
    return "Terracotta bowl of chunky salsa in a ring of tortilla chips, one stuck in the dip", [layer("Terracotta", "terracotta", [bowl, lip]), layer("Vegetable", "vegetable", salsa, rough=.35),
                                                                                             layer("Bread", "bread", chips+[dip], rough=.75)], SURF


@piece("mozzarella_sticks")
def mozzarella_sticks():
    # sticks 9 cm x 2.7 cm; sauce cup 7 cm; 20 cm over all
    rng = random.Random(9); C, W = "#d9892b", "#f6ecc4"; r = .0135
    def lumps(n, l, col):
        out = [cyl("body", [0, 0, 0], r, l, col, axis="z", round=.45)]
        m = max(2, int(l/.011))
        for j in range(m):
            z = -l/2+.008+j*(l-.016)/max(m-1, 1)
            out.append(grp(f"crumbs{j}", [ball("crumb", [0, 0, 0], .0064, col, repeat=rad(9, r*.9, "z"), blend=.0018)], at=P(0, 0, z), rotate=[0, 0, j*23], blend=.0018))
        return out
    cloud = lambda l: [[0, 0, s, r] for s in np.linspace(-l/2+r, l/2-r, 12)]
    L = .092
    lay = [(-.030, -.004, 48, [0, 4, -4]), (-.020, .028, 55, [0, 4, -4]), (-.022, -.034, 95, [0]), (-.020, .004, -52, list(range(-24, 25, 4)))]
    items = [(cloud(L), x, z, y, t) for x, z, y, t in lay]
    poses = heap(items, .002)
    sticks = [put(f"stick{i}", lumps("s", L, ["#d9892b", "#e29532", "#d48225"][i % 3]), p) for i, p in enumerate(poses)]
    # the pulled stick: two halves joined by stretched cheese
    pull = grp("pulled", [grp("half_a", lumps("a", .046, C), at=[0, 0, -.033]), grp("half_b", lumps("b", .036, C), at=[0, 0, .036])], at=[.036, r+.001, .030], rotate=[0, 68, 0])
    cheese = grp("pull", [ball("face_a", [0, 0, -.0105], [.019, .019, .009], W), ball("face_b", [0, 0, .0185], [.019, .019, .009], W),
                          rod("string", [-.002, .001, -.011], [-.001, -.003, .019], .0042, W, round_=1, blend=.006), rod("string2", [.005, -.002, -.011], [.004, -.006, .019], .0026, W, round_=1, blend=.004)],
                 at=[.036, r+.001, .030], rotate=[0, 68, 0])
    tip = ball("cheese_end", P(*(np.array(poses[3][0])+mat(*poses[3][1][:2]) @ [0, 0, L/2-.002])), .0165, W)
    cup = shell("cup", [[.025, 0], [.029, .004], [.035, .032]], .0038, "#d8cbb8", at=[.052, 0, -.028], floor=.006)
    sauce = [cyl("sauce", [.052, .0155, -.028], .0297, .022, "#b02b18"), ball("swirl", [.052, .026, -.028], [.040, .006, .040], "#bd3520", blend=.003)]
    return "Breaded mozzarella sticks, one pulled apart into a cheese string, with a cup of tomato sauce", [layer("Bread", "bread", sticks+[pull], rough=.8), layer("Cheese", "cheese", [cheese, tip], rough=.45),
                                                                                                    layer("Ceramic", "ceramic", [cup], finish="glazed"), layer("Vegetable", "vegetable", sauce, rough=.35)], SURF


@piece("popcorn_bucket")
def popcorn_bucket():
    # bucket 17 cm high, 18 cm across at the rim; popcorn mounded to 23 cm
    rng = random.Random(6); W, S1 = "#f1e5cc", "#d8ab73"
    prof = [[.064, 0], [.066, .004], [.089, .165]]
    body = shell("cup", prof, .0035, W, floor=.008)
    stripes = grp("stripes", [lathe("skin", [0, 0, 0], [[.0675, .008], [.0891, .158]], S1), lathe("core", [0, 0, 0], [[.0650, .004], [.0874, .162]], S1, mode="sub"),
                              box("wedges", [0, .083, 0], [.027, .19, .03], S1, mode="intersect", repeat=rad(9, .078))])
    lip = torus("rim", [0, .165, 0], .0885, .0042, "#fbf4e4")
    foot = torus("foot", [0, .0035, 0], .0645, .0035, "#fbf4e4")
    corn = [lathe("packed", [0, 0, 0], [[.070, .10], [.0845, .160], [.066, .176], [.040, .196], [.002, .205]], "#e9cf80")]
    def kernel(n, at, i):
        col = ["#fbefc6", "#fdf5d8", "#f4dd92", "#fbefc6"][i % 4]; s = rng.uniform(.017, .023)
        M = mat(rng.uniform(-60, 60), rng.uniform(0, 360))
        kids = [ball("puff0", [0, 0, 0], s, col)]
        for j, v in enumerate([(1, .25, 0), (-.6, .5, .8), (-.4, -.1, -1), (.1, 1, -.1)]):
            v = M @ (np.array(v, float)/np.linalg.norm(v))*s*.55
            kids.append(ball(f"puff{j+1}", P(*v), s*rng.uniform(.62, .78), col, blend=.0012))
        return grp(n, kids, at=P(*at))
    pts = []
    for ring_r, n, y in [(.074, 19, .172), (.060, 14, .190), (.044, 10, .206), (.025, 6, .216), (.004, 1, .224)]:
        for k in range(n):
            a = 2*math.pi*(k+.5*(n % 2))/n+rng.uniform(-.12, .12)
            pts.append((ring_r*math.cos(a), y+rng.uniform(-.004, .004), ring_r*math.sin(a)))
    corn += [kernel(f"kernel{i}", p, i) for i, p in enumerate(pts)]
    return "Striped paper bucket heaped with popcorn", [layer("Paper", "paper", [body, stripes, lip, foot], hollow=False), layer("Vegetable", "vegetable", corn, rough=.8)], SURF


@piece("cheese_puffs")
def cheese_puffs():
    # crooked puffs 6 to 8 cm long, 1.8 cm thick; heap 15 cm
    rng = random.Random(12); specs = []
    for i in range(13):
        l = rng.uniform(.058, .078); b = rng.uniform(.008, .017)*rng.choice([-1, 1]); r = rng.uniform(.0088, .0102)
        specs.append([(0, 0, -l/2, r*.85), (b*.8, 0, -l/6, r*1.05), (b*.8, 0, l/6, r), (0, 0, l/2, r*.9)])
    def samples(s):
        q = np.array(s, float)
        return [list(q[a]+(q[a+1]-q[a])*t) for a in range(3) for t in np.linspace(0, 1, 5)]
    pl = spots(13, .045, .034, rng)
    items = [(samples(s), x, z, (60 if i % 2 else -45)+rng.uniform(-35, 35), list(range(-24, 25, 6))) for i, (s, (x, z)) in enumerate(zip(specs, pl))]
    kids = []
    for i, (s, pose) in enumerate(zip(specs, heap(items, .0025, w=.36, reach=.062))):
        C = ["#f5950f", "#ffa51e", "#ee8708"][i % 3]
        body = [spl("puff", s, C)]
        for j, q in enumerate(samples(s)[1:-1]):
            for m in (0, 1):
                a = j*2.3+i+m*2.9; body.append(ball(f"lump{j}_{m}", P(q[0]+math.cos(a)*q[3]*.85, math.sin(a)*q[3]*.85, q[2]+m*.003), .0068, C, blend=.0018))
        kids.append(put(f"cheese_puff{i}", body, pose))
    return "A heap of crooked orange cheese puffs", [layer("Cheese", "cheese", kids, rough=.85)], SURF


@piece("trail_mix")
def trail_mix():
    # peanuts, almonds, cashews, raisins and seeds in a flat heap 17 cm across
    rng = random.Random(14)
    kinds = ["peanut"]*26+["almond"]*18+["cashew"]*10+["raisin"]*22+["seed"]*10
    rng.shuffle(kinds)
    specs = []
    for k in kinds:
        if k == "peanut": sh = [ball("nut", [0, 0, 0], [.0125, .0115, .019], rng.choice(["#e0b676", "#d8a862", "#e8c48a"]))]; cl = [[0, 0, z, .0058] for z in (-.0035, .0035)]
        elif k == "almond":
            c = rng.choice(["#a5602e", "#b46c36"])
            sh = [ball("nut", [0, 0, -.001], [.0135, .009, .021], c), ball("tip", [0, 0, .0085], [.0055, .0052, .009], c, blend=.004)]; cl = [[0, 0, z, .005] for z in (-.005, .001, .008)]
        elif k == "cashew":
            c = "#efd39a"; pts = [(.0035, 0, -.011), (-.0035, 0, -.0055), (-.0045, 0, .0045), (.0035, 0, .0105)]; rr = [.0056, .0063, .0055, .0046]
            sh = [rod(f"s{j}", pts[j], pts[j+1], rr[j], c, round_=1, blend=.002) for j in range(3)]; cl = [[*p, .0055] for p in pts]
        elif k == "raisin":
            c = rng.choice(["#4a2130", "#5a2a2c", "#3b1c2e"])
            sh = [ball("body", [0, 0, 0], [.0105, .0095, .0145], c)]+[ball(f"wrinkle{j}", P(.0033*math.cos(j*2.1), .0028*math.sin(j*2.9), -.0045+.0031*j), .0062, c, blend=.0008) for j in range(4)]; cl = [[0, 0, z, .0052] for z in (-.0028, .0028)]
        else:
            c = rng.choice(["#8d9a4c", "#a0a85a"]); sh = [ball("seed", [0, 0, 0], [.0095, .0052, .0155], c), ball("tip", [0, 0, .006], [.0045, .004, .006], c, blend=.003)]; cl = [[0, 0, z, .0029] for z in (-.004, 0, .005)]
        specs.append((sh, cl))
    pl = spots(len(kinds), .066, .054, rng); order = list(range(len(pl)))
    items = [(cl, x+rng.uniform(-.003, .003), z+rng.uniform(-.003, .003), rng.uniform(0, 360), [-25, -12, 0, 12, 25]) for (sh, cl), (x, z) in zip(specs, pl)]
    # the outer ones first, the middle ones on top of them
    mid = items[:30]; rest = items[30:]; seq = rest+mid; sq = specs[30:]+specs[:30]
    kids = [put(f"{i}", sh, pose) for i, ((sh, cl), pose) in enumerate(zip(sq, heap(seq, .0022, w=.3, reach=.075)))]
    return "A heap of trail mix: peanuts, almonds, cashews, raisins and pumpkin seeds", [layer("Vegetable", "vegetable", kids, rough=.5)], SURF


@piece("beef_jerky")
def beef_jerky():
    # strips about 14 x 3.5 cm, 7 mm thick, crossed; 17 cm over all
    rng = random.Random(10); t = .0034
    def outline(l, w):
        zs = np.linspace(-l/2, l/2, 5)
        return [(z, w/2*rng.uniform(.72, 1.08), -w/2*rng.uniform(.72, 1.08), rng.uniform(-.0035, .0035)) for z in zs]
    specs = [outline(rng.uniform(.12, .15), rng.uniform(.032, .040)) for _ in range(6)]
    lay = [(-.012, -.030, 78), (.006, .030, 104), (-.010, .004, 70), (.004, -.010, 112), (.006, .012, 86), (.0, -.002, 36)]
    items = []
    for s, (x, z, yaw) in zip(specs, lay):
        cl = [[sh+u, 0, zz, t] for zz, a, b, sh in [tuple(np.array(p)+(np.array(q)-p)*f) for p, q in zip(np.array(s), np.array(s)[1:]) for f in np.linspace(0, 1, 7)] for u in np.linspace(b+t, a-t, 6)]
        items.append((cl, x, z, yaw, list(range(-12, 13, 2))))
    kids = []
    for i, (s, pose) in enumerate(zip(specs, heap(items, .0012, w=.04, reach=.035))):
        C = ["#84301f", "#943a24", "#74251b"][i % 3]; D = "#4a120e"
        body = []
        for j, (p, q) in enumerate(zip(s, s[1:])):
            # one trapezoid piece per stretch, drawn in the outline plane and laid flat
            pts = [(p[3]+p[2], -p[0]+.001), (p[3]+p[1], -p[0]+.001), (q[3]+q[1], -q[0]-.001), (q[3]+q[2], -q[0]-.001)]
            body.append(grp(f"seg{j}", [poly("p", [pts[3], pts[2], pts[1], pts[0]], -t, t, C, soft=.0015)], rotate=[-90, 0, 0], blend=.0015))
        for k in range(3):
            x = -.009+.009*k+rng.uniform(-.002, .002); l = (s[-1][0]-s[0][0])*rng.uniform(.28, .4); z = rng.uniform(-.025, .025)
            body.append(rod(f"grain{k}", [x, t+.0008, z-l/2], [x+rng.uniform(-.006, .006), t+.0008, z+l/2], .0017, D, round_=1, mode="sub", blend=.0015))
        for k in range(9):
            body.append(ball(f"knot{k}", P(rng.uniform(-.011, .011), t*.6, rng.uniform(-.05, .05)), [.008, .0035, .014], "#a8492c" if k % 2 else C, blend=.002))
        kids.append(put(f"strip{i}", body, pose))
    return "Crossed strips of dried beef jerky with torn edges and grain", [layer("Beef", "beef", kids, rough=.55)], SURF


@piece("sunflower_seeds")
def sunflower_seeds():
    # striped seeds 1.7 x .9 x .55 cm, heap 11 cm
    rng = random.Random(15); W, D = "#ddd3bd", "#3d3a37"
    cloud = [[0, 0, z, rr] for z, rr in ((-.0045, .0025), (-.0015, .0027), (.0015, .0023), (.0045, .0016), (.0072, .0009))]
    pl = spots(52, .044, .034, rng)
    order = pl[20:]+pl[:20]
    items = [(cloud, x, z, rng.uniform(0, 360), [-16, -8, 0, 8, 16]) for x, z in order]
    kids = []
    for i, pose in enumerate(heap(items, .0012, w=.14, reach=.05)):
        sh = [ball("husk", [0, 0, -.0018], [.0095, .0056, .0135], W), ball("point", [0, 0, .0036], [.0052, .0038, .0108], W, blend=.0028),
              ball("back", [0, .0009, -.0014], [.0078, .0050, .0134], D), ball("back_point", [0, .0006, .0038], [.0032, .0036, .0094], D, blend=.0022),
              rod("stripe", [0, .0034, -.0062], [0, .0025, .0058], .00048, W, round_=1, mirror="x") ]
        sh[4] = rod("stripe", [.0017, .00315, -.0052], [.0007, .0025, .0048], .00055, W, round_=1, mirror="x")
        kids.append(put(f"seed{i}", sh, pose))
    return "A small heap of striped sunflower seeds", [layer("Vegetable", "vegetable", kids, rough=.45)], SURF


@piece("roasted_chestnuts")
def roasted_chestnuts():
    # nuts 3.6 cm across, 3.2 cm high, heap 11 cm
    rng = random.Random(16); K = "#dba64a"
    prof = [[.0115, 0], [.0172, .005], [.019, .012], [.0165, .022], [.0095, .0295], [.0022, .033]]
    inner = [[r*.9, .0015+h*.9] for r, h in prof]
    shells, kernels, scars = [], [], []
    def nut(n, at, yaw, tilt, i, split):
        C = ["#7a3418", "#883e1c", "#6a2c14"][i % 3]
        body = [lathe("husk", [0, -.016, 0], prof, C), lathe("tuft", [0, -.016, 0], [[.0026, .0315], [.0014, .0365]], "#a98252")]
        k = [lathe("meat", [0, -.016, 0], inner, K)]
        if split:
            body.append(box("slit", [0, .006, .020], [.044, .0125, .024], C, mode="sub", round=1, rotate=[0, 0, 42]))
            k += [ball(f"crack{j}", P((j-3)*.0036+(j % 2)*.001, (j-3)*.0032-(j % 2)*.001+.006, .0122-abs(j-3)*.0009), .0062, ["#eec064", "#c98f38"][j % 2], blend=.0012) for j in range(7)]
        base = [ball("scar", [0, -.0152, 0], [.0232, .0028, .0232], "#c9a06a")]
        for store, sh, nm in ((shells, body, "s"), (kernels, k, "k"), (scars, base, "b")):
            store.append(grp(f"{nm}{i}", sh, at=P(*at), rotate=[tilt, yaw, 0]))
    nut("a", [-.031, .016, -.020], 30, 8, 0, True)
    nut("b", [.028, .016, -.022], -35, 6, 1, False)
    nut("c", [.0, .034, -.006], 5, 16, 2, True)
    nut("d", [-.038, .016, .012], 25, 0, 3, True)
    nut("e", [.038, .016, .011], -40, 12, 4, True)
    nut("f", [.0, .016, .022], -8, -6, 5, True)
    nut("g", [-.002, .016, -.030], 160, 0, 6, False)
    return "A pile of roasted chestnuts, their shells split to show the golden nut", [layer("Wood", "vegetable", shells, rough=.35), layer("Vegetable", "vegetable", kernels, rough=.8), layer("Fruit_scar", "vegetable", scars)], SURF


@piece("pork_rinds")
def pork_rinds():
    # puffed curls 5 cm across, 2 cm thick, heap 15 cm
    rng = random.Random(17); specs = []
    for i in range(13):
        R = rng.uniform(.0165, .0215); a0 = rng.uniform(0, 1); span = rng.uniform(3.4, 4.7); r = rng.uniform(.0085, .0105)
        specs.append([(R*math.cos(a0+span*j/4)*(1+.18*(j % 2)), rng.uniform(-.003, .003), R*math.sin(a0+span*j/4), r*[.75, 1.05, .95, 1.08, .8][j]) for j in range(5)])
    def samples(s):
        q = np.array(s, float)
        return [list(q[a]+(q[a+1]-q[a])*t) for a in range(4) for t in (0, .33, .66)]+[list(q[4])]
    pl = spots(13, .046, .036, rng)
    items = [(samples(s), x, z, rng.uniform(0, 360), list(range(-32, 33, 8))) for s, (x, z) in zip(specs, pl)]
    kids = []
    for i, (s, pose) in enumerate(zip(specs, heap(items, .0035, w=.4, reach=.065))):
        C = ["#f3c675", "#f8d288", "#eab560"][i % 3]
        body = [spl("curl", s, C)]
        for j, q in enumerate(samples(s)):
            a = j*2.6+i; body.append(ball(f"blister{j}", P(q[0]+math.cos(a)*q[3]*.72, q[1]+abs(math.sin(a))*q[3]*.72, q[2]+math.sin(a*1.7)*q[3]*.35), q[3]*.92, C, blend=.0016))
        kids.append(put(f"rind{i}", body, pose))
    return "A heap of curled, puffy pork rinds", [layer("Pork", "pork", kids, rough=.7)], SURF


@piece("rice_cakes")
def rice_cakes():
    # cakes 9.6 cm across, 1.7 cm thick: three stacked, one leaning on the front left
    rng = random.Random(18); R, h = .048, .0168
    def cake(n, faces, i):
        C = ["#f1e6cd", "#ebddbd", "#f5ecd8"][i % 3]
        kids = [cyl("disc", [0, 0, 0], R-.002, h-.003, C, round=.3)]
        g = .0098
        for f in faces:
            for a in range(-6, 7):
                for b in range(-6, 7):
                    x = g*(a+.5*(b % 2))+rng.uniform(-.0012, .0012); z = g*.866*b+rng.uniform(-.0012, .0012)
                    if math.hypot(x, z) > R-.0058: continue
                    col = "#e2cc9c" if rng.random() < .08 else C
                    kids.append(ball(f"grain{len(kids)}", P(x, f*(h/2-.0028), z), [.0108, .0062, .0108], col, blend=.0009))
        for j, y in enumerate((-.0035, .0038)):
            kids.append(grp(f"rim{j}", [ball("rim_grain", [0, 0, 0], [.0105, .0086, .0105], C, repeat=rad(30, R-.0042), blend=.0009)], at=[0, y, 0], rotate=[0, j*6, 0], blend=.0009))
        return grp(n, kids)
    stack = [grp(f"s{i}", [cake("cake", (1,) if i == 2 else (), i)], at=P(.022+dx, h/2+i*(h-.0012), -.018+dz), rotate=[0, i*37, 0]) for i, (dx, dz) in enumerate([(0, 0), (.003, -.002), (-.002, .002)])]
    lean = grp("leaning", [cake("cake", (1,), 0)], at=[-.040, .0345, .016], rotate=[43, 26, 0])
    return "Puffed rice cakes: a stack of three with one leaning against it", [layer("Rice", "rice", stack+[lean], rough=.9)], SURF


run(__file__)
