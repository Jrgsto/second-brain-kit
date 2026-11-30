# Session notes

Updated: 2026-11-29. How a chat leaves its note for the nightly job. Every chat follows this; there is no command for it.

## Why

Chats do not write memory, diary or index. They leave a note, and the nightly job files it. Without a note, a chat on the phone is invisible to the brain.

## Where

The session-start hook names the file: `_claude/inbox/YYYY-MM-DD-<id>.md`, one per chat. If the hook did not run, use today's date and a short subject instead of the id.

## When

- Write it as soon as the chat does or settles something worth keeping. Keep it current as the chat goes on: one note per chat, updated, never a second one.
- Commit and push after each update, with the message `Note: <subject>`.
- A chat with nothing worth keeping gets a note with the single line `Nothing to file.`, so the hook stops asking.

## Format

Copy `_claude/templates/session-note.md`. Leave out empty lines.

- **Folder** is the area or `area/project` the work belongs to. Several are fine, comma separated. "none" when nothing fits: the nightly job will propose a place.
- **Done** names the files changed.
- **Decided** carries the date and the reason, as the decision will be appended.
- **Insights** are what came out of the chat and is worth finding again under that folder: something the owner recognised or understood ("I put off whatever has an office at the other end"), or something that was found out ("the slower train arrives rested, for little more money"). One kind, one line each. When the owner said it themselves, keep their words exactly, in the first person, and never flatten it into a neutral fact. Keep the bar high: at most one or two from a chat, and none from a chat that produced nothing worth looking up in three months.
- **Written** lists the owner's own texts from this chat. Each is saved word for word as a file in its folder during the chat, before the note is written: `<folder>/YYYY-MM-DD-short-title.md`. Never rephrased, never "improved".
- **Learned** is only for facts about the owner and their life that still hold in a month; they go into the memory. What was found out about a project is an insight. A chat is not summarised: if it produced no decision, no insight and no task, it leaves nothing, and a chat in passing, a recipe, a lookup, a translation, is the single line `Nothing to file.`
- **Remember** is what the owner said to remember, in their words.

## Tasks that got done

When something said or done in the chat completes an open task ("I booked the flight", a file finished, a call made), mark the task done in its file right then, with the method of `/todo`, and say so in one line: "Marked done: Book the flight." If it is not clear which task is meant, or whether it is really finished, ask once. The note's **Tasks** line lists what was marked: `done: Book the flight`. Never mark a task done because it merely came up.

## Limits

- The exclusion list in the root `CLAUDE.md` holds here too. A secret met in the chat is not written; the note says "secret encountered, not written".
- The note records. The work itself, such as editing a project file, happens in the chat as usual.
