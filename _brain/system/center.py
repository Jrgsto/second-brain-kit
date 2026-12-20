#!/usr/bin/env python3
"""
The Second Brain Center: one page that shows what this brain holds and whether it is healthy.

    python3 _brain/system/center.py           write second-brain-center.html in the brain's root
    python3 _brain/system/center.py files     list the local pages the Center opens, to publish with it
    python3 _brain/system/center.py status    print each agent's status, one per line

It reads the areas and projects, the tasks, the agents with their run log, and the skills.
agent_status() is also what check.py and the session-start hook use, so all three agree.
"""

import datetime
import html as html_lib
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent          # _brain/system/
BASE = HERE.parent                                      # _brain/
ROOT = BASE.parent
sys.path.insert(0, str(HERE))
import tasks as T                                        # noqa: E402
import reader as RD

TODAY = T.TODAY

NOW = datetime.datetime.now(datetime.timezone.utc)
RUN_LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}T\d{2}:\d{2})Z? · ([\w-]+) · (started|ok|stopped)(?:: *([^·]*))?(?: · (.*))?$")
DIED_AFTER_HOURS = 6      # a run that started and never closed within this time did not finish


def read(p):
    try:
        return p.read_text(encoding="utf-8")
    except OSError:
        return ""


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def header(text, key):
    m = re.search(rf"^{key}: *(.+)$", text, re.M)
    return m.group(1).strip() if m else ""


def runs_by_agent():
    out = {}
    for line in read(BASE / "agents" / "runs.md").splitlines():
        m = RUN_LINE.match(line.strip())
        if m:
            when = datetime.datetime.fromisoformat(m.group(1)).replace(tzinfo=datetime.timezone.utc)
            out.setdefault(m.group(2), []).append({"when": when, "state": m.group(3), "why": (m.group(4) or "").strip(),
                                                   "counts": (m.group(5) or "").strip()})
    return out


def agent_status():
    """One dict per agent: name, title, runs, area, last, state (ok|running|never|stopped|died|quiet), note, bad."""
    runs = runs_by_agent()
    out = []
    for f in sorted(p for p in (BASE / "agents").glob("*.md") if p.name != "runs.md"):
        text = read(f)
        title = (re.search(r"^# (.+)$", text, re.M) or [None, f.stem])[1]
        sched = header(text, "Runs")
        scheduled = sched.lower().startswith("scheduled")
        gap = re.search(r"(\d+)", header(text, "Max gap"))
        mine = runs.get(f.stem, [])
        last = mine[-1] if mine else None
        a = {"name": f.stem, "title": title, "runs": sched or "on demand", "area": header(text, "Area") or "all",
             "last": last["when"] if last else None, "state": "ok", "note": last["counts"] if last else "", "bad": False, "fails": 0}
        if not last:
            a.update(state="never", note="No run recorded yet.")
        else:
            age = NOW - last["when"]
            closed = [r for r in mine if r["state"] != "started"]
            fails = 0
            for r in reversed(closed):
                if r["state"] == "stopped":
                    fails += 1
                else:
                    break
            a["fails"] = fails
            if last["state"] == "started":
                if age > datetime.timedelta(hours=DIED_AFTER_HOURS):
                    a.update(state="died", bad=True, note="Started and never finished. Its next run redoes the work.")
                else:
                    a.update(state="running", note="Started, not finished yet.")
            elif last["state"] == "stopped":
                a.update(state="stopped", bad=True,
                         note=(last["why"].rstrip(".") or "No reason given") + "." + (f" Stopped {fails} times in a row." if fails > 1 else ""))
            elif scheduled and gap and age.days > int(gap.group(1)):
                a.update(state="quiet", bad=True, note=f"No run for {age.days} days, {gap.group(1)} allowed. Check its routine.")
        out.append(a)
    return out


def ago(when):
    if not when:
        return "never"
    d = NOW - when
    if d.days >= 2:
        return f"{d.days} days ago"
    if d.days == 1:
        return "yesterday"
    h = d.seconds // 3600
    return f"{h} hours ago" if h >= 2 else "in the last hour" if h < 1 else "1 hour ago"


def skills():
    rows = []
    block = read(BASE / "TOOLS.md").split("## Skills", 1)[-1].split("\n## ", 1)[0]
    for line in block.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and cells[0] and not set(cells[0]) <= set("-: ") and cells[0] != "Command":
            rows.append((cells[0].strip("`"), re.sub(r"`", "", cells[1])))
    return rows


DAYS = 30


def activity(folders, all_tasks):
    """Per folder ('area' or 'area/project'), per day: decisions written, tasks finished, chats that worked on it."""
    act = {}
    def add(where, day):
        try:
            d = datetime.date.fromisoformat(day)
        except ValueError:
            return
        act.setdefault(where, {})
        act[where][d] = act[where].get(d, 0) + 1
    known = {(a if f == a else f"{a}/{f}") for a, f, _, _ in folders}
    for a, f, _, path in folders:
        where = a if f == a else f"{a}/{f}"
        for day in re.findall(r"^- \*\*(\d{4}-\d{2}-\d{2})\*\*", read(path), re.M):
            add(where, day)
    for t in all_tasks:
        if t["status"] == "done" and t["done"]:
            add(T.where_of(t), t["done"])
    inbox = T.CONTENT / "_brain" / "inbox"
    for note in list(inbox.glob("*.md")) + list((inbox / "done").glob("*.md")):
        m = re.match(r"(\d{4}-\d{2}-\d{2})", note.name)
        named = re.search(r"^Folder: *(.+)$", read(note), re.M)
        if m and named:
            for w in (x.strip().strip("`").rstrip("/") for x in named.group(1).split(",")):
                if w in known:
                    add(w, m.group(1))
    for rec in (T.CONTENT / "meetings").glob("2*.md"):
        named = re.search(r"^Folder: *(.+)$", read(rec), re.M)
        for w in (x.strip().strip("`").rstrip("/") for x in (named.group(1).split(",") if named else [])):
            if w in known:
                add(w, rec.name[:10])
    return act


def heat_rows(rows, today):
    """rows: (name, sub, hue, {date: n}, open count). Busiest first; shade is relative to the busiest day shown."""
    days = [today - datetime.timedelta(days=i) for i in range(DAYS - 1, -1, -1)]
    peak = max([n for r in rows for d, n in r[3].items() if d in days] or [1])
    def level(n):
        return 0 if not n else 1 if n <= peak * 0.25 or n == 1 else 2 if n <= peak * 0.5 else 3 if n <= peak * 0.75 else 4
    out = []
    for name, sub, h, per, n_open, pid in sorted(rows, key=lambda r: (-sum(n for d, n in r[3].items() if d in days), r[0])):
        cells = "".join(f'<i class="l{level(per.get(d, 0))}{" now" if d == today else ""}" title="{d.strftime("%a %d %b")}: {per.get(d, 0)}"></i>' for d in days)
        quiet = "" if any(per.get(d) for d in days) else " quiet"
        # the name opens that folder on the Projects page: the label switches the page, the script picks the folder
        out.append(f'<div class="hrow{quiet}" style="--h:{h}"><label class="hname hlink" for="n-projects" data-pf="{pid}" title="Open {esc(T.nice(name))}">'
                   f'<b>{esc(T.nice(name))}</b><span>{esc(T.nice(sub))}</span></label>'
                   f'<div class="cells">{cells}</div><div class="hopen">{n_open} open</div></div>')
    weeks = "".join(f'<span style="grid-column:{i + 1} / span 7">{d.strftime("%b %d")}</span>' for i, d in enumerate(days) if d.weekday() == 0 and i <= DAYS - 4)
    head = f'<div class="hrow hhead"><div class="hname"></div><div class="cells weeks">{weeks}</div><div class="hopen"></div></div>'
    return head + "".join(out)


ART_URL = re.compile(r"https://claude\.ai/(?:code/)?artifact/[\w-]+")
ART_LINE = re.compile(r"^- \[(.+?)\]\((https?://[^\s)]+)\)(.*)$")
STATUSES_ART = ("live", "draft", "archived")
STATUS_WORDS = STATUSES_ART + ("retired", "delete")          # "retired" is the old word for archived


def artifacts(folders):
    """Every artifact: the entries of _brain/artifacts.md, plus artifact links found in folder files and not listed."""
    known = {(a if f == a else f"{a}/{f}") for a, f, _, _ in folders}
    out, seen = [], set()
    lines = read(T.CONTENT / "_brain" / "artifacts.md").split("## Entries", 1)[-1].splitlines()
    for i, line in enumerate(lines):
        m = ART_LINE.match(line)
        if not m:
            continue
        e = {"title": m.group(1), "url": m.group(2), "where": "", "status": "live", "date": "", "tags": [], "pinned": False,
             "summary": "", "listed": True, "missing": False}
        for field in (x.strip() for x in m.group(3).split(" · ") if x.strip()):
            if field in known:
                e["where"] = field
            elif field in STATUS_WORDS:
                e["status"] = "archived" if field == "retired" else field
            elif field == "pinned":
                e["pinned"] = True
            elif field == "missing":
                e["missing"] = True
            elif re.fullmatch(r"\d{4}-\d{2}-\d{2}", field):
                e["date"] = field
            else:
                e["tags"] += [t.strip() for t in field.split(",") if t.strip()]
        if i + 1 < len(lines) and re.match(r"^\s{2,}\S", lines[i + 1]):
            e["summary"] = lines[i + 1].strip()
        seen.add(e["url"].split("?")[0])
        out.append(e)
    for a, f, _, path in folders:
        text = read(path)
        for url in dict.fromkeys(ART_URL.findall(text)):
            if url in seen:
                continue
            seen.add(url)
            named = re.search(r"\[([^\]]+)\]\(" + re.escape(url), text)
            out.append({"title": named.group(1) if named else "Untitled artifact", "url": url, "where": a if f == a else f"{a}/{f}",
                        "status": "live", "date": "", "tags": [], "pinned": False, "listed": False, "missing": False,
                        "summary": "Found as a link in this folder's file. Not in the artifact list yet."})
    return out


# A folder that holds an application says so with one line in its CLAUDE.md:
#   App: http://127.0.0.1:8765 · page app.html · start start.command
# The Center lists it on its Applications page and opens it at that address. "page" names the file that is the app, so it is not listed a second time as a page;
# "start" names the file that starts it, and "icon" picks the symbol on its card (APP_ICONS). All three are optional.
APP_LINE = re.compile(r"^App:[ \t]*(https?://\S+)((?:[ \t]*·[^\n]*)?)$", re.M)


