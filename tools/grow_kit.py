"""Kit for the things of _brief/GROW.md: one function per thing, one command that writes, builds, checks and pictures them.

  from grow_kit import *
  @piece("wooden_stool")
  def wooden_stool():
      seat = lathe("seat", [0, .43, 0], [[.14, -.015], [.16, 0], [.15, .015]], "#b98a55")
      leg = rod("leg", [.11, .42, .11], [.15, 0, .15], .017, "#a87a48", mirror="xz")
      return "Stool 45 cm high: turned seat, four splayed legs", [layer("Wood", "lumber", [seat, leg])]
  run(__file__)

  python tools/designs/gr_01a.py [id ...]     writes candidates/c01.json, builds (2 side by side), prints points, size and problems,
                                              and joins picture | iso | front | side | back of each in _scratch/gr_01a/look.png (look_2.png ... per 6 things)
A piece returns (about, layers) or (about, layers, tags); tags adds to or overrules what is filled in: is, aka, mount ("ground"), setting, parts, sockets, cut, contents, depicts, style."""
import json, math, os, pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, horn, almond, almond_ring, crystal, plinth
from he01 import spl
from he16 import fine, up

ROUGH = dict(clear_glass=(.08, .1), glass=(.15, .2), mirror_glass=(.05, .9), rubber=(.85, 0), plastic=(.35, 0), steel=(.4, .3), stainless_steel=(.3, .5), aluminium=(.35, .5), iron=(.55, .4),
             cast_iron=(.6, .4), brass=(.3, .8), bronze=(.4, .7), copper=(.35, .8), gold=(.25, .9), silver=(.25, .9), leather=(.55, 0), lumber=(.7, 0), porcelain=(.2, 0), ceramic=(.35, 0), obsidian=(.12, 0),
             cloth=(.9, 0), cotton=(.9, 0), wool=(.95, 0), felt=(.95, 0), fur=(.9, 0), paper=(.85, 0), cardboard=(.9, 0), stone=(.85, 0), brick=(.9, 0), concrete=(.9, 0), crystal=(.1, .1), gemstone=(.08, .1), ice=(.1, .05))
def P(*v): return [round(float(q), 5) for q in v]
def sn(a): return math.sin(math.radians(a))
def cs(a): return math.cos(math.radians(a))
def bx(n, x0, x1, y0, y1, z0, z1, c, **k):
    """Box from its six faces."""
    return box(n, P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), P(x1-x0, y1-y0, z1-z0), c, **k)
def rod(n, a, b, r, c, round_=0, **k):
    """Straight bar from point a to point b."""
    return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": round(float(r), 5), "color": c, "round": round_, "blend": k.pop("blend", 0), **k}
def bent(n, pts, r, c, f=.05, seg=4, **k):
    """Tube of even thickness along a polyline (bails, handles, frames), its corners bent on a radius of about f."""
    def toward(a, b, d): l = math.dist(a, b); t = min(d, l*.48)/l; return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
    path = [pts[0]]
    for a, b, d in zip(pts, pts[1:], pts[2:]):
        p, q = toward(b, a, f), toward(b, d, f)
        path += [tuple((1-t)**2*p[j]+2*t*(1-t)*b[j]+t*t*q[j] for j in range(3)) for t in (i/seg for i in range(seg+1))]
    path.append(pts[-1])
    return grp(n, [rod(f"{n}{i}", a, b, r, c, round_=1) for i, (a, b) in enumerate(zip(path, path[1:])) if math.dist(a, b) > 1e-4], **k)
def torus(n, at, R, t, c, axis="y", **k):
    """Ring of round section: middle radius R, half thickness t."""
    prof = [P(R+t*math.cos(a), t*math.sin(a)) for a in (math.radians(q) for q in (-80, -45, 0, 45, 80))]
    g = grp(n, [lathe("out", [0, 0, 0], prof, c), cyl("in", [0, 0, 0], R-t*.98, 4*t, c, mode="sub", round=0)], at=P(*at), **k)
    if axis != "y": g["rotate"] = [0, 0, -90] if axis == "x" else [90, 0, 0]
    return g
def poly(n, pts, z0, z1, c, soft=0, **k):
    """Convex plate or wedge: corner points (x, y) counter-clockwise, from z0 to z1. Turn it with rotate=[...]. soft: how far its corners are rounded."""
    B = 8*max(max(abs(q) for p in pts for q in p), z1-z0, 1e-3); xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    kids = [bx("stock", min(xs), max(xs), min(ys), max(ys), z0, z1, c)]
    for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
        du, dv = b[0]-a[0], b[1]-a[1]; l = math.hypot(du, dv)
        if min(abs(du), abs(dv)) < 1e-9: continue
        nu, nv = -dv/l, du/l
        kids.append(box(f"edge{i}", P((a[0]+b[0])/2+nu*B/2, (a[1]+b[1])/2+nv*B/2, (z0+z1)/2), P(B, B, B), c, rotate=[0, 0, round(math.degrees(math.atan2(nv, nu)), 4)], mode="intersect", blend=soft))
    return grp(n, kids, **k)
