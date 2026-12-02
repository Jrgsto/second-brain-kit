#!/usr/bin/env python3
"""
Tasks of a second brain built from the kit.

A task is one line in an area, project or collection CLAUDE.md:

    - [ ] Apply for the visa · due 2026-12-05 · prio high      open
    - [/] Draft the letter · prio low                           in progress
    - [x] Book the flight · done 2026-11-29                     done

Fields after the text are optional, separated by " · ": due YYYY-MM-DD,
prio high|medium|low (no prio means medium), done YYYY-MM-DD. Lines right below
a task, indented by two spaces or more, are its description.

Usage:
    python3 _brain/system/tasks.py all      write _brain/TODO.md and _brain/task-management-board.html
    python3 _brain/system/tasks.py todo     write _brain/TODO.md
    python3 _brain/system/tasks.py board    write _brain/task-management-board.html (--demo: a preview whose changes are not saved)
    python3 _brain/system/tasks.py due      print what is overdue and due today, for MORNING.md
    python3 _brain/system/tasks.py check    print malformed task lines, exit 1 if any
    python3 _brain/system/tasks.py apply <changes.json>
                                      apply status changes made on the board:
                                      a JSON list of {"id": ..., "status": "open"|"in progress"|"done"}
                                      and of new tasks {"new": true, "text", "where", "due", "prio", "description"}
"""

import datetime
import hashlib
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent          # _brain/system/
BASE = HERE.parent                                      # _brain/
ROOT = BASE.parent
CONTENT = ROOT                                          # where the areas are read from: the brain, or the example brain before setup
EXAMPLE = False


def set_up():
    try:
        return "Not set up yet" not in (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    except OSError:
        return False


def use_examples(force=False):
    """Before setup, or for a preview, the pages are built from the example brain of examples.py. Returns True when they are."""
    global CONTENT, EXAMPLE
    if EXAMPLE:
        return True
    if not force and (set_up() or folder_files()):
        return False
    sys.path.insert(0, str(HERE))
    import examples
    CONTENT, EXAMPLE = examples.build(), True
    import atexit, shutil
    atexit.register(shutil.rmtree, str(CONTENT), True)          # the example brain is thrown away when the build ends
    _NAMES.clear()
    return True
TODAY = datetime.date.today()

LINE = re.compile(r"^\s*- \[(?P<mark>[ /xX])\] (?P<body>.+?)\s*$")
ANY_BOX = re.compile(r"^\s*- \[(.)\] ")
DESC = re.compile(r"^(?: {2,}|\t)\s*(\S.*)$")
MARK = {"open": " ", "in progress": "/", "done": "x"}
STATUS = {" ": "open", "/": "in progress", "x": "done", "X": "done"}
PRIOS = ("high", "medium", "low")
FIELD = re.compile(r"^(due|prio|done)\s+(.+)$")


def date_or_none(s):
    try:
        return datetime.date.fromisoformat(s.strip())
    except ValueError:
        return None


def folder_files():
    """(area, folder, kind, path) for every area, project and collection file."""
    out = []
    for area in sorted(p for p in CONTENT.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))):
        if (area / "CLAUDE.md").exists():
            out.append((area.name, area.name, "area", area / "CLAUDE.md"))
        for sub in sorted(p for p in area.iterdir() if p.is_dir() and (p / "CLAUDE.md").exists()):
            text = (sub / "CLAUDE.md").read_text(encoding="utf-8")
            m = re.search(r"^Kind: *(\w+)", text, re.M)
            out.append((area.name, sub.name, m.group(1).lower() if m else "project", sub / "CLAUDE.md"))
    return out


def repo_slug():
    """owner/name of the GitHub repository this brain lives in, or "" when there is none."""
    try:
        import subprocess
        url = subprocess.run(["git", "-C", str(ROOT), "remote", "get-url", "origin"], capture_output=True, text=True, timeout=5).stdout.strip()
    except Exception:
        return ""
    m = re.search(r"github\.com[:/]([\w.-]+/[\w.-]+?)(?:\.git)?$", url)
    return m.group(1) if m else ""


