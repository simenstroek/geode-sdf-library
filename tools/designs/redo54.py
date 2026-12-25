"""REDO 54: octopus, crab, lobster, scorpion; goldfish, dolphin, clam, lizard.
Usage: python tools/designs/redo54.py [name ...]   (writes the candidate; no name: all). Needs GEODE_EXE: each piece is measured once to centre it.
Small animals are drawn larger inside one group with `size` per layer."""
import json, math, os, pathlib, subprocess, sys, tempfile
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import basis, spl, unit, V, save, T, bigger, put, rod
from he01 import rot, euler, R, curve
import beasts as B
from he16 import fine
from he04 import inflate
from animal_kit import patches
from redo07 import flat, flip
from redo18 import eye_pair
from redo30 import facing, line, fin
from redo46 import head_group, solid
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
AN = "everyday/props/animals/"
FUR = lambda m="skin": {"material": m, "hollow": True}


def out(d, about, is_, aka, setting, layers, mats, size=1, floor=(), head=None, cand="c02", **more):
    """layers: [(name, shapes, roughness)], drawn at 1/size of life. The layers in `floor` are cut flat at y 0. The piece is built once, measured, and centred on x and z.
    head: (point, width[, front]) in the drawing's own units."""
    def make(at):
        Ls = []
        for n, k, r in layers:
            if n in floor: k = [grp(n, k), box("ground", [0, -5, 0], [30, 10, 30], "#8a8078", mode="sub")]
            Ls.append(L(n, [grp(n, [grp(n, k, at=R(at))], size=size)], r))
        return Ls
    with tempfile.TemporaryDirectory() as td:
        a, b = f"{td}/a.json", f"{td}/a.sdf"; json.dump({"layers": make((0, 0, 0))}, open(a, "w"), default=float); G = os.environ["GEODE_EXE"]
        r = subprocess.run([G, "--build", a, b], capture_output=True, text=True); assert r.returncode == 0, r.stdout+r.stderr
        lo, hi = map(V, json.loads(subprocess.run([G, "--measure", b], capture_output=True, text=True).stdout.splitlines()[0])["bounds"])
    o = V(-(lo[0]+hi[0])/2, 0, -(lo[2]+hi[2])/2)/size; print(d, "size", (hi-lo).round(4), "foot", lo[1].round(4))
    if head: more.setdefault("sockets", {})["head"] = {"takes": "head", "at": R((V(head[0])+o)*size), "size": round(head[1]*size, 4), **({"front": R(head[2])} if len(head) > 2 else {})}
    save(AN+d, cand, about, T(is_, aka, mats, setting=setting, **more), make(o))