def shell(n, profile, wall, c, at=(0, 0, 0), floor=None, inside=None, **k):
    """Open round vessel: outside profile [[radius, height], ...] from the foot up, hollowed to an even wall."""
    top = profile[-1][1]; fl = wall if floor is None else floor; base = profile[0][1]
    cut = [[max(r-wall, 1e-3), h] for r, h in profile if h > base+fl]
    r0 = next((a[0]+(b[0]-a[0])*(base+fl-a[1])/(b[1]-a[1]) for a, b in zip(profile, profile[1:]) if a[1] <= base+fl <= b[1]), profile[0][0])
    cut = [[max(r0-wall, 1e-3), base+fl], *cut]; cut[-1] = [cut[-1][0], top+wall]
    return grp(n, [lathe("body", [0, 0, 0], profile, c), lathe("hollow", [0, 0, 0], cut, inside or c, mode="sub")], at=P(*at), **k)

def layer(name, material, shapes, rough=None, metal=None, hollow=False, finish=None, condition=None):
    r = ROUGH.get(material, (.7, 0)); t = {"material": material}
    if hollow: t["hollow"] = True
    if finish: t["finish"] = [finish] if isinstance(finish, str) else list(finish)
    if condition: t["condition"] = [condition] if isinstance(condition, str) else list(condition)
    return {"name": name, "roughness": r[0] if rough is None else rough, "metallic": r[1] if metal is None else metal, "shapes": shapes, "_tag": t}
def part(layers, joint="loose", pivot=None, axis=None, on=None):
    """A moving part for tags["parts"]: joint hinge, spin, slide, ball or loose."""
    d = {"layers": list(layers), "joint": joint}
    if pivot is not None: d["pivot"] = P(*pivot)
    if axis is not None: d["axis"] = list(axis)
    if on: d["on"] = on
    return d

LIMIT = 90   # seconds for one build, check or picture
DIRS = {}
def folder(i):
    if not DIRS: DIRS.update({q.parent.name: q.parent for p in ("everyday", "food", "vehicles") for q in (ROOT / p).glob("*/*/*/type.json")})
    return DIRS[i]
OUT = {}
def piece(i):
    def keep(f): OUT[i] = f; return f
    return keep
def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    return [clean(v) for v in x] if isinstance(x, (list, tuple)) else x
def write(i, cand="c01"):
    about, layers, *more = OUT[i](); d = folder(i); t = json.loads((d / "type.json").read_text(encoding="utf-8"))
    assert t.get("grow"), f"{i} is not a thing of _brief/GROW.md"
    tags = {"schema": 1, "is": t["is"], "aka": t.get("aka", []), "mount": "ground", "layers": {}, **(more[0] if more else {})}
    tags["layers"] = {l["name"]: l["_tag"] for l in layers}
    if not tags["aka"]: tags.pop("aka")
    (d / "candidates").mkdir(exist_ok=True)
    (d / "candidates" / f"{cand}.json").write_text(json.dumps(clean({"about": about, "tags": tags, "layers": [{k: v for k, v in l.items() if k != "_tag"} for l in layers]}), indent=1, default=float), encoding="utf-8")
    return d
def top_view(d, cand):
    from render import GEODE
    sdf, out = d / "build" / f"{cand}.sdf", d / "img" / f"{cand}_top.png"
    if not sdf.exists(): return None
    if not out.exists() or out.stat().st_mtime < sdf.stat().st_mtime:
        try: subprocess.run([str(GEODE), "--preview", str(sdf), str(out), "--size", "400", "--view", "top", "--zoom", "0.9", "--color"], capture_output=True, timeout=40, check=True)
        except Exception: return None
    return out
