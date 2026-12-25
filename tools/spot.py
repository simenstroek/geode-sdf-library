"""Widths of a model at each height, in its own metres, from its straight pictures: to find where a head, neck or back is.
python tools/spot.py TYPE_DIR [from] [to] [cNN]     heights as parts of the whole, 0 the foot, 1 the top; default .6 to 1"""
import json, pathlib, sys
import numpy as np
from PIL import Image


def rows(d, low=.6, high=1., c=None, n=16):
    """(y, x from, x to, z from, z to) for n heights from the top down, and the box."""
    d = pathlib.Path(d); c = c or json.loads((d / "meta.json").read_text(encoding="utf8")).get("candidate", "c01")
    im = np.asarray(Image.open(d / "img" / f"{c}_color.png").convert("RGB")).astype(int); S = im.shape[0]
    dims = json.loads((d / "status.json").read_text())[c]["dims"]
    def view(v):
        a = im[:, v*S:(v+1)*S]; f = abs(a - a[4, S//2]).sum(2) > 9
        f[:, :S//8][int(S*.86):] = False; f[int(S*.93):] = False  # the axes and the scale line
        f[:S//16, :S//4] = False
        return f
    front, side = view(1), view(2); ys = np.where(front.any(1))[0]; top, foot = ys.min(), ys.max() + 1; m = dims[1] / (foot - top)
    out = []
    for k in range(n):
        h = high - (high - low) * k / (n - 1); y = min(max(int(foot - h * (foot - top)), top), foot - 1)
        x, z = np.where(front[y])[0], np.where(side[y])[0]
        if len(x) and len(z): out.append([round(float(v), 4) for v in ((foot - y) * m, (x.min() - S/2) * m, (x.max() + 1 - S/2) * m, (S/2 - z.max() - 1) * m, (S/2 - z.min()) * m)])
    return out, dims


if __name__ == "__main__":
    a = sys.argv[1:]; got, dims = rows(a[0], *map(float, a[1:3]), *a[3:4])
    print(a[0], "size", dims, "- heights count from the foot of the box, x and z from its middle; +z is the front")
    for y, x0, x1, z0, z1 in got: print(f"y {y:7.3f}   x {x0:7.3f} .. {x1:6.3f} = {x1-x0:.3f}   z {z0:7.3f} .. {z1:6.3f} = {z1-z0:.3f}")
