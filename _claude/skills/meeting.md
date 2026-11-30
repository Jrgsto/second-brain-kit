# Meeting

Updated: 2026-11-30. The method `/meeting` follows. It turns a meeting into one record in `meetings/`. The nightly agent then files the record like a chat note: decisions into the project, the owner's actions into tasks.

`meetings/` sits at the top of the brain and is no area: a meeting belongs to the area or project its `Folder:` line names. One file per meeting, `meetings/YYYY-MM-DD-short-title.md`, from `_claude/templates/meeting.md`. Create the folder if it is missing.

## What a record holds, and what it never holds

- The summary, the decisions, the actions and the open questions. Never the transcript: it is read, and not kept.
- Other people appear by name or role, with what they decided or took on. Never what they felt, never an assessment of them, and nothing about anyone's health, money or private life. The exclusion list in the root `CLAUDE.md` is binding.
- "How I showed up" is about the owner only, and only what a transcript shows.
- A meeting that is plainly excluded (a confidential group, a client the root file names) gets no record. Say so in one line.

## From pasted notes or a pasted transcript

1. Work out the date, the title and who was there. Ask only for what you cannot tell, one question.
2. Work out the folder. If nothing fits, write `Folder: none`; the nightly agent proposes a place.
3. Write the record, `Status: complete`, `Filed: no`. Actions: `- Mine: ...` for the owner, with `· due YYYY-MM-DD` when a date was said, and `- <Name>: ...` for the others.
4. Show the owner the decisions and their own actions in a few lines, and ask if anything is wrong. Correct it.
5. Session note, commit and push. The nightly agent files it; if the owner wants the tasks now, add them with the method of `/todo` and set `Filed:` to today.

## From a link, or "fetch it tonight"

When the owner gives a link to a recording, a notes page or a notetaker entry and no content:

1. If this chat can read the link (a connected notetaker, or a page that opens), read it and go on as above.
2. If not, or if they say "tonight": write a stub, the template with the title and date as far as known, `Source: <the link>`, `Status: to fetch`, and the other blocks reading "To fetch." Commit and push. Say: "Saved. The nightly update fetches it, and tells you in the morning if it could not."

## From a connected notetaker

If the root `CLAUDE.md` names a notetaker under "Mail and calendar", "debrief my last meeting" or "my meeting with X" means: find it there, read its summary and transcript, and write the record as above. Never write a record for a meeting the owner did not attend or did not ask about.

## Changing or removing

A record is edited in its file. Set `Filed: no` again if decisions or actions changed, so the nightly agent files the difference. A record is deleted only when the owner says so.

Meeting notes are an optional part: this method is only reached once the part is switched on, as "6b. Optional parts" in `_claude/skills/setup.md` describes. To switch it off again: delete `.claude/skills/meeting/`, the `/meeting` row in `_claude/TOOLS.md`, and the notetaker line in the root `CLAUDE.md`. The records stay as they are, and so does the "Meeting notes" page while there are records.
