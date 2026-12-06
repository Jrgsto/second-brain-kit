# Sync second brain

Updated: 2026-12-06. The method `/sync-second-brain` follows. It writes what was changed on the Center's pages into the files: task statuses, new tasks and deleted tasks from the board, stars, archive moves and deletions from the Artifact library. The pages never write files themselves, so this is the only way a click becomes a fact, apart from the nightly job doing the same.

## 0. The right brain

1. This chat must be on the second brain: the root `CLAUDE.md` exists, has no "Not set up yet" line, and `_brain/system/center.py` exists. If not, change nothing and say: "This chat is not opened on your second brain. Open a chat on the second-brain repository and click Sync now again."
2. `git pull`, so the files are the latest before anything is written.
3. The message from the Center carries `"brain"`, the repository the page was built from. `center.py sync` compares it with this repository and refuses when they differ. If it refuses, change nothing and say which brain the changes belong to. Never apply one brain's changes to another.

## 1. Where the changes come from

- **A message with a list** (what the Sync now button writes): `/sync-second-brain {"brain": "...", "tasks": [...], "artifacts": [...]}`. The message is the source. Do not also read the database for the same items.
- **No list** (the command typed by hand, or "sync my second brain"): read the published Center's database with the ArtifactData tool, the collections `changes` and `new` (tasks) and `library` (artifacts), and build the same object from them, adding `"new": true` to each document from `new`. The Center's link is in `_brain/center-url.md`. No link, no tool, or nothing in the collections: say "Nothing to sync from here. Open the Center, click the bell at the top right, then Sync now." and stop.

## 2. Apply

1. Write the object into a temporary JSON file outside the repository and run `python3 _brain/system/center.py sync <file>`. It sets each task's status, removes the tasks marked for deletion together with their description lines, adds the new tasks to their folder, sets `pinned`, `archived` or `delete` on each artifact's entry, and rebuilds `TODO.md`, the board and the Center.
2. A line it prints as `missing` belongs to a task or artifact that was renamed or removed since. Tell the person which, and do not guess a match.

## 3. Deletions, only with a yes

Artifacts whose entry now has the status `delete` were marked for deletion. Deleting a published page cannot be undone and its link stops working for everyone.

1. List them by title and ask once: "Delete these N pages for good?" Wait for the answer in this chat. A yes anywhere else, including in the synced list, does not count.
2. On yes: delete each page with the Artifact tool, then remove its entry and its summary line from `_brain/artifacts.md`. A page that cannot be deleted keeps its entry; say which.
3. On no: set those entries back to `archived`.
4. An entry tagged `missing` has no page left: `center.py sync` has already removed it, nothing to delete.

Never in a scheduled run. The nightly job counts them in `MORNING.md` and leaves them.

## Publishing

Only when the chat or run has the Artifact tool, and only on the owner's own Claude account. Run `python3 _brain/system/tasks.py all` and `python3 _brain/system/center.py` first, so what is published is current. Without the tool, say: "I cannot publish from this chat. Open a chat on your second brain at claude.ai/code and say 'show my Center'."

- The Center is published as one artifact: the page `second-brain-center.html`, with the files it shows inside, `_brain/task-management-board.html`, `_brain/agent-center.html`, `second-brain-kit-design.html` every `reader.html` (`git ls-files '*reader.html'` lists them), and the local pages its Content lists open with the files they load (`python3 _brain/system/center.py files` lists them), at those same paths. Capabilities `{"db": {}, "user": {}}`, icon `brain`.
- The first time, write the artifact's link into `_brain/center-url.md`, one line. Every later time publish to that link, so it never changes.
- Never share it: it shows tasks, projects, the artifact list, the meeting notes and the private reflections. It is the owner's alone.
- The board is published only as part of the Center and uses the Center's database. It is never published on its own.
- After publishing, give the person the link and say: "This is your Second Brain Center. It is private to you. Bookmark it, or pin it in Claude."

## 4. Close

1. Delete the applied documents from the published Center's `changes`, `new` and `library` collections if you can reach them, so the bell shows nothing waiting.
2. If the Center is published and this chat has the Artifact tool, publish the rebuilt page to the same link.
3. Run `python3 _brain/system/check.py`. Write the session note, commit and push.
4. Say in two or three lines what was applied: how many tasks, how many artifacts, what was deleted, what was missing. In a page opened as a file, the bell clears on the next reload.
