"""Batch ga_16: the chimera, half big shaggy dog and half girl with two braids.
python tools/designs/ga_16.py  writes type.json and candidates/c01.json. Body and fur come from the mutt."""
import colorsys, json, math
from ga_01 import ROOT, ball, spl, grp, L, write

D, SIZE = "everyday/props/animals/chimera", .50
HAIR = ("#6b3f22", "#7d4b29", "#5a341c")


def cream(n):
    """The same coat, long and pale."""
    if "color" in n and n["name"] not in ("upper", "lower"):
        r, g, b = (int(n["color"][i:i+2], 16)/255 for i in (1, 3, 5))
        v = .52+.44*max(r, g, b)
        n["color"] = "#%02x%02x%02x" % tuple(round(255*c) for c in colorsys.hsv_to_rgb(.105, .30-.10*max(r, g, b), v))
    for c in n.get("children", []): cream(c)


def hair():
    """In the frame of the head: parted in the middle, gathered at the sides, two loose braids."""
    out = []
    for sg, s in ((1, "l"), (-1, "r")):
        root = (.40*sg, -.02, .20)
        for i, (z, y, zm, out_) in enumerate(((.60, .30, .52, .33), (.50, .37, .42, .37), (.36, .40, .32, .385), (.22, .38, .20, .37), (.08, .32, .08, .34), (-.02, .20, .02, .31))):
            out.append(spl(f"{s}_strand{i}", [(.012*sg, y, z, .055), (.20*sg, y-.03, (z+zm)/2, .075), (out_*sg, .16, zm, .075), (root[0], root[1], root[2]+.10*(zm-.27), .060)], HAIR[i % 3], blend=.012))
        n = 9
        for i in range(n):      # lobes that overlap from side to side
            t = i/(n-1); side = 1 if i % 2 else -1; w = 1-.30*t
            x, y, z = (.41+.05*math.sin(2.2*t))*sg, -.08-.80*t, .22+.16*t
            out.append(ball(f"{s}_lobe{i}", [x+.034*side*w, y, z], [.135*w, .185*w, .150*w], HAIR[i % 3], blend=.012, rotate=[0, 0, 38*side]))
        out.append(spl(f"{s}_end", [(.455*sg, -.94, .385, .040), (.460*sg, -1.03, .400, .065), (.455*sg, -1.17, .425, .012)], HAIR[1], blend=.01))
    # the mane over the back of the neck, longest in the middle
    for i, x in enumerate((-.30, -.20, -.10, 0, .10, .20, .30)):
        low = -.62+.9*abs(x)
        out.append(spl(f"mane{i}", [(x*.5, .36, .12, .065), (x*.9, .20, -.07, .085), (x*1.05, -.10, -.22, .090), (x*1.1, low*.75, -.33, .075), (x*1.15, low-.10, -.42, .015)], HAIR[i % 3], blend=.012))
    # a fringe swept to both sides of the part
    for i, (x, z, d) in enumerate(((.03, .60, .10), (.10, .58, .16), (.17, .54, .20))):
        out.append(spl(f"fringe{i}", [(x*.4, .33, z-.03, .045), (x+.04, .28, z+.055, .045), (x+d*.8, .19, z+.03, .012)], HAIR[i % 3], blend=.012, mirror="x"))
    return out


def chimera():
    s = json.loads((ROOT/"everyday/props/animals/mutt/spec.json").read_text(encoding="utf8"))
    t = json.loads((ROOT/"everyday/props/animals/mutt/meta.json").read_text(encoding="utf8"))["tags"]
    layers = s["layers"]
    for l in layers:
        g = l["shapes"][0]; g["at"] = [round(v*SIZE/.28, 4) for v in g["at"]]; g["children"][0]["size"] = SIZE
        if l["name"] == "Fur": cream(g)
    frame = lambda kids, n: [{**layers[2]["shapes"][0], "name": n, "children": [{**layers[2]["shapes"][0]["children"][0], "name": n, "children": [
        grp("Head", kids, at=[.01, 1.7, .56], rotate=[4, 20, -4], size=.8)]}]}]
    layers.append(L("Hair", frame(hair(), "Hair"), .6))
    layers.append(L("Ribbon", frame([ball("tie", [.456, -.925, .383], [.105, .055, .105], "#b8483f", mirror="x")], "Ribbon"), .7))
    aka = ["dog girl", "alchemy beast", "hybrid"]
    lay = {**t["layers"], "Hair": {"material": "hair"}, "Ribbon": {"material": "cloth"}}
    d = ROOT/D; (d/"candidates").mkdir(parents=True, exist_ok=True)
    (d/"type.json").write_text(json.dumps({"id": "chimera", "category": "props/animals", "culture": "everyday", "name": "Chimera",
        "brief": "Big gentle shaggy dog with pale fur and a girl's long chestnut hair in two loose braids.", "max_dim_m": [.9, 1.5], "batch": "15 Chimera", "aka": aka}, indent=1)+"\n", encoding="utf8", newline="\n")
    write(D, "c01", "Chimera: the shaggy dog's body in pale cream, larger; a mane of chestnut hair parted in the middle and two braids of overlapping lobes with red ties.",
          {"schema": 1, "is": "chimera", "aka": aka, "mount": "ground", "layers": lay, "setting": ["laboratory"]}, layers)


if __name__ == "__main__": chimera()
