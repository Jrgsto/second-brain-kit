#!/usr/bin/env python3
"""
Health check of a second brain built from the kit. It checks the wiring, whether
the system holds together, never whether its facts are true.

Usage:  python3 _brain/system/check.py
Exits 1 if anything is BROKEN, 0 otherwise. WARN lines never fail the check.
"""

import datetime
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent          # _brain/system/
BASE = HERE.parent                                      # _brain/
ROOT = BASE.parent
TODAY = datetime.datetime.now(datetime.timezone.utc)
NIGHTLY_STALE_DAYS = 2
INBOX_STALE_DAYS = 3

HEADINGS = {
    "area": ["Digest", "Purpose", "Standing rules", "Contents", "Agents", "Open", "Decisions"],
    "project": ["Digest", "Context and goal", "Decisions", "How we work here", "Agents",
                "State and next steps", "Ruled out, and why"],
    "collection": ["Digest", "What goes in", "Format", "Index"],
    "agent": ["What it is for", "What it does not do", "When it runs", "What it reads", "What it writes", "Steps",
              "Checks before finishing", "Stop conditions", "Limits", "Run log", "Changes"],
}
ROOT_HEADINGS = ["What must never enter this brain", "Who I am", "How to write to me",
                 "How this brain works", "Session notes", "Tasks", "Artifacts", "Mail and calendar", "Rules",
                 "Decisions about this brain"]

SECRETS = [
    (r"sk-[A-Za-z0-9_-]{20,}", "API key"),
    (r"gh[pousr]_[A-Za-z0-9]{30,}", "GitHub token"),
    (r"AKIA[0-9A-Z]{16}", "AWS key"),
    (r"xox[abprs]-[A-Za-z0-9-]{10,}", "Slack token"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key"),
    (r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}\b", "IBAN-like number"),
]
TEXT_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml", ".csv", ".html", ".py"}

broken, warned = [], []


NOT_AREAS = {"rollups", "meetings"}          # top-level folders that are no area: the monthly rollup's pages


def report(level, label, ok, detail=""):
    if ok:
        print(f"  ok     {label}")
        return
    print(f"  {level:<6} {label}  {detail}")
    (broken if level == "BROKEN" else warned).append(f"{label}: {detail}")


def read(p):
    try:
        return p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def headings(text):
    return {m.group(1).strip() for m in re.finditer(r"^## (.+)$", text, re.M)}


def kind(text):
    m = re.search(r"^Kind: *(\w+)", text, re.M)
    return m.group(1).lower() if m else None


def updated_ok(text):
    m = re.search(r"^Updated: *(\d{4}-\d{2}-\d{2})", text, re.M)
    if not m:
        return False
    try:
        datetime.date.fromisoformat(m.group(1))
        return True
    except ValueError:
        return False


def luhn(digits):
    total, alt = 0, False
    for d in reversed(digits):
        n = int(d) * (2 if alt else 1)
        total += n - 9 if n > 9 else n
        alt = not alt
    return total % 10 == 0


def tracked_files():
    try:
        out = subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True, timeout=10).stdout
        return [ROOT / f for f in out.splitlines()]
    except Exception:
        return [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts]


