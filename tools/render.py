"""Render a .sdf to fixed-view PNGs: clay (grey) and colour (iso, front, side, back panels).
Usage: python tools/render.py FILE.sdf OUTDIR"""
import os, pathlib, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
VIEWS = "iso,front,side,back"


def find_geode():
    near = [ROOT.parent / d / "target/release/geode.exe" for d in ("Geode", "geode", "_Noiser")]
    own = ROOT / "_scratch/geode.exe"   # a copy of its own, so no run touches the app the user has open
    for p in [os.environ.get("GEODE_EXE"), own, *near, shutil.which("geode")]:
        if p and pathlib.Path(p).exists():
            return pathlib.Path(p)
    sys.exit("geode not found: build https://github.com/simenstroek/Geode (cargo build --release) and set GEODE_EXE")


GEODE = find_geode()


def render(sdf, outdir, size=768, zoom=0.85, clay=True):
    sdf, outdir = pathlib.Path(sdf), pathlib.Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    outs = []
    for tag, extra in (("clay", []), ("color", ["--color"]))[not clay:]:
        out = outdir / f"{sdf.stem}_{tag}.png"
        subprocess.run([str(GEODE), "--preview", str(sdf), str(out), "--size", str(size), "--view", VIEWS, "--zoom", str(zoom), *extra], check=True)
        outs.append(out)
    return outs


if __name__ == "__main__":
    print(*render(sys.argv[1], sys.argv[2]), sep="\n")
