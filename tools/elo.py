"""Elo per candidate within each asset type, judged by Haiku through `claude -p`.

  python elo.py seed                      import the user's pair votes and verdicts (safe to repeat)
  python elo.py run [--pairs 100] [--culture roman] [--type amphora]
  python elo.py report                    types whose top-rated candidate is not the promoted one
  python elo.py test
Ratings live in <type folder>/elo.json. Nothing is promoted automatically."""
from render import ROOT
import argparse, json, pathlib, random, re, shutil, subprocess, sys, tempfile
from PIL import Image

LIB = ROOT
BATCH = 10  # pairs per judge call; a longer context costs more per pair
K_BOT, K_USER = 24, 48


def play(e, a, b, winner, k, source):
    """winner is "a", "b" or "same"."""
    r, n = e["ratings"], e["n"]
    ra, rb = r.setdefault(a, 1000.0), r.setdefault(b, 1000.0)
    score = {"a": 1.0, "b": 0.0, "same": 0.5}[winner]
    delta = k * (score - 1 / (1 + 10 ** ((rb - ra) / 400)))
    r[a], r[b] = round(ra + delta, 1), round(rb - delta, 1)
    for c in (a, b):
        n[c] = n.get(c, 0) + 1
    e["matches"].append([a, b, winner, source])


def load(d):
    f = d / "elo.json"
    return json.loads(f.read_text()) if f.exists() else {"ratings": {}, "n": {}, "matches": [], "rejected": []}


def save(d, e):
    (d / "elo.json").write_text(json.dumps(e, indent=1))


def types(culture=None, name=None):
    out = [p.parent for p in sorted(LIB.glob("*/**/type.json")) if (p.parent / "status.json").exists()]
    return [d for d in out if (not culture or d.relative_to(LIB).parts[0] == culture) and (not name or d.name == name)]


def usable(d):
    status = json.loads((d / "status.json").read_text())
    return sorted(c for c, v in status.items() if v["ok"] and (d / "img" / f"{c}_color.png").exists())


def pick_pairs(dirs, count, rng):
    """Least-judged types first; in each, the least-judged candidate against its nearest-rated other."""
    state = {d: load(d) for d in dirs}
    pool = {d: cs for d in dirs if len(cs := [c for c in usable(d) if c not in state[d]["rejected"]]) > 1}
    total = {d: sum(state[d]["n"].values()) for d in pool}
    pending, used, pairs = {}, {d: set() for d in pool}, []
    while pool and len(pairs) < count:
        d = min(pool, key=lambda t: (total[t], rng.random()))
        e, cs = state[d], pool[d]
        seen = lambda c: e["n"].get(c, 0) + pending.get((d, c), 0)
        a = min(cs, key=lambda c: (seen(c), rng.random()))
        others = [c for c in cs if c != a and frozenset((a, c)) not in used[d]]
        if not others:
            del pool[d]
            continue
        b = min(others, key=lambda c: (abs(e["ratings"].get(c, 1000) - e["ratings"].get(a, 1000)), seen(c), rng.random()))
        used[d].add(frozenset((a, b)))
        for c in (a, b):
            pending[(d, c)] = pending.get((d, c), 0) + 1
        total[d] += 2
        pairs.append((d, *((a, b) if rng.random() < 0.5 else (b, a))))
    return pairs