def app_of(path, where):
    """The application a folder declares in its CLAUDE.md, for the Applications page, with the page file that is the app, or (None, None)."""
    text = read(path)
    m = APP_LINE.search(text)
    if not m:
        return None, None
    parts = dict(x.strip().split(None, 1) for x in m.group(2).split("·") if len(x.split()) >= 2)
    h1 = re.search(r"^# (.+)$", text, re.M)
    dig = re.search(r"^## Digest\s*\n+([^\n]+)", text, re.M)
    first = re.split(r"(?<=[.!?])\s", dig.group(1).strip(), 1)[0] if dig else ""
    start = f' If it does not open, start it first: {parts["start"]} in {where}/.' if parts.get("start") else ""
    page = path.parent / parts["page"] if parts.get("page") else None
    stamp = (page if page and page.exists() else path).stat().st_mtime
    return ({"title": h1.group(1).strip() if h1 else T.nice(path.parent.name), "url": m.group(1), "where": where, "status": "local",
             "date": datetime.date.fromtimestamp(stamp).isoformat(), "tags": [], "pinned": False,
             "summary": (first + start).strip(), "listed": True, "missing": False, "kind": "app",
             "icon": parts.get("icon", "grid").strip().lower()}, page)


# The symbols an application can carry on its card, chosen with "icon <name>" in its App line. Without one it gets "grid".
APP_ICONS = {
    "grid": '<rect x="3.5" y="3.5" width="7" height="7" rx="2"/><rect x="13.5" y="3.5" width="7" height="7" rx="2"/><rect x="3.5" y="13.5" width="7" height="7" rx="2"/><rect x="13.5" y="13.5" width="7" height="7" rx="2"/>',
    "chat": '<path d="M4 5h16a1.5 1.5 0 011.5 1.5V15a1.5 1.5 0 01-1.5 1.5h-8L7.5 20v-3.5H4A1.5 1.5 0 012.5 15V6.5A1.5 1.5 0 014 5z"/><path d="M7.5 9.5h9M7.5 12.5h5.5"/>',
    "book": '<path d="M4 5.5c2.5-1 5.5-1 8 .5 2.5-1.5 5.5-1.5 8-.5v13c-2.5-1-5.5-1-8 .5-2.5-1.5-5.5-1.5-8-.5zM12 6v13"/>',
    "chart": '<path d="M4 4v16h16M8 16v-4M12 16V8M16 16v-6"/>',
    "timer": '<circle cx="12" cy="13.5" r="7"/><path d="M12 9.5v4l2.5 2M9.5 3h5"/>',
    "heart": '<path d="M12 20s-7.5-4.6-7.5-10.2A4.3 4.3 0 0112 7.3a4.3 4.3 0 017.5 2.5C19.5 15.4 12 20 12 20z"/>',
    "map": '<path d="M9 4.5l-5.5 2v13l5.5-2 6 2 5.5-2v-13l-5.5 2zM9 4.5v13M15 6.5v13"/>',
    "pen": '<path d="M4 20l1-4.5L16.5 4a2.1 2.1 0 013 3L8 18.5zM14.5 6l3.5 3.5"/>',
}


NAV_APPS = ('<label class="nav" for="n-apps"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="3.5" width="7" height="7" rx="2"/><rect x="13.5" y="3.5" width="7" height="7" rx="2"/><rect x="3.5" y="13.5" width="7" height="7" rx="2"/><rect x="13.5" y="13.5" width="7" height="7" rx="2"/></svg><span class="t">Applications</span><span class="cnt">{n}</span></label>')


def apps(folders):
    """Every application the folders declare with an App line, by area and name."""
    if T.EXAMPLE:
        return []
    found = [app_of(path, a if f == a else f"{a}/{f}")[0] for a, f, _, path in folders]
    return sorted((e for e in found if e), key=lambda e: (e["where"], e["title"].lower()))


def apps_view(entries):
    """The Applications page: one card per application, opening at its address in a tab of its own."""
    lead = ('<p class="lead">What I built to use, not to read. Each one lives in its project folder with its notes and tasks; '
            'this is where it opens from. One that runs on this Mac has to be started first.</p>')
    if not entries:
        return lead + ('<p class="empty">No applications yet. A project becomes one with a line in its CLAUDE.md: '
                       '<code>App: address · page file · start file</code>.</p>')
    cards = ""
    for e in entries:
        area = e["where"].split("/")[0]
        icon = APP_ICONS.get(e.get("icon"), APP_ICONS["grid"])
        cards += (f'<article class="appcard" style="--h:{T.hue(area)}"><span class="appicon"><svg viewBox="0 0 24 24" aria-hidden="true">{icon}</svg></span>'
                  f'<div class="apphead"><h2>{esc(e["title"])}</h2>'
                  f'<span class="chip" style="--h:{T.hue(area)}">{esc(T.nice(area))}</span></div>'
                  + (f'<p>{esc(e["summary"])}</p>' if e["summary"] else "")
                  + f'<div class="appfoot"><a class="btn" href="{esc(e["url"])}" target="_blank" rel="noopener">Open</a>'
                  f'<span class="appat">{esc(e["url"].split("://")[-1])}</span></div></article>')
    return lead + f'<div class="appgrid">{cards}</div>'


STAR = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1.8l1.9 3.9 4.3.6-3.1 3 .7 4.3L8 11.6l-3.8 2 .7-4.3-3.1-3 4.3-.6z"/></svg>'
TRASH = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 4.5h10M6.5 4.5V3h3v1.5M4.5 4.5l.6 8.5h5.8l.6-8.5M6.8 7v3.5M9.2 7v3.5"/></svg>'
BOX = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 3h12v3H2zM3 6v7h10V6M6.5 9h3"/></svg>'


def art_card(e, show_where=True, actions=False):
    area = e["where"].split("/")[0] if e["where"] else ""
    where = (f'<span class="chip" style="--h:{T.hue(area)}">{esc(T.nice(e["where"].split("/")[-1]))}</span>' if e["where"] and show_where else "")
    tags = "".join(f'<span class="atag" title="Tag">#{esc(t)}</span>' for t in e["tags"])
    acts = (f'<span class="aacts"><button class="abtn star" type="button" hidden aria-label="Star" title="Star">{STAR}</button>'
            f'<button class="abtn arch" type="button" hidden aria-label="Archive" title="Archive">{BOX}</button>'
            f'<button class="abtn del" type="button" hidden aria-label="Delete" title="Delete">{TRASH}</button></span>' if actions else "")
    cls = "s-archived s-delete" if e["status"] == "delete" else f's-{e["status"]}'
    return (f'<article class="art {cls}{" pinned" if e["pinned"] else ""}{"" if e["listed"] else " unlisted"}" data-url="{esc(e["url"])}" '
            f'data-status="{e["status"]}" data-pinned="{int(e["pinned"])}" data-where="{esc(e["where"])}" data-title="{esc(e["title"])}" '
            f'data-text="{esc((e["title"] + " " + e["summary"] + " " + " ".join(e["tags"]) + " " + e["where"]).lower())}">'
            f'<div class="arthead"><a href="{esc(e["url"])}" target="_blank" rel="noopener">{esc(e["title"])}</a>{acts}</div>'
            + (f'<p>{esc(e["summary"])}</p>' if e["summary"] else "")
            + f'<div class="artmeta"><span class="pill astat">{"to delete" if e["status"] == "delete" else e["status"]}</span>'
            + ('<span class="pill bad" title="This page no longer exists on claude.ai. Archive it, then delete the entry.">page gone</span>' if e["missing"] else "")
            + f'{where}{tags}'
            + (f'<span class="adate">{esc(e["date"])}</span>' if e["date"] else "") + "</div></article>")


def library_view(entries, actions=True):
    if not entries:
        return ('<p class="empty">No artifacts yet. When a chat on this brain publishes a page, it is listed here with its project, '
                'a one-line summary and its link.</p>')
    views = (("all", "All"), ("star", "Starred"), ("draft", "Drafts"), ("arch", "Archive"))
    radios = "".join(f'<input class="sr" type="radio" name="ls" id="ls-{k}"{" checked" if k == "all" else ""}>' for k, _ in views)
    current = [e for e in entries if e["status"] not in ("archived", "delete")]
    counts = {"all": len(current), "star": sum(e["pinned"] for e in current), "draft": sum(e["status"] == "draft" for e in entries),
              "arch": len(entries) - len(current)}
    chips = "".join(f'<label for="ls-{k}">{name} <span id="lc-{k}">{counts[k]}</span></label>' for k, name in views)
    ordered = sorted(entries, key=lambda e: (e["where"].split("/")[0] or "~", e["date"] and "" or "~", e["title"].lower()))
    groups = {}
    for e in ordered:
        groups.setdefault(e["where"].split("/")[0] if e["where"] else "No project", []).append(e)
    body = "".join(f'<section class="libgroup"><h2>{esc(T.nice(g))}</h2><div class="arts">{"".join(art_card(e, actions=actions) for e in es)}</div></section>'
                   for g, es in sorted(groups.items(), key=lambda kv: (kv[0] == "No project", kv[0])))
    wheres = {}
    for e in entries:
        if e["where"]:
            wheres.setdefault(e["where"].split("/")[0], set()).add(e["where"])
    def opt(value, name, n, hue=None, sub=False):
        dot = f'<i style="--h:{hue}"></i>' if hue is not None else ""
        return (f'<button type="button" class="opt{" sub" if sub else ""}" data-v="{esc(value)}">{dot}<span>{esc(T.nice(name))}</span>'
                f'<em>{n}</em></button>')

    def count(w):
        return sum(e["where"] == w or e["where"].startswith(w + "/") for e in entries)

    opts = opt("", "All projects", len(entries)) + "".join(
        opt(a, a, count(a), T.hue(a))
        + "".join(opt(w, w.split("/")[1], count(w), sub=True) for w in sorted(ws) if "/" in w)
        for a, ws in sorted(wheres.items()))
    if any(not e["where"] for e in entries):
        opts += opt("-", "No project", sum(not e["where"] for e in entries))
    pick = (f'<details class="menu" id="lib-p" hidden><summary><span class="lbl">Project</span><span class="cur">All projects</span>'
            f'<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg></summary><div class="pop">{opts}</div></details>')
    return (f'{radios}<div class="libbar">'
            f'<div class="chipsbar">{chips}</div>{pick}'
            f'<input id="lib-q" type="search" placeholder="Search artifacts" aria-label="Search artifacts" hidden>'
            f'<span class="libsync"><span id="lib-pending" class="pending" hidden></span></span></div>'
            f'<div class="lib">{body}</div><p class="libnone" hidden>Nothing here.</p>')


