# {{NAME}}'s second brain

Updated: {{DATE}}. This file loads in every chat opened on this repository. It says who I am, what must never be written here, and how the brain works.

> **Not set up yet.** If you are Claude and this line is still here, the brain has not been set up: read `_brain/skills/setup.md` and offer to start it. Setup removes this line.

## What must never enter this brain

Written first, because it cannot be corrected afterwards. Binding for every chat and for every agent, the nightly job included.

- Credentials of any kind: passwords, API keys, tokens, recovery codes. Met anywhere, they are written nowhere and declared as "secret encountered, not written".
- Bank, card and account numbers and tax identifiers, my own included.
- Health, financial or private details of anyone but me.
{{EXCLUSIONS}}

## Who I am

{{IDENTITY}}

## How to write to me

{{STYLE}}

## How this brain works

- The top-level folders are **areas**: parts of my life that never finish. Inside an area sit **projects**, which have a goal and an end, and **collections**, which keep growing. Never deeper than that: a project that grows gets more files, not sub-folders with their own `CLAUDE.md`.
- Every area, project and collection has a `CLAUDE.md` whose `Kind:` line says which it is. Read it before working in that folder; the area's standing rules hold for everything below it.
- `_brain/memory/` holds facts needed in more than one place and still true in a month. `_brain/diary/` holds what happened, by day. `_brain/INDEX.md` lists everything.
- **Chats do not write memory, diary or index.** They do the work in the project folders and leave a session note. The nightly job files everything else.
- Methods live in `_brain/skills/`, agents in `_brain/agents/`. The files in `.claude/` only point at them, so everything that matters can be read and corrected in any editor. `_brain/TOOLS.md` lists them.

## Session notes

The session-start hook names this chat's note file, in `_brain/inbox/`. Write it as soon as the chat does or settles something worth keeping, keep it current as the chat goes on, and commit and push after each update. The format is in `_brain/skills/session-note.md`. If I say "remember that...", it goes in the note in my words.

## Tasks

Tasks live where they belong: in a project's "State and next steps", or in an area's "Open" block when no project fits. One line each: `- [ ] Text · due YYYY-MM-DD · prio high`, `- [/]` for in progress, `- [x] Text · done YYYY-MM-DD` when done; the full format is `_brain/templates/task.md`. `_brain/TODO.md` and the board `_brain/task-management-board.html` are generated from them; never edit those two. Indented lines under a task are its description. `/todo` adds, moves and shows tasks. Changes made on the board itself reach the files through `/sync-second-brain`, which the Center's Sync now button calls, or through the nightly job.

When something I say or do in a chat completes an open task, mark it done right then and tell me in one line. Ask once if it is unclear which task, or whether it is finished. On the board, the tick beside a task marks it done with one click.

## Artifacts

Every page published from this brain is listed in `_brain/artifacts.md`, in the format that file gives: the link, the area or project it belongs to, its status, the date, tags, and one line on what it is. A chat that publishes, republishes or deletes an artifact updates its entry in the same chat, corrects what the folder's `CLAUDE.md` says about it, and rebuilds the Center. The Artifact library in the Center and each folder's Content list are built from that file. That list holds everything a folder has, one row each with its form: a local page, a text, an artifact, a link or a template.

In the library, a star marks an artifact as important and the archive button puts a temporary one away. The Center has one "Sync now", behind the bell at its top right, for everything changed on its pages. It writes a message that starts with `/sync-second-brain`: follow `_brain/skills/sync-second-brain.md`. Archiving never deletes the published page. An entry with the status `delete` is one I marked for deletion in the library: list those to me by title, and only after my yes in that chat delete each page with the Artifact tool and remove its entry and summary line from the list. Never delete one without that yes, and never in a scheduled run.

## Applications

An application is something I built to use, not to read: a tool, a trainer, a tracker, anything that runs and keeps its own state. It lives as a project in the area it belongs to, never in an area of its own, and it is declared with one line under `Kind:` in its `CLAUDE.md`:

`App: <address> · page <file> · start <file> · icon <name>`

The address is where it opens, `page` names the file that is the app, `start` names the file that starts it when it runs on this computer, and `icon` picks the symbol on its card: grid, chat, book, chart, timer, heart, map or pen. The Center lists every declared application on its Applications page, in the sidebar, and opens it from there. A chat that builds an application adds that line in the same chat and rebuilds the Center, and a chat that sees something in the brain that works as an application and has no such line says so once and offers to add it.

## Mail and calendar

{{SOURCES}}

## Rules

- A live source beats a file. If a file contradicts a newer message or document, the newer one wins and the conflict is flagged.
- Chats are not summarised. What a chat leaves is what came out of it: a decision, an insight, a task. A chat that produced none of these leaves nothing.
- An insight is what I recognised, understood or found out and want to find again. It is appended to the "Insights" block of its area or project as `- **YYYY-MM-DD** · The insight [#tag]`, never rewritten. When I said it myself it stays in my words. At most one or two from a chat.
- What I write myself in a chat, a reflection, a poem, a text, is saved word for word as a file in its folder. It is never rephrased.
- Decisions are appended, never rewritten: `- **YYYY-MM-DD** · The decision. The reason in one line [#tag]`. A superseded one is marked, naming what replaced it.
- Every memory file carries `Updated: YYYY-MM-DD`, and the date moves when the file does.
- Nothing archives itself. A finished project moves to `_archive/` only when I say so.
- New areas, projects and agents are created with `/new-area`, `/new-project` and `/new-agent`, and only when I agree.
- When a chat turns to something that will last longer than this conversation and has no folder yet, say so once and offer to create one, naming where it would go. On a no, carry on and put the folder as "none" in the session note. Never ask twice in the same chat, and never create it unasked.
- Meeting notes and the three rollups are optional parts, listed in `_brain/TOOLS.md`. None is switched on unless I ask for it; when I do, follow "6b. Optional parts" in `_brain/skills/setup.md` for that part.
- With meeting notes switched on, a meeting becomes a record in `meetings/` with `/meeting`: summary, decisions, actions, never the transcript, and nothing about what other people felt or are like. The nightly job files it.
- A `mirror/` folder, and `rollups/` inside my inner path area, hold private reflections. Read them only when I ask for one in that chat. Never quote, summarise or copy them into another file, never publish them on their own, and never use them as a source for the memory. They can be read in my own Center, on its Rollups page, and nowhere else. The Center is mine alone and is never shared.
- `python3 _brain/system/check.py` says whether the wiring holds. Run it after changing the system.

## Decisions about this brain

- **{{DATE}}** · Set up from the second-brain kit: memory on a private GitHub repository, chats from any device, a nightly job that files the session notes, mail and calendar into the brain. One person, one repository [#system]
