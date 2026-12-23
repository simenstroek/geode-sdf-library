"""Shared parts and standards of the fantasy set (see _brief/FANTASY.md): the same stone, slate, wheel, chain, candle and flame on
every piece is what makes the set read as one place. Use with sdfkit. y is up, fronts face +z."""
import math, random
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, L

STONE, STONE_L, STONE_D, JOINT = "#9a937f", "#aea78f", "#7f7967", "#5f5b4e"     # wall, coping and trim, plinth and weathered, joints
OAK, OAK_L, OAK_D, PLANK = "#6b4a30", "#86603f", "#4c3423", "#94714c"           # beams, tops and worn edges, recesses, plain boards
IRON, IRON_L, BRASS, PEWTER = "#565a5f", "#7b8086", "#a8843f", "#8d9195"
SLATE, SLATE_D, SHINGLE, BRICK = "#667078", "#5e6870", "#7a5f49", "#97553f"
PLASTER, CANVAS, LEATHER, LEATHER_D = "#d3c8ac", "#cdbf9d", "#6d3f2a", "#4e2c1e"
VELVET, PARCH, WAX, STRAW, ROPE, CLAY = "#7a1f2b", "#d9c79c", "#eadfc0", "#c9a95c", "#b0905c", "#a8653f"
BONE, EARTH, LEAF, GLOW, FLAME, FLAME_L = "#d6cbad", "#5c4a38", "#5f7a3c", "#8fdcf0", "#f08a24", "#ffd25a"
WALL = (3.0, 3.0, .5)      # width, height, thickness of every wall module; thickness centred on z = 0


def stone_wall(W=3.0, H=3.0, t=.5, seed=1, plinth=.32, coping=.18, proud=12, c=STONE, y0=0):
    """Coursed uneven blocks, joints cut in both faces, `proud` blocks standing out on each face. A list of shapes: cut openings after it.
    plinth / coping 0: none. The ends are flush so copies tile."""
    r = random.Random(seed); b, T = y0+plinth, y0+H-coping; n = max(2, round((T-b)/.3))
    ys = [b]; hs = [r.uniform(.78, 1.25) for _ in range(n)]; k = (T-b)/sum(hs)
    for h in hs: ys.append(ys[-1]+h*k)
    beds = [box(f"bed{i}", [0, y, t/2], [W+.1, .026, .05], JOINT, mirror="z") for i, y in enumerate(ys[1:-1])]
    heads, cells = [], []
    for i in range(n):
        m = max(1, round(W/.52)+r.choice([-1, 0, 0, 1])); s = W/(m+(.5 if i % 2 else 1)); o = r.uniform(-.3, .3)*s; xs = [o+(j-(m-1)/2)*s for j in range(m)]
        heads.append(grp(f"heads{i}", [box("head", [0, 0, t/2], [.026, ys[i+1]-ys[i], .05], JOINT, mirror="z")], at=[o, (ys[i]+ys[i+1])/2, 0], repeat=lin(nx=m, sx=s)))
        cells += [((p+q)/2, (ys[i]+ys[i+1])/2, q-p, ys[i+1]-ys[i]) for p, q in zip(xs, xs[1:])]
    out = [box("wall", [0, y0+H/2, 0], [W, H, t], c), grp("joints", beds+heads, mode="sub")]
    for side in (1, -1):
        for j, (x, y, w, h) in enumerate(r.sample(cells, min(proud, len(cells)))):
            out.append(box(f"block{'f' if side > 0 else 'b'}{j}", [x, y, side*(t/2-.03)], [w-.03, h-.03, .06+r.uniform(.03, .07)], r.choice([c, STONE_L, STONE_D]), round=.35))
    if plinth: out += [box("plinth", [0, y0+plinth/2, 0], [W, plinth, t+.12], STONE_D),
                       box("plinth_bevel", [0, y0+plinth, t/2+.06], [W+.2, .08, .08], STONE_D, mode="sub", rotate=[45, 0, 0], mirror="z"),
                       grp("plinth_joints", [box("j", [0, y0+plinth/2, t/2+.06], [.026, plinth, .05], JOINT, mirror="z")], repeat=lin(nx=3, sx=W/3.5), mode="sub")]
    if coping: out += [box("coping", [0, y0+H-coping/2, 0], [W, coping, t+.1], STONE_L, round=.12),
                       grp("coping_joints", [box("j", [0, y0+H-coping/2, 0], [.026, coping+.1, t+.3], JOINT)], repeat=lin(nx=3, sx=W/3.2), mode="seam", blend=.02)]
    return out


def tiled_slope(n, W, D, H, c=SLATE, c2=SLATE_D, row=.27, tile=.3, t=.045, seed=1, mirror="z", at=(0, 0, 0)):
    """Straight roof slope facing +z of overlapping slates or shingles: ridge along x at height H over `at`, eave at z = D, y = 0.
    mirror "z" makes the other side too. Two shapes a row. Put rafters, boards and a ridge under and on it yourself."""
    r = random.Random(seed); l = math.hypot(D, H); a = math.degrees(math.atan2(H, D)); m = round(l/row); s = l/m; k = []
    k.append(box("boards", [0, -.03, l/2], [W, .05, l], OAK_D))
    for i in range(m):                      # i = 0 at the ridge; each row's lower edge lies on the next row
        z = (i+.5)*s; cc = c if i % 2 else c2
        nt = round(W/tile)+(i % 2)
        k.append(grp(f"row{i}", [box("slates", [0, t*.55, z], [W, t, s*1.22], cc, rotate=[-4.5, 0, 0]),
                                 grp("gaps", [box("gap", [0, t*.6, z], [.018, t*3, s*1.4], "#3f464c" if c == SLATE else OAK_D)], at=[r.uniform(-.04, .04), 0, 0], repeat=lin(nx=nt, sx=W/nt), mode="sub")]))
    kids = [grp("slope", k, at=[0, H, 0], rotate=[a, 0, 0])]
    return grp(n, kids, at=at, **({"mirror": mirror} if mirror else {}))