# ================================================================ octopus (1 unit = 10 cm)
def octopus():
    C, C2, SU, IR = "#d2765c", "#c0634c", "#f0c3ae", "#e8b04a"
    arms, cups, floor_ = [], [], 0
    def arm(i, az, Ln, yaw, pitch, twist, r0=.40, y0=.92):
        """yaw, pitch, twist: tables ((share of the length, ...), (degrees, ...)); the suckers start below and are carried along the path, then turned by twist."""
        n = 90; t = np.linspace(0, 1, n); ds = Ln/(n-1); a = np.radians(az+np.interp(t, *yaw)); p = np.radians(np.interp(t, *pitch))
        D = np.stack([np.sin(a)*np.cos(p), np.sin(p), np.cos(a)*np.cos(p)], 1); r = np.interp(t, (0, .12, .30, .55, .80, 1), (r0, .86*r0, .64*r0, .42*r0, .245*r0, .105*r0))
        P = np.zeros((n, 3)); P[0] = V(math.sin(math.radians(az))*.42, y0, math.cos(math.radians(az))*.42)
        for j in range(1, n): P[j] = P[j-1]+(D[j-1]+D[j])/2*ds; P[j, 1] = max(P[j, 1], r[j]*.90)
        q = int(.42*(n-1)); u = np.clip(t/.42, 0, 1); P[:, 1] = np.maximum(P[:, 1]-u*u*(3-2*u)*(P[q, 1]-r[q]*.90), r*.90)
        Tn = np.gradient(P, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None]; v = V(0, -1, 0); VV = []
        for j in range(n): v = unit(v-Tn[j]*(v@Tn[j])); VV.append(v)
        keep = [0, 6, 12, 19, 26, 33, 40, 47, 53, 59, 64, 69, 74, 78, 82, 86, 89]
        arms.append(spl(f"arm{i}", [(*P[j], r[j]) for j in keep], C, .30 if i else .35))
        s = .16*Ln; W = lambda s_, X: V([np.interp(s_/Ln, t, X[:, q]) for q in range(3)]); VV = np.array(VV); k = 0
        while s < .93*Ln:
            ri = float(np.interp(s/Ln, t, r)); p, tn = W(s, P), unit(W(s, Tn)); w = unit(W(s, VV)); w = unit(w-tn*(w@tn)); g = math.radians(float(np.interp(s/Ln, *twist))); w = w*math.cos(g)+np.cross(tn, w)*math.sin(g); d = ri*.88
            if (p+w*ri)[1] > .10 and w[1] > -.80 and s > .30*Ln:
                h = max(d*.46, .03); cups.append({**S("cube", f"cup{i}_{k}", R(p+w*(ri*.86)), R([d, h, d]), SU, bevel=1, round=.6, thickness=.62, rotate=euler(np.column_stack([np.cross(w, tn), w, tn]))), "repeat": lin(2, 1, 1, round(d*1.02, 4))})
            s += d*1.22; k += 1
    arm(0, 24, 5.7, ((0, .30, .52, .66, .80, 1), (0, 14, -28, -110, -260, -520)), ((0, .10, .26, 1), (-32, -30, 0, 0)), ((0, .25, .50, 1), (0, 20, 92, 112)))
    arm(1, -26, 5.2, ((0, .30, .55, .72, 1), (0, -30, 5, 95, 330)), ((0, .10, .26, 1), (-32, -30, 0, 0)), ((0, .25, .50, 1), (0, -20, -95, -112)))
    arm(2, 68, 5.6, ((0, .4, .7, 1), (0, 16, -6, -20)), ((0, .12, .28, .45, .60, .76, 1), (-28, -26, 0, 6, 70, 200, 470)), ((0, 1), (0, 0)))
    arm(3, -70, 5.8, ((0, .30, .50, .66, .80, 1), (0, 20, -20, 70, 210, 470)), ((0, .12, .28, 1), (-28, -26, 0, 0)), ((0, .25, .48, 1), (0, -10, -90, -108)))
    arm(4, 112, 5.4, ((0, .32, .52, .70, 1), (0, -26, 14, 110, 380)), ((0, .12, .28, 1), (-26, -26, 0, 0)), ((0, .25, .52, 1), (0, -10, -92, -110)))
    arm(5, -112, 5.5, ((0, .4, .7, 1), (0, 18, 4, 0)), ((0, .12, .28, .42, .58, .74, 1), (-26, -24, 4, 22, 92, 220, 480)), ((0, 1), (0, 0)))
    arm(6, 157, 5.0, ((0, .30, .55, .72, 1), (0, 24, -20, -120, -400)), ((0, .12, .28, 1), (-26, -26, 0, 0)), ((0, .3, .55, 1), (0, 10, 85, 105)))
    arm(7, -158, 5.2, ((0, .35, .60, 1), (0, -34, 20, 120)), ((0, .12, .28, 1), (-26, -26, 0, 0)), ((0, .4, .6, 1), (0, -20, -88, -100)))
    core = [spl("mantle", [(0, 1.62, .16, .60), (.02, 2.12, -.18, .74), (.05, 2.62, -.76, 1.00), (.10, 2.98, -1.40, 1.07), (.15, 3.16, -1.95, .80)], C), ball("head", [0, 1.62, .30], [1.30, 1.25, 1.10], C, blend=.25), ball("crown", [0, .98, .06], [1.75, 1.05, 1.75], C, blend=.35)]
    eyeh = [ball("eye_hump", [.50, 2.02, .56], [.60, .66, .66], C, blend=.16, **m_)]
    base = [*core, *eyeh]; F = B.Hide(base)
    ec, ey = eye_pair(F, (.50, 2.06, .56), 54, 6, .225, .185, .165, 0, IR, C, "#5b2a22", (.82, .40), .035, face=.15)
    coat = [*core, *arms, *eyeh]; g = np.random.default_rng(4); bumps = []
    for i, (x, z, s) in enumerate(((.30, -.35, .15), (-.42, -.75, .24), (.62, -1.05, .20), (.05, -1.15, .29), (-.75, -1.35, .19), (.45, -1.75, .25), (-.22, -1.95, .22), (-.12, -.30, .13), (.80, -1.55, .15), (-.24, -1.42, .13), (.36, -1.32, .12), (.10, -.72, .17), (-.56, -1.78, .14), (.12, -2.35, .20), (-.14, .22, .11), (.17, .02, .10))):
        P, N = F.hits([over(x, z)]); bumps.append(ball(f"bump{i}", R(P[0]-N[0]*s*.10), R([s*1.35, s*.80, s]), C, blend=s*.22, rotate=euler(basis(N[0], (g.uniform(-1, 1), 0, 1)))))
    sg = -1; siphon = [spl("siphon", [(-.42, 1.50, -.30, .30), (-.80, 1.52, -.10, .22), (-1.00, 1.62, .16, .17)], C, .14), rod("bore", (-.90, 1.56, .02), (-1.08, 1.66, .28), .105, "#7d3a30", mode="sub", blend=.03)]
    Ls = [("Fish", inflate(core, -.12, "#e6a593"), .6), ("Skin_red", [grp("skin", [*coat, *bumps, *siphon]), grp("lids", ec)], .45), ("Skin_suckers", cups, .5), ("Obsidian_eyes", ey, .08)]
    out("octopus", "Octopus resting on eight arms, the big soft mantle leaning back. Drawn in units of 10 cm inside a shrunk group. Mass: one egg-shaped mantle that narrows behind the eyes, a crown from which the arms run out as tapered tubes, webbed at the root. Each arm is a computed path with its own turns: some lie on the ground and end in a flat curl, two rise and roll up. Added: eyes with a level pupil on raised humps, the breathing tube on one side, low uneven warts, a double row of ring-shaped suckers that starts where an arm turns its underside to view. Mirror: only the eyes.", "octopus", ["squid"], ["harbour"], Ls, {"Fish": "fish", "Skin_red": FUR(), "Skin_suckers": "skin", "Obsidian_eyes": "obsidian"}, .1, ("Skin_red", "Skin_suckers"), head=((0, 2.42, .15), 1.45))


def plate(n, a, b, w0, w1, t, c, up=(0, 1, 0), rnd=.18, bev=1, over_=.0, **k):
    """A stiff flattened limb section from a to b, w0 broad at a and w1 at b, t thick (at the broad end); `up` is the way its broad side stands."""
    a, b = V(a), V(b)
    if w1 > w0: a, b, w0, w1 = b, a, w1, w0
    d = unit(b-a); l = np.linalg.norm(b-a)+2*over_; u = V(up); u = unit(u-d*(u@d)); M = np.column_stack([u, d, np.cross(u, d)])
    return S("cube", n, R((a+b)/2), R([w0, l, t]), c, bevel=bev, round=rnd, cone=round(1-w1/w0, 3), rotate=euler(M), **k)
def hook(n, pts, c, blend=0, **k): return spl(n, pts, c, blend, **k)


