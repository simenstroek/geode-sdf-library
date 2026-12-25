"""How wide a model is at each height, in the metres `at` counts in, from its straight pictures: to find a head, neck or back.
python tools/spot.py TYPE_DIR [from] [to] [cNN]     heights as parts of the whole, 0 the foot, 1 the top; default .6 to 1"""
import json, pathlib, subprocess, sys
import numpy as np
from PIL import Image
from render import GEODE


def rows(d, low=.6, high=1., c=None, n=16):
    """(y, x from, x to, z from, z to) for n heights from the top down, and the box."""
    d = pathlib.Path(d)
    now = json.loads((d / "meta.json").read_text(encoding="utf8"))["candidate"] if (d / "meta.json").exists() else "c01"
    c = c or now
    sdf = d / "build" / f"{c}.sdf"
    if not sdf.exists() and c == now:
        sdf = d / "asset.sdf"
    img = d / "img" / f"{c}_color.png"
    if not img.exists() or not sdf.exists():
        sys.exit(f"{img} or {sdf} is missing: build {c} first")
    box = json.loads(subprocess.run([str(GEODE), "--measure", str(sdf)], capture_output=True, text=True, check=True).stdout.splitlines()[0])["bounds"]
    im = np.asarray(Image.open(img).convert("RGB")).astype(int)
    S = im.shape[0]

    def view(v, wide):  # the model's pixels, and metres per pixel
        a = im[:, v * S:(v + 1) * S]
        f = abs(a - a[4, S // 2]).sum(2) > 9
        axes = np.isin(a @ [65536, 256, 1], [90 * 65536 + 210 * 256 + 90, 230 * 65536 + 70 * 256 + 70, 80 * 65536 + 130 * 256 + 240])
        f[int(S * .83):, :S // 5] &= ~axes[int(S * .83):, :S // 5]
        f[int(S * .92):] = False  # the scale line
        ys, xs = np.where(f)
        w, h = xs.max() + 1 - xs.min(), ys.max() + 1 - ys.min()
        tall = box[1][1] - box[0][1]
        if abs(w / h * tall / wide - 1) > .06:
            sys.exit(f"{img}: the picture is {w}x{h} dots and the model {wide:.3f} x {tall:.3f} m, so they do not belong together")
        return f, xs.min(), ys.min(), ys.max(), w, h

    out = []
    seen = [view(1, box[1][0] - box[0][0]), view(2, box[1][2] - box[0][2])]
    for k in range(n):
        part = high - (high - low) * k / (n - 1)
        row = [box[0][1] + part * (box[1][1] - box[0][1])]
        for (f, left, top, foot, w, h), axis in zip(seen, (0, 2)):
            xs = np.where(f[round(foot - part * (foot - top))])[0]
            a, b = (xs.min() - left) / w, (xs.max() + 1 - left) / w
            if axis == 2:  # seen from +x, the front is on the left
                a, b = 1 - b, 1 - a
            row += [box[0][axis] + v * (box[1][axis] - box[0][axis]) for v in (a, b)]
        out.append(row)
    return out, box


if __name__ == "__main__":
    a = sys.argv[1:]
    got, box = rows(a[0], *map(float, a[1:3]), *a[3:4])
    print(a[0], "box", *[[round(v, 3) for v in p] for p in box], "; +z is the front")
    for y, x0, x1, z0, z1 in got:
        print(f"y {y:7.3f}   x {x0:7.3f} .. {x1:6.3f} = {x1-x0:.3f}   z {z0:7.3f} .. {z1:6.3f} = {z1-z0:.3f}")
