# Update

Updated: 2026-11-30. The method `/update` follows. It brings the brain's system files to the kit's current version and switches optional parts on. It never touches content: areas, projects, collections, memory, diary, tasks, artifacts, the root `CLAUDE.md`.

## What is what

- `_brain/system/kit.json` lists what the kit manages. **Core** files are the machinery, the same in every brain: the scripts, the templates, the skills, the pages' sources. An update replaces them. **Merge** files hold lines of this brain's own beside the kit's, such as the nightly agent with its change log, `_brain/TOOLS.md` with the brain's own tools, and the settings. An update never replaces them; they are merged by hand, below. **Modules** are the optional parts; their files are looked at only when the part is switched on here.
- `_brain/system/kit-lock.json` records the version this brain has and each file as the kit shipped it. That is how an edit made in this brain is told apart from a change in the kit. Never edit it by hand.

## Updating

1. `git pull`, then `python3 _brain/system/update.py status`. It fetches the kit, changes nothing, and lists what an update would do. If it says "Up to date", say so and stop. If it cannot reach GitHub, say so and stop: nothing is half done.
2. Tell the person in plain words what is coming: which pages or skills change and what that means for them, from the kit's `README.md` and the files named, never as a list of paths. Name separately:
   - files **edited in this brain**. An update would overwrite the edit. For each, `python3 _brain/system/update.py diff <path>` shows the kit's version against theirs. Ask: keep theirs, take the kit's, or carry their change into the kit's version. Never decide this for them.
   - files to **merge by hand**. You do these in step 4.
3. On their yes: the working tree must be clean, so commit anything open first. Then `python3 _brain/system/update.py apply`, adding `--take <path>` for each edited file they chose to replace.
4. For each file listed for a hand merge: read `update.py diff <path>`, bring the kit's change into the brain's file, and keep every line that is the brain's own: rows it added to a table, its change log, its run log, names and areas the setup filled in, permissions it added. Then `python3 _brain/system/update.py merged <path>`. If you cannot tell what is the brain's own, leave the file as it is and say so.
5. `python3 _brain/system/tasks.py all`, `python3 _brain/system/reader.py all`, `python3 _brain/system/center.py`, `python3 _brain/system/check.py`. If the check reports BROKEN, undo with `git checkout -- .` and `git clean -fd _brain .claude`, and say what broke.
6. One commit, "Updated to kit X.Y.Z", and push. Session note. Say what is new in two or three lines, and that the published Center shows it after the next publish.

To undo an update later: `git revert` its commit.

## Switching an optional part on

`update.py status` ends with the parts this brain has not switched on. When the person asks for one, follow step "6b. Optional parts" of `_brain/skills/setup.md` for that part alone: ask what it needs, create its files from the templates, add its rows, and for an agent its scheduled task. Then run `update.py status` again: the part's files are now tracked. Switching a part off is removing what 6b created; ask first, and never remove what the part wrote, such as meeting records or reviews.

## What an update never does

- It never replaces a file the kit does not list, and never deletes one except a core file the kit itself dropped and this brain never edited.
- It never runs by itself. The nightly agent may say that a new version exists; applying it is the person's yes in a chat.
- It never changes the source in `_brain/system/kit.json`. A brain made from someone else's kit updates from that kit.

## In the kit itself

After changing any managed file, run `python3 _brain/system/update.py release`. It keeps the version. A new number (`release 1.1.0`) is set only when the owner of the kit says a version is released, never on every change: brains compare the files, not the number, so an update is found either way. The check fails in the kit while the lock is behind the files.