# ================================================================ crab (1 unit = 5 cm)
def crab():
    C, C2, P, PD, K, FU = "#dd6246", "#c44f38", "#f0d3a8", "#d9b487", "#54302b", "#b04632"
    yb = 1.10
    dome = lambda c, g=0: [ball("wide", [0, yb, .12], R(V(2.86, 1.06, 1.66)+2*g), c), ball("rear", [0, yb, -.36], R(V(1.90, 1.00, 1.36)+2*g), c, blend=.22), ball("stomach", [0, yb+.18, .28], R(V(1.10, .78, .90)+2*g), c, blend=.16), ball("gill", [.66, yb+.12, -.16], R(V(.96, .80, 1.10)+2*g), c, blend=.16, **m_)]
    flat_ = lambda c, y=yb-.03: box("flat", [0, y+2, 0], [8, 4, 8], c, mode="intersect", blend=.03); D = B.Hide(dome(C))
    def edge(a, y=yb):
        d = V(math.sin(a), 0, math.cos(a)); lo, hi = 0, 4
        for _ in range(36): q = (lo+hi)/2; lo, hi = (q, hi) if D((V(0, y, 0)+d*q)[None])[0] < 0 else (lo, q)
        return V(0, y, 0)+d*lo
    teeth = []
    for i, a in enumerate((36, 47, 57.5, 68, 79, 91)):
        p, q = edge(math.radians(a)), edge(math.radians(a+5)); f = (.80, .90, 1.0, 1.04, 1.12, 1.32)[i]; t = unit(edge(math.radians(a-4))-q); o = unit(V(t[2], 0, -t[0])); o = o if o@p > 0 else -o; d = unit(o+t*(.55 if i < 5 else .25))
        teeth.append(spl(f"tooth{i}", [(*(p-d*.16+V(0, .02, 0)), .150*f), (*(p+d*.03+V(0, .045, 0)), .100*f), (*(p+d*.20*f+V(0, .075, 0)), .018)], C2, .045, **m_))
    lobes = [spl(f"lobe{i}", [(x, yb+.10, z-.16, .115), (x*1.03, yb+.115, z, .085), (x*1.06, yb+.10, z+.10, .028)], C2, .04, **m_) for i, (x, z) in enumerate(((.115, .955), (.60, .845)))]
    ov = lambda x, z: over(x, z)
    F = B.Hide(dome(C)); fur = [B.groove(f"furrow{i}", F, ov, pts, [w*.5, *[w]*(len(pts)-2), w*.4], FU, w*.85, blend=w*.9, **m_) for i, (pts, w) in enumerate((([(.50, .66), (.42, .36), (.24, .08), (.20, -.06)], .050), ([(.20, -.06), (.34, -.26), (.30, -.50), (.36, -.76)], .046), ([(.42, .36), (.66, .30), (.90, .36)], .040), ([(.24, .08), (.60, -.02), (.92, .04)], .036)))]
    fur.append(B.groove("furrow_mid", F, ov, [(-.24, -.07), (0, -.12), (.24, -.07)], .044, FU, .036, blend=.04)); fur.append(B.groove("furrow_front", F, ov, [(0, .74), (0, .50)], [.03, .022], FU, .026, blend=.03))
    orbit = [ball("orbit", [.36, yb+.10, .98], [.33, .34, .40], C2, mode="sub", blend=.04, **m_)]
    shell = [grp("carapace", [*dome(C), flat_(C), *teeth, *lobes, *orbit, *fur])]
    # pale underside: a shallow bowl, mouth plates, breast plates and the folded tail
    under = [ball("bowl", [0, yb-.02, .06], [2.44, 1.14, 1.46], P), ball("bowl_rear", [0, yb-.02, -.36], [1.60, 1.06, 1.12], P, blend=.2), box("top", [0, yb+2.02, 0], [8, 4, 8], P, mode="sub")]
    uf = B.Hide(under[:2]); fr = [grp("mouth", [B.muscle("plate", (.150, yb-.46, .62), (.170, yb+.02, .80), .22, .33, "#dba27c", 0, out=(0, 0, 1), long=1.1), box("part", [-.02, yb-.2, .7], [.06, 1, 1], "#b9805e", mode="sub"), B.groove("mouth_line", B.Hide([B.muscle("plate", (.150, yb-.46, .62), (.170, yb+.02, .80), .22, .33, P, 0, out=(0, 0, 1), long=1.1)]), front, [(.03, yb-.17), (.15, yb-.21), (.30, yb-.17)], .018, "#b9805e", .016)], **m_)]
    dn = lambda x, z: (V(x, -4., z), V(0, 1., 0)); br = [B.groove(f"breast{i}", uf, dn, [(.12, z), (.45, z+.05), (.80, z+.20)], .024, PD, .022, blend=.012, **m_) for i, z in enumerate((.30, .06, -.18, -.42))]
    apron = [plate("apron", (0, yb-.54, .16), (0, yb-.42, -.74), .20, .52, .10, P, up=(1, 0, 0), rnd=.5), *[box(f"apron_joint{i}", R([0, yb-.52+.02*i, -.08-.17*i]), [.7, .5, .012], PD, mode="seam", blend=.018) for i in range(4)]]
    pale = [grp("belly", [*under, *br]), *fr, grp("tail_flap", apron)]
    # legs: hip, knee, wrist, tip
    red, tips = [], []
    def leg(i, sg, az, hz, re, kn, dz):
        a = math.radians(az); d = V(sg*math.cos(a), 0, math.sin(a)); h = V(sg*(1.00-.10*abs(i-1.3)), yb-.16, hz); o = lambda q, y, x=0: V(h[0], 0, h[2])+d*q+V(0, y, dz*x)
        k, k2, w, f = o(re*.50, kn), o(re*.70, kn-.10, .2), o(re*.92, .60, .6), o(re, .0, 1); up = V(0, 1, 0); wd = .47*(1-.06*i); n = f"leg{i}{'lr'[sg < 0]}"
        red.extend([ball(n+"_hip", R(h+d*.02), [.36, .34, .34], PD), plate(n+"_thigh", h+d*.04, k, wd*.66, wd*.90, wd*.56, C, up), B.muscle(n+"_thigh_swell", h*.62+k*.38, k*.96+h*.04, wd*.66, wd*1.12, C, .10, out=np.cross(d, V(0, 1, 0)), long=1.12), B.muscle(n+"_knee", k*1.04-k2*.04+V(0, .01, 0), k2, wd*.70, wd*.88, C2, 0, out=np.cross(d, V(0, 1, 0)), long=1.55), plate(n+"_shin", k2, w, wd*.72, wd*.52, wd*.46, C, d), B.muscle(n+"_shin_swell", k2, k2*.35+w*.65, wd*.56, wd*.84, C, .09, out=np.cross(d, V(0, 1, 0)), long=1.10)])
        m = w*.5+f*.5+d*.05; red.append(spl(n+"_foot", [(*w, wd*.30), (*(w*.72+f*.28+d*.035), wd*.255), (*m, wd*.18), (*(w*.22+f*.78+d*.03), wd*.10)], C2)); tips.append(spl(n+"_tip", [(*(w*.26+f*.74+d*.034), wd*.115), (*(w*.12+f*.88+d*.018), wd*.072), (*f, .022)], K))
    for i, (az, hz, re, kn) in enumerate(((34, .36, 1.92, 1.72), (9, .06, 2.02, 1.84), (-19, -.26, 1.92, 1.76), (-50, -.56, 1.66, 1.52))):
        leg(i, 1, az+(0, 3, -3, 2)[i], hz, re, kn, (.10, .05, -.08, -.05)[i]); leg(i, -1, az+(4, -3, 3, -4)[i], hz, re*(.97, 1, 1.02, .98)[i], kn-.05*(i % 2), (-.05, -.10, .04, .06)[i])
    # claws: a heavy one with blunt teeth, a slimmer one with a fine saw. Drawn upright: fingers up, the moving finger towards the middle, flat face to +z
    def claw(sg, sh, el, wr, Mc, f, slim, open_, teeth_):
        n = "claw"+"lr"[sg < 0]; sh, el, wr = V(sh), V(el), V(wr)
        red.extend([ball(n+"_hip", R(sh), [.40, .38, .40], PD), plate(n+"_arm", sh, el, .32, .44, .36, C, (0, 1, 0)), B.muscle(n+"_arm_swell", sh*.55+el*.45, el*.94+sh*.06, .46*f, .54*f, C, .10, out=(0, 0, 1), long=1.3), ball(n+"_elbow", R(el*.45+wr*.55), [.52*f, .50*f, .52*f], C2, rotate=[20, sg*20, 0])])
        spike = spl("spike", [(sg*.12, .05, .16, .09), (-sg*.02, .15, .30, .05), (-sg*.08, .24, .38, .016)], C2, .02); red.append(grp(n+"_elbow_spike", [spike], at=R(el*.45+wr*.55)))
        s_ = -sg                                      # the moving finger's side
        palm = [ball("palm", [0, .56, 0], [1.02*slim, 1.24, .66], C), ball("heel", [0, .10, 0], [.56*slim+.06, .52, .46], C, blend=.14), spl("fixed", [(-s_*.20*slim, .84, 0, .25), (-s_*.34*slim, 1.20, .01, .185), (-s_*.30*slim, 1.52, .03, .125), (-s_*.13*slim, 1.78, .05, .045)], C, .10)]
        a = math.radians(open_)*s_; hg = V(s_*.27*slim, .98, 0); T_ = lambda x, y, z: hg+rot((0, 0, -math.degrees(a)))@V(s_*x*slim, y, z)
        mov = [(-.04, -.10, 0, .19), (.10, .18, .01, .185), (.12, .50, .03, .130), (-.07, .84, .05, .042)]; mv = [(*T_(*p[:3]), p[3]) for p in mov]; bed = ball("bed", R(hg+V(0, .06, 0)), [.52, .50, .80], C2, mode="sub", blend=.02)
        k = [grp("hand", [*palm[:2], bed, palm[2]]), spl("moving", mv, C2)]
        cf, cm = curve([p for p in palm[2]["points"]], 14), curve(mv, 14); ft = [spl("fixed_tip", [(*cf[j][:3], cf[j][3]+.014) for j in (29, 35, 41)], K), spl("moving_tip", [(*cm[j][:3], cm[j][3]+.014) for j in (29, 35, 41)], K)]
        for q, (cv, e) in enumerate(((cf, s_), (cm, -s_))):
            for j, r in teeth_: p = cv[j]; t = unit(cv[min(j+1, len(cv)-1)][:3]-cv[j-1][:3]); o = unit(V(t[1], -t[0], 0)); o = o if o[0]*e > 0 else -o; k.append(ball(f"bite{q}_{j}", R(p[:3]+o*(p[3]-r*.10)), R([2*r, 2.3*r, 1.9*r]), "#ef9a78"))
        k.append(B.groove("palm_ridge", B.Hide(palm[:2]), front, [(-s_*.05, .28), (s_*.02, .60), (s_*.04, .86)], .03, FU, .02, blend=.04))
        red.append(put(n, Mc, wr, k, size=f)); tips.append(put(n+"_tips", Mc, wr, ft, size=f))
    fr_ = lambda y, z: basis(y, z)
    claw(1, (.80, .92, .60), (1.42, .98, 1.02), (1.62, 1.40, 1.16), fr_((-.10, .94, .32), (.22, -.25, 1)), 1.02, 1.06, 20, ((12, .070), (18, .085), (24, .062)))
    claw(-1, (-.80, .92, .60), (-1.36, .92, 1.06), (-1.54, 1.26, 1.24), fr_((.10, .86, .42), (-.24, -.40, 1)), .90, .80, 28, ((10, .038), (14, .044), (18, .040), (22, .036), (26, .032)))
    stalk = [spl("stalk", [(.33, yb+.14, .82, .10), (.37, yb+.34, .92, .082), (.40, yb+.46, .96, .092)], C2, **m_)]
    eyes = [ball("eye", [.405, yb+.565, .975], [.225, .29, .235], "#15110f", rotate=[8, 0, -8], **m_), ball("glint", [.435, yb+.64, 1.070], [.055, .06, .04], "#f6f3ea", **m_)]
    feel = [spl("feeler", [(.17, yb+.06, .88, .036), (.21, yb+.16, 1.10, .028), (.27, yb+.34, 1.22, .021), (.30, yb+.44, 1.23, .013)], C2, **m_)]
    Ls = [("Meat", [ball("meat", [0, yb-.02, .02], [2.1, .72, 1.24], "#e6a98e")], .6), ("Shell_red", [*shell, *red, *stalk, *feel], .35), ("Shell_pale", pale, .45), ("Shell_tips", tips, .3), ("Obsidian_eyes", eyes, .06)]
    out("crab", "Crab standing on eight legs, both claws raised, one heavier than the other. Drawn in units of 5 cm inside a shrunk group. Mass: a broad low shell of two blended domes, wide in front and narrow behind, cut flat along its rim over a pale shallow bowl. Cut: soft furrows between the fields of the back, eye sockets, joints of the breast and of the folded tail. Added: six forward teeth a side and small lobes between the eyes, eyes on stalks, legs of flattened stiff sections (thigh, knee, shin, pointed foot), claws of palm, fixed and moving finger: blunt teeth on the crusher, a finer row on the cutter. Mirror: the shell; legs and claws differ.",
        "crab", ["hermit crab"], ["harbour"], Ls, {"Meat": "meat", "Shell_red": FUR("shell"), "Shell_pale": FUR("shell"), "Shell_tips": "shell", "Obsidian_eyes": "obsidian"}, .05, head=((0, yb+.52, .45), 1.30))


