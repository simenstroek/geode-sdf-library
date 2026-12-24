"""HE24: six people: haka warrior, woman in a feather cloak, Plains warrior, weaver at her loom, harpoon fisher, basket weaver.
Usage: python tools/designs/he24.py [id ...]   (writes candidates/c01.json; BARE=1 draws the bare pose). Body, hands, face and cloth come from people.py."""
import os, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from people import *
from sdfkit import almond, ring
C = "c01"; BARE = os.environ.get("BARE")


def turn(az, at=(0, 0)):
    """Local (x, y, z) of a figure that faces azimuth az -> world; .d turns a direction only."""
    M = rot((0, az, 0)); f = lambda x, y, z: M@V(x, y, z)+V(at[0], 0, at[1]); f.d = lambda x, y, z: M@V(x, y, z); return f


# ---------------------------------------------------------------- poses
def pose_haka():
    along = unit((-.30, .93, .10)); G = V(-.50, 1.18, .27)
    return Person(1.80, "m", 1.16, pelvis=dict(at=(0, -.04), drop=.185, rot=(2, 6, 0)), chest=(5, 10, 3), head=(-4, 24, -3),
                  feet=dict(L=dict(at=(.37, .05), yaw=48), R=dict(at=(-.36, -.02), yaw=-44)), knees=dict(L=(1, .2, .75), R=(-1, .2, .75)),
                  hands=dict(R=dict(grip=G, along=along, r=.021, fwd=(-.1, .1, 1)), L=dict(at=(.52, 1.33, .33), fwd=(.35, .80, .45), palm=(-.2, -.35, .9), pose="open")),
                  elbows=dict(R=(-1, -.6, -.4), L=(.5, -1, -.2))), G, along
def pose_cloak():
    along = unit((.16, .95, .22)); G = V(-.135, 1.005, .285)
    return Person(1.68, "f", 1.0, pelvis=dict(at=(-.02, 0), drop=.015, rot=(0, 8, -3)), chest=(-2, 12, 3), head=(-2, 26, -3),
                  feet=dict(R=dict(at=(-.085, -.02), yaw=-8), L=dict(at=(.115, .10), yaw=26)),
                  hands=dict(R=dict(grip=G, along=along, r=.017, fwd=(.35, .15, 1)), L=dict(grip=V(.085, 1.175, .235), along=(.25, 1, -.1), r=.016, fwd=(-1, .35, .35))),
                  elbows=dict(R=(-1, -.8, -.3), L=(1, -.8, -.2))), G, along
def pose_plains():
    G = V(-.42, 1.26, .23); HB = V(.335, .80, .10); ab = unit((.0, .34, .94))
    return Person(1.80, "m", 1.02, pelvis=dict(at=(.03, 0), drop=.014, rot=(0, 10, 3)), chest=(-3, 14, -3), head=(-3, 26, 2),
                  feet=dict(L=dict(at=(.105, -.02), yaw=22), R=dict(at=(-.16, .10), yaw=-12)),
                  hands=dict(R=dict(grip=G, along=(0, 1, 0), r=.019, fwd=(-.15, .1, 1)), L=dict(grip=HB, along=ab, r=.019, fwd=(.1, -1, .25))),
                  elbows=dict(R=(-1, -.9, -.4), L=(1, -.1, -.8))), G, HB, ab
def pose_weaver():
    az = 122; W = turn(az, (-.40, .30)); hl = V(-.17, .72, -.165); g = V(.055, .60, .155); al = unit((.1, .9, -.45))
    P = Person(1.60, "f", 1.04, pelvis=dict(at=(-.40, .30), drop=.98-.262/.889, rot=(4, az, 0)), chest=(7, az-8, 2), head=(13, az-34, 0),
               feet={q: dict(ankle=W(m*.085, .058, -.055), yaw=az-m*6, heel=168) for q, m in (("L", 1), ("R", -1))}, knees={q: W.d(m*.16, -.2, 1) for q, m in (("L", 1), ("R", -1))},
               hands=dict(L=dict(at=hl+V(-.075, -.03, .13), fwd=(.55, .15, -.85), palm=(0, -.5, -1), pose="rest"), R=dict(grip=g, along=al, r=.016, fwd=(.45, .1, -.9))),
               elbows=dict(L=W.d(1, -1, -.2), R=W.d(-1, -.9, -.1)))
    return P, W, g, al