def brain_id():
    """A short name for this brain, so a browser keeps each brain's unsynced changes apart."""
    import hashlib
    if EXAMPLE:
        return "example"          # the example pages carry no repository name
    return repo_slug() or "local-" + hashlib.sha1(str(ROOT.resolve()).encode()).hexdigest()[:8]


_NAMES = {}


def nice(slug):
    """A folder name as people read it: without hyphens, first letter capital. The title of its file gives the capitals when it is the same words."""
    if not _NAMES:
        _NAMES[""] = ""
        for _, folder, _, path in folder_files():
            m = re.match(r"\s*# +(.+)", path.read_text(encoding="utf-8"))
            title = m.group(1).strip() if m else ""
            if title != folder and re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") == folder:
                _NAMES[folder] = title            # same words as the folder, with the person's own capitals
    if slug in _NAMES:
        return _NAMES[slug]
    s = str(slug).replace("-", " ").strip()
    return s[:1].upper() + s[1:]


def nice_where(w):
    return " / ".join(nice(x) for x in str(w).split("/"))


def parse_line(line):
    """Return (task dict, list of problems) or (None, []) when the line is no task."""
    m = LINE.match(line)
    if not m:
        box = ANY_BOX.match(line)
        return (None, [f"unknown status [{box.group(1)}], use [ ], [/] or [x]"] if box else [])
    parts = [p.strip() for p in m.group("body").split(" · ")]
    task = {"text": parts[0], "status": STATUS[m.group("mark")], "prio": "medium", "due": None, "done": None}
    problems = []
    for part in parts[1:]:
        f = FIELD.match(part)
        if not f:
            task["text"] += " · " + part
            continue
        key, value = f.group(1), f.group(2).strip().lower()
        if key == "prio":
            if value in PRIOS:
                task["prio"] = value
            else:
                problems.append(f"prio '{value}' is not high, medium or low")
        else:
            d = date_or_none(value)
            if d:
                task[key] = d.isoformat()
            else:
                problems.append(f"{key} '{value}' is not a date YYYY-MM-DD")
    if not task["text"]:
        problems.append("task has no text")
    return task, problems


def task_id(file, text):
    return hashlib.sha1(f"{file}\n{text}".encode("utf-8")).hexdigest()[:10]


def collect():
    tasks, problems = [], []
    for area, folder, kind, path in folder_files():
        rel = str(path.relative_to(CONTENT))
        current = None
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            task, probs = parse_line(line)
            for p in probs:
                problems.append(f"{rel}:{n}: {p}")
            if task:
                task.update(area=area, folder=folder, kind=kind, file=rel, line=n,
                            id=task_id(rel, task["text"]), description="")
                tasks.append(task)
                current = task
                continue
            d = DESC.match(line)
            if current is not None and d and not ANY_BOX.match(line):
                current["description"] += ("\n" if current["description"] else "") + d.group(1).strip()
            else:
                current = None
    return tasks, problems