# ================================================================ lobster (1 unit = 10 cm)
def lobster():
    C, C2, CL, FU, P, IV = "#dc5646", "#c24638", "#ec7a5a", "#96332a", "#eeb491", "#f0a27c"
    # head and breast: one shell, higher than broad, that ends in a beak and in a thickened rim behind
    rows_ = [(1.12, .70, .150, .02), (.95, .67, .250, .05), (.62, .645, .335, .09), (.20, .640, .385, .12), (-.22, .635, .385, .12), (-.46, .630, .355, .11)]
    shell = [spl("breast", [(0, y+h, z, r) for z, y, r, h in rows_], C), spl("breast_low", [(0, y-h*.7, z, r*.98) for z, y, r, h in rows_], C, .10)]
    beak = [spl("beak", [(0, .93, .62, .100), (0, .90, .92, .085), (0, .90, 1.18, .055), (0, .955, 1.42, .016)], C, .09), *[spl(f"beak_spine{i}", [(.045, .925, z, .040), (.085, .965, z+.07, .026), (.105, 1.00, z+.13, .011)], C2, .012, **m_) for i, z in enumerate((1.12, .95))], spl("brow_spine", [(.17, .84, .78, .055), (.20, .885, .92, .036), (.205, .915, 1.03, .012)], C2, .03, **m_)]
    base = [*shell, *beak[:1]]; F = B.Hide(base); wr = wrap([(0, .70, 1.0), (0, .68, .5), (0, .68, 0), (0, .67, -.45)])
    cut = [B.groove("neck_groove", F, wr, [(.63, 0), (.60, 22), (.54, 48), (.44, 74), (.34, 100), (.30, 124)], [.030, .034, .036, .034, .030, .022], FU, .034, blend=.035, **m_), B.groove("side_groove", F, wr, [(.46, 66), (.62, 78), (.78, 82), (.93, 80)], [.022, .028, .028, .02], FU, .024, blend=.03, **m_), B.groove("mid", F, wr, [(.66, 0), (.80, 0), (.94, 0)], .018, FU, .022, blend=.012)]
    rim = [grp("rim", [grp("ring", bigger(shell, .030, C2)), box("where", [0, .6, -.425], [2, 2, .10], C2, mode="intersect", blend=.02)])]
    red = [grp("breast", [*base, *beak[1:], *cut]), *rim]
    # tail: six plates, each slipping under the one before it, side flaps, then the fan
    path = [(.655, -.62, .375), (.690, -.90, .368), (.690, -1.19, .350), (.640, -1.47, .325), (.535, -1.73, .292), (.390, -1.95, .250)]; flap = []; pt = [(.63, -.36)]+[q[:2] for q in path]+[(.24, -2.13)]
    for i, (y, z, r) in enumerate(path):
        d = unit(V(0, pt[i][0]-pt[i+2][0], pt[i][1]-pt[i+2][1])); l = .40; M = basis(d, (0, 1, 0)); up = M[:, 2]
        red.append(put(f"tail{i}", M, (0, y, z), [lathe("plate", [0, 0, 0], [[r*.80, -l*.52], [r*.985, -l*.46], [r*1.03, -l*.30], [r*.98, l*.05], [r*.90, l*.52]], (C, C2)[i % 2 == 9]), cyl("edge", [0, -l*.43, 0], r*1.045, .045, CL, round=.5)]))
        q = V(0, y, z)-d*.06; f = r/.375; a, b = q+V(r*.90, 0, 0)-up*r*.10, q+V(r*1.06, 0, 0)-up*(r*.98)-d*.10*f; flap += [B.muscle(f"flap{i}", a, b, .10*f, .36*f, C2, 0, out=(1, .1, 0), long=1.45, **m_)]
        if i < 5: flap.append(B.muscle(f"swimmer{i}", q-up*r*.82+V(r*.42, 0, 0), q-up*r*1.34+V(r*.50, 0, 0)-d*.12, .06, .17*f, P, 0, long=1.3, **m_))
    fan = []; root = V(0, .275, -2.08)
    def blade(n, az, l, w, c, dz=0, seam_=0, mir=True):
        a = math.radians(az); e = V(math.sin(a)*l, 0, -math.cos(a)*l); A_, B__ = root+V(math.sin(a)*.10, dz, -.02), V(root[0]+e[0], .060+dz*.5, root[2]+e[2]); d = unit(B__-A_); nr = unit(np.cross(d, V(math.cos(a), 0, math.sin(a)))); nr = nr if nr[1] > 0 else -nr; M = np.column_stack([np.cross(d, nr), d, nr]); L_ = np.linalg.norm(B__-A_)
        k = [ball("fringe", [0, L_*.62, -.012], [w*1.06, L_*.98, .075], FU), ball("leaf", [0, L_*.50, 0], [w, L_*1.10, .110], c), *[spl(f"rib{j}", [(x*.35, L_*.16, .047, .018), (x*.8, L_*.55, .050, .017), (x*1.05, L_*.88, .036, .012)], CL, .012) for j, x in enumerate((-w*.24, 0, w*.24))]]
        if seam_: k.append(ball("joint", [0, L_*1.10, 0], [w*1.5, L_*.80, .5], FU, mode="seam", blend=.018))
        fan.append(put(n, M, A_, k, **(m_ if mir else {})))
    blade("fan_out", 50, .74, .42, C2, .0, 1); blade("fan_in", 25, .82, .40, C, .035); blade("fan_mid", 0, .80, .38, C2, .075, 0, False)
    # walking legs: thigh, shin, foot; the first two pairs end in a small nipper
    legs, pale = [], []
    for sg in (1, -1):
        for i, (z, az, re, kn) in enumerate(((.60, 34, 1.12, .74), (.32, 10, 1.20, .80), (.02, -16, 1.18, .78), (-.26, -42, 1.08, .70))):
            az += sg*(3, -4, 4, -3)[i]; re *= 1+.04*sg*(-1)**i; a = math.radians(az); d = V(sg*math.cos(a), 0, math.sin(a)); h = V(sg*.27, .42, z); o = lambda q, y: V(h[0], y, h[2])+d*q; k, w, f = o(re*.46, kn), o(re*.80, .40), o(re, 0); n = f"leg{i}{'lr'[sg < 0]}"; q = 1-.06*i
            legs += [spl(n+"_thigh", [(*h, .085*q), (*(h*.5+k*.5+V(0, .02, 0)), .088*q), (*k, .072*q)], C), spl(n+"_shin", [(*(k+d*.02), .082*q), (*(k*.45+w*.55), .066*q), (*w, .052*q)], C2), spl(n+"_foot", [(*(w+d*.004), .064*q), (*(w*.5+f*.5+d*.02), .044*q), (*(f+V(0, .02, 0)), .020)], C)]
            if i < 2: legs.append(spl(n+"_nipper", [(*(w*.62+f*.38+V(0, 0, .055)), .030), (*(w*.34+f*.66+V(0, 0, .085)), .026), (*(w*.12+f*.88+V(0, 0, .035)), .013)], C2))
    # big claws, flat face up: a broad crusher with blunt knobs, a long cutter with a row of points
    def claw(sg, pts, y, z, f, wd, ln, open_, big):
        n = "claw"+"lr"[sg < 0]; p = [V(q) for q in pts]; red.extend([spl(n+"_root", [(*p[0], .135), (*(p[0]*.5+p[1]*.5), .125), (*p[1], .130)], C2), plate(n+"_arm", p[1], p[2], .22, .34, .25, C, (1, 0, 0), over_=.04), ball(n+"_knuckle", R(p[2]*.62+p[3]*.38), [.44*f, .36*f, .42*f], C), *[spl(f"{n}_thorn{j}", [(*(p[2]+V(-sg*x, u, w)), .050), (*(p[2]+V(-sg*(x+.08), u+.05, w+.05)), .030), (*(p[2]+V(-sg*(x+.14), u+.09, w+.10)), .011)], C2) for j, (x, u, w) in enumerate(((.13, .05, -.02), (.15, .02, .16)))]])
        s_ = sg; palm = [ball("palm", [0, .52*ln, 0], [.92*wd, 1.22*ln, .50], C), ball("heel", [0, .08, 0], [.44, .42, .34], C, blend=.10), spl("fixed", [(-s_*.17*wd, .78*ln, 0, .225*wd), (-s_*.29*wd, 1.10*ln, .01, .175*wd), (-s_*.27*wd, 1.42*ln, .02, .118*wd), (-s_*.10*wd, 1.70*ln, .03, .036)], C, .12)]
        hg = V(s_*.25*wd, .86*ln, 0); Rz = rot((0, 0, -open_*s_)); T_ = lambda x, u, w: hg+Rz@V(s_*x*wd, u*ln, w); mv = [(*T_(*q[:3]), q[3]*wd) for q in ((-.03, -.06, 0, .165), (.09, .20, .01, .172), (.10, .50, .02, .120), (-.08, .84, .03, .036))]
        k = [*palm[:2], ball("bed", R(hg+V(0, .05, 0)), [.46*wd, .44, .70], FU, mode="sub", blend=.02), palm[2], spl("moving", mv, C2)]; cf, cm = curve(palm[2]["points"], 14), curve(mv, 14)
        PF = B.Hide(palm[:2])
        for q, (cv, e) in enumerate(((cf, s_), (cm, -s_))):
            for j, r in big:
                c_ = cv[j]; t = unit(cv[min(j+1, len(cv)-1)][:3]-cv[j-1][:3]); o = unit(V(t[1], -t[0], 0)); o = o if o[0]*e > 0 else -o; k.append(ball(f"bite{q}_{j}", R(c_[:3]+o*(c_[3]-r*.15)), R([2*r, 2.2*r, 1.9*r]), IV))
        k += [spl(f"thorn{j}", [(*(q0-V(s_*.03, 0, 0)), .055), (*(q0+V(s_*.05, .035, .01)), .034), (*(q0+V(s_*.105, .085, .02)), .012)], C2) for j, q0 in enumerate([PF.hits([(V(s_*4, u*ln, .02), V(-s_, 0, 0))])[0][0] for u in (.22, .42, .60)])]
        k += [*[{**x} for x in (spl("fixed_tip", [(*cf[j][:3], cf[j][3]+.010) for j in (33, 37, 41)], IV), spl("moving_tip", [(*cm[j][:3], cm[j][3]+.010) for j in (33, 37, 41)], IV))], B.groove("ridge", PF, front, [(-s_*.05*wd, .24*ln), (s_*.02, .52*ln), (s_*.05, .78*ln)], .026, FU, .020, blend=.035)]
        red.append(put(n, basis(y, z), p[3], k, size=f))
    claw(1, ((.24, .50, .72), (.55, .52, 1.02), (.86, .58, 1.28), (1.00, .54, 1.50)), (.06, -.10, 1), (-.14, 1, .10), 1.02, 1.08, 1.0, 17, ((14, .062), (20, .078), (26, .058)))
    claw(-1, ((-.24, .50, .72), (-.52, .52, 1.06), (-.80, .62, 1.36), (-.92, .66, 1.60)), (-.08, .06, 1), (.22, 1, -.06), .95, .80, 1.12, 24, ((11, .030), (15, .036), (19, .036), (23, .034), (27, .030)))
    # feelers: stout root joints, the long pair swung up and back until it lies along the tail
    fe = []
    for sg, q in ((1, 0), (-1, 1)):
        fe += [spl(f"feeler_root{sg}", [(sg*.15, .66, 1.00, .085), (sg*.21, .70, 1.17, .078)], C2), spl(f"feeler_joint{sg}", [(sg*.215, .71, 1.19, .066), (sg*.265, .80, 1.31, .062)], C),
               spl(f"feeler{sg}", [(sg*.265, .80, 1.31, .050), (sg*.36, 1.02, 1.42-.05*q, .046), (sg*(.55+.04*q), 1.28, 1.20-.1*q, .043), (sg*(.72+.05*q), 1.36-.05*q, .62-.1*q, .040), (sg*(.76+.04*q), 1.24-.06*q, -.12, .036), (sg*(.68-.02*q), 1.05-.05*q, -.80, .033), (sg*(.50-.05*q), .90-.03*q, -1.30, .030), (sg*.32, .86-.0*q, -1.52+.1*q, .026)], CL),
               spl(f"short_feeler{sg}", [(sg*.06, .80, 1.12, .036), (sg*.09, .86, 1.40, .028), (sg*(.17+.03*q), 1.00, 1.62, .022), (sg*(.27+.03*q), 1.18, 1.70, .014)], CL)]
    eyes = [ball("eye", [.172, .855, 1.065], [.180, .190, .185], "#15110f", **m_), ball("glint", [.222, .908, 1.128], [.038, .042, .032], "#f6f3ea", **m_)]; stalk = [spl("stalk", [(.08, .78, .92, .070), (.150, .835, 1.02, .070)], C2, **m_)]
    pale += [spl("breast_plate", [(0, .40, .76, .10), (0, .38, .45, .19), (0, .38, -.10, .20), (0, .42, -.42, .16)], P), B.muscle("jaw", (.080, .42, .96), (.085, .62, 1.17), .12, .17, "#e08a6c", 0, out=(0, 0, 1), long=1.25, **m_)]
    Ls = [("Fish", [spl("fish", [(0, .66, .8, .16), (0, .66, .2, .27), (0, .66, -.5, .25), (0, .66, -1.1, .24), (0, .52, -1.7, .18)], "#f0c9b0")], .6), ("Shell_red", [*red, *flap, *fan, *legs, *fe, *stalk], .32), ("Shell_pale", pale, .45), ("Obsidian_eyes", eyes, .06)]
    out("lobster", "Red lobster on its walking legs, the claws forward, the feelers swung back over the body so that nothing thin sticks out. Drawn in units of 10 cm inside a shrunk group. Mass: a breast shell higher than broad with a pointed beak; six tail plates turned on a lathe, each slipping under the one before it along an arched path, side flaps, a fan of five flat leaves with ribs and a dark fringe. Cut: neck groove, side and middle lines, the beds of the moving fingers. Added: a broad crusher with blunt knobs and a slimmer, longer cutter with a row of points, thorns along both; four pairs of legs, two with nippers; eyes on short stalks. Mirror: shell, tail and fan; claws, legs and feelers differ.",
        "lobster", ["crayfish"], ["harbour"], Ls, {"Fish": "fish", "Shell_red": FUR("shell"), "Shell_pale": FUR("shell"), "Obsidian_eyes": "obsidian"}, .095, ("Shell_red",), head=((0, 1.0, .72), .62))


