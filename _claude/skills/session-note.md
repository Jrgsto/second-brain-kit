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
- **Insights** are what the owner recognised or understood: a realisation, a connection seen, a shift in how they look at something. Write them the way the owner said them, in the first person, and never flatten one into a neutral fact. An insight is about how the owner sees something; what was merely found out goes under Learned.
- **Written** lists the owner's own texts from this chat. Each is saved word for word as a file in its folder during the chat, before the note is written: `<folder>/YYYY-MM-DD-short-title.md`. Never rephrased, never "improved".
- **Learned** is what the chat found out and is worth keeping: a finding about the project ("the slower train arrives rested and costs little more"), a fact, a way that works, or something about the owner's life. One line each, plain and specific. Only what still holds in a month. A chat is not summarised: if it produced no decision, no insight and nothing learned, it leaves nothing but its tasks, and a chat in passing, a recipe, a lookup, a translation, is the single line `Nothing to file.`
- **Remember** is what the owner said to remember, in their words.

## Limits

- The exclusion list in the root `CLAUDE.md` holds here too. A secret met in the chat is not written; the note says "secret encountered, not written".
- The note records. The work itself, such as editing a project file, happens in the chat as usual.
