#!/usr/bin/env python3
"""
Brings a brain's system files up to the kit's current version. Content is never touched.

  python3 _brain/system/update.py status            what an update would change; changes nothing
  python3 _brain/system/update.py apply             replace the system files that are safe to replace
  python3 _brain/system/update.py apply --take P    also replace P, a system file that was edited in this brain
  python3 _brain/system/update.py diff P            the kit's version of P against this brain's
  python3 _brain/system/update.py merged P          record that the kit's change to P was merged by hand
  python3 _brain/system/update.py release [X.Y.Z]   in the kit itself: stamp the lock, with a new version if given

Add --from <folder> to status, apply and diff to read the kit from a folder instead of GitHub.

What counts as a system file is listed in _brain/system/kit.json: "core" files are replaced, "merge" files hold
lines of this brain's own (the nightly agent's change log, the tools index, settings) and are never
replaced: the update names them and they are merged by hand. A module's files are looked at only when the
module is switched on in this brain. _brain/system/kit-lock.json remembers each file as the kit shipped it, which
is how an edit made in this brain is told apart from a change in the kit.
"""

import difflib
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent          # _brain/system/
BASE = HERE.parent                                      # _brain/
ROOT = BASE.parent
LOCK = HERE / "kit-lock.json"
OWN = {"_brain/system/kit-lock.json"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def expand(tree, patterns):
    out = []
    for pat in patterns:
        hits = sorted(p for p in tree.glob(pat) if p.is_file() and ".git" not in p.relative_to(tree).parts)
        out += [str(p.relative_to(tree)) for p in hits]
    return list(dict.fromkeys(out))


def entries(kit, brain):
    """Every file the kit manages, as (source in the kit, place in the brain, merge by hand?, module or '')."""
    m = load(kit / "_brain" / "system" / "kit.json")
    out = [(p, p, False, "") for p in expand(kit, m.get("core", []))]
    out += [(p, p, True, "") for p in expand(kit, m.get("merge", []))]
    off = []
    for name, mod in sorted(m.get("modules", {}).items()):
        if not (brain / mod.get("on_if", "")).is_file():
            off.append((name, mod.get("what", "")))
            continue
        out += [(f["from"], f["to"], False, name) for f in mod.get("files", [])]
        out += [(f["from"], f["to"], True, name) for f in mod.get("merge", [])]
    return m, out, off


def plan(kit, brain, take=()):
    """Sort every managed file into: same, add, replace, edited (changed here, skipped), merge (by hand), gone."""
    m, ents, off = entries(kit, brain)
    lock = load(brain / "_brain" / "system" / "kit-lock.json").get("files", {})
    res = {"same": [], "add": [], "replace": [], "edited": [], "merge": [], "gone": [], "off": off}
    for src, dst, merge, mod in ents:
        new, cur, base = sha(kit / src), sha(brain / dst), lock.get(dst)
        if dst in OWN or new is None:
            continue
        if cur == new:
            res["same"].append((src, dst))
        elif cur is None:
            res["add"].append((src, dst))
        elif merge:
            if base != new:                       # the kit's version moved since this brain last took it
                res["merge"].append((src, dst))
        elif base is None or cur == base or dst in take:
            res["replace"].append((src, dst))
        else:
            res["edited"].append((src, dst))
    managed = {dst for _, dst, _, _ in ents}
    for dst, base in sorted(lock.items()):        # shipped once, no longer part of the kit
        if dst not in managed and (brain / dst).is_file() and not dst.startswith("_brain/agents/") and sha(brain / dst) == base:
            res["gone"].append((dst, dst))
    return m, res


def fetch(args):
    """The kit's files, as a folder: --from <folder>, or a fresh copy from GitHub."""
    if "--from" in args:
        return pathlib.Path(args[args.index("--from") + 1]).resolve(), None
    source = load(HERE / "kit.json").get("source", "")
    if not source:
        sys.exit("_brain/system/kit.json names no source repository.")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="kit-"))
    r = subprocess.run(["git", "clone", "--quiet", "--depth", "1", f"https://github.com/{source}.git", str(tmp / "kit")],
                       capture_output=True, text=True)
    if r.returncode != 0:
        shutil.rmtree(tmp, ignore_errors=True)
        sys.exit(f"Could not fetch the kit from github.com/{source}: {r.stderr.strip() or 'no connection'}")
    return tmp / "kit", tmp


def show(m, res, installed):
    latest = m.get("version", "?")
    print(f"Kit {latest}. This brain has {installed or 'no recorded version'}.")
    names = [("add", "New"), ("replace", "Updated"), ("gone", "No longer part of the kit, will be removed"),
             ("merge", "Changed in the kit, and yours holds lines of its own: merge by hand"),
             ("edited", "Changed in the kit, and edited in this brain: skipped unless you pass --take")]
    for key, label in names:
        if res[key]:
            print(f"\n{label}:")
            for _, dst in res[key]:
                print(f"  {dst}")
    if res["off"]:
        print("\nOptional parts this brain has not switched on: " + ", ".join(n for n, _ in res["off"]) + ".")
    work = sum(len(res[k]) for k in ("add", "replace", "gone", "merge", "edited"))
    if not work:
        print("\nUp to date.")
    return work


