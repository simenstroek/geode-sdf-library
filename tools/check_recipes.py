"""Builds and validates every recipe spec in examples/construction/ with geode.exe (the same gate as the library's).
Usage: python tools/check_recipes.py  (GEODE_EXE overrides the exe path)"""
import glob, os, subprocess, sys, tempfile

EXE = os.environ.get("GEODE_EXE", r"E:\_Noiser\target\release\geode.exe")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "construction")
failed = 0
for spec in sorted(glob.glob(os.path.join(ROOT, "**", "*.json"), recursive=True)):
    out = os.path.join(tempfile.mkdtemp(), "x.sdf")
    for args in (["--build", spec, out], ["--validate", out]):
        r = subprocess.run([EXE, *args], capture_output=True, text=True)
        if r.returncode:
            failed += 1
            print("FAIL", os.path.relpath(spec, ROOT), args[0], (r.stderr or r.stdout).strip()[-200:])
            break
    else:
        print("ok  ", os.path.relpath(spec, ROOT))
sys.exit(1 if failed else 0)
