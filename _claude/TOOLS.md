# Tools

Updated: 2026-11-29. Every skill and agent in this brain. The method is always in `_claude/`; what sits in `.claude/` only points at it.

## Skills

| Command | What it does | Method |
|---|---|---|
| `/setup` | Turns a fresh copy of the kit into your brain. Once. | `_claude/skills/setup.md` |
| `/review` | Works through the questions the nightly job left. | `_claude/skills/review.md` |
| `/new-area` | Creates an area. | `_claude/skills/new-area.md` |
| `/new-project` | Creates a project or collection inside an area. | `_claude/skills/new-project.md` |
| `/new-agent` | Creates an agent from the template. | `_claude/skills/new-agent.md` |
| `/todo` | Adds, changes and shows tasks. | `_claude/skills/todo.md` |
| `/sync-second-brain` | Writes what you changed on the Center's pages into the files: tasks and artifacts together. The Center's Sync now button calls it. Also publishes the Center: "show my Center". | `_claude/skills/sync-second-brain.md` |
| `/dates` | Adds a birthday or another date to remember, and its yearly calendar event with a reminder at 9:00 if the calendar may be written. | `_claude/skills/dates.md` |
| `/update` | Brings the system files to the kit's current version and switches optional parts on. Never touches content. | `_claude/skills/update.md` |
| `/reader` | What a reader is and how to trim it, switch it off, or make a designed page from a collection. Every folder with something to read has one already. | `_claude/skills/reader.md` |
| none | How every chat leaves its session note. | `_claude/skills/session-note.md` |

## Agents

| Agent | Area | Runs | Method |
|---|---|---|---|
| Nightly | all | Every night, 02:00 UTC, routine "Second brain nightly". Files the day, syncs the Center, lists artifacts, republishes the pages, checks the other agents | `_claude/agents/nightly.md` |

## Optional parts

Off until asked for. Setup asks about each one; later, say "switch on meeting notes", "add the monthly rollup", "add the mirror" or "add the inner path rollup", and Claude follows "6b. Optional parts" in `_claude/skills/setup.md` for that one part.

| Part | What it adds | Kept ready in |
|---|---|---|
| Meeting notes | The command `/meeting`, the folder `meetings/`, the "Meeting notes" page | `_claude/templates/skills/meeting/SKILL.md`, method `_claude/skills/meeting.md` |
| Monthly rollup | An agent, the folder `rollups/`, the "Rollups" page | `_claude/templates/agents/monthly-rollup.md` |
| Mirror | An agent, the collection `mirror/` in the inner path area | `_claude/templates/agents/mirror.md` |
| Inner path rollup | An agent, the collection `rollups/` in the inner path area | `_claude/templates/agents/inner-rollup.md` |

## Machinery

| File | What it does |
|---|---|
| `_claude/check.py` | Checks the wiring. |
| `_claude/agents/runs.md` | The run log: every agent's starts, finishes and stops. |
| `_claude/artifacts.md` | The list of every published page, which the Artifact library is built from. |
| `_claude/center.py` | Builds `second-brain-center.html`: dashboard, projects, artifact library, agents, skills, and the meeting notes and rollups pages when those parts are on. `center.py sync <file>` writes changes made on its pages into the files. `center.py rollup YYYY-MM` builds the month's page in `rollups/`. |
| `_claude/templates/second-brain-center.html` | The look of the Center page. |
| `_claude/templates/agent-center.html` | The look of the agent center, which `center.py` builds as `_claude/agent-center.html`. |
| `_claude/examples.py` | The example brain the Center and the board show until setup is done. Built into the pages, never stored in the repository. |
| `_claude/update.py` | Compares this brain's system files with the kit and replaces the ones that are safe to replace. `_claude/kit.json` lists them, `_claude/kit-lock.json` records the version. |
| `_claude/reader.py` | Builds `reader.html` in every area, project and collection that has something to read. The Center opens it over the page. |
| `_claude/tasks.py` | Collects every task into `_claude/TODO.md` and the board `_claude/task-management-board.html`. |
| `_claude/templates/meeting.md` | The form of a meeting record. |
| `_claude/templates/task.md` | The task line format, with examples. |
| `_claude/templates/task-management-board.html` | The look of the board. Edit here, never in `task-management-board.html`. |
| `_claude/hooks/note.py` | At a chat's start: fetches the latest files on a computer, names the chat's note. At its end: rebuilds the pages if files changed, asks for the note. |
| `.gitattributes` | Keeps the generated pages from clashing when two chats are merged. They are rebuilt anyway. |
| `.claude/settings.json` | Runs the hook. Allows the check, the two page builders and git without asking each time. |