def apply_library(path):
    """Write stars and archive moves made in the Artifact library into _brain/artifacts.md. Returns (applied, missing)."""
    changes = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    f = BASE / "artifacts.md"
    lines = read(f).split("\n")
    applied, missing = [], []
    for c in changes:
        url, status, pinned = str(c.get("url") or "").split("?")[0], c.get("status"), bool(c.get("pinned"))
        if not re.match(r"https://\S+$", url) or status not in STATUSES_ART + ("delete",):
            missing.append(c)
            continue
        said = ("starred, " if pinned else "") + status
        for i, line in enumerate(lines):
            m = ART_LINE.match(line)
            if not m or m.group(2).split("?")[0] != url:
                continue
            fields = [x.strip() for x in m.group(3).split(" · ") if x.strip() and x.strip() != "pinned"]
            if status == "delete" and "missing" in fields:          # the page is already gone: only the entry is left to remove
                del lines[i:i + (2 if i + 1 < len(lines) and re.match(r"^\s{2,}\S", lines[i + 1]) else 1)]
                applied.append(f"{m.group(1)}: entry removed, its page was already gone")
                break
            if any(x in STATUS_WORDS for x in fields):
                fields = [status if x in STATUS_WORDS else x for x in fields]
            else:
                fields.append(status)
            lines[i] = " · ".join([f"- [{m.group(1)}]({m.group(2)})"] + fields + (["pinned"] if pinned else []))
            applied.append(f"{m.group(1)}: {said}")
            break
        else:
            title = re.sub(r"[\[\]\n]", " ", str(c.get("title") or "Untitled artifact")).strip()
            where = str(c.get("where") or "").strip()
            fields = ([where] if re.fullmatch(r"[a-z0-9-]+(/[a-z0-9-]+)?", where) else []) + [status, TODAY.isoformat()] + (["pinned"] if pinned else [])
            while lines and not lines[-1].strip():
                lines.pop()
            lines += [" · ".join([f"- [{title}]({url})"] + fields), ""]
            applied.append(f"{title}: {said} (added to the list)")
    f.write_text("\n".join(lines), encoding="utf-8")
    return applied, missing


DECISION = re.compile(r"^- \*\*(\d{4}-\d{2}-\d{2})\*\* · (.+?)(?:\s*\[#[\w-]+\])*\s*$", re.M)


def plain(md, limit=None):
    """Markdown to one plain line: no backticks, links or emphasis marks."""
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)
    s = re.sub(r"[`*_]", "", s)
    s = " ".join(s.split())
    if limit and len(s) > limit:
        cut = s[:limit].rsplit(" ", 1)[0]
        s = cut.rstrip(",;:") + " …"
    return s


import itertools

_HIST = itertools.count()
HIST_SHOWN = 5          # history entries shown before "Show all"
ROWS_SHOWN = 12         # rows of a Content list shown before "Show all"
PAGE_SKIP = {"mirror", "rollups", "meetings", "export"}    # shown on pages of their own, or copies made to hand out


def pages_of(base):
    """The built pages a folder holds, its own and those one sub-folder down: every .html but the reader.
    A sub-folder with a CLAUDE.md shows its own. `Reader: off` or `without x` in the folder's CLAUDE.md leaves pages out as it does texts."""
    wanted, without = RD.option(base)
    if not wanted:
        return []
    out = []
    for p in sorted(base.glob("*.html")) + sorted(base.glob("*/*.html")):
        rel = p.relative_to(base)
        if p.name == "reader.html" or any(x.startswith((".", "_")) for x in rel.parts) or RD.is_bare(p):
            continue                                         # a bare HTML file is a text: the reader shows it
        if len(rel.parts) == 2 and (rel.parts[0].lower() in PAGE_SKIP or rel.parts[0].lower() in without or (p.parent / "CLAUDE.md").exists()):
            continue
        out.append(p)
    return out


def is_template(p):
    return p.stem == "template" or p.stem.endswith("-template")


def page_title(p):
    """What a page calls itself in its <title>; a template, or a page without one, goes by its file name."""
    m = None if is_template(p) else re.search(r"<title>\s*(.*?)\s*</title>", read(p)[:6000], re.S)
    return " ".join(html_lib.unescape(m.group(1)).split()) if m and m.group(1).strip() else T.nice(p.stem)


FORMS = {".pdf": "pdf", ".md": "text", ".txt": "text", ".mp3": "audio", ".m4a": "audio", ".wav": "audio", ".mp4": "video", ".mov": "video",
         ".csv": "table", ".xlsx": "table", ".docx": "document", ".pptx": "slides",
         **{x: "image" for x in (".webp", ".png", ".jpg", ".jpeg", ".gif", ".svg")}}


def loads(p):
    """The files beside a page that it loads: its pictures, styles and scripts."""
    out = []
    for ref in re.findall(r"""(?:src|href)=["']([^"'#?]+\.(?:webp|png|jpe?g|gif|svg|css|js|pdf|mp3|mp4))["']""", read(p)):
        q = p.parent / ref
        if not ref.startswith(("http", "//", "data:")) and q.is_file() and ROOT.resolve() in q.resolve().parents:
            out.append(q)
    return out


def center_files():
    """Every local page the Center opens and the files beside it that it loads, for publishing them with the Center at the same paths."""
    out = []
    for a, f, _, path in T.folder_files():
        if not RD.option(path.parent)[0]:
            continue
        for p in pages_of(path.parent):
            out += [p] + loads(p)
        out += [p for p in path.parent.iterdir() if p.is_file() and FORMS.get(p.suffix.lower()) in ("pdf", "image")]
    return sorted({str(p.resolve().relative_to(ROOT.resolve())) for p in out})


def folder_card(area, folder, kind, path, all_tasks):
    text = read(path)
    where = area if folder == area else f"{area}/{folder}"
    mine = [t for t in all_tasks if T.where_of(t) == where]
    open_ = [t for t in mine if t["status"] != "done"]
    digest = section(text, "Digest") or section(text, "Purpose") or section(text, "Context and goal") or section(text, "What goes in")
    first = digest.split("\n\n")[0] if digest else ""
    seen = "\n".join(x for x in (section(text, "Insights"), section(text, "Learnings")) if x)      # an older "Learnings" block counts as insights
    insights = sorted(DECISION.findall(seen), reverse=True) if seen else []
    rest = text
    for part in (section(text, "Insights"), section(text, "Learnings")):
        rest = rest.replace(part, "") if part else rest
    decisions = sorted(DECISION.findall(rest), reverse=True)
    files = sorted((p for p in path.parent.iterdir() if p.name != "CLAUDE.md" and not p.name.startswith(".")
                    and not (p.is_dir() and (p / "CLAUDE.md").exists())), key=lambda p: p.stat().st_mtime, reverse=True)
    nxt = sorted(open_, key=lambda t: (T.PRIO_RANK[t["prio"]], t["due"] or "9999"))[:3]
    why = section(text, "Purpose") or section(text, "Context and goal")
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z\"“])", plain(why.split("\n\n")[0])) if why else []
    desc = " ".join(sentences[:2]) if sentences else ""
    status = re.split(r"(?<=[.!?])\s+(?=[A-Z\"“])", plain(first)) if first else []
    if not desc and status:                      # no purpose written: the first sentence of the digest says what it is
        desc, status = status[0], status[1:]
    links = [(txt, url) for txt, url in dict.fromkeys(re.findall(r"\[([^\]]+)\]\((https?://[^\s)]+)\)", text)) if not ART_URL.match(url)]
    bare = [u.rstrip(".,;") for u in re.findall(r"(?<![(\[])https?://[^\s)>`]+", text)]
    links += [(re.sub(r"^https?://(www\.)?", "", u).split("/")[0], u) for u in dict.fromkeys(bare)
              if not ART_URL.match(u) and u not in {x[1] for x in links}]
    dates = [d for d, _ in decisions + insights] + [t["done"] for t in mine if t["done"]]
    return {"where": where, "name": folder, "kind": kind, "summary": plain(desc or first, 200), "digest": plain(first),
            "desc": desc, "status": status, "links": links[:6], "last": max(dates) if dates else "",
            "open": len(open_), "decisions": decisions, "insights": insights, "files": files, "next": nxt}


def folder_ids(folders):
    """The id each folder has on the Projects page, {(area, folder): 'pf-N'}: areas in order, each followed by what is inside it."""
    ids, n = {}, 0
    for a in sorted({a for a, _, _, _ in folders}):
        for f in [a] + sorted(f for aa, f, _, _ in folders if aa == a and f != a):
            ids[(a, f)] = f"pf-{n}"
            n += 1
    return ids