def grid(png, out):
    im = Image.open(png).convert("RGB")
    s = im.height
    g = Image.new("RGB", (2 * s, 2 * s))
    for i in range(4):
        g.paste(im.crop((i * s, 0, (i + 1) * s, s)), ((i % 2) * s, (i // 2) * s))
    g.resize((900, 900), Image.LANCZOS).save(out, quality=88)


def judge(pairs):
    """{pair number: "a" | "b" | "same" | "bad"} from one Haiku call."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        shutil.copy(LIB / "_brief/JUDGING.md", tmp)
        lines = []
        for i, (d, a, b) in enumerate(pairs):
            for side, c in (("a", a), ("b", b)):
                grid(d / "img" / f"{c}_color.png", tmp / f"{i:02d}_{side}.jpg")
            lines.append(f"{i:02d}: {d.name.replace('_', ' ')}")
        prompt = ("You are a blind visual judge. Read JUDGING.md (five criteria). Each pair below has images NN_a.jpg and NN_b.jpg in this folder; "
                  "open both with the Read tool and pick the better asset of that type by the criteria: \"a\", \"b\", \"same\" or \"bad\" (both bad). "
                  "Reply with only a JSON object such as {\"00\": \"a\", \"01\": \"b\"}.\n" + "\n".join(lines))
        r = subprocess.run([shutil.which("claude"), "-p", "--model", "haiku", "--tools", "Read", "--allowedTools", "Read", "--strict-mcp-config", "--setting-sources", ""],
                           input=prompt, cwd=tmp, capture_output=True, text=True, encoding="utf-8", timeout=600)
    m = re.search(r"\{[^{}]*\}", r.stdout)
    if r.returncode or not m:
        sys.exit(f"judge call failed ({r.returncode}): {(r.stderr or r.stdout)[-500:]}")
    return json.loads(m.group(0))


def run(args):
    pairs = pick_pairs(types(args.culture, args.type), args.pairs, random.Random())
    print(len(pairs), "pairs")
    for start in range(0, len(pairs), BATCH):
        chunk = pairs[start:start + BATCH]
        answers = judge(chunk)
        done = 0
        for i, (d, a, b) in enumerate(chunk):
            v = answers.get(f"{i:02d}")
            if v in ("a", "b", "same"):
                e = load(d)
                play(e, a, b, v, K_BOT, "haiku")
                save(d, e)
                done += 1
        print(f"{start + len(chunk)}/{len(pairs)} judged, {done} rated in this batch", flush=True)


def seed(_):
    dirs = {d.name: d for d in types()}
    assert len(dirs) == len(types()), "two types share a name; match the votes by culture"
    for tag, f, key in (("user1", "round1.json", r"p_(.+)_(c\d+)_(c\d+)$"), ("user2", "round2.json", r"r2p_(.+)_(c\d+)_(c\d+)$")):
        for k, v in json.loads((LIB / "votes" / f).read_text()).items():
            v = v["v"] if isinstance(v, dict) else v
            m = re.match(key, k)
            if m and v in ("a", "b", "same"):
                t, a, b = m.groups()
                if tag == "user1" and "c11" in (a, b):
                    continue  # c11 was redesigned after round 1
                e = load(dirs[t])
                if [a, b, v, tag] not in e["matches"]:
                    play(e, a, b, v, K_USER, tag)
                    save(dirs[t], e)
            keep = re.match(r"r2k_(.+)_(c\d+)$", k)
            if keep and v == "reject":
                t, c = keep.groups()
                e = load(dirs[t])
                if c not in e["rejected"]:
                    e["rejected"].append(c)
                    save(dirs[t], e)


def report(args):
    for d in types(args.culture, args.type):
        e, meta = load(d), d / "meta.json"
        live = {c: r for c, r in e["ratings"].items() if c not in e["rejected"] and e["n"][c] >= 3}
        if live and meta.exists():
            best, cur = max(live, key=live.get), json.loads(meta.read_text())["candidate"]
            if best != cur and live[best] > e["ratings"].get(cur, 1000):
                print(f"{d.name}: {best} {live[best]:.0f} ({e['n'][best]} matches) over promoted {cur} {e['ratings'].get(cur, 1000):.0f} ({e['n'].get(cur, 0)})")


def test(_):
    e = {"ratings": {}, "n": {}, "matches": [], "rejected": []}
    play(e, "c01", "c02", "a", 24, "t")
    assert e["ratings"] == {"c01": 1012.0, "c02": 988.0} and e["n"] == {"c01": 1, "c02": 1}
    play(e, "c01", "c02", "same", 24, "t")
    assert e["ratings"]["c01"] < 1012 and sum(e["ratings"].values()) == 2000
    print("ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["seed", "run", "report", "test"])
    ap.add_argument("--pairs", type=int, default=100)
    ap.add_argument("--culture")
    ap.add_argument("--type")
    a = ap.parse_args()
    {"seed": seed, "run": run, "report": report, "test": test}[a.cmd](a)
