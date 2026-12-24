"""Animals of the everyday pack: a standing four-legged body from a few measures, and the layers the game needs.
Everything else (Head, Hide, foreleg, hindleg, muscle, groove, lock, rows ...) comes from tools/designs/beasts.py: read its docstring first.
Worked examples: cow, pig in tools/designs/ev_01.py. Sitting: tiger_sitting, wolf_howling in tools/designs/he22.py.

  b = body(H=1.40, L=1.75, belly=.45, r=.33, t=.10, c="#f1ece0", hoof=dict(r=.075, h=.09, horn="#4a4038", cloven=True))
      H: height at the shoulder, L: chest to rump, belly: height of the belly line as a share of H, r: half the width, t: thickness of the upper leg
      hoof or paw as in beasts.foreleg. step: how far left and right legs are apart in the stance. sag: hanging belly in metres.
  b.coat (blended masses), b.horn (hooves or claws), b.core (trunk only), b.J (the joints by leg: fl fr hl hr)
  patches("black", coat, [patch("spot", (x, y, z), (w, h, d)), ...], colour)   coloured areas in the coat: spots, stripes, socks; part of the coat's layer
  animal(...) puts it together and returns what write() takes; the flesh is the trunk, a little smaller, inside the coat."""
import json, pathlib, sys
from types import SimpleNamespace
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from beasts import *
from he04 import inflate
from he08 import tags


def body(H, L, belly, r, t, c, c2=None, hoof=None, paw=None, step=.10, sag=0, chest=1, rump=1, blend=.05, wide=.52):
    B = belly*H; yc = (B+H)/2; rt, rb = .50*r, .55*r; e = min(blend, .22*r)
    core = trunk([(yc-.01*H, .42*L, .76*r*chest), (yc-.02*H, .22*L, .96*r*chest), (yc-.02*H-sag*.4, 0, r), (yc-.01*H, -.24*L, .97*r), (yc+.03*H, -.38*L, .84*r*rump), (yc+.05*H, -.46*L, .56*r*rump)],
                 [(H-rt, .28*L, rt), (.985*H-rt, .06*L, rt), (.97*H-rt, -.18*L, rt), (.99*H-rt, -.36*L, rt*rump), (.94*H-rt, -.46*L, rt*.8*rump)], c,
                 [(B+rb+.02*H, .30*L, rb*chest), (B+rb-sag, 0, rb*1.1), (B+rb+.03*H-sag*.3, -.28*L, rb)], None, e)
    J, coat, horn = {}, [], []; f = B/H; k = lambda y: y*H
    for n, sx, dz in (("fl", 1, step/2), ("fr", -1, -step/2)):
        x = sx*r*wide; J[n] = dict(top=(x*.80, k(.93), .28*L), sho=(x*1.08, k(f+.52*(1-f)), .43*L), elb=(x*1.08, k(f+.10*(1-f)), .31*L+dz*.2), wri=(x, k(f*.55), .345*L+dz*.6), foot=(x*.98, 0, .345*L+dz+.4*t))
        if hoof: J[n]["fet"] = (x*.98, k(f*.20), .34*L+dz)
        a, h = foreleg(n, J[n], t, c, c2, hoof, paw, e); coat += a; horn += h
    for n, sx, dz in (("hl", 1, -step/2), ("hr", -1, step/2)):
        x = sx*r*wide; J[n] = dict(hip=(x*.9, k(.93), -.30*L), but=(x*.78, k(.80), -.46*L), sti=(x*1.15, k(f+.12*(1-f)), -.27*L+dz*.2), hock=(x, k(f*.64), -.47*L+dz*.8), foot=(x*.98, 0, -.42*L+dz+.4*t))
        if hoof: J[n]["fet"] = (x*.98, k(f*.20), -.44*L+dz)
        a, h = hindleg(n, J[n], t*1.08, c, c2, hoof, paw, e); coat += a; horn += h
    return SimpleNamespace(core=core, coat=core+coat, horn=horn, J=J)

def patch(n, at, d, **k): return ball(n, R(at), R(d if isinstance(d, (list, tuple)) else [d]*3), "#000000", **k)
def patches(n, coat, spots, c, rise=.005, only=None, blend=.03):
    """Coloured areas of the coat: the body's own surface, `rise` proud, where the `spots` (patch() or any shape) pass through it; the spots melt together.
    coat: the masses under them, not more than needed (`only`: names that begin so), each is built a second time. (Mode "paint" does nothing in Geode 0.47.)"""
    skin = [x for x in coat if x.get("mode", "add") == "add" and (only is None or x["name"].startswith(tuple(only)))]
    return grp(n, [grp("spots", [{**x, "color": c, "blend": blend if i else 0} for i, x in enumerate(spots)]), grp("skin", inflate(skin, rise, c), mode="intersect")])
def tail(pts, c, tuft=None):
    """Thin tail along points (x, y, z, r) with a thicker tuft at the end; both go in the coat."""
    out = [spl("tail", pts, c, .02)]
    if tuft: x, y, z, r = pts[-1]; out.append(spl("tuft", [(x, y+.02, z, r), (x, y-.5*tuft[0], z, tuft[1]), (x, y-tuft[0], z, tuft[1]*.35)], tuft[2], .008))
    return out

def animal(is_, aka, about, meat, core, coat, heads=None, horn=(), skin=(), extra=(), coat_material="fur", coat_name="Fur", thick=None, setting=("farm",), more_tags=None, size=None):
    """core: the masses the flesh is made from. coat: everything in the coat, patches last. heads: what Head.place() gave. extra: [(layer name, material, shapes, roughness)]."""
    hd = heads or dict(coat=[], eyes=[], horn=[], bone=[]); d = thick or max(.012, .06*max(max(p[3] for p in s["points"]) if "points" in s else min(s["size"])/2 for s in core))
    Ls = [(meat.capitalize(), meat, inflate(core, -d, "#a8443c"), .6), (coat_name, coat_material, [grp("coat", [*coat])], .85), ("Skin", "skin", list(skin), .6), ("Horn", "horn", [*horn, *hd["horn"]], .45), ("Eyes", "obsidian", hd["eyes"], .12), ("Bone", "bone", hd["bone"], .4), *extra]
    Ls = [x for x in Ls if x[2]]; lt = {n: {"material": m} for n, m, _, _ in Ls}; lt[coat_name]["hollow"] = True
    return about, {**tags(is_, list(aka), "ground", lt, setting=list(setting)), **(more_tags or {})}, finish([L(n, s, r) for n, _, s, r in Ls])

def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    return [clean(v) for v in x] if isinstance(x, (list, tuple)) else x
def write(types, names, pack="everyday/props/animals", cand="c01"):
    """types: {id: function -> (about, tags, layers)}. Usage of a design script: python tools/designs/ev_NN.py [id ...] [cNN]"""
    names = [n for n in names if not (n[0] == "c" and n[1:].isdigit())] or list(types); cand = next((n for n in sys.argv[1:] if n[0] == "c" and n[1:].isdigit()), cand)
    for t in names:
        about, tg, layers = types[t](); d = ROOT/pack/t/"candidates"
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/f"{cand}.json", "w"), indent=1, default=float); print(d.parent.relative_to(ROOT).as_posix(), cand)