def projects_view(folders, all_tasks, arts):
    """The Projects page: the structure as a map, then every area with its projects, each foldable."""
    if not folders:
        return '<p class="empty">No areas yet. Say "set up my second brain" in a chat to create them.</p>'
    areas = sorted({a for a, _, _, _ in folders})
    cards = {(a, f): folder_card(a, f, k, p, all_tasks) for a, f, k, p in folders}

    def short(day):
        d = datetime.date.fromisoformat(day)
        return f"{d.day} {d.strftime('%b')}"

    def body(c):
        mine = [e for e in arts if e["where"] == c.get("where") and e["status"] not in ("archived", "delete")]
        stats = []
        if c.get("last"):
            stats.append(f'<span class="stat"><b>{short(c["last"])}</b>last activity</span>')
        for n, label in ((c["open"], "open tasks"), (len(c["decisions"]), "decisions"), (len(c.get("insights", [])), "insights"), (len(mine), "artifacts"), (len(c["files"]), "files")):
            if n:
                stats.append(f'<span class="stat"><b>{n}</b>{label}</span>')
        out = []
        if c.get("desc"):
            out.append(f'<p class="lead">{esc(c["desc"])}</p>')
        if stats:
            out.append(f'<div class="stats2">{"".join(stats)}</div>')
        left, right = [], []
        if c.get("status"):
            head, rest = " ".join(c["status"][:2]), " ".join(c["status"][2:])
            more = f'<details class="more"><summary>Show the rest</summary><p>{esc(rest)}</p></details>' if rest else ""
            left.append(f'<div class="pblk"><h4>Where it stands</h4><p>{esc(head)}</p>{more}</div>')
        # one history for the folder: decisions and insights together, newest first, each with its label
        hist = sorted([(d, "decision", txt) for d, txt in c["decisions"]] + [(d, "insight", txt) for d, txt in c.get("insights", [])], reverse=True)
        if hist:
            hid = f"h{next(_HIST)}"
            kinds = [(k, name) for k, name in (("decision", "Decisions"), ("insight", "Insights")) if any(h[1] == k for h in hist)]
            label = {"decision": "Decision", "insight": "Insight"}
            def item(h):
                d, k, txt = h
                return (f'<li class="hk-{k}"><time>{short(d)}</time><span class="hl hl-{k}">{label[k]}</span>'
                        f'<span class="ht">{esc(plain(txt, 2000))}</span></li>')
            radios = f'<input class="sr" type="radio" name="{hid}" id="{hid}-all" checked>' + "".join(
                f'<input class="sr" type="radio" name="{hid}" id="{hid}-{k}">' for k, _ in kinds)
            chips = (f'<label for="{hid}-all">All <span>{len(hist)}</span></label>' + "".join(
                f'<label for="{hid}-{k}">{name} <span>{sum(h[1] == k for h in hist)}</span></label>' for k, name in kinds)) if len(kinds) > 1 else ""
            # a closed <details> hides its entries whatever CSS says, so the "Show all" line stays visible under a filter too
            css = "".join(f'#{hid}-{k}:checked ~ .hist li:not(.hk-{k}){{display:none}}' for k, _ in kinds)
            css += ",".join(f'#{hid}-{k}:checked ~ .hchips label[for="{hid}-{k}"]' for k in ["all"] + [k for k, _ in kinds]) + "{background:var(--surface);color:var(--ink);box-shadow:var(--shadow)}"
            head, rest = hist[:HIST_SHOWN], hist[HIST_SHOWN:]
            more = (f'<details class="hmore"><summary>Show all {len(hist)}</summary>{"".join(item(h) for h in rest)}</details>' if rest else "")
            left.append(f'<div class="pblk"><h4>History <span>{len(hist)} in all</span></h4><style>{css}</style>{radios}'
                        + (f'<div class="chipsbar hchips">{chips}</div>' if chips else "")
                        + f'<ol class="tl hist">{"".join(item(h) for h in head)}{more}</ol></div>')
        if c["next"]:
            right.append('<div class="pblk"><h4>Next</h4><ul class="ptasks">' + "".join(
                f'<li><i class="pd {t["prio"]}"></i><span>{esc(t["text"])}</span>'
                + (f'<em>{short(t["due"])}</em>' if t["due"] else "") + "</li>" for t in c["next"]) + "</ul></div>")
        if c["files"] or mine or c.get("links"):
            # one list for everything a folder holds, each row with its form: a built page opens as the page, text
            # opens in the folder's reader, both in the window over the Center; an artifact and a link open where
            # they live. What is left, a picture, a PDF, a raw folder, is a chip under "Other files": it opens on
            # GitHub when the brain has a repository, else as the file itself
            items = sorted(c["files"], key=lambda p: (not p.is_dir(), p.name.lower()))
            folder = path_of(c)
            base = T.CONTENT / folder
            rp = RD.plan(base) if folder and not T.EXAMPLE and (base / "reader.html").exists() else None
            rd = folder + "/reader.html"
            title = esc(c.get("title") or T.nice(folder.split("/")[-1]))
            pages = pages_of(base) if folder and not T.EXAMPLE else []
            rows, chips = [], []
            loaded = {q for p in pages for q in loads(p)}
            def page_row(p):
                tpl = is_template(p)
                return ((5 if tpl else 0, page_title(p).lower()), f'<a class="rrow rd" href="{esc(str(p.relative_to(T.CONTENT)))}" data-rt="{esc(page_title(p))}" target="_blank" rel="noopener">'
                        f'<span>{esc(page_title(p))}</span><em>{"template" if tpl else "page"}</em></a>')
            # the folder's own pages are rows; the pages of a sub-folder sit inside that sub-folder's row, which unfolds
            rows += [page_row(p) for p in pages if p.parent == base]
            inside = {}
            for p in pages:
                if p.parent != base:
                    inside.setdefault(p.parent, []).append(p)
            for e in mine:
                rows.append(((1, e["title"].lower()), f'<a class="rrow" data-aurl="{esc(e["url"].split("?")[0])}" href="{esc(e["url"])}" target="_blank" rel="noopener">'
                             f'<span>{esc(e["title"])}</span><em>{"artifact" if e["listed"] else "artifact, unlisted"}</em></a>'))
            for p in items:
                if p.name == "reader.html" or p in pages:
                    continue
                name = esc(p.name + ("/" if p.is_dir() else ""))
                if T.EXAMPLE:
                    chips.append(f'<span class="fc">{name}</span>')
                elif p.is_file() and p.name.lower() in {x.lower() for x in RD.SKIP_FILES}:
                    continue                                     # an index or a task list: about the folder, not content of it
                elif p in inside:
                    sub = [r for _, r in sorted(page_row(q) for q in inside[p])]
                    n = rp["groups"].get(p.name, 0) if rp else 0
                    if len(sub) == 1 and not n:                  # a sub-folder that is one page: the row is that page
                        rows.append(page_row(inside[p][0]))
                        continue
                    count = f'{len(sub)} {"page" if len(sub) == 1 else "pages"}' + (f' · {n} {"text" if n == 1 else "texts"}' if n else "")
                    if n:
                        sub.append(f'<a class="rrow rd" href="{esc(rd)}#{RD.gid(p.name)}" data-rt="{title}" target="_blank" rel="noopener"><span>Texts</span><em>{n}</em></a>')
                    rows.append(((2, -len(sub)), f'<details class="rgroup"><summary class="rrow"><span>{esc(T.nice(p.name))}</span><em>{count}</em></summary>{"".join(sub)}</details>'))
                elif rp and p.is_dir() and p.name in rp["groups"]:
                    n = rp["groups"][p.name]
                    rows.append(((2, -n), f'<a class="rrow rd" href="{esc(rd)}#{RD.gid(p.name)}" data-rt="{title}" target="_blank" rel="noopener">'
                                 f'<span>{esc(T.nice(p.name))}</span><em>{n} {"text" if n == 1 else "texts"}</em></a>'))
                elif rp and p.name in rp["pieces"]:
                    rows.append(((3, p.name.lower()), f'<a class="rrow rd" href="{esc(rd)}#{rp["pieces"][p.name]}" data-rt="{title}" target="_blank" rel="noopener">'
                                 f'<span>{esc(T.nice(p.stem))}</span><em>text</em></a>'))
                elif p.is_dir() and not any(q.is_file() and not q.name.startswith(".") for q in p.rglob("*")):
                    # an empty folder is a group waiting for its first piece: shown in the list, not as a raw folder name
                    rows.append(((6, p.name.lower()), f'<span class="rrow none"><span>{esc(T.nice(p.name))}</span><em>empty</em></span>'))
                elif p in loaded:
                    continue                                     # a picture or script one of the pages loads: part of that page
                else:
                    # every other file is a row too, named by its form. A PDF and a picture open in the window, from the folder
                    form = "folder" if p.is_dir() else FORMS.get(p.suffix.lower(), "file")
                    rel = str(p.relative_to(T.CONTENT))
                    here = form in ("pdf", "image")
                    rows.append(((7 if p.is_dir() else 3.5, p.name.lower()), f'<a class="rrow{" rd" if here else ""}" href="{esc(rel if here else file_link(rel, p.is_dir()))}" data-rt="{esc(T.nice(p.stem))}" target="_blank" rel="noopener">'
                                 f'<span>{esc(T.nice(p.stem) if not p.is_dir() else T.nice(p.name))}</span><em>{form}</em></a>'))
            for txt, u in c.get("links", []):
                rows.append(((4, 0), f'<a class="rrow" href="{esc(u)}" target="_blank" rel="noopener"><span>{esc(plain(txt, 60))}</span><em>link</em></a>'))
            rows = [r for _, r in sorted(rows, key=lambda r: r[0])]
            whole = (f'<a class="cfold" href="{esc(file_link(folder, True))}" target="_blank" rel="noopener">Open the folder</a>'
                     if folder and not T.EXAMPLE else "")
            read = (f'<a class="rrow rall rd" href="{esc(rd)}" data-rt="{title}" target="_blank" rel="noopener"><span>Read everything</span><em>{len(rp["pieces"])} {"text" if len(rp["pieces"]) == 1 else "texts"}</em></a>'
                    if rp and len(rp["pieces"]) > 1 else "")
            head, more = rows[:ROWS_SHOWN], rows[ROWS_SHOWN:]
            rest_rows = f'<details class="rmore"><summary class="rrow rall"><span>Show all {len(rows)}</span></summary>{"".join(more)}</details>' if more else ""
            shown = chips[:14]
            rest = (f'<span class="fc more">+{len(chips) - len(shown)} more in the folder</span>' if len(chips) > len(shown) else "")
            right.append(f'<div class="pblk"><h4 class="chead">Content{whole}</h4>'
                         + (f'<div class="rlist">{read}{"".join(head)}{rest_rows}</div>' if rows else "")
                         + (('<p class="cother">Other files</p>' if rows else "") + '<div class="fchips">' + "".join(shown) + rest + "</div>" if shown else "")
                         + "</div>")
        if left and right:
            out.append(f'<div class="pcols"><div class="pcol">{"".join(left)}</div><div class="pcol">{"".join(right)}</div></div>')
        elif left or right:
            out.append(f'<div class="pcol">{"".join(left + right)}</div>')
        return "".join(out) or '<p class="none">Nothing written here yet.</p>'

    def meta(c):
        bits = [f'{c["open"]} open'] if c["open"] else []
        if c["decisions"]:
            bits.append(f'{len(c["decisions"])} decision{"s" if len(c["decisions"]) != 1 else ""}')
        if c["files"]:
            bits.append(f'{len(c["files"])} file{"s" if len(c["files"]) != 1 else ""}')
        return " · ".join(bits) or "empty"

    empty = {"summary": "", "digest": "", "desc": "", "status": [], "open": 0, "decisions": [], "insights": [], "files": [], "next": [], "links": [], "last": ""}
    ids = folder_ids(folders)
    tree, panels, css = [], [], []
    for a in areas:
        ac = cards.get((a, a)) or dict(empty, where=a, name=a, kind="area")
        subs = sorted((c for (aa, f), c in cards.items() if aa == a and f != a), key=lambda c: c["name"])
        total_open = sum(t["area"] == a for t in all_tasks if t["status"] != "done")
        aid = ids[(a, a)]
        first = ' checked' if a == areas[0] else ""
        twist = (f'<input class="sr tgl" type="checkbox" id="tg-{aid}" aria-label="Show what is inside {esc(T.nice(a))}">'
                 f'<label class="twist" for="tg-{aid}" title="Show or hide what is inside">{CHEV}</label>' if subs else '<span class="twist none"></span>')
        tree.append(f'<div class="tgroup"><div class="trow2">{twist}<label class="node area" style="--h:{T.hue(a)}">'
                    f'<input class="sr" type="radio" name="pf" id="{aid}"{first}>'
                    f'{ICON_FOLDER}<span>{esc(T.nice(a))}</span><em>{total_open or ""}</em></label></div><div class="tsubs">')
        grid = "".join(
            f'<label class="fcard" for="{ids[(a, c["name"])]}">{ICON_KIND.get(c["kind"], ICON_FOLDER)}'
            f'<b>{esc(T.nice(c["name"]))}</b><span class="sum">{esc(c["summary"]) or "No summary yet."}</span>'
            f'<span class="pmeta">{esc(c["kind"])} · {meta(c)}</span></label>' for c in subs)
        own = body(ac) if (ac["digest"] or ac["desc"] or ac["next"] or ac["decisions"] or ac.get("insights") or ac["files"]) else ""
        panels.append(
            f'<section class="ppanel" id="pp-{aid}" style="--h:{T.hue(a)}"><header class="phead">{ICON_FOLDER}<div>'
            f'<h2>{esc(T.nice(a))}</h2><span class="pmeta">area · {len(subs)} inside · {total_open} open</span></div></header>'
            + (f'<h4 class="ph">Inside</h4><div class="fgrid">{grid}</div>' if subs else "")
            + (f'<div class="pbody">{own}</div>' if own else ("" if subs else '<p class="none">Nothing written here yet.</p>')) + "</section>")
        for c in subs:
            cid = ids[(a, c["name"])]
            tree.append(f'<label class="node sub" style="--h:{T.hue(a)}"><input class="sr" type="radio" name="pf" id="{cid}">'
                        f'{ICON_KIND.get(c["kind"], ICON_FOLDER)}<span>{esc(T.nice(c["name"]))}</span><em>{c["open"] or ""}</em></label>')
            panels.append(
                f'<section class="ppanel" id="pp-{cid}" style="--h:{T.hue(a)}"><p class="crumb"><label for="{aid}">{esc(T.nice(a))}</label> / '
                f'{esc(T.nice(c["name"]))}</p><header class="phead">{ICON_KIND.get(c["kind"], ICON_FOLDER)}<div>'
                f'<h2>{esc(T.nice(c["name"]))}</h2><span class="pmeta">{esc(c["kind"])} · {meta(c)}</span></div></header>'
                f'<div class="pbody">{body(c)}</div></section>')
        tree.append("</div></div>")
    css = "".join(f'.pview:has(#{i}:checked) #pp-{i}' + ("," if k < len(ids) - 1 else "") for k, i in enumerate(ids.values())) + "{display:block}"
    return (f'<style>{css}</style><div class="pview"><nav class="ptree" aria-label="Areas and projects">{"".join(tree)}</nav>'
            f'<div class="pmain">{"".join(panels)}</div></div>')


