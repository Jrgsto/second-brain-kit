#!/usr/bin/env python3
"""
Example content for a brain that is not set up yet.

Until setup has run, the Center and the board would be empty. So they are built from a small
example brain instead: a few areas and projects, tasks, decisions, published pages and a month
of activity. It is written into a temporary folder each time the pages are built, with dates
relative to today, and never into the repository. Once the root CLAUDE.md no longer says
"Not set up yet", the pages are built from the real folders and the examples are gone:
there is nothing to delete.
"""

import datetime
import pathlib
import tempfile

TODAY = datetime.date.today()


def day(n):
    return (TODAY + datetime.timedelta(days=n)).isoformat()


AREAS = {
    "travel": ("Travel", "One project per trip: dates, bookings, visas, logistics.", "One trip in planning: two weeks by train this summer."),
    "administration": ("Administration", "Documents, insurance, contracts, taxes, renewals and their dates.", "Passport renewal is due. Last year's tax papers half sorted."),
    "finances": ("Finances", "Budgets, recurring costs, savings goals, payment deadlines.", "One subscription to cancel. Budget reviewed last month."),
    "health": ("Health", "My own body and mind: sport, doctors, appointments, routines.", "Running three times a week. Dentist check-up to book."),
    "learning": ("Learning", "Courses, skills and general reading.", "Spanish course, chapter 4. A growing list of books."),
    "home": ("Home", "Where I live: moves, household, repairs.", "Moving in spring. Collecting quotes from movers."),
    "inner-journey": ("Inner journey", "My inner path: growth, practice, what I recognise about myself.", "A morning practice, most days. A monthly mirror and a monthly look back."),
}

PROJECTS = {
    ("travel", "summer-trip"): ("Summer trip", "project", "Two weeks by night train in August. Flights home are booked; the visa and the sleeper are next.",
                                "A slow trip instead of a flight there and back. Done when every night has a bed and every border a paper.",
                                [(-21, "Going by train one way, flying home. The night train is half the trip", "route"),
                                 (-9, "August, not July. Cheaper, and the heat is past its worst", "dates"),
                                 (-2, "Flights home booked direct with the airline, flexible fare. Worth the extra for a trip this long", "bookings")]),
    ("learning", "spanish"): ("Spanish", "project", "An online course, one chapter a week, and a conversation group on Thursdays.",
                              "Enough Spanish to get through the summer trip without switching to English. Done at the end of the course, chapter 12.",
                              [(-26, "One chapter a week, no more. Two a week did not stick", "pace"),
                               (-5, "Joined the Thursday conversation group. Speaking is what the course lacks", "practice")]),
    ("learning", "books"): ("Books", "collection", "What I read and what I took from it, one entry per book.", "", []),
    ("inner-journey", "mirror"): ("Mirror", "collection", "The monthly mirror: a private reflection on the month, one file each.", "", []),
    ("inner-journey", "rollups"): ("Inner rollups", "collection", "A private look back over the inner path, one file per month.", "", []),
    ("home", "moving-house"): ("Moving house", "project", "Moving in spring. The new kitchen is measured; movers' quotes are coming in.",
                               "Out of the old flat and into the new one with nothing broken and nothing forgotten. Done when the old keys are handed back.",
                               [(-14, "Hiring movers instead of renting a van. Four floors without a lift", "movers"),
                                (-1, "Kitchen measured: the old cupboards fit along the long wall", "kitchen")]),
}

TASKS = [
    # (text, status, prio, due offset or None, done offset or None, area, folder, description)
    ("Apply for the tourist visa", "open", "high", 14, None, "travel", "summer-trip",
     "Online on the embassy portal. Needs a passport scan, the hotel booking and three months of bank statements."),
    ("Book the night train", "in progress", "medium", 3, None, "travel", "summer-trip", "Sleeper, lower berth. Compare the two operators first."),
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
    ("Get three quotes for the movers", "open", "high", 4, None, "home", "moving-house", "Ask for a fixed price including packing material."),
    ("Measure the new kitchen", "done", "medium", None, -1, "home", "moving-house", ""),
    ("Sit for ten minutes before the day starts", "in progress", "medium", None, None, "inner-journey", "inner-journey", ""),
]

ARTIFACTS = [
    ("Packing list for the summer trip", "example-packing-list", "travel/summer-trip", "live", -3, "checklist", True, "What goes in the one bag, by day and by weather."),
    ("Train route, day by day", "example-train-route", "travel/summer-trip", "draft", -8, "map", False, "Every leg with its departure, its seat and where to sleep."),
    ("Moving checklist", "example-moving-checklist", "home/moving-house", "live", -6, "checklist", False, "Twelve weeks to moving day, week by week."),
    ("Spanish verb chart", "example-verb-chart", "learning/spanish", "live", -12, "reference", True, "The irregular verbs of chapters 1 to 4 on one page."),
    ("Budget overview, last year", "example-budget", "finances", "archived", -40, "yearly", False, "Where the money went, by month and by kind."),
]

