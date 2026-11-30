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
- **Essence** is the chat in two to four sentences: what was thought through and where it landed. It is Claude's summary. Write it only when the chat mattered for an area or project: something was thought through, planned, weighed or changed there, also when nothing was decided. Leave it out for anything in passing: a recipe, a quick lookup, a translation, a one-off question, small talk. The test is whether the owner would want to find this again under that folder in three months. If the whole chat was in passing, the note is the single line `Nothing to file.` Insights are the owner's own words; the essence is the gist around them.
- **Insights** are what the owner recognised or understood: a realisation, a connection seen, a shift in how they look at something. Write them the way the owner said them, in the first person, and never flatten one into a neutral fact. A chat that thought something through and decided nothing still has an insight to keep.
- **Written** lists the owner's own texts from this chat. Each is saved word for word as a file in its folder during the chat, before the note is written: `<folder>/YYYY-MM-DD-short-title.md`. Never rephrased, never "improved".
- **Learned** is only what still holds in a month.
- **Remember** is what the owner said to remember, in their words.

## Limits

- The exclusion list in the root `CLAUDE.md` holds here too. A secret met in the chat is not written; the note says "secret encountered, not written".
- The note records. The work itself, such as editing a project file, happens in the chat as usual.