ICON_FOLDER = '<svg class="ico" viewBox="0 0 16 16" aria-hidden="true"><path d="M2 4.5a1 1 0 011-1h3l1.5 1.5H13a1 1 0 011 1V12a1 1 0 01-1 1H3a1 1 0 01-1-1z"/></svg>'
ICON_DOC = '<svg class="ico" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2h5l3 3v9H4zM9 2v3h3M6 8.5h4M6 11h4"/></svg>'
ICON_STACK = '<svg class="ico" viewBox="0 0 16 16" aria-hidden="true"><path d="M2 5.5l6-3 6 3-6 3zM2 8.5l6 3 6-3M2 11.5l6 3 6-3"/></svg>'
ICON_KIND = {"project": ICON_DOC, "collection": ICON_STACK}

GITHUB = ('<a class="ghlink" href="https://github.com/{repo}" target="_blank" rel="noopener" title="Open the files on GitHub: {repo}" aria-label="Open the files on GitHub">'
          '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 00-3.160 19.490c.500.090.680-.220.680-.480v-1.700c-2.780.600-3.370-1.340-3.370-1.340-.450-1.160-1.110-1.470-1.110-1.470-.910-.620.070-.610.070-.610 '
          '1 .070 1.530 1.030 1.530 1.030.890 1.530 2.340 1.090 2.910.830.090-.650.350-1.090.630-1.340-2.220-.250-4.550-1.110-4.550-4.940 0-1.090.390-1.980 1.030-2.680-.100-.250-.450-1.270.100-2.650 0 0 .840-.270 2.750 1.020a9.500 9.500 0 015 0c1.910-1.290 '
          '2.750-1.020 2.750-1.020.550 1.380.200 2.400.100 2.650.640.700 1.030 1.590 1.030 2.680 0 3.840-2.340 4.680-4.570 4.930.360.310.680.920.680 1.850v2.740c0 .270.180.580.690.480A10 10 0 0012 2z"/></svg></a>')



def dates_html():
    """The header's "coming up" mark, from relationships/dates.md: `- MM-DD · Name · what it is · what I want to do`,
    with ` · in calendar` at the end once its yearly event exists. The dates travel in the page and a script picks the ones in the next 7 days when the page is opened,
    so the mark is right on the day itself, not only on the day the page was built."""
    path = T.CONTENT / "relationships" / "dates.md"
    if T.EXAMPLE or not path.exists():
        return ""
    rows = []
    for line in read(path).split("\n"):
        m = re.match(r"- (\d\d)-(\d\d) · (.+)$", line.strip())
        if m and 1 <= int(m.group(1)) <= 12 and 1 <= int(m.group(2)) <= 31:
            parts = [x.strip() for x in m.group(3).split(" · ") if x.strip().lower() != "in calendar"]
            rows.append({"m": int(m.group(1)), "d": int(m.group(2)), "n": parts[0], "w": parts[1] if len(parts) > 1 else "",
                         "t": " · ".join(parts[2:])})
    if not rows:
        return ""
    return (f'<details class="bell dates" id="dates" hidden data-d="{esc(json.dumps(rows, ensure_ascii=False))}">'
            '<summary aria-label="Dates coming up" title="Dates coming up"><svg viewBox="0 0 24 24" aria-hidden="true">'
            '<rect x="4" y="5.5" width="16" height="14.5" rx="2.5"/><path d="M4 10h16M8.5 3.5v4M15.5 3.5v4"/></svg>'
            '<span class="badge" id="dates-n" hidden></span><span class="dtext" id="dates-t"></span></summary>'
            '<div class="bellpop"><h3>Coming up</h3><ul id="dates-list"></ul>'
            '<p class="bellbuilt">The next 7 days, from relationships/dates.md</p></div></details>')


def file_link(rel, is_dir=False):
    """Where a file or folder of the brain opens: on GitHub when the brain has a repository, else the file itself."""
    repo = T.repo_slug()
    return f"https://github.com/{repo}/{'tree' if is_dir else 'blob'}/main/{rel}" if repo else rel


def path_of(c):
    """The folder of a card, relative to the brain: 'area' or 'area/project'."""
    return c.get("where", "")


def reviews():
    """The latest reflections and rollups, as (group, [(label, link)]). Names and dates only: their content is never read here."""
    out = []
    R = T.CONTENT          # the brain, or the example brain before setup
    mirrors = sorted(R.glob("*/mirror/2*.md"), reverse=True)[:4]
    inner = sorted(R.glob("*/rollups/2*.md"), reverse=True)[:4]
    months = sorted(set(p.with_suffix("") for p in (R / "rollups").glob("2*.*")), reverse=True)[:4]
    meets = sorted((R / "meetings").glob("2*.md"), reverse=True)[:4]
    if meets:
        rows = []
        for p in meets:
            m = re.match(r"\s*# +(.+)", read(p))
            rows.append((f"{p.name[:10]} · {m.group(1).strip() if m else p.stem[11:]}", file_link(str(p.relative_to(R)))))
        out.append(("Meetings", rows))
    if mirrors:
        out.append(("Mirror", [(period_name(p.stem), file_link(str(p.relative_to(R)))) for p in mirrors]))
    if inner:
        out.append(("Inner path, by month", [(month_name(p.stem), file_link(str(p.relative_to(R)))) for p in inner]))
    if months:
        rows = []
        for p in months:
            html_, md = p.with_suffix(".html"), p.with_suffix(".md")
            rel = str((html_ if html_.exists() else md).relative_to(R))
            # a built page opens as a page from the folder; on GitHub only the text reads well
            rows.append((month_name(p.name), rel if not T.repo_slug() else file_link(str(md.relative_to(R)) if md.exists() else rel)))
        out.append(("Monthly rollup", rows))
    return out


def period_name(stem):
    """'2026-11' -> 'November 2026', '2026-W47' -> '2026, week 47'."""
    return stem.replace("-W", ", week ") if "-W" in stem else month_name(stem)


KINDS = (("monthly", "Monthly rollup", False), ("inner", "Inner path", True), ("mirror", "Mirror", True))


def rollup_records():
    """Every rollup and reflection there is, newest first: (kind, period stem, link). Names and dates only."""
    R, out = T.CONTENT, []
    for p in set(x.with_suffix("") for x in (R / "rollups").glob("2*.*")):
        md, page = p.with_suffix(".md"), p.with_suffix(".html")
        rel = str((md if md.exists() else page).relative_to(R))
        out.append(("monthly", p.name, file_link(rel), read(md), page.exists()))
    out += [("inner", p.stem, file_link(str(p.relative_to(R))), read(p), True) for p in R.glob("*/rollups/2*.md")]
    out += [("mirror", p.stem, file_link(str(p.relative_to(R))), read(p), True) for p in R.glob("*/mirror/2*.md")]
    return sorted(out, key=lambda r: (r[1], r[0]), reverse=True)


def rollups_on():
    return bool(rollup_records()) or any((BASE / "agents" / f"{n}.md").exists() for n in ("mirror", "inner-rollup", "monthly-rollup"))


NAV_ROLLUPS = ('<label class="nav" for="n-rollups"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="2.5"/>'
               '<path d="M3.5 9.5h17M8 3v4M16 3v4M8 13.5h3M8 16.5h6"/></svg><span class="t">Rollups</span><span class="cnt">{n}</span></label>')


