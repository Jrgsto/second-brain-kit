# Todo

Updated: 2026-11-29. The method `/todo` follows, and the task format every file uses.

## The format

The full reference with examples is `_brain/templates/task.md`.

One task per line, in the `CLAUDE.md` of the folder it belongs to: a project's "State and next steps", or an area's "Open" block when no project fits.

```
- [ ] Apply for the visa · due 2026-12-05 · prio high
- [/] Draft the letter · prio low
- [x] Book the flight · done 2026-11-29
```

- `[ ]` open, `[/]` in progress, `[x]` done. Nothing else between the brackets.
- After the text, optional and in any order, separated by ` · `: `due YYYY-MM-DD`, `prio high` or `prio low` (no prio means medium), `done YYYY-MM-DD`.
- The text says what to do, starting with a verb. No dates or priorities inside the text.
- Lines right below the task, indented by two spaces, are its description: details, links, what is needed. Optional.

`_brain/TODO.md` and `_brain/task-management-board.html` are generated from these lines by `_brain/system/tasks.py`. Never edit them.

## What the person says, and what you do

- **Add** ("todo: book the flight", "remind me to renew the passport by March"): find the folder it belongs to. If it is unclear, ask with the two or three likely folders as options; with no fitting folder, put it in the area's "Open" block. Turn "by March" into a date, and ask only when the date is truly unclear.
- **Start** ("I'm on the visa now"): `[ ]` becomes `[/]`.
- **Done** ("done: visa"): `[x]` and `· done <today>`. Match loosely; with several matches, ask which.
- **Change** priority or date: edit the fields, keep the text.
- **Drop** ("forget the flight"): delete the line and record it in the session note.
- **Show** ("what's open this week?", "what's in travel?"): run `python3 _brain/system/tasks.py todo` and answer from `_brain/TODO.md`, filtered to what was asked. Short.
- **Describe** ("add to the visa task: needs bank statements"): add or change the indented lines under the task.
- **Board** ("show my board", "show my Center"): see "The board" below.
- **Sync** ("/todo sync", "I moved things on the board"): follow `_brain/skills/sync-second-brain.md`, which syncs the board and the artifact library together.

After every change: `python3 _brain/system/tasks.py all`, then the session note, commit and push. The change is live at once; the nightly job only tidies.

## The board

`_brain/task-management-board.html` shows tasks as cards or as a list, grouped by status, by area with its projects below, or by project, with a search box and a detail window per task. On it a task is marked done with one click on the tick beside its title, and a second click reopens it. The arrow next to the tick, and "Work on it in Claude" in a task's detail window, open a Claude chat on the brain with the task written in: when such a message arrives, read the task's folder first, say where it stands in two or three lines, and ask what the owner wants to do first. Any status can be set by clicking the circle on a card or row, in the detail window, or by dragging a card. A task can be added with the "New task" button and deleted in its detail window; a deleted task is struck through and can be kept again until the next sync. The three tiles count open, in progress and done, and a click on one shows only those.

The board is the Tasks page of the Second Brain Center, and it is seen there. "Show my board" and "show my Center" mean the same: publish the Center as "Publishing" in `_brain/skills/sync-second-brain.md` says, and give the link.

The board never writes the files. What is changed on it is marked "Not synced" and waits, in the published Center's database or, for a page opened as a file, in that browser. It reaches the files through `_brain/skills/sync-second-brain.md`: the Sync now button behind the Center's bell, the command `/sync-second-brain`, or the nightly job. That skill is the only sync method; a message starting `/todo sync` is handled by it too.

## Limits

- Tasks of other people are not tasks here. "Waiting for Anna's answer" is an **Open** line in the session note, not a task.
- The exclusion list holds for task text too.
