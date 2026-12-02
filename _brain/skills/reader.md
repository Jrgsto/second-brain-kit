# Reader

Updated: 2026-11-30. What a reader is, and the method `/reader` follows.

## What it is

Every area, project and collection that holds markdown files of its own has a reader: one page with the list of its pieces on the left, by group, a search box, and the chosen piece on the right with its line breaks kept. In the Center, the Content card of a folder opens it in a window over the page: "Read it" opens the whole reader, a group such as Poems opens it at that group, a single file opens it at that piece. Files that are not markdown, a PDF or a picture, open as before.

- The files are the only source. `python3 _brain/system/reader.py all` builds `reader.html` in each folder; the end of a chat that changed files runs it, and so does the nightly agent. The page is never edited by hand.
- Sub-folders are the groups. A sub-folder with its own `CLAUDE.md` is a project of its own and has its own reader.
- Left out always: `CLAUDE.md`, `index.md`, `tasks.md`, anything in a folder starting with `_` or `.`, and the folders `mirror`, `rollups` and `meetings`, which the Center shows on pages of their own and which are never copied anywhere else.
- When the Center is published, the readers are published with it, each at its own path, so the same clicks work there. They are as private as the Center.

## Changing one

One line in the header of the folder's `CLAUDE.md`, under `Kind:`:

- `Reader: without sessions, drafts` leaves those sub-folders out.
- `Reader: off` means no reader for this folder; its Content card then links to the files.

Add or change the line, run `python3 _brain/system/reader.py all` and `python3 _brain/system/center.py`, say how many pieces the reader now holds, then session note, commit and push. If the root `CLAUDE.md` says some material must stay where it is, propose `Reader: off` or `without` for the folder that holds it before the Center is next published.

## A page of their own design

The reader is the plain, always-current view, and it looks the same for every folder. When the owner wants something made for a purpose, a booklet of ten poems, a page for a retreat, a designed selection, a version to share, that is an ordinary artifact:

1. Ask which pieces, and who it is for.
2. Build it as its own page in the folder, from the pieces they choose, designed for that purpose. The exclusion list in the root `CLAUDE.md` holds for it as for any file.
3. Publish it as its own private artifact if this chat can, and list it in `_brain/artifacts.md` under the folder. Sharing it is the owner's click.
4. Say plainly that such a page is a snapshot: it does not follow the files, and changes only when they ask.