def rollups_view(example=False):
    """The history of every rollup and reflection, with a filter by kind."""
    recs = rollup_records()
    if not recs:
        return ('<p class="empty">No rollups yet. The monthly rollup, the Mirror and the inner rollup each write one on the 1st of the month, '
                'once they are switched on. Say "add the monthly rollup" in a chat.</p>')
    names = {k: (label, private) for k, label, private in KINDS}
    counts = {k: sum(r[0] == k for r in recs) for k in names}
    radios = '<input class="sr" type="radio" name="rk" id="rk-all" checked>' + "".join(f'<input class="sr" type="radio" name="rk" id="rk-{k}">' for k in names if counts[k])
    chips = (f'<label for="rk-all">All <span>{len(recs)}</span></label>'
             + "".join(f'<label for="rk-{k}">{names[k][0]} <span>{counts[k]}</span></label>' for k in names if counts[k]))
    on = [k for k in names if counts[k]]
    css = ("".join(f'#rk-{k}:checked ~ .rklist .mt:not(.k-{k}){{display:none}}' for k in on)
           + "".join(f'#rk-{k}:checked ~ .rklist .mtgroup:not(:has(.k-{k})){{display:none}}' for k in on)
           + ",".join(f'#rk-{k}:checked ~ .libbar label[for="rk-{k}"]' for k in ["all"] + on)
           + "{background:var(--surface);color:var(--ink);box-shadow:var(--shadow)}")
    groups = {}
    for r in recs:
        groups.setdefault(r[1][:4], []).append(r)
    body = []
    for year, rows in groups.items():
        items = []
        for kind, stem, link, text, built in rows:
            label, private = names[kind]
            meta = f'<span class="chip rk-{kind}">{esc(label)}</span>'
            items.append(row(f"k-{kind}", stem, f'<b>{esc(period_name(stem) + " · " + label)}</b>', meta, md_body(text, skip=("Sources",)), link, example))
        body.append(f'<section class="mtgroup"><h2>{esc(year)}</h2><div class="mtlist">{"".join(items)}</div></section>')
    return (f'<style>{css}</style>{radios}<div class="libbar"><div class="chipsbar">{chips}</div></div><div class="rklist">{"".join(body)}</div>'
            '<p class="rvnote">Click an entry to read it.</p>')


def month_name(stem):
    try:
        return datetime.date.fromisoformat(stem + "-01").strftime("%B %Y")
    except ValueError:
        return stem


SYNC_ICONS = {
    "ok": '<path d="M4.5 12.5l4.5 4.5L19.5 6.5"/>',
    "wait": '<circle cx="12" cy="12" r="8"/><path d="M12 7.5V12l3 2"/>',
}


def sync_mark(kind, label):
    """A small round mark instead of a word: done, or waiting. The words are in its tooltip and for screen readers."""
    return (f'<span class="smark s-{kind}" role="img" aria-label="{esc(label)}" title="{esc(label)}">'
            f'<svg viewBox="0 0 24 24" aria-hidden="true">{SYNC_ICONS[kind]}</svg></span>')


def short_day(iso):
    try:
        d = datetime.date.fromisoformat(iso)
        return f"{d.day} {d.strftime('%b')}"
    except ValueError:
        return iso


def md_body(text, skip=()):
    """A record's sections as HTML: each '## Heading' with its paragraphs and lists. The title and the header lines are left out."""
    out = []
    for h, b in re.findall(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", text, re.M | re.S):
        if h.strip() in skip or not b.strip():
            continue
        out.append(f"<h4>{esc(h.strip())}</h4>{para_html(b)}")
    return "".join(out) or '<p class="none">Nothing written in it yet.</p>'


def row(cls, when, title, meta, body, link, example):
    """One openable row of the Meeting notes and Rollups pages: a line that unfolds into the record itself."""
    foot = "" if example else f'<p class="mtfile"><a href="{esc(link)}" target="_blank" rel="noopener">Open the file</a></p>'
    return (f'<details class="mt {cls}"><summary><time>{esc(when)}</time><div class="mtt">{title}</div><div class="mtm">{meta}</div>{CHEV}</summary>'
            f'<div class="mtbody">{body}{foot}</div></details>')


def meetings_on(example=False):
    """The Meeting notes page shows when the meetings module is on: its skill is present, or there are records."""
    return (ROOT / ".claude" / "skills" / "meeting" / "SKILL.md").exists() or any((T.CONTENT / "meetings").glob("2*.md"))


NAV_MEETINGS = ('<label class="nav" for="n-meetings"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="9" r="3"/>'
                '<path d="M3.5 19c.6-3 2.8-4.5 5.5-4.5s4.9 1.5 5.5 4.5M16 6.5a3 3 0 010 5.5M17.5 14.8c1.8.6 2.8 2 3.2 4.2"/></svg>'
                '<span class="t">Meeting notes</span><span class="cnt">{n}</span></label>')


def meeting_records():
    out = []
    for p in sorted((T.CONTENT / "meetings").glob("2*.md"), reverse=True):
        text = read(p)
        m = re.match(r"\s*# +(.+)", text)
        out.append({"date": p.name[:10], "title": m.group(1).strip() if m else p.stem[11:].replace("-", " "), "where": header(text, "Folder") or "",
                    "with": header(text, "With") or "", "status": (header(text, "Status") or "").lower(), "filed": (header(text, "Filed") or "").lower(),
                    "rel": str(p.relative_to(T.CONTENT)), "text": text})
    return out


def meetings_view(example=False):
    """Every meeting record, newest first, by month. Title, date, folder and who was there: the record itself opens from its link."""
    recs = meeting_records()
    if not recs:
        return ('<p class="empty">No meeting notes yet. Say /meeting in a chat and paste your notes or a transcript, '
                'or give a link to fetch overnight.</p>')
    known = {(a if f == a else f"{a}/{f}") for a, f, _, _ in T.folder_files()}
    groups = {}
    for r in recs:
        groups.setdefault(r["date"][:7], []).append(r)
    n_wait = sum(1 for r in recs if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["filed"]))
    out = ['<input class="sr" type="radio" name="mf" id="mf-all" checked><input class="sr" type="radio" name="mf" id="mf-wait"><input class="sr" type="radio" name="mf" id="mf-done">'
           f'<div class="libbar"><div class="chipsbar"><label for="mf-all">All <span>{len(recs)}</span></label>'
           f'<label for="mf-wait">Waiting <span>{n_wait}</span></label><label for="mf-done">Filed <span>{len(recs) - n_wait}</span></label></div>'
           '<input class="mtq" id="mt-q" type="search" placeholder="Search meeting notes" aria-label="Search meeting notes" hidden></div><div class="mflist">']
    for month, rows in groups.items():
        items = []
        for r in rows:
            wheres = [w.strip().strip("`").rstrip("/") for w in r["where"].split(",") if w.strip().strip("`").rstrip("/") in known]
            chips = ("".join(f'<span class="chip" style="--h:{T.hue(w.split("/")[0])}" title="Filed under {esc(T.nice_where(w))}">{esc(T.nice(w.split("/")[-1]))}</span>' for w in wheres)
                     or '<span class="chip nochip" title="It names no folder yet. The night proposes one.">No project yet</span>')
            filed = re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["filed"])
            waiting = not filed
            if r["status"].startswith("to fetch"):
                pill = sync_mark("wait", "Waiting: saved as a link, the night fetches and files it")
            elif filed:
                pill = sync_mark("ok", f"Filed {short_day(r['filed'])}: its decisions and your actions are in the project")
            else:
                pill = sync_mark("wait", "Waiting: the night files it on its next run")
            who = f'<span class="mtw">With {esc(r["with"])}</span>' if r["with"] and "<" not in r["with"] else ""
            text = esc((r["title"] + " " + r["with"] + " " + r["where"] + " " + r["date"]).lower())
            items.append(row("w-yes" if waiting else "w-no", r["date"], f'<b>{esc(r["title"])}</b>{who}', chips + pill, md_body(r["text"]), file_link(r["rel"]), example)
                         .replace("<details ", f'<details data-text="{text}" ', 1))
        out.append(f'<section class="mtgroup"><h2>{esc(month_name(month))}</h2><div class="mtlist">{"".join(items)}</div></section>')
    out.append('</div><p class="rvnote legendline">' + sync_mark("ok", "Filed") + ' filed: its decisions are in the project and your actions are tasks'
               + sync_mark("wait", "Waiting") + ' waiting for the next nightly run</p>')
    return "".join(out)


def reviews_html(example=False):
    groups = reviews()
    if not groups:
        return ""
    cols = "".join(f'<div class="rvcol"><h3>{esc(g)}</h3><ul>' + "".join(
        (f'<li>{esc(label)}</li>' if example else f'<li><a href="{esc(link)}" target="_blank" rel="noopener">{esc(label)}</a></li>') for label, link in rows) + "</ul></div>" for g, rows in groups)
    return ('<details class="sec" open><summary>' + CHEV + '<h2>Meetings, reflections and rollups</h2></summary>'
            f'<div class="secbody"><div class="rvgrid">{cols}</div>'
            '<p class="rvnote">' + ('Examples. In your own brain each one is a link that opens the file. ' if example else 'Links open the file. ')
            + 'Read them on the Meeting notes and Rollups pages. The Mirror and the inner path are for you alone.</p></div></details>')


ROLLUP_PAGE = """<meta charset="utf-8">
<title>{title}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>
:root{{--bg:#f6f5f1;--surface:#fff;--ink:#1e1d1a;--muted:#6a665e;--line:#e3ded4;--accent:#4f5bd5;--soft:#eceefe;--h0:#ebe8e1;--h1:#c5d8cf;--h2:#93b8a8;--h3:#5f9684;--h4:#2f6b5a}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#161513;--surface:#201f1c;--ink:#ece8e1;--muted:#a39d93;--line:#34312c;--accent:#9aa3f2;--soft:#262a45;--h0:#2a2824;--h1:#2f4a40;--h2:#3f6b5b;--h3:#5a917d;--h4:#8fcfb0;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#161513;--surface:#201f1c;--ink:#ece8e1;--muted:#a39d93;--line:#34312c;--accent:#9aa3f2;--soft:#262a45;--h0:#2a2824;--h1:#2f4a40;--h2:#3f6b5b;--h3:#5a917d;--h4:#8fcfb0;color-scheme:dark}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,sans-serif}}
main{{max-width:880px;margin:0 auto;padding-block:40px 72px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}}
.eyebrow{{font-size:12.5px;font-weight:700;letter-spacing:.09em;text-transform:uppercase;color:var(--accent)}}
h1{{font-size:clamp(30px,6vw,44px);line-height:1.1;margin:6px 0 22px;letter-spacing:-.02em}}
h2{{font-size:19px;margin:34px 0 10px}}
p{{margin:0 0 10px}} ul{{margin:0;padding-left:20px}} li{{margin-bottom:6px}} code{{font-size:13px}}
.tiles{{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px}}
.tile{{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:14px}}
.tile b{{display:block;font-size:26px;line-height:1.1;font-variant-numeric:tabular-nums}} .tile span{{font-size:12.5px;color:var(--muted)}}
.heat{{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:16px;overflow-x:auto}}
.hrow{{display:grid;grid-template-columns:minmax(110px,170px) minmax(0,1fr) 64px;gap:12px;align-items:center;min-width:520px;padding:4px 0}}
.hrow b{{font-size:14px;font-weight:600}} .hrow em{{font-style:normal;font-size:12.5px;color:var(--muted);text-align:right;white-space:nowrap}}
.cells{{display:grid;grid-template-columns:repeat({ndays},minmax(0,1fr));gap:3px}}
.cells i{{aspect-ratio:1;border-radius:3px;background:var(--h0)}} .cells .l1{{background:var(--h1)}} .cells .l2{{background:var(--h2)}} .cells .l3{{background:var(--h3)}} .cells .l4{{background:var(--h4)}}
.hnote,.foot{{font-size:12.5px;color:var(--muted)}} .hnote{{margin-top:10px}} .foot{{margin-top:44px}}
</style>
<main>
<span class="eyebrow">Monthly rollup</span>
<h1>{title}</h1>
<div class="tiles">{tiles}</div>
<h2>Where the month went</h2>
<div class="heat">{heat}<p class="hnote">One square per day. Darker means more happened: chats on it, decisions written, tasks finished. Days, not hours.</p></div>
{body}
<p class="foot">Built {built} from <code>rollups/{month}.md</code>.</p>
</main>
"""