def pose_fisher():
    T_ = 80; a = turn(T_).d(0, 0, 1)*math.cos(math.radians(13))+V(0, -math.sin(math.radians(13)), 0); G = V(-.33, 1.84, .10)
    return Person(1.76, "m", 1.0, pelvis=dict(at=(-.04, 0), drop=.075, rot=(0, 42, 3)), chest=(2, 26, 7), head=(0, 60, 4),
                  feet=dict(L=dict(at=(.33, .06), yaw=74), R=dict(at=(-.30, -.10), yaw=18, heel=0)), knees=dict(L=(1, .1, .5), R=(-.3, 0, 1)),
                  hands=dict(R=dict(grip=G, along=-a, r=.019, fwd=(-.15, 1, .1)), L=dict(at=(.56, 1.25, .30), fwd=(.9, .25, .25), palm=(.0, -.6, .8), pose="hold")),
                  elbows=dict(R=(-1, -.6, .35), L=(.1, -1, -.1))), G, a
def pose_basket():
    B = V(-.06, .225, .285); w = .155
    P = Person(1.56, "f", 1.06, pelvis=dict(at=(.02, -.02), drop=.98-.150/.867, rot=(-6, 4, -4)), chest=(9, 6, 2), head=(20, 14, 3),
               feet=dict(R=dict(ankle=(.02, .055, .43), yaw=80, heel=20, roll=-55), L=dict(ankle=(.40, .055, .02), yaw=142, heel=35, roll=55)), knees=dict(R=(-1, .1, .5), L=(-.1, .2, 1)),
               hands=dict(R=dict(at=B+V(-.215, .175, -.05), fwd=(.35, -.10, .75), palm=(.95, -.15, -.2), pose="rest"), L=dict(at=B+V(.235, .215, -.03), fwd=(-.55, -.05, .75), palm=(-.8, -.35, -.5), pose="rest")),
               elbows=dict(R=(-1, -.7, -.3), L=(1, -.7, -.3)))
    return P, B


DIRS = {"warrior_haka": "maori", "woman_cloak": "maori", "warrior_plains": "native_american", "woman_weaver": "native_american", "fisher_harpoon": "first_nations", "woman_basket": "first_nations"}
POSE = dict(zip(DIRS, (pose_haka, pose_cloak, pose_plains, pose_weaver, pose_fisher, pose_basket)))
def bare(i):
    P, *x = POSE[i](); P.report(); c = "#b98560"; sh = P.torso(c)+P.neck(c)+P.face(c)
    for q in "LR": sh += P.arm(q, c)+P.leg(q, c)+P.hand(q, c)+P.foot(q, c)
    rods = [rod("shaft", x[k]-V(x[k+1])*.6, x[k]+V(x[k+1])*.6, .018, "#7a4a2c") for k in range(len(x)-1) if len(x) > 1 and not callable(x[k]) and not callable(x[k+1]) and abs(np.linalg.norm(x[k+1])-1) < .01]
    if i == "woman_weaver": rods = [box("loom", [.05, .75, -.24], [1.1, 1.5, .03], "#ddd0b0")]
    if i == "woman_basket": rods = [cyl("b", R(x[0]+V(0, .09, 0)), .13, .2, "#d8975a")]
    rods.append(box("ground", [0, -.005, 0], [1, .02, .7], "#555555"))
    save(f"{DIRS[i]}/props/people/{i}", C, "pose", T("person", [], {"Skin": "skin", "Wood": "lumber"}), [L("Skin", sh, .6), L("Wood", rods, .8)])
if __name__ == "__main__":
    for i in sys.argv[1:] or DIRS: bare(i) if BARE else globals()[i]()
