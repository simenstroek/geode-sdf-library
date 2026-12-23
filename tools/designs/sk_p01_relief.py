"""Demo for FORM RULE 17: the same panel as a raised (emboss) and a sunk (deboss) panel, wrapping over the shoulder.
Raised: the panel cutter INTERSECT the body grown by h.  Sunk: the panel cutter MINUS the body shrunk by h, as one `sub` group."""
import json, sys
sys.argv = ["x", "none"]
from sk_p01 import *
lo, hi = [-.3, 0, -.65], [.3, .9, .65]
body = [X(.3), top(.3, .9, .65, .58), top(-.65, .58, -.3, .9), bot(.45, 0, .65, .2), bot(-.65, .2, -.45, 0), lean(.3, .78, .2, .9), top(0, .9, 1, .9), bot(0, 0, 1, 0), rear(-.65), front(.65)]
def panel():
    return [follow("skin", onx(X(.3), [(0, -.45), (0, .45), (.2, .65), (.58, .65), (.78, .431), (.78, -.431), (.58, -.65), (.2, -.65)]), .075, corner=.03, inside=(0, .45, 0), mirror="x", c=HULL),
            span("over_shoulder", -1, 1, .55, 1.5, -.2, .2, HULL, blend=.05)]
def shell_(d): return sconv("copy", lo, hi, body, HULL, .022, d=d)
def raised(h=.016): return grp("Raised", [shell_(-h), grp("panel", panel(), mode="intersect", blend=.006)], blend=.004)
def sunk(h=.016): return grp("Sunk", [grp("panel", panel()), dict(shell_(h), mode="sub")], mode="sub", blend=.006)
json.dump({"shapes": [grp(n, [sconv("Body", lo, hi, body, HULL, .022), f()], at=[x, 0, z]) for n, f, x, z in (("emboss", raised, 0, .0), ("deboss", sunk, 1.1, -1.1))]}, open(ROOT/"_scratch/panel/relief.json", "w"))