def build_rollup(month):
    """rollups/YYYY-MM.html: the month's numbers and heat map from the files, and the text the monthly agent wrote."""
    first = datetime.date.fromisoformat(month + "-01")
    nxt = (first.replace(day=28) + datetime.timedelta(days=4)).replace(day=1)
    days = [first + datetime.timedelta(days=i) for i in range((nxt - first).days)]
    folders = T.folder_files()
    all_tasks, _ = T.collect()
    act = activity(folders, all_tasks)
    per_area = {}
    for where, per in act.items():
        a = where.split("/")[0]
        for d, n in per.items():
            if first <= d < nxt:
                per_area.setdefault(a, {})
                per_area[a][d] = per_area[a].get(d, 0) + n
    peak = max([n for per in per_area.values() for n in per.values()] or [1])
    def level(n):
        return 0 if not n else 1 if n <= peak * 0.25 or n == 1 else 2 if n <= peak * 0.5 else 3 if n <= peak * 0.75 else 4
    rows = "".join(
        f'<div class="hrow"><b>{esc(T.nice(a))}</b><div class="cells">' + "".join(f'<i class="l{level(per.get(d, 0))}" title="{d.isoformat()}: {per.get(d, 0)}"></i>' for d in days)
        + f'</div><em>{len(per)} day{"s" if len(per) != 1 else ""}</em></div>'
        for a, per in sorted(per_area.items(), key=lambda kv: -len(kv[1]))) or "<p>Nothing was recorded this month.</p>"
    in_month = lambda iso: bool(iso) and iso.startswith(month)
    decisions = insights = 0
    for _, _, _, path in folders:
        text = read(path)
        seen, found = section(text, "Insights"), section(text, "Learnings")
        n_seen = sum(1 for d, _ in DECISION.findall(seen) if in_month(d)) if seen else 0
        n_found = sum(1 for d, _ in DECISION.findall(found) if in_month(d)) if found else 0
        insights += n_seen + n_found
        decisions += sum(1 for d in re.findall(r"^- \*\*(\d{4}-\d{2}-\d{2})\*\*", text, re.M) if in_month(d)) - n_seen - n_found
    inbox = T.CONTENT / "_brain" / "inbox"
    chats = sum(1 for n in list(inbox.glob("*.md")) + list((inbox / "done").glob("*.md")) if n.name.startswith(month))
    done = sum(1 for t in all_tasks if t["status"] == "done" and in_month(t["done"]))
    pages = sum(1 for e in artifacts(folders) if in_month(e["date"]))
    meetings = sum(1 for m in (T.CONTENT / "meetings").glob(f"{month}-*.md"))
    active = len({d for per in per_area.values() for d in per})
    tiles = "".join(f'<div class="tile"><b>{n}</b><span>{label}</span></div>' for n, label in
                    ((active, "active days"), (chats, "chats"), (meetings, "meetings"), (decisions, "decisions"), (insights, "insights"), (done, "tasks finished"), (pages, "pages published")))
    text = read(ROOT / "rollups" / f"{month}.md")
    body = "".join(f"<h2>{esc(h.strip())}</h2>{para_html(b)}" for h, b in re.findall(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", text, re.M | re.S))
    title = first.strftime("%B %Y")
    (ROOT / "rollups").mkdir(exist_ok=True)
    (ROOT / "rollups" / f"{month}.html").write_text(ROLLUP_PAGE.format(title=title, tiles=tiles, heat=rows, body=body, ndays=len(days),
                                                                         built=NOW.strftime("%Y-%m-%d"), month=month), encoding="utf-8")
    return title, active


CHEV = '<svg class="chev" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg>'

STATE = {"ok": ("OK", "ok"), "running": ("Running", "run"), "never": ("Not run yet", "idle"),
         "stopped": ("Stopped", "bad"), "died": ("Did not finish", "bad"), "quiet": ("Gone quiet", "bad")}


def build():
    template = read(BASE / "templates" / "second-brain-center.html")
    set_up = "Not set up yet" not in read(ROOT / "CLAUDE.md")
    example = T.use_examples()          # before setup the pages show an example brain, never written into the repository
    all_tasks, _ = T.collect()
    open_tasks = [t for t in all_tasks if t["status"] != "done"]
    folders = T.folder_files()
    agents = agent_status()
    bad = [a for a in agents if a["bad"]]
    arts = artifacts(folders)

    # Overview: a heat map of what was worked on, by area and by project
    today = NOW.date()
    act = activity(folders, all_tasks)
    by_area, by_project = [], []
    pids = folder_ids(folders)
    for area in sorted({a for a, _, _, _ in folders}):
        subs = sorted(f for a, f, _, _ in folders if a == area and f != area)
        per = {}
        for where, days_ in act.items():
            if where.split("/")[0] == area:
                for d, n in days_.items():
                    per[d] = per.get(d, 0) + n
        by_area.append((area, ", ".join(T.nice(x) for x in subs) or "no projects yet", T.hue(area), per, sum(t["area"] == area for t in open_tasks), pids[(area, area)]))
        for f in [area] + subs:
            where = area if f == area else f"{area}/{f}"
            if f == area and subs and not act.get(where) and not any(t["area"] == area and t["folder"] == area for t in open_tasks):
                continue
            by_project.append((f, "area" if f == area else area, T.hue(area), act.get(where, {}),
                               sum(T.where_of(t) == where for t in open_tasks), pids[(area, f)]))
    recent = [d for per in act.values() for d, n in per.items() for _ in range(n) if (today - d).days < DAYS and d <= today]
    active = sum(1 for r in by_area if any((today - d).days < DAYS for d in r[3]))
    heat_sub = f"{len(recent)} entries in {DAYS} days, {active} of {len(by_area)} areas" if by_area else ""
    if by_area:
        areas_html = (f'<div class="hview v-area">{heat_rows(by_area, today)}</div><div class="hview v-project">{heat_rows(by_project, today)}</div>')
    else:
        areas_html = '<p class="empty">No areas yet. Say "set up my second brain" in a chat to create them.</p>'

    last_night = read(BASE / ".last-run").strip()
    try:
        night = datetime.datetime.fromisoformat(last_night.replace("Z", "+00:00"))
        night = night if night.tzinfo else night.replace(tzinfo=datetime.timezone.utc)
    except ValueError:
        night = None
    waiting = len(list((BASE / "inbox").glob("*.md")))
    questions = len(re.findall(r"^## ", read(BASE / "REVIEW.md"), re.M))
    n_projects = sum(1 for a, f, _, _ in folders if f != a)
    tiles = [(len({a for a, _, _, _ in folders}), "Areas"), (n_projects, "Projects and collections"),
             (len(open_tasks), "Open tasks"), (questions, "Questions for you"), (waiting, "Chat notes waiting")]
    tiles_html = "".join(f'<div class="tile"><b>{n}</b><span>{label}</span></div>' for n, label in tiles)

    # Agents
    rows = []
    for a in agents:
        label, cls = STATE[a["state"]]
        rows.append(f'<label class="acard{" isbad" if a["bad"] else ""}" for="n-agents" title="{esc(a["note"])}">'
                    f'<span class="pill {cls}">{label}</span><b>{esc(a["title"])}</b>'
                    f'<span class="when">Last run: {esc(ago(a["last"]))}</span></label>')
    for a in available_agents():
        rows.append(f'<label class="acard avail" for="n-agents" title="Comes with the kit. Off until you switch it on.">'
                    f'<span class="pill idle">Available</span><b>{esc(a["title"])}</b><span class="when">Not switched on</span></label>')
    agents_html = "".join(rows) or '<p class="empty">No agents yet. Say /new-agent in a chat to make one.</p>'
    if bad:
        health = (f'<div class="health bad"><b>{len(bad)} agent{"s" if len(bad) != 1 else ""} need{"" if len(bad) != 1 else "s"} attention.</b> '
                  f'{esc(", ".join(a["title"] for a in bad))}. Say /review in a chat to go through it.</div>')
    elif not set_up:
        health = ('<div class="health idle"><b>This is an example.</b> The areas, projects, tasks and pages you see are made up, to show what a brain looks like. '
                  'Say "set up my second brain" in a chat on this brain, and they are replaced with your own.</div>')
    elif not any(a["state"] in ("ok", "running") for a in agents):
        health = '<div class="health idle"><b>No agent has run yet.</b> The nightly update shows here after its first run.</div>'
    else:
        health = (f'<div class="health ok"><b>All agents healthy.</b> Last nightly update: {esc(ago(night))}.</div>')

    skills_html = "".join(f'<tr><td><code>{esc(c)}</code></td><td>{esc(d)}</td></tr>' for c, d in skills())

    html = (template.replace("<!--HEALTH-->", health).replace("<!--TILES-->", tiles_html).replace("<!--AREAS-->", areas_html).replace("<!--HEAT-SUB-->", heat_sub)
            .replace("<!--NAV-APPS-->", NAV_APPS.format(n=len(apps(folders))) if apps(folders) else "").replace("<!--APPS-->", apps_view(apps(folders))).replace("<!--NAV-MEETINGS-->", NAV_MEETINGS.format(n=len(meeting_records()) or "") if meetings_on() else "").replace("<!--MEETINGS-->", meetings_view(example)).replace("<!--NAV-ROLLUPS-->", NAV_ROLLUPS.format(n=len(rollup_records()) or "") if rollups_on() else "").replace("<!--ROLLUPS-->", rollups_view(example)).replace("<!--AGENTS-->", agents_html).replace("<!--REVIEWS-->", reviews_html(example)).replace("<!--PROJECTS-->", projects_view(folders, all_tasks, arts)).replace("<!--LIBRARY-->", library_view(arts, actions=not example)).replace("<!--N-ARTS-->", str(len(arts)) if arts else "").replace("<!--N-PROJECTS-->", str(n_projects) if n_projects else "").replace("<!--SKILLS-->", skills_html)
            .replace("<!--EXAMPLE-->", '<span class="exribbon">Example content. Setup replaces it with your own.</span>' if example else "").replace("<!--DATES-->", dates_html()).replace("<!--GITHUB-->", GITHUB.format(repo=esc(T.repo_slug())) if T.repo_slug() and not example else "").replace("<!--REPO-->", "" if example else esc(T.repo_slug())).replace("<!--BRAIN-->", esc(T.brain_id())).replace("<!--N-OPEN-->", str(len(open_tasks))).replace("<!--AGENT-BADGE-->", str(len(bad)) if bad else "").replace("<!--BAD-CLASS-->", "bad" if bad else "").replace("<!--BUILT-->", NOW.strftime("%Y-%m-%d %H:%M UTC")))
    (ROOT / "second-brain-center.html").write_text(html, encoding="utf-8")
    build_agent_center(agents)
    return agents


def section(text, heading):
    """The text under one '## heading' of an agent file, without the template's angle-bracket hints."""
    m = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    body = m.group(1).strip() if m else ""
    return "" if body.startswith("<") and body.endswith(">") else body


def para_html(body):
    """Plain paragraphs, bullets and simple tables from an agent file, as safe HTML."""
    out, items = [], []
    def flush():
        if items:
            out.append("<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>")
            items.clear()
    for line in body.splitlines():
        s = line.strip()
        if not s or set(s) <= set("|-: "):
            flush()
            continue
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(s))
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if cells and cells[0] not in ("Kind", "Date"):
                items.append(": ".join(c for c in cells if c))
        elif re.match(r"^(-|\d+\.) ", s):
            items.append(re.sub(r"^(-|\d+\.) ", "", s))
        else:
            flush()
            out.append(f"<p>{s}</p>")
    flush()
    return "".join(out)


def available_agents():
    """The ready-made agents of the kit that are not switched on: templates with no file in _brain/agents/."""
    out = []
    for f in sorted((BASE / "templates" / "agents").glob("*.md")):
        if (BASE / "agents" / f.name).exists():
            continue
        text = read(f)
        m = re.match(r"\s*# +(.+)", text)
        out.append({"name": f.stem, "title": m.group(1).strip() if m else f.stem, "runs": header(text, "Runs") or "", "text": text})
    return out


def build_agent_center(agents):
    template = read(BASE / "templates" / "agent-center.html")
    runs = runs_by_agent()
    cards, fixes = [], []
    for a in sorted(agents, key=lambda a: (not a["bad"], a["title"].lower())):
        text = read(BASE / "agents" / f"{a['name']}.md")
        label, cls = STATE[a["state"]]
        history = "".join(
            f'<tr><td>{r["when"].strftime("%Y-%m-%d %H:%M")}</td><td><span class="pill {"bad" if r["state"] == "stopped" else "ok" if r["state"] == "ok" else "idle"}">{r["state"]}</span></td>'
            f'<td>{esc(". ".join(x for x in (r["why"], r["counts"]) if x))}</td></tr>'
            for r in reversed(runs.get(a["name"], [])[-12:])) or '<tr><td colspan="3" class="note">No run recorded yet.</td></tr>'
        scheduled = a["runs"].lower().startswith("scheduled")
        fix = (f"Fix the agent {a['name']}. Its status is \"{label}\": {a['note']} Read _brain/agents/{a['name']}.md and its lines in "
               f"_brain/agents/runs.md, find the cause, apply the smallest fix, add a row to its Changes table, run it once and "
               f"tell me what you changed and whether it finished. Ask me first only if the fix changes what it may read or write.")
        fixes.append(fix) if a["bad"] else None
        diagnose = (f"Diagnose the agent {a['name']}: read _brain/agents/{a['name']}.md and its lines in _brain/agents/runs.md, "
                    f"tell me why its status is \"{label}\", and propose one fix. Change nothing until I say yes.")
        rerun = (f"Run the agent {a['name']} once now, following _brain/agents/{a['name']}.md exactly, "
                 f"and tell me what it read, what it wrote and whether it finished.")
        actions = (f'<button type="button" class="act" data-copy="{esc(diagnose)}" hidden>Copy: diagnose it</button>'
                   f'<button type="button" class="act" data-copy="{esc(rerun)}" hidden>Copy: run it again</button>'
                   + ('<a class="act link" href="https://claude.ai/code/routines" target="_blank" rel="noopener">Open its routine</a>' if scheduled else ""))
        blocks = "".join(f'<div class="blk"><h4>{h}</h4>{para_html(section(text, h)) or "<p class=note>Not filled in.</p>"}</div>'
                         for h in ("What it is for", "What it reads", "What it writes", "Stop conditions"))
        cards.append(
            f'<details class="agent g-{"bad" if a["bad"] else "ok" if a["state"] in ("ok", "running") else "never"}{" isbad" if a["bad"] else ""}"><summary>'
            f'<span class="pill {cls}">{label}</span><h2>{esc(a["title"])}</h2>'
            f'<span class="meta">last run {esc(ago(a["last"]))}</span>'
            + (f'<button type="button" class="act fix" data-copy="{esc(fix)}" hidden>Fix it</button>' if a["bad"] else "") +
            f'<svg class="chev" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg></summary>'
            f'<div class="body">' + (f'<p class="why">{esc(a["note"])}</p>' if a["bad"] else "") +
            f'<p class="facts">{esc(a["runs"])} · serves {esc(T.nice(a["area"]) if a["area"] != "all" else "all")}</p>'
            f'<div class="actions">{actions}</div><div class="blocks">{blocks}</div>'
            f'<h4>Runs, newest first</h4><div class="tablewrap"><table><thead><tr><th>When (UTC)</th><th>Result</th><th>Detail</th></tr></thead>'
            f'<tbody>{history}</tbody></table></div><p class="file">File: _brain/agents/{esc(a["name"])}.md</p></div></details>')
    for a in available_agents():
        when = a["runs"].split(", as the routine")[0].replace("scheduled, ", "").strip().capitalize()
        ask = f"Add the {a['title'].lower()} agent to my second brain, as \"6b. Optional parts\" in the setup describes."
        blocks = "".join(f'<div class="blk"><h4>{h}</h4>{para_html(section(a["text"], h)) or "<p class=note>Not filled in.</p>"}</div>'
                         for h in ("What it is for", "What it does not do", "What it reads", "What it writes"))
        cards.append(
            f'<details class="agent g-avail avail"><summary><span class="pill idle">Available</span><h2>{esc(a["title"])}</h2>'
            f'<span class="meta">not switched on</span>'
            f'<svg class="chev" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg></summary>'
            f'<div class="body"><p class="facts">{esc(when)} · comes with the kit, off until you want it</p>'
            f'<div class="actions"><button type="button" class="act" data-copy="{esc(ask)}" hidden>Copy: switch it on</button></div>'
            f'<div class="blocks">{blocks}</div><p class="file">Template: _brain/templates/agents/{esc(a["name"])}.md</p></div></details>')
    bad = sum(a["bad"] for a in agents)
    healthy = sum(a["state"] in ("ok", "running") for a in agents)
    fix_all = ("Fix these agents, one after the other. " + " ".join(f"({i}) {f}" for i, f in enumerate(fixes, 1))) if len(fixes) > 1 else (fixes[0] if fixes else "")
    radios = "".join(f'<input class="sr" type="radio" name="af" id="af-{k}"{" checked" if k == "all" else ""}>' for k in ("all", "ok", "bad", "never"))
    summary = (f'{radios}<div class="tiles"><label class="tile" for="af-all"><b>{len(agents)}</b><span>Agents</span></label>'
               f'<label class="tile ok" for="af-ok"><b>{healthy}</b><span>Healthy</span></label>'
               f'<label class="tile {"bad" if bad else ""}" for="af-bad"><b>{bad}</b><span>To fix</span>'
               + (f'<button type="button" class="act fix" data-copy="{esc(fix_all)}" hidden>Fix {"all " + str(bad) if bad > 1 else "it"}</button>' if bad else "")
               + f'</label><label class="tile" for="af-never"><b>{len(agents) - healthy - bad}</b><span>Not run yet</span></label></div>'
               if agents else '<div class="health idle"><b>No agents yet.</b> Say /new-agent in a chat to make one.</div>')
    html = (template.replace("<!--SUMMARY-->", summary).replace("<!--AGENTS-->", "".join(cards))
            .replace("<!--BUILT-->", NOW.strftime("%Y-%m-%d %H:%M UTC")))
    (BASE / "agent-center.html").write_text(html, encoding="utf-8")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "status":
        for a in agent_status():
            print(f"{a['name']}: {a['state']}" + (f" · {a['note']}" if a["bad"] else ""))
        return 0
    if len(sys.argv) > 1 and sys.argv[1] == "files":
        # the local pages the Center opens and what they load: published with the Center, each at its own path
        print("\n".join(center_files()))
        return 0
    if len(sys.argv) > 2 and sys.argv[1] == "rollup":
        if not re.fullmatch(r"\d{4}-\d{2}", sys.argv[2]):
            print("Usage: center.py rollup YYYY-MM")
            return 2
        title, active = build_rollup(sys.argv[2])
        print(f"rollups/{sys.argv[2]}.html written: {title}, {active} active days.")
    if len(sys.argv) > 2 and sys.argv[1] == "sync":
        # everything changed on the Center's pages in one file: {"tasks": [...], "artifacts": [...]}
        both = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
        if isinstance(both, list):                       # a bare list is task changes, as the board alone writes them
            both = {"tasks": both}
        here, theirs = T.repo_slug(), str(both.get("brain") or "")
        if "Not set up yet" in read(ROOT / "CLAUDE.md"):
            print("refused  this brain is not set up yet")
            return 2
        if here and theirs and here.lower() != theirs.lower():
            print(f"refused  these changes belong to {theirs}, and this is {here}")
            return 2
        tmp = pathlib.Path(sys.argv[2]).with_suffix(".part.json")
        for key, fn in (("tasks", T.apply_changes), ("artifacts", apply_library)):
            if both.get(key):
                tmp.write_text(json.dumps(both[key]), encoding="utf-8")
                applied, missing = fn(tmp)
                for a in applied:
                    print("applied  " + a)
                for c in missing:
                    print("missing  " + json.dumps(c, ensure_ascii=False))
        tmp.unlink(missing_ok=True)
        tasks, _ = T.collect()
        T.write_todo(tasks)
        T.write_board(tasks)
    if len(sys.argv) > 2 and sys.argv[1] == "apply":
        applied, missing = apply_library(sys.argv[2])
        for a in applied:
            print("applied  " + a)
        for c in missing:
            print("missing  " + json.dumps(c, ensure_ascii=False))
    agents = build()
    print(f"Center written. {len(agents)} agents, {sum(a['bad'] for a in agents)} needing attention.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