def look(out, items, cand="c01", S=300, cols=2):
    """Per thing: its picture, then the render from iso, front, side and back (from above instead of back when it lies flat)."""
    from PIL import Image, ImageDraw
    sheet = Image.new("RGB", (cols*(5*S+10), (len(items)+cols-1)//cols*(S+18)), (10, 12, 16)); dr = ImageDraw.Draw(sheet)
    for k, d in enumerate(items):
        t = json.loads((d / "type.json").read_text(encoding="utf-8")); st = json.loads((d / "status.json").read_text(encoding="utf-8")).get(cand, {}); x, y = k % cols*(5*S+10), k//cols*(S+18)
        dr.text((x+4, y+3), f"{t['id']}   {' x '.join(f'{q:.3g}' for q in st.get('dims') or [])} m   {st.get('points', '')} points   {'' if st.get('ok') and not st.get('tags') else 'FAILS'}", fill=(255, 255, 255))
        ref = ROOT / "_scratch/refs" / t["culture"] / f"{t['id']}.jpg"; im = d / "img" / f"{cand}_color.png"
        if ref.exists(): sheet.paste(Image.open(ref).resize((S, S)), (x, y+18))
        if im.exists():
            im = Image.open(im).convert("RGB"); w = im.width//4
            flat = top_view(d, cand) if st.get("dims") and st["dims"][1] < .3*max(st["dims"]) else None   # what lies flat shows itself from above
            if flat: sheet.paste(Image.open(flat).convert("RGB").resize((S, S), Image.LANCZOS), (x+4*S, y+18))
            for j, p in enumerate((0, 1, 2) if flat else (0, 1, 2, 3)): sheet.paste(im.crop((p*w, 0, (p+1)*w, im.height)).resize((S, S), Image.LANCZOS), (x+(j+1)*S, y+18))
    out.parent.mkdir(parents=True, exist_ok=True); sheet.save(out); return out
def gentle():
    """Below normal priority for this process and the Geodes it starts: people use this computer."""
    if sys.platform == "win32":
        import ctypes; k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p; k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x4000)
        n = os.cpu_count() or 1
        if n >= 8: k.SetProcessAffinityMask(ctypes.c_void_p(k.GetCurrentProcess()), ctypes.c_size_t(((1 << n)-1) ^ ((1 << n//2)-1)))   # the upper half of the processors
class Slot:
    """One of three places for a build, shared by all builders on this computer."""
    def __enter__(s):
        import msvcrt, time, random
        while True:
            for i in range(3):
                s.f = open(ROOT / f"_scratch/slot_{i}", "a+")
                try: s.f.seek(0); msvcrt.locking(s.f.fileno(), msvcrt.LK_NBLCK, 1); return s
                except OSError: s.f.close()
            time.sleep(.3+random.random()*.4)
    def __exit__(s, *a):
        import msvcrt; s.f.seek(0); msvcrt.locking(s.f.fileno(), msvcrt.LK_UNLCK, 1); s.f.close()
def run(script, cand="c01"):
    if pathlib.Path(getattr(sys.modules["__main__"], "__file__", "") or "").resolve() != pathlib.Path(script).resolve(): return   # only imported for its helpers
    import lib, render, io, contextlib
    gentle(); real = subprocess.run
    subprocess.run = lambda *a, **k: real(*a, **{"timeout": LIMIT, **k})   # lib.py and render.py start Geode through this
    ids = [a for a in sys.argv[1:]] or list(OUT); bad = [i for i in ids if i not in OUT]
    if bad: sys.exit(f"no such piece here: {bad}")
    def one(i):
        try: d = write(i, cand)
        except Exception as e:
            import traceback; return i, None, "SCRIPT: " + "".join(traceback.format_exception_only(e)).strip() + f" (line {traceback.extract_tb(e.__traceback__)[-1].lineno} of {pathlib.Path(traceback.extract_tb(e.__traceback__)[-1].filename).name})"
        try:
            with Slot(): lib.build(d, cand)
        except subprocess.TimeoutExpired: return i, d, f"TOO HEAVY: more than {LIMIT} s for one step. Use far fewer shapes, small blends, no big intersect"
        except Exception as e: return i, d, f"BUILD: {e}"
        sp = json.loads((d / "candidates" / f"{cand}.json").read_text(encoding="utf-8")); n = sum(lib.points(s) for l in sp["layers"] for s in l["shapes"])
        st = json.loads((d / "status.json").read_text(encoding="utf-8")); s = st[cand]; s["points"] = n; (d / "status.json").write_text(json.dumps(st, indent=1), encoding="utf-8")
        why = "; ".join([s["why"], *map(str, s.get("tags") or []), *s.get("warn", [])]).strip("; ")
        return i, d, f"{'x'.join(f'{q:.3g}' for q in s.get('dims') or [])} m, {n} points{'  TOO MANY POINTS' if n > 2000 else ''}  {'ok' if s['ok'] and not s.get('tags') else 'FAILS'} {why}"
    hush = io.StringIO()
    with contextlib.redirect_stdout(hush), ThreadPoolExecutor(2) as ex: res = list(ex.map(one, ids))
    for i, d, msg in res: print(i, "|", msg)
    done = [d for _, d, m in res if d and (d / "img" / f"{cand}_color.png").exists()]; name = pathlib.Path(script).stem
    for k in range(0, len(done), 6): print(look(ROOT / "_scratch" / name / f"look{'' if k == 0 else f'_{k//6+1}'}.png", done[k:k+6], cand).relative_to(ROOT).as_posix())