# what was worked on, as (days ago, folder): feeds the dashboard's heat map
ACTIVITY = [(1, "travel/summer-trip"), (1, "home/moving-house"), (2, "travel/summer-trip"), (3, "learning/spanish"), (4, "home/moving-house"),
            (5, "learning/spanish"), (6, "travel/summer-trip"), (6, "finances"), (8, "travel/summer-trip"), (9, "health"), (10, "learning/spanish"),
            (11, "home/moving-house"), (12, "learning/spanish"), (13, "administration"), (14, "home/moving-house"), (15, "travel/summer-trip"),
            (17, "learning/spanish"), (18, "health"), (19, "travel/summer-trip"), (21, "travel/summer-trip"), (22, "finances"),
            (24, "learning/spanish"), (26, "learning/spanish"), (27, "administration"), (28, "travel/summer-trip"),
            (2, "inner-journey"), (7, "inner-journey"), (9, "inner-journey"), (16, "inner-journey"), (23, "inner-journey")]

ESSENCE = {
    "inner-journey": "Talked through why the mornings matter. It is less about the sitting than about starting the day unhurried. Agreed to keep it at ten minutes and not make it a project.",
    "travel/summer-trip": "Compared the two night trains. The slower one leaves later and arrives rested; the price difference is small. Leaning to the slower one, not booked yet.",
    "home/moving-house": "Went through the movers' three quotes. Two are fixed price, one is by the hour and would cost more with four floors. The cheapest fixed one has the best reviews.",
    "learning/spanish": "Reviewed chapter 4. The past tenses are the sticking point; the conversation group helps more than the exercises.",
}

ESSENCE2 = {
    "inner-journey": "Looked at the evenings. The plan for tomorrow keeps getting rewritten instead of started. Tried naming one first thing instead of a list.",
    "travel/summer-trip": "Went through what the visa needs. The bank statements are the slow part; everything else is a form.",
}

INSIGHTS = {
    ("inner-journey", "inner-journey"): [(-4, "I put off whatever has an office at the other end. It is not laziness, it is the waiting room", "avoidance"),
                                         (-8, "When I say I have no time, I mean I have not decided", "time"),
                                         (-20, "Being tired after people is not the same as not liking them", "energy"),
                                         (-15, "The mornings I sit first are the days I do not rush anyone", "practice"),
                                         (-27, "I plan in the evening so that I do not have to begin", "planning")],
    ("travel", "summer-trip"): [(-10, "I do not want to arrive. I want the two days in between", "why")],
    ("learning", "spanish"): [(-6, "I learn when I have someone to say it to, not when I have a chapter to finish", "practice")],
}

MEETING_BODY = """## Summary

An example record. We went through what is needed, agreed on the next step and fixed a date for it. The open point is the price, which comes in writing this week.

## Decisions

- We go ahead, on the date we discussed.
- The offer comes in writing before anything is signed.

## Actions

- Mine: send the two dates that work · due in a week
- Them: send the written offer

## Open questions

- Whether the earlier date is still free.
"""

ROLLUP_BODY = {
    "monthly": """## Summary

An example month. Most of it went to the trip and the move, with Spanish kept up every week.

## Highlights

- The flights home are booked (travel)
- The new kitchen is measured (home)

## Key decisions

- Going by train one way, flying home (summer trip)

## Finished

- Signed up for the conversation group (learning)

## Still open

- The passport renewal is past its date.

## Next month

- The visa application is due.
""",
    "mirror": """## Patterns and behaviour

An example. The passport renewal was moved three times this month, each time on the day it was due. The same happened with the tax papers. Both are tasks with an office at the other end.

## Blind spots

Three notes mention being tired after the conversation group. None says what to do about it.

## Shadows

On two evenings the plan for the next day was rewritten instead of started.

## Lights

Spanish was kept up every single week, without a reminder. That is what a habit looks like.

## Said and lived

You wrote that mornings are for the body. Running happened on nine of twelve planned days.

## Last month's challenge

Taken up on most days.

## This month's challenge

Book the passport appointment on the 1st, before anything else that day.

## Questions for you

- What is it about offices?
""",
    "inner": """## The month in a few lines

An example. A steady month: the morning practice held, and one theme kept coming back.

## Highlights

- Twelve mornings in a row, the longest run so far.

## What kept returning

Putting off whatever has an office at the other end.

## Practices

Sitting in the morning was kept. The evening review fell away in the second week.

## Carried into next month

One intention, as a proposal: one small thing done before the first screen.
""",
}

MARK = {"open": " ", "in progress": "/", "done": "x"}


def task_lines(area, folder):
    out = []
    for text, status, prio, due, done, a, f, desc in TASKS:
        if (a, f) != (area, folder):
            continue
        line = f"- [{MARK[status]}] {text}"
        if due is not None:
            line += f" · due {day(due)}"
        if prio != "medium":
            line += f" · prio {prio}"
        if done is not None:
            line += f" · done {day(done)}"
        out.append(line)
        if desc:
            out.append("  " + desc)
    return "\n".join(out) or "Nothing open."