def main():
    root_text = read(ROOT / "CLAUDE.md")
    set_up = bool(root_text) and "Not set up yet" not in root_text
    print(f"Second brain check · {TODAY:%Y-%m-%d} · {'set up' if set_up else 'NOT SET UP YET'}\n")

    # 1. Root file
    missing = [h for h in ROOT_HEADINGS if h not in headings(root_text)]
    report("BROKEN", "root CLAUDE.md has every section", not missing, f"missing: {', '.join(missing)}")
    if set_up:
        left = sorted(set(re.findall(r"\{\{[A-Z]+\}\}", root_text)))
        report("BROKEN", "root CLAUDE.md has no unfilled placeholders", not left, ", ".join(left))

    # 2. Folders: areas at level 1, projects and collections at level 2, nothing deeper
    areas, level2, names, problems = [], [], {}, []
    for d in sorted(p for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith((".", "_")) and p.name not in NOT_AREAS):
        text = read(d / "CLAUDE.md")
        if kind(text) != "area":
            problems.append(f"{d.name}/ needs a CLAUDE.md with 'Kind: area'")
        areas.append(d)
        names.setdefault(d.name, []).append(d.name)
        for sub in sorted(p for p in d.iterdir() if p.is_dir() and (p / "CLAUDE.md").exists()):
            k = kind(read(sub / "CLAUDE.md"))
            if k not in ("project", "collection"):
                problems.append(f"{d.name}/{sub.name}/ CLAUDE.md needs 'Kind: project' or 'Kind: collection'")
            level2.append(sub)
            names.setdefault(sub.name, []).append(f"{d.name}/{sub.name}")
        for deep in d.glob("*/*/**/CLAUDE.md"):
            problems.append(f"{deep.parent.relative_to(ROOT)}/ is a third level")
    report("BROKEN", "areas, projects and collections are wired as two levels", not problems, "; ".join(problems))
    dupes = {n: where for n, where in names.items() if len(where) > 1}
    report("BROKEN", "folder names are unique across the brain", not dupes,
           "; ".join(f"{n}: {', '.join(w)}" for n, w in dupes.items()))

    # 3. Headings and Updated lines
    bad = []
    agent_files = sorted(f for f in (BASE / "agents").glob("*.md") if f.name != "runs.md")
    for f in [d / "CLAUDE.md" for d in areas + level2] + agent_files:
        text = read(f)
        k = kind(text)
        if k in HEADINGS:
            miss = [h for h in HEADINGS[k] if h not in headings(text)]
            if miss:
                bad.append(f"{f.relative_to(ROOT)} lacks {', '.join(miss)}")
            if not updated_ok(text):
                bad.append(f"{f.relative_to(ROOT)} has no valid 'Updated:' line")
    for f in sorted((BASE / "memory").glob("*.md")):
        if not updated_ok(read(f)) and set_up:
            bad.append(f"{f.relative_to(ROOT)} has no valid 'Updated:' line")
    report("BROKEN", "every folder file has its blocks and an Updated date", not bad, "; ".join(bad))

    # 3a. Template text left behind: a line that is nothing but <...> is a block nobody filled
    unfilled = []
    for f in [d / "CLAUDE.md" for d in areas + level2] + agent_files:
        n = sum(1 for line in read(f).splitlines() if re.fullmatch(r"<[^<>]{12,}>\s*", line))
        if n:
            unfilled.append(f"{f.relative_to(ROOT)}: {n}")
    report("WARN", "no template text is left in folder and agent files", not unfilled, "; ".join(unfilled))

    # 3b. Task lines
    try:
        sys.path.insert(0, str(HERE))
        import tasks as task_module
        _, task_problems = task_module.collect()
        report("BROKEN", "every task line is well formed", not task_problems, "; ".join(task_problems))
    except Exception as e:
        report("BROKEN", "tasks.py can read the tasks", False, str(e))

    # 4. Index
    if set_up:
        index = read(BASE / "INDEX.md")
        absent = [p.name for p in areas + level2 if p.name not in index]
        report("BROKEN", "INDEX.md lists every area, project and collection", not absent, ", ".join(absent))

    # 5. Pointers in .claude/ resolve to _brain/
    dangling = []
    for f in list((ROOT / ".claude" / "skills").glob("*/SKILL.md")) + list((ROOT / ".claude" / "agents").glob("*.md")):
        targets = re.findall(r"`(_brain/[^`]+\.md)`", read(f))
        if not targets or not all((ROOT / t).exists() for t in targets):
            dangling.append(str(f.relative_to(ROOT)))
    tools = read(BASE / "TOOLS.md")
    for f in agent_files:
        if f"_brain/agents/{f.name}" not in tools:
            dangling.append(f"_brain/agents/{f.name} has no row in TOOLS.md")
    for t in re.findall(r"`(_brain/[^`*<>]+)`", tools):
        if not (ROOT / t).exists():
            dangling.append(f"TOOLS.md names {t}, which does not exist")
    report("BROKEN", "skill and agent pointers resolve", not dangling, "; ".join(dangling))

    # The kit's version. In the kit itself the lock must match the files, or brains would update to a stale record.
    try:
        import json
        import update as U
        lock = json.loads((HERE / "kit-lock.json").read_text(encoding="utf-8")) if (HERE / "kit-lock.json").exists() else {}
        if not set_up:
            _, ents, _ = U.entries(ROOT, ROOT)
            stale = sorted(dst for src, dst, _, mod in ents if not mod and dst not in U.OWN and lock.get("files", {}).get(dst) != U.sha(ROOT / src))
            report("BROKEN", "the kit's lock matches its files", not stale,
                   f"run python3 _brain/system/update.py release ({len(stale)} behind: {', '.join(stale[:4])})")
        else:
            report("WARN", "this brain records its kit version", bool(lock.get("version")), "no _brain/system/kit-lock.json: run /update once")
    except Exception as e:
        report("WARN", "update.py can read the kit files", False, str(e))

    # 5b. Optional parts are whole: switched on with everything they need, or not there at all
    half = []
    has = lambda name: (BASE / "agents" / f"{name}.md").exists()
    inner = lambda sub: any(p.is_dir() and (p / sub / "CLAUDE.md").exists() for p in areas)
    if has("mirror") != inner("mirror"):
        half.append("the mirror agent and a mirror/ collection in the inner path area belong together")
    if has("inner-rollup") != inner("rollups"):
        half.append("the inner-rollup agent and a rollups/ collection in the inner path area belong together")
    if (ROOT / ".claude" / "skills" / "meeting" / "SKILL.md").exists() != ("| `/meeting` |" in tools):
        half.append("the /meeting command and its row in TOOLS.md belong together")
    report("BROKEN", "optional parts are switched on whole or not at all", not half, "; ".join(half))

    # 6. The nightly job is alive
    if set_up:
        stamp = read(BASE / ".last-run").strip()
        if not stamp:
            report("WARN", "nightly job has run at least once", False, "no _brain/.last-run yet")
        else:
            try:
                last = datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
                if last.tzinfo is None:
                    last = last.replace(tzinfo=datetime.timezone.utc)
                age = (TODAY - last).days
                report("BROKEN", f"nightly job ran in the last {NIGHTLY_STALE_DAYS} days", age <= NIGHTLY_STALE_DAYS,
                       f"last run {stamp}, {age} days ago: check the routine on claude.ai/code/routines")
            except ValueError:
                report("BROKEN", "nightly stamp is readable", False, f"_brain/.last-run holds '{stamp}'")
        old = []
        for n in (BASE / "inbox").glob("*.md"):
            m = re.match(r"(\d{4}-\d{2}-\d{2})", n.name)
            if m and (TODAY.date() - datetime.date.fromisoformat(m.group(1))).days > INBOX_STALE_DAYS:
                old.append(n.name)
        report("BROKEN", f"no session note waits longer than {INBOX_STALE_DAYS} days", not old, ", ".join(sorted(old)))

    # 6b. Agents that stopped, died mid-run or went quiet, as the Center page shows them
    if set_up:
        try:
            sys.path.insert(0, str(HERE))
            import center
            states = [a for a in center.agent_status() if a["name"] != "nightly" or a["state"] != "never"]
            faults = [f"{a['name']}: {a['state']}, {a['note']}" for a in states if a["bad"]]
            report("BROKEN", "every agent is healthy", not faults, "; ".join(faults))
        except Exception as e:
            report("BROKEN", "center.py can read the agents", False, str(e))

    # 7. No secrets in tracked files
    hits = []
    for f in tracked_files():
        if f.suffix.lower() not in TEXT_SUFFIXES or f.name == "check.py":
            continue
        text = read(f)
        for pattern, what in SECRETS:
            if re.search(pattern, text):
                hits.append(f"{f.relative_to(ROOT)} ({what})")
        # a card number is 13 to 19 digits in one run, or in groups of four: not any digits with spaces, which also matches drawing coordinates
        for m in re.finditer(r"\b\d{13,19}\b|\b(?:\d{4}[ -]){3}\d{1,7}\b", text):
            digits = re.sub(r"\D", "", m.group(0))
            if 13 <= len(digits) <= 19 and luhn(digits) and len(set(digits)) > 3:
                hits.append(f"{f.relative_to(ROOT)} (card-like number)")
                break
    report("BROKEN", "no secrets or card numbers in tracked files", not hits, "; ".join(sorted(set(hits))))

    print()
    if broken:
        print(f"BROKEN: {len(broken)}. Fix these before the next pass.")
        return 1
    print("Wiring intact." + (f" {len(warned)} warning(s)." if warned else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