def dirty():
    r = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain"], capture_output=True, text=True)
    return [l for l in r.stdout.splitlines() if l.strip()] if r.returncode == 0 else []


def write_lock(kit, brain, res, keep_old=()):
    """Remember each file as the kit shipped it. Files left for a hand merge or skipped keep their old entry."""
    old = load(brain / "_brain" / "system" / "kit-lock.json").get("files", {})
    shipped = load(kit / "_brain" / "system" / "kit-lock.json")
    files = {}
    _, ents, _ = entries(kit, brain)
    for src, dst, _, _ in ents:
        if dst in OWN:
            continue
        if dst in keep_old:
            if dst in old:
                files[dst] = old[dst]
        else:
            files[dst] = sha(kit / src)
    (brain / "_brain" / "system" / "kit-lock.json").write_text(
        json.dumps({"version": shipped.get("version") or load(kit / "_brain" / "system" / "kit.json").get("version", ""), "files": files},
                   indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main():
    args = sys.argv[1:]
    cmd = args[0] if args else ""
    if cmd == "release":
        m = load(HERE / "kit.json")
        if len(args) > 1:
            m["version"] = args[1]
            (HERE / "kit.json").write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
        _, ents, _ = entries(ROOT, ROOT)
        files = {dst: sha(ROOT / src) for src, dst, _, mod in ents if dst not in OWN and not mod}
        for mod in m.get("modules", {}).values():        # optional parts, on or off: a brain that switches one on
            for f in mod.get("files", []) + mod.get("merge", []):   # starts from this version, so it is not "changed in the kit"
                files.setdefault(f["to"], sha(ROOT / f["from"]))
        LOCK.write_text(json.dumps({"version": m.get("version", ""), "files": files}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"Kit {m.get('version')}: lock written for {len(files)} files.")
        return 0
    if cmd == "merged" and len(args) > 1:
        kit, tmp = fetch(args)
        lock = load(LOCK)
        _, ents, _ = entries(kit, ROOT)
        hit = [src for src, dst, _, _ in ents if dst == args[1]]
        if not hit:
            print(f"{args[1]} is not a file the kit manages.")
            return 1
        lock.setdefault("files", {})[args[1]] = sha(kit / hit[0])
        LOCK.write_text(json.dumps(lock, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"{args[1]}: recorded as merged.")
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
        return 0
    if cmd not in ("status", "apply", "diff"):
        print(__doc__)
        return 2
    kit, tmp = fetch(args)
    try:
        if kit.resolve() == ROOT.resolve():
            print("This is the kit itself. There is nothing to update from.")
            return 1
        installed = load(LOCK).get("version", "")
        if cmd == "diff":
            if len(args) < 2:
                print("Name the file: update.py diff <path>")
                return 2
            _, ents, _ = entries(kit, ROOT)
            hit = [src for src, dst, _, _ in ents if dst == args[1]]
            if not hit:
                print(f"{args[1]} is not a file the kit manages.")
                return 1
            a = (ROOT / args[1]).read_text(encoding="utf-8", errors="replace").splitlines() if (ROOT / args[1]).is_file() else []
            b = (kit / hit[0]).read_text(encoding="utf-8", errors="replace").splitlines()
            print("\n".join(difflib.unified_diff(a, b, "this brain: " + args[1], "the kit: " + hit[0], lineterm="")) or "No difference.")
            return 0
        take = [args[i + 1] for i, a in enumerate(args) if a == "--take" and i + 1 < len(args)]
        m, res = plan(kit, ROOT, take)
        work = show(m, res, installed)
        if cmd == "status" or not work:
            return 0
        if dirty():
            print("\nNothing replaced: this brain has changes that are not committed. Commit them first, so the update is one commit that can be undone.")
            return 1
        for src, dst in res["add"] + res["replace"]:
            (ROOT / dst).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(kit / src, ROOT / dst)
        for _, dst in res["gone"]:
            (ROOT / dst).unlink()
        write_lock(kit, ROOT, res, keep_old={dst for _, dst in res["merge"] + res["edited"]})
        done = len(res["add"]) + len(res["replace"]) + len(res["gone"])
        print(f"\n{done} file{'s' if done != 1 else ''} brought to kit {m.get('version')}.")
        if res["merge"] or res["edited"]:
            print("Still open: the files listed above for a hand merge or as edited here. `update.py diff <path>` shows each.")
        return 0
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