def build():
    """Write the example brain into a fresh temporary folder and return its path."""
    root = pathlib.Path(tempfile.mkdtemp(prefix="second-brain-examples-"))
    base = root / "_claude"
    (base / "inbox" / "done").mkdir(parents=True)
    for area, (title, purpose, digest) in AREAS.items():
        subs = [(f, v) for (a, f), v in PROJECTS.items() if a == area]
        contents = "\n".join(f"| `{f}/` | {v[1]} | {v[2].split('.')[0]} | |" for f, v in subs)
        (root / area).mkdir()
        (root / area / "CLAUDE.md").write_text(
            f"# {title}\n\nKind: area\nUpdated: {TODAY.isoformat()}\n\n## Digest\n\n{digest}\n\n## Purpose\n\n{purpose}\n\n## Standing rules\n\n\n"
            f"## Contents\n\n| Folder | Kind | State in one line | Next step |\n|---|---|---|---|\n{contents}\n\n## Agents\n\n\n"
            f"## Open\n\n{task_lines(area, area)}\n\n## Decisions\n\n\n## Insights\n\n"
            + "\n".join(f"- **{day(n)}** · {t} [#{tag}]" for n, t, tag in INSIGHTS.get((area, area), [])) + "\n", encoding="utf-8")
        for f, (ptitle, kind, pdigest, goal, decisions) in subs:
            (root / area / f).mkdir()
            dec = "\n".join(f"- **{day(n)}** · {text} [#{tag}]" for n, text, tag in decisions)
            if kind == "collection":
                body = (f"## What goes in\n\n{pdigest}\n\n## Format\n\nTitle, author, when I read it, and three lines on what stayed.\n\n## Index\n\n"
                        f"- A book about walking\n- A book about attention\n")
            else:
                seen = "\n".join(f"- **{day(n)}** · {t} [#{tag}]" for n, t, tag in INSIGHTS.get((area, f), []))
                body = (f"## Digest\n\n{pdigest}\n\n## Context and goal\n\n{goal}\n\n## Decisions\n\n{dec}\n\n## Insights\n\n{seen}\n\n## How we work here\n\n\n## Agents\n\n\n"
                        f"## State and next steps\n\n{TODAY.isoformat()}. {pdigest}\n\n{task_lines(area, f)}\n\n## Ruled out, and why\n\n")
            (root / area / f / "CLAUDE.md").write_text(f"# {ptitle}\n\nKind: {kind}\nUpdated: {TODAY.isoformat()}\n\n{body}", encoding="utf-8")
    entries = []
    for title, slug, where, status, n, tags, pinned, summary in ARTIFACTS:
        entries.append(f"- [{title}](https://claude.ai/artifact/{slug}) · {where} · {status} · {day(n)} · {tags}" + (" · pinned" if pinned else "")
                       + f"\n  {summary}")
    (base / "artifacts.md").write_text("# Artifacts\n\n## Entries\n\n" + "\n".join(entries) + "\n", encoding="utf-8")
    told = {}             # the two most recent conversations per folder carry an essence
    for i, (ago, where) in enumerate(sorted(ACTIVITY)):
        n = told.get(where, 0)
        gist = (ESSENCE.get(where) if n == 0 else ESSENCE2.get(where) if n == 1 else None)
        told[where] = n + 1
        (base / "inbox" / "done" / f"{day(-ago)}-example{i:02d}.md").write_text(
            f"# Session note\n\nFolder: {where}\n\n" + (f"- **Essence**: {gist}\n" if gist else ""), encoding="utf-8")
    (root / "meetings").mkdir()
    for ago, slug, title, where, who in ((2, "movers-visit", "Visit from the movers", "home/moving-house", "the movers' estimator"), (6, "conversation-group", "Conversation group, first evening", "learning/spanish", "the group's host"), (20, "trip-planning-call", "Trip planning call", "travel/summer-trip", "a friend who made the trip last year"), (34, "landlord", "Handover with the landlord", "home/moving-house", "the landlord"), (1, "old-friend", "Catch-up call", "none", "an old friend")):
        (root / "meetings" / f"{day(-ago)}-{slug}.md").write_text(f"# {title}\n\nDate: {day(-ago)}\nFolder: {where}\nWith: {who}\nStatus: {'to fetch' if slug == 'old-friend' else 'complete'}\nFiled: {day(-ago + 1) if ago > 3 else 'no'}\n\n" + MEETING_BODY, encoding="utf-8")
    # reflections and rollups, so the dashboard shows where they will be linked; the files are empty
    month = TODAY.replace(day=1)
    (root / "rollups").mkdir()
    for k in (1, 2, 3):
        month = (month - datetime.timedelta(days=1)).replace(day=1)
        (root / "inner-journey" / "rollups" / f"{month:%Y-%m}.md").write_text(ROLLUP_BODY["inner"], encoding="utf-8")
        (root / "inner-journey" / "mirror" / f"{month:%Y-%m}.md").write_text(ROLLUP_BODY["mirror"], encoding="utf-8")
        (root / "rollups" / f"{month:%Y-%m}.md").write_text(ROLLUP_BODY["monthly"], encoding="utf-8")
    return root