def flame(n, at, h, **k):
    """Only for rebuilding older pieces: new work has no flames but a socket (_brief/TAGS.md). Flame of height h standing on `at`: three tongues melted together, a bright core in front."""
    def tongue(m, x, z, s, tilt, c): return lathe(m, [x, h*s/2, z], [[h*.05*s, -h*s*.5], [h*.17*s, -h*s*.28], [h*.12*s, h*s*.08], [h*.04*s, h*s*.34], [0, h*s*.5]], c, rotate=[0, 0, tilt])
    a, b, d = tongue("mid", 0, 0, 1, 4, FLAME), tongue("left", -h*.12, .02*h, .68, 14, FLAME), tongue("right", h*.13, -.02*h, .56, -16, FLAME)
    b["blend"] = d["blend"] = h*.05
    return grp(n, [a, b, d, tongue("core", 0, h*.07, .6, 0, FLAME_L)], at=at, **k)


def candle(n, at, r, h, drip=True, c=WAX):
    """Candle standing on `at`: a shaft with a sunk melted top, a wick and two wax runs. Its flame socket goes at y + h + r*.5."""
    s = [cyl("shaft", [0, h/2, 0], r, h, c, round=.15), ball("pool", [0, h+r*.25, 0], [r*1.5, r*.9, r*1.5], c, mode="sub", blend=r*.1),
         cyl("wick", [0, h+r*.1, 0], r*.12, r*.9, IRON)]
    if drip: s += [cyl("run", [r*.72, h*.72, r*.5], r*.24, h*.5, c, round=1, blend=r*.2), cyl("run2", [-r*.5, h*.82, r*.72], r*.2, h*.3, c, round=1, blend=r*.2)]
    return grp(n, s, at=at)


def chain(n, top, length, link=.1, c=IRON):
    """Chain hanging down from `top`: pairs of crossed links, one repeat. Its real length is a whole number of pairs (returned length second)."""
    p = link*.66; k = max(1, round(length/(2*p))); w, th = link*.6, link*.17
    def lk(m, y, turn): return grp(m, [box("o", [0, 0, 0], [w, link, th], c, round=.9), box("i", [0, 0, 0], [w-2*th, link-2*th, th*3], c, round=.5, mode="sub")], at=[0, y, 0], rotate=[0, turn, 0])
    return grp(n, [grp("pair", [lk("a", p/2, 0), lk("b", -p/2, 90)], repeat=lin(ny=k, sy=2*p))], at=[top[0], top[1]-k*p, top[2]]), 2*p*k


def wheel(n, at, R, w=.09, spokes=10, axis_x=True, c=OAK, tyre=IRON):
    """Spoked cart wheel, its axle along x (or z): wooden rim with felloe joints, iron tyre, turned hub. Returns (wood group, iron group)."""
    turn = {"rotate": [0, 90, 0]} if axis_x else {}
    wood = grp(n, [grp("rim", [cyl("o", [0, 0, 0], R*.95, w, c, axis="z"), cyl("i", [0, 0, 0], R*.8, w*2, c, axis="z", mode="sub"),
                               grp("joints", [box("j", [0, 0, 0], [.012, R*.3, w*2], OAK_D)], repeat=rad(max(4, spokes//2), R*.88, "z"), mode="seam", blend=.008)]),
                   grp("spokes", [box("s", [0, 0, 0], [R*.075, R*.72, w*.6], OAK_L, round=.3)], repeat=rad(spokes, R*.48, "z")),
                   lathe("hub", [0, 0, 0], [[R*.09, -w*1.1], [R*.13, -w*.7], [R*.18, -w*.3], [R*.18, w*.3], [R*.13, w*.7], [R*.09, w*1.1]], c, axis="z")], at=at, **turn)
    iron = grp(n+"_iron", [cyl("tyre", [0, 0, 0], R, w*.86, tyre, axis="z"), cyl("ti", [0, 0, 0], R*.94, w*2, tyre, axis="z", mode="sub"),
                           grp("bands", [cyl("bo", [0, 0, w*.75], R*.16, w*.18, tyre, axis="z"), cyl("cap", [0, 0, w*1.1], R*.07, w*.2, tyre, axis="z")], mirror="z")], at=at, **turn)
    return wood, iron


def studs(n, at, count, step, r=.014, c=IRON_L, along="x"):
    """A row of domed nail heads on a face pointing +z."""
    return grp(n, [ball("nail", [0, 0, 0], [2*r, 2*r, 1.3*r], c)], at=at, repeat=lin(count if along == "x" else 1, count if along == "y" else 1, 1, step, step, 0))