# ================================================================ scorpion (1 unit = 5 cm)
def scorpion():
    C, C2, B1, B2, FU, P, ST = "#e3a052", "#cf8640", "#c4703a", "#b05f30", "#7c3f22", "#ecc68a", "#7a2f22"
    y0 = .60; red, tail, legs, pin = [], [], [], []
    # back plates: each a flat oval ring, a little higher and broader at its hind edge, lying over the next
    W = (.84, .94, 1.02, 1.06, 1.04, .96, .80); z = .36
    for i, w in enumerate(W):
        l = (.18, .20, .22, .235, .25, .25, .30)[i]; h = .56+.03*math.sin(math.pi*i/6); a, b = (0, y0+.012, z-l-.035), (0, y0-.012, z+.05); n = f"plate{i}"
        red.append(plate(n, a, b, w, w*(.90 if i < 6 else .98), h, (B1, B2)[i % 2], (1, 0, 0), rnd=.16))
        red.append(spl(f"keel{i}", [(0, y0+h*.47, z-.01, .018), (0, y0+h*.50, z-l*.55, .030), (0, y0+h*.515, z-l-.02, .026)], B1, .02)); red.append(spl(f"keel_side{i}", [(w*.25, y0+h*.40, z-.02, .012), (w*.27, y0+h*.435, z-l*.6, .022), (w*.275, y0+h*.445, z-l-.02, .018)], B1, .02, **m_)); z -= l
    # head plate: narrower in front, a middle furrow, eyes on a low knob
    head = [plate("shield", (0, y0+.005, .33), (0, y0+.005, 1.04), .90, .66, .58, B1, (1, 0, 0), rnd=.30), ball("knob", [0, y0+.27, .70], [.30, .16, .36], B1, blend=.05), ball("brow", [.20, y0+.18, .90], [.26, .22, .28], B1, blend=.06, **m_)]; hF = B.Hide([ball("h", [0, y0, .68], [.90, .58, 1.1], B1), *head[1:]])
    head += [ball("notch", [0, y0+.05, 1.13], [.20, .60, .24], FU, mode="sub", blend=.03), B.groove("furrow", hF, over, [(0, .56), (0, .46), (0, .36)], .024, FU, .024, blend=.02), B.groove("furrow_side", hF, over, [(.10, .54), (.20, .46), (.33, .42)], .022, FU, .020, blend=.02, **m_)]
    red.append(grp("head", head)); eyes = [ball("eye", [.088, y0+.345, .755], [.118, .118, .126], "#15110f", **m_), ball("glint", [.112, y0+.392, .795], [.030, .028, .026], "#f6f3ea", **m_), ball("side_eye", [.265, y0+.170, 1.000], [.062, .062, .062], "#15110f", **m_), ball("side_eye2", [.312, y0+.135, .945], [.050, .050, .050], "#15110f", **m_)]
    jaws = [B.muscle("jaw", (.105, y0+.03, .98), (.085, y0-.03, 1.26), .17, .16, C2, 0, out=(0, 1, 0), long=1.35, **m_), spl("fang", [(.090, y0-.01, 1.26, .045), (.075, y0-.05, 1.36, .032), (.045, y0-.07, 1.42, .014)], ST, **m_)]
    belly = [plate("belly", (0, y0-.20, -1.18), (0, y0-.20, .85), .74, .66, .26, P, (1, 0, 0), rnd=.3), *[box(f"belly_joint{i}", [0, y0-.32, .10-.27*i], [2, .16, .012], "#c89c62", mode="seam", blend=.018) for i in range(5)]]
    # tail: five round links that grow longer, four low ridges on each, then the bulb and the sting
    pt = [(0, .62, -1.20), (.02, .80, -1.56), (.06, 1.18, -1.84), (.11, 1.68, -1.92), (.15, 2.18, -1.74), (.17, 2.56, -1.32), (.16, 2.66, -.80)]; rr = (.300, .285, .272, .262, .250)
    for i in range(5):
        a, b = (V(pt[i]), V(pt[i+1])) if i else (V(0, .60, -1.12), V(pt[1])); d = unit(b-a); l = np.linalg.norm(b-a); q = rr[i]
        tail.append(put(f"link{i}", basis(d, (1, 0, 0)), (a+b)/2, [lathe("barrel", [0, 0, 0], [[q*.58, -l*.56], [q*.86, -l*.42], [q*.96, -l*.10], [q*1.02, l*.22], [q*.92, l*.44], [q*.62, l*.55]], (C, C2)[i == 4]), spl("ridge", [(q*.50, -l*.40, q*.50, .030), (q*.66, 0, q*.66, .040), (q*.70, l*.30, q*.70, .045), (q*.60, l*.46, q*.60, .026)], C2, .02, mirror="xz")]))
    e, d = V(pt[5]), unit(V(-.01, .10, .52)); a = V(pt[5])+d*.04; tail.append(put("bulb", basis(d, (1, 0, 0)), a, [lathe("bulb", [0, .30, 0], [[.10, -.32], [.20, -.24], [.275, -.04], [.255, .16], [.165, .31], [.10, .38]], C2)])); t = a+d*.60
    sting = [spl("sting", [(*(t-d*.03), .112), (*(t+V(0, -.03, .16)), .088), (*(t+V(0, -.17, .30)), .060), (*(t+V(0, -.37, .345)), .034), (*(t+V(0, -.50, .325)), .013)], ST)]
    # legs: hip, thigh, knee, shin, foot with two small hooks
    for sg in (1, -1):
        for i, (z, az, re, kn) in enumerate(((.80, 46, 1.20, .92), (.55, 16, 1.32, 1.02), (.28, -14, 1.46, 1.08), (.00, -42, 1.66, 1.06))):
            az += sg*(-3, 4, -4, 3)[i]; re *= 1+.035*sg*(-1)**i; a = math.radians(az); d = V(sg*math.cos(a), 0, math.sin(a)); h = V(sg*.36, .52, z); o = lambda q, y: V(h[0], y, h[2])+d*q; k, k2, w, f = o(re*.42, kn), o(re*.64, kn-.12), o(re*.86, .30), o(re, 0); n = f"leg{i}{'lr'[sg < 0]}"
            legs += [spl(n+"_thigh", [(*(h-d*.06), .115), (*(h*.55+k*.45+V(0, .03, 0)), .120), (*k, .088)], C), spl(n+"_knee", [(*(k+V(0, .005, 0)), .100), (*(k*.5+k2*.5+V(0, .03, 0)), .108), (*k2, .080)], C2), spl(n+"_shin", [(*(k2+d*.01), .088), (*(k2*.55+w*.45+d*.03), .076), (*w, .056)], C), spl(n+"_foot", [(*(w+V(0, .01, 0)), .066), (*(w*.45+f*.55+d*.01+V(0, .02, 0)), .046), (*(f+V(0, .035, 0)), .036), (*(f+d*.10+V(0, .012, 0)), .014)], C2)]
    # pincers: thick arm, round palm, two slender dark fingers
    def pincer(sg, pts, y, z, f, open_):
        n = "pincer"+"lr"[sg < 0]; p = [V(q) for q in pts]; pin.extend([ball(n+"_hip", R(p[0]), [.30, .28, .34], C2), spl(n+"_arm", [(*p[0], .120), (*(p[0]*.45+p[1]*.55+V(0, .03, 0)), .150), (*p[1], .125)], C), spl(n+"_fore", [(*(p[1]+V(0, .01, 0)), .150), (*(p[1]*.45+p[2]*.55+V(sg*.03, .01, 0)), .200), (*p[2], .120)], C2)])
        palm = [ball("palm", [0, .44, 0], [.74, 1.00, .62], C), ball("heel", [0, .04, 0], [.30, .30, .28], C, blend=.08)]; PF = B.Hide(palm); fixed = [(-sg*.12, .78, 0, .165), (-sg*.21, 1.08, 0, .115), (-sg*.17, 1.38, .01, .074), (-sg*.01, 1.62, .02, .018)]
        hg = V(sg*.17, .76, 0); Rz = rot((0, 0, -open_*sg)); mv = [(*(hg+Rz@V(sg*x, u, w)), q) for x, u, w, q in ((-.02, -.04, 0, .140), (.09, .26, 0, .110), (.08, .56, .01, .072), (-.07, .84, .02, .018))]
        k = [*palm, *[B.groove(f"ridge{j}", PF, front, [(x*.6, .16), (x, .46), (x*.7, .76)], .022, FU, .018, blend=.03) for j, x in enumerate((-.14, .10))], spl("fixed", fixed, ST, .02), ball("socket", R(hg), [.32, .30, .36], C2, blend=.03), spl("moving", mv, ST)]
        pin.append(put(n, basis(y, z), p[2], k, size=f))
    pincer(1, ((.30, .60, .92), (.82, .74, 1.22), (1.12, .72, 1.76)), (-.10, -.06, 1), (-.20, 1, .06), 1.06, 20)
    pincer(-1, ((-.30, .60, .92), (-.88, .72, 1.12), (-1.24, .80, 1.62)), (.16, .10, 1), (.26, 1, -.10), 1.0, 30)
    Ls = [("Meat", [ball("meat", [0, y0-.02, -.20], [.66, .36, 2.0], "#c98a70")], .6), ("Shell_orange", [*red, *jaws[:1], *tail, *legs, *pin], .32), ("Shell_dark", [*jaws[1:], *sting], .22), ("Shell_belly", belly, .45), ("Obsidian_eyes", eyes, .06)]
    out("scorpion", "Orange scorpion, pincers held forward, the tail curled over its back. Drawn in units of 5 cm inside a shrunk group. Mass: a low body of seven overlapping oval back plates with keels behind a head plate that narrows to the front. Tail: five round links turned on a lathe, each with four low ridges, along an arc that leans a little to one side, then a bulb and a curved dark sting. Cut: furrows of the head plate and palms, the notch between the jaws, joints of the pale belly. Added: two eyes on a knob and small ones at the corners, legs of four sections with a foot, pincers of round palm and two slender dark fingers, one wider open. Mirror: body and head; tail, legs and pincers differ.",
        "scorpion", ["scorpio", "scorpions"], ["desert"], Ls, {"Meat": "meat", "Shell_orange": FUR("shell"), "Shell_dark": "shell", "Shell_belly": FUR("shell"), "Obsidian_eyes": "obsidian"}, .05, ("Shell_orange",), head=((0, y0+.44, .66), .84))


FUN = {k: v for k, v in globals().items() if k in ("octopus", "crab", "lobster", "scorpion", "goldfish", "dolphin", "clam", "lizard")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
