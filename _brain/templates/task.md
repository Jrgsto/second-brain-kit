# Task

Updated: 2026-11-29. How one task is written. Every task in the brain follows this line format, so `_brain/system/tasks.py` can build `_brain/TODO.md` and the board from it. This file is a reference: tasks written here are not collected.

## The line

```
- [<status>] <What to do, starting with a verb> · due <YYYY-MM-DD> · prio <high|low> · done <YYYY-MM-DD>
```

Only the status and the text are required. The fields after the text are optional, in any order, each separated by ` · ` (space, middle dot, space).

| Part | Values | Meaning |
|---|---|---|
| status | `[ ]` | open |
| | `[/]` | in progress |
| | `[x]` | done |
| `due` | a date, `YYYY-MM-DD` | when it must be done |
| `prio` | `high`, `medium`, `low` | no `prio` means medium |
| `done` | a date, `YYYY-MM-DD` | when it was finished; the nightly job adds it if missing |

## Description

Lines right below a task, indented by two spaces, are its description. The board shows it when the task is opened.

```
- [ ] Apply for the tourist visa · due 2026-12-05 · prio high
  Online on the embassy portal. Needs a passport scan and the hotel booking.
  Processing takes about two weeks.
```

## Examples

```
- [ ] Apply for the tourist visa · due 2026-12-05 · prio high
- [ ] Buy travel insurance · prio low
- [/] Sort last year's tax documents · due 2027-01-31
- [x] Book the flights · done 2026-11-28
```

## Where it goes

- In a project: the block "State and next steps" of the project's `CLAUDE.md`.
- In an area, when no project fits: the block "Open" of the area's `CLAUDE.md`.
- From a chat that cannot place it yet: the **Tasks** line of the session note. The nightly job files it.

## Not a task

- Something another person has to do. That is an **Open** line in the session note: "Waiting for the landlord's answer".
- A date with no action. That belongs in the calendar.
- Dates or priorities inside the text: "Visa (urgent, by Friday)" becomes `- [ ] Apply for the visa · due 2026-12-04 · prio high`.