def add_task(c, log):
    """Write a task created on the board into its folder's file. Returns False when it cannot."""
    files = {(a if f == a else f"{a}/{f}"): (kind, path) for a, f, kind, path in folder_files()}
    text = " ".join(str(c.get("text", "")).split()).replace(" · ", " - ")
    where = str(c.get("where", ""))
    if not text or where not in files:
        return False
    kind, path = files[where]
    rel = str(path.relative_to(ROOT))
    existing, _ = collect()
    if any(t["file"] == rel and t["text"] == text for t in existing):
        log.append(f"{text}: already there ({rel})")
        return True
    status = c.get("status") if c.get("status") in MARK else "open"
    line = f"- [{MARK[status]}] {text}"
    if date_or_none(str(c.get("due") or "")):
        line += f" · due {c['due']}"
    if c.get("prio") in ("high", "low"):
        line += f" · prio {c['prio']}"
    if status == "done":
        line += f" · done {TODAY.isoformat()}"
    block = [line] + ["  " + " ".join(d.split()) for d in str(c.get("description") or "").split("\n") if d.strip()]
    lines = path.read_text(encoding="utf-8").split("\n")
    heading = "## Open" if kind == "area" else "## State and next steps"
    if heading not in lines and "## Open" in lines:          # a collection keeps its tasks under "Open"
        heading = "## Open"
    if heading in lines:
        end = next((i for i in range(lines.index(heading) + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
        while end > 0 and not lines[end - 1].strip():
            end -= 1
        lines[end:end] = block + ([""] if end < len(lines) and lines[end].strip() else [])
    else:
        lines += [""] + block
    path.write_text("\n".join(lines), encoding="utf-8")
    log.append(f"{text}: added ({rel})")
    return True


def apply_changes(path):
    """Set the status of tasks changed on the board. Returns (applied, missing)."""
    changes = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    tasks, _ = collect()
    by_id = {t["id"]: t for t in tasks}
    applied, missing = [], []
    deletions = []
    for c in changes:
        if c.get("delete"):
            t = by_id.get(c.get("id"))
            if t:
                deletions.append(t)
            else:
                missing.append(c)
            continue
        if c.get("new"):
            if not add_task(c, applied):
                missing.append(c)
            continue
        t, status = by_id.get(c.get("id")), c.get("status")
        if not t or status not in MARK:
            missing.append(c)
            continue
        f = ROOT / t["file"]
        lines = f.read_text(encoding="utf-8").split("\n")
        line = lines[t["line"] - 1]
        line = re.sub(r"^(\s*- \[)[ /xX](\] )", lambda m: m.group(1) + MARK[status] + m.group(2), line, count=1)
        line = re.sub(r" · done \d{4}-\d{2}-\d{2}", "", line)
        if status == "done":
            line += f" · done {TODAY.isoformat()}"
        lines[t["line"] - 1] = line
        f.write_text("\n".join(lines), encoding="utf-8")
        applied.append(f"{t['text']}: {status} ({t['file']}:{t['line']})")
    # Deletions last and from the bottom of each file up, so the line numbers collected above stay true.
    for t in sorted(deletions, key=lambda t: (t["file"], -t["line"])):
        f = ROOT / t["file"]
        lines = f.read_text(encoding="utf-8").split("\n")
        i = t["line"] - 1
        if not (0 <= i < len(lines)) or t["text"] not in lines[i]:
            missing.append({"id": t["id"], "delete": True, "text": t["text"]})
            continue
        indent = len(lines[i]) - len(lines[i].lstrip())
        j = i + 1
        while j < len(lines) and lines[j].strip() and len(lines[j]) - len(lines[j].lstrip()) > indent and not LINE.match(lines[j]):
            j += 1                                        # the task's indented description goes with it
        del lines[i:j]
        f.write_text("\n".join(lines), encoding="utf-8")
        applied.append(f"{t['text']}: deleted ({t['file']})")
    return applied, missing


def bucket(t):
    if t["status"] == "done":
        return "done"
    if t["due"]:
        d = datetime.date.fromisoformat(t["due"])
        if d < TODAY:
            return "overdue"
        if d == TODAY:
            return "today"
        if d <= TODAY + datetime.timedelta(days=7):
            return "this week"
        return "later"
    return "no date"


def label(t):
    where = t["area"] if t["folder"] == t["area"] else f"{t['area']}/{t['folder']}"
    bits = [t["text"]]
    if t["due"]:
        bits.append(f"due {t['due']}")
    if t["prio"] != "medium":
        bits.append(f"prio {t['prio']}")
    if t["status"] == "in progress":
        bits.append("in progress")
    if t["done"]:
        bits.append(f"done {t['done']}")
    return f"- {' · '.join(bits)} ({where}, `{t['file']}`)"


def write_todo(tasks):
    order = ["overdue", "today", "this week", "later", "no date"]
    rank = {p: i for i, p in enumerate(PRIOS)}
    lines = ["# To do", "",
             f"Generated {TODAY.isoformat()} by `_brain/system/tasks.py`. Never edit this file: change the task in the file it names, "
             "or use `/todo`.", ""]
    open_tasks = [t for t in tasks if t["status"] != "done"]
    for b in order:
        group = sorted((t for t in open_tasks if bucket(t) == b), key=lambda t: (rank[t["prio"]], t["due"] or "", t["text"]))
        if group:
            lines += [f"## {b.capitalize()} ({len(group)})", ""] + [label(t) for t in group] + [""]
    if not open_tasks:
        lines += ["Nothing open.", ""]
    done = [t for t in tasks if t["status"] == "done"]
    if done:
        lines += [f"## Done recently ({len(done)})", ""] + [label(t) for t in sorted(done, key=lambda t: t["done"] or "", reverse=True)] + [""]
    (BASE / "TODO.md").write_text("\n".join(lines), encoding="utf-8")


EXAMPLES = [
    # (text, status, prio, due offset in days or None, done offset or None, area, folder, description)
    ("Apply for the tourist visa", "open", "high", 14, None, "travel", "summer-trip",
     "Online on the embassy portal. Needs a passport scan, the hotel booking and three months of bank statements."),
    ("Book the night train", "in progress", "medium", 3, None, "travel", "summer-trip",
     "Sleeper, lower berth. Compare the two operators first."),
    ("Buy travel insurance", "open", "low", None, None, "travel", "summer-trip", ""),
    ("Book the flights", "done", "medium", None, -2, "travel", "summer-trip", "Booked direct with the airline, flexible fare."),
    ("Renew the passport", "open", "high", -1, None, "administration", "administration",
     "Appointment at the citizens' office. Bring the old passport and a biometric photo."),
    ("Sort last year's tax documents", "in progress", "medium", 20, None, "administration", "administration", ""),
    ("Cancel the unused streaming subscription", "open", "low", 0, None, "finances", "finances", ""),
    ("Book the dentist check-up", "open", "medium", 9, None, "health", "health", ""),
    ("Run three times a week", "in progress", "low", None, None, "health", "health", "Monday, Wednesday, Saturday mornings."),
    ("Finish chapter 4 of the Spanish course", "open", "medium", 6, None, "learning", "spanish", ""),
    ("Sign up for the conversation group", "done", "low", None, -5, "learning", "spanish", ""),
    ("Get three quotes for the movers", "open", "high", 4, None, "home", "moving-house",
     "Ask for a fixed price including packing material."),
    ("Measure the new kitchen", "done", "medium", None, -1, "home", "moving-house", ""),
]


def example_tasks():
    out = []
    day = lambda n: (TODAY + datetime.timedelta(days=n)).isoformat() if n is not None else None
    for i, (text, status, prio, due, done, area, folder, desc) in enumerate(EXAMPLES):
        where = area if folder == area else f"{area}/{folder}"
        f = f"{where}/CLAUDE.md"
        out.append({"text": text, "status": status, "prio": prio, "due": day(due), "done": day(done),
                    "area": area, "folder": folder, "kind": "area" if folder == area else "project",
                    "file": f, "line": 20 + i, "id": task_id(f, text), "description": desc})
    return out


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def hue(s):
    h = 0
    for c in s:
        h = (h * 31 + ord(c)) % 360
    return h


def short_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b')}"


ICON_CAL = '<svg viewBox="0 0 16 16" aria-hidden="true"><rect x="2" y="3" width="12" height="11" rx="2"/><path d="M2 6.5h12M5.5 1.5v3M10.5 1.5v3"/></svg>'
ICON_FLAG = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 14.5v-12M3.5 2.5h8l-1.6 3 1.6 3h-8"/></svg>'
ICON_CHECK = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8.5l3 3 7-7"/></svg>'
ICON_TEXT = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 4h10M3 8h10M3 12h6"/></svg>'
STATUSES = [("open", "Open", "[ ]"), ("in progress", "In progress", "[/]"), ("done", "Done", "[x]")]
PRIO_RANK = {p: i for i, p in enumerate(PRIOS)}


def slug(status):
    return status.replace(" ", "-")


def where_of(t):
    return t["area"] if t["folder"] == t["area"] else f"{t['area']}/{t['folder']}"


def flags(t):
    classes = [f"s-{slug(t['status'])}"]
    b = bucket(t)
    if b in ("overdue", "today", "this week"):
        classes.append("is-week")
    if t["status"] == "in progress":
        classes.append("is-progress")
    if t["prio"] == "high":
        classes.append("is-high")
    return classes


def date_html(t):
    if t["status"] == "done" and t["done"]:
        return f'<span class="date done-date">{ICON_CHECK}{short_date(t["done"])}</span>'
    if not t["due"]:
        return ""
    n = (datetime.date.fromisoformat(t["due"]) - TODAY).days
    rel = (f"{-n} day{'s' if n != -1 else ''} late" if n < 0 else "today" if n == 0
           else "tomorrow" if n == 1 else f"in {n} days" if n <= 7 else "")
    cls = "late" if n < 0 else "soon" if n <= 7 else ""
    return f'<span class="date {cls}">{ICON_CAL}{short_date(t["due"])}{" · " + rel if rel else ""}</span>'


def flag_html(t):
    if t["prio"] == "medium":
        return ""
    return f'<span class="flag {t["prio"]}" title="Priority {t["prio"]}">{ICON_FLAG}{t["prio"].capitalize()}</span>'


def tag_html(t):
    return f'<span class="tag" style="--h:{hue(t["area"])}" title="{esc(nice_where(where_of(t)))}">{esc(nice(t["folder"]))}</span>'


def attrs(t, kind):
    srank = [s for s, _, _ in STATUSES].index(t["status"])
    return (f'class="item {kind} {" ".join(flags(t))}" style="--s:{srank};--p:{t.get("rp", 0)};--d:{t.get("rd", 0)}" data-id="{t["id"]}" data-area="{esc(t["area"])}" '
            f'data-where="{esc(where_of(t))}" data-prio="{t["prio"]}" data-status="{t["status"]}" '
            f'data-text="{esc((t["text"] + " " + where_of(t)).lower())}"')


def body_html(t):
    desc = "".join(f"<p>{esc(line)}</p>" for line in t["description"].split("\n") if line) \
        or '<p class="none">No description. Add one as indented lines under the task.</p>'
    return f'<div class="body">{desc}<div class="src">{esc(t["file"])}, line {t["line"]}</div></div>'


def status_select(t):
    opts = "".join(f'<option value="{s}"{" selected" if s == t["status"] else ""}>{title}</option>' for s, title, _ in STATUSES)
    return f'<span class="stw" title="Status"><span class="sdot" aria-hidden="true"></span><select class="st" aria-label="Status" hidden>{opts}</select></span>'


def card_html(t):
    note = f'<span class="has-desc" title="Has a description">{ICON_TEXT}</span>' if t["description"] else ""
    return (f'<details {attrs(t, "card")}><summary><div class="head">{status_select(t)}<div class="title">{esc(t["text"])}</div></div>'
            f'<div class="meta">{tag_html(t)}{date_html(t)}{flag_html(t)}{note}</div></summary>'
            f'{body_html(t)}</details>')


def row_html(t):
    return (f'<details {attrs(t, "row")}><summary>'
            f'{status_select(t)}<span class="title">{esc(t["text"])}</span>'
            f'<span class="c-st"><span class="badge" title="Status"></span></span>'
            f'<span class="c-where">{tag_html(t)}</span><span class="c-date">{date_html(t)}</span>'
            f'<span class="c-prio">{flag_html(t)}</span></summary>'
            f'{body_html(t)}</details>')


def sort_tasks(items, status):
    if status == "done":
        return sorted(items, key=lambda t: t["done"] or "", reverse=True)
    return sorted(items, key=lambda t: (PRIO_RANK[t["prio"]], t["due"] or "9999", t["text"]))


ICON_CHEV = '<svg class="chev" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg>'
_tog = [0]


def tog(name):
    """A hidden checkbox that collapses the section it sits in; returns (input html, id)."""
    _tog[0] += 1
    tid = f"t{_tog[0]}"
    return f'<input class="sr tog" type="checkbox" id="{tid}" aria-label="Collapse {esc(name)}">', tid


def column_html(items, status, title, mark):
    cards = "".join(card_html(t) for t in sort_tasks(items, status))
    box, tid = tog(title)
    return (f'<section class="column c-{slug(status)}" data-status="{status}" aria-label="{title}">{box}'
            f'<label class="colhead" for="{tid}">{ICON_CHEV}<span class="sdot"></span><h2>{title}</h2><code>{esc(mark)}</code></label>'
            f'<div class="cards">{cards}<div class="empty">No tasks</div></div><span class="count" aria-hidden="true"></span></section>')


def write_board(tasks, demo=False):
    example = False
    if not tasks and use_examples(force=demo):      # before setup, and for a preview, the board shows the example brain
        tasks, example = collect()[0], True
    template = (BASE / "templates" / "task-management-board.html").read_text(encoding="utf-8")

    # Sort ranks, used by the board's Sort menu through CSS order. Done tasks always go newest first.
    active = [t for t in tasks if t["status"] != "done"]
    finished = sorted((t for t in tasks if t["status"] == "done"), key=lambda t: t["done"] or "", reverse=True)
    for i, t in enumerate(sorted(active, key=lambda t: (PRIO_RANK[t["prio"]], t["due"] or "9999", t["text"]))):
        t["rp"] = i
    for i, t in enumerate(sorted(active, key=lambda t: (t["due"] or "9999", PRIO_RANK[t["prio"]], t["text"]))):
        t["rd"] = i
    for i, t in enumerate(finished):
        t["rp"] = t["rd"] = i

    # Area and project menu: one radio per place, CSS does the filtering
    places = {}
    for t in tasks:
        places.setdefault(t["area"], set()).add(where_of(t))
    radios, items, css = [], [], []
    for i, area in enumerate(sorted(places)):
        subs = [area] + sorted(w for w in places[area] if w != area)
        for j, w in enumerate(subs):
            rid = f"w{i}-{j}"
            radios.append(f'<input class="sr" type="radio" name="where" id="{rid}">')
            label = nice(area if w == area else w.split("/", 1)[1])
            cls = "opt" if w == area else "opt sub"
            dot = f'<i style="--h:{hue(area)}"></i>' if w == area else ""
            items.append(f'<label for="{rid}" class="{cls}">{dot}{esc(label)}</label>')
            attr = f'data-area="{area}"' if w == area else f'data-where="{w}"'
            css.append(f'#{rid}:checked ~ * .item:not([{attr}]),#{rid}:checked ~ * .lane:not([{attr}]),#{rid}:checked ~ * .pgroup:not([{attr}]){{display:none}}')
            css.append(f'#{rid}:checked ~ * .alane:not([data-area="{area}"]),#{rid}:checked ~ * .agroup:not([data-area="{area}"]){{display:none}}')
            if w != area:
                css.append(f'#{rid}:checked ~ * .sub:not([data-where="{w}"]){{display:none}}')
            css.append(f'#{rid}:checked ~ .toolbar label[for="{rid}"]{{background:var(--col);font-weight:600}}')
            css.append(f'#{rid}:checked ~ .toolbar .cur::after{{content:"{esc(nice_where(w))}"}}')

    open_tasks = [t for t in tasks if t["status"] != "done"]
    stats = {
        "open": sum(t["status"] == "open" for t in tasks),
        "progress": sum(t["status"] == "in progress" for t in tasks),
        "done": sum(t["status"] == "done" for t in tasks),
    }

    board = "".join(column_html([t for t in tasks if t["status"] == s], s, title, mark) for s, title, mark in STATUSES)

    groups = []
    for s, title, mark in STATUSES:
        rows = "".join(row_html(t) for t in sort_tasks([t for t in tasks if t["status"] == s], s))
        box, tid = tog(title)
        groups.append(f'<section class="group g-{slug(s)} column" data-status="{s}">{box}<label class="grouphead" for="{tid}">{ICON_CHEV}'
                      f'<h2 class="badge b-{slug(s)}">{title}</h2></label><div class="rows cards">{rows}'
                      f'<div class="empty">No tasks</div></div><span class="count" aria-hidden="true"></span></section>')

    lanes, pgroups = [], []
    for area, folder in sorted({(t["area"], t["folder"]) for t in tasks}):
        items_ = [t for t in tasks if t["area"] == area and t["folder"] == folder]
        done = sum(t["status"] == "done" for t in items_)
        pct = round(100 * done / len(items_)) if items_ else 0
        w = area if folder == area else f"{area}/{folder}"
        attr = f'data-area="{esc(area)}"' + (f' data-where="{esc(w)}"' if folder != area else "")
        cols = "".join(column_html([t for t in items_ if t["status"] == s], s, title, mark) for s, title, mark in STATUSES)
        lanes.append(f'<section class="lane" {attr}><header class="lanehead">'
                     f'<span class="tag" style="--h:{hue(area)}">{esc("area" if folder == area else nice(area))}</span>'
                     f'<h3>{esc(nice(folder))}</h3><span class="progress" title="{done} of {len(items_)} done">'
                     f'<span style="width:{pct}%"></span></span><span class="ratio">{done}/{len(items_)} done</span>'
                     f'</header><div class="lanecols">{cols}</div></section>')
        rows = "".join(row_html(t) for s, _, _ in STATUSES for t in sort_tasks([x for x in items_ if x["status"] == s], s))
        box, tid = tog(nice(folder))
        pgroups.append(f'<section class="group pgroup" {attr}>{box}<label class="grouphead" for="{tid}">{ICON_CHEV}'
                       f'<span class="tag" style="--h:{hue(area)}">{esc("area" if folder == area else nice(area))}</span>'
                       f'<h2>{esc(nice(folder))}</h2><span class="ratio">{done}/{len(items_)} done</span></label>'
                       f'<div class="rows cards">{rows}<div class="empty">No tasks</div></div>'
                       f'<span class="count" aria-hidden="true"></span></section>')

    alanes, agroups = [], []
    for area in sorted(places):
        a_items = [t for t in tasks if t["area"] == area]
        done = sum(t["status"] == "done" for t in a_items)
        pct = round(100 * done / len(a_items)) if a_items else 0
        head = (f'<span class="tag" style="--h:{hue(area)}">area</span>')
        cols = "".join(column_html([t for t in a_items if t["status"] == s], s, title, mark) for s, title, mark in STATUSES)
        alanes.append(f'<section class="alane" data-area="{esc(area)}"><header class="lanehead">{head}<h3>{esc(nice(area))}</h3>'
                      f'<span class="progress" title="{done} of {len(a_items)} done"><span style="width:{pct}%"></span></span>'
                      f'<span class="ratio">{done}/{len(a_items)} done</span></header><div class="lanecols">{cols}</div></section>')
        subs = []
        for w in [area] + sorted(x for x in places[area] if x != area):
            s_items = [t for t in a_items if where_of(t) == w]
            if not s_items:
                continue
            rows = "".join(row_html(t) for s, _, _ in STATUSES for t in sort_tasks([x for x in s_items if x["status"] == s], s))
            name = "No project" if w == area else nice(w.split("/", 1)[1])
            sbox, sid = tog(name)
            subhead = (f'{sbox}<label class="subhead" for="{sid}">{ICON_CHEV}'
                       f'<span class="tag" style="--h:{hue(area)}">{esc(name)}</span></label>')
            if all(where_of(t) == area for t in a_items):
                subhead = ""          # an area without projects shows its tasks directly
            subs.append(f'<div class="sub" data-where="{esc(w)}">{subhead}'
                        f'<div class="rows cards">{rows}<div class="empty">No tasks</div></div></div>')
        box, tid = tog(area)
        agroups.append(f'<section class="group agroup" data-area="{esc(area)}">{box}<label class="grouphead" for="{tid}">{ICON_CHEV}{head}'
                       f'<h2>{esc(nice(area))}</h2><span class="ratio">{done}/{len(a_items)} done</span></label>'
                       f'<div class="subs">{"".join(subs)}</div><span class="count" aria-hidden="true"></span></section>')

    banner = ('<div class="banner"><strong>These are example tasks.</strong> Setup replaces them with your own.</div>') if example else (
              '<div class="banner"><strong>No tasks yet.</strong> Say "todo: book the flight by Friday" in a chat on your second brain, '
              'and it shows up here.</div>' if not tasks else "")
    folders = sorted({where_of(t) for t in tasks} | ({a if f == a else f"{a}/{f}" for a, f, _, _ in folder_files()} if not example else set()))
    data = json.dumps({"generated": TODAY.isoformat(), "example": example, "demo": demo, "folders": folders, "repo": "" if example else repo_slug(), "brain": brain_id(), "names": {x: nice(x) for w in folders for x in w.split("/")}, "tasks": tasks},
                      ensure_ascii=False).replace("<", "\\u003c")
    html = (template.replace("<!--BANNER-->", banner)
            .replace("<!--WHERE-RADIOS-->", "".join(radios)).replace("<!--WHERE-ITEMS-->", "".join(items))
            .replace("/*WHERE-CSS*/", "\n".join(css)).replace("<!--BOARD-->", board)
            .replace("<!--LIST-->", "".join(groups)).replace("<!--LANES-->", "".join(lanes)).replace("<!--PLIST-->", "".join(pgroups))
            .replace("<!--ALANES-->", "".join(alanes)).replace("<!--ALIST-->", "".join(agroups))
            .replace("/*TASKS*/null", data))
    for k, v in stats.items():
        html = html.replace(f"<!--N-{k.upper()}-->", str(v))
    (BASE / "task-management-board.html").write_text(html, encoding="utf-8")


def due_summary(tasks):
    open_tasks = [t for t in tasks if t["status"] != "done"]
    overdue = [t for t in open_tasks if bucket(t) == "overdue"]
    today = [t for t in open_tasks if bucket(t) == "today"]
    lines = []
    if overdue:
        lines += [f"Overdue ({len(overdue)}):"] + [label(t) for t in overdue]
    if today:
        lines += [f"Due today ({len(today)}):"] + [label(t) for t in today]
    return "\n".join(lines) or "Nothing due today, nothing overdue."


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    tasks, problems = collect()
    if cmd == "check":
        for p in problems:
            print(p)
        return 1 if problems else 0
    if cmd == "apply":
        if len(sys.argv) < 3:
            print("Usage: tasks.py apply <changes.json>")
            return 2
        applied, missing = apply_changes(sys.argv[2])
        for a in applied:
            print("applied  " + a)
        for m in missing:
            print("missing  " + json.dumps(m, ensure_ascii=False))
        tasks, _ = collect()
        write_todo(tasks)
        write_board(tasks)
        return 1 if missing else 0
    if cmd == "due":
        print(due_summary(tasks))
        return 0
    if cmd in ("all", "todo"):
        write_todo(tasks)
    if cmd in ("all", "board"):
        write_board(tasks, demo="--demo" in sys.argv)
    if cmd not in ("all", "todo", "board"):
        print(__doc__)
        return 2
    print(f"{len(tasks)} tasks, {sum(t['status'] != 'done' for t in tasks)} not done."
          + (f" {len(problems)} malformed lines: run 'tasks.py check'." if problems else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
