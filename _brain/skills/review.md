# Review

Updated: 2026-11-29. The method `/review` follows: working through the questions the nightly job left in `_brain/REVIEW.md`.

## Steps

1. `git pull`. Read `_brain/REVIEW.md`. If it holds no items, say "Nothing to review." and stop.
2. Say how many items there are. Take them one at a time, oldest first. For each: the question in one or two lines, the options, and your recommendation first. Use AskUserQuestion when the options are clear.
3. Act on each answer at once:
   - A new folder: create it with the method of `/new-area` or `/new-project`, then file the material that was waiting for it.
   - A conflict: correct the file the answer names and note the decision where it belongs.
   - A correction that keeps recurring: write it as a rule into the root or area `CLAUDE.md`, or propose `/new-agent` or a skill if it is a method.
   - A project to archive: move its folder to `_archive/` and update the area's Contents table.
   - An agent that keeps failing: apply the proposed fix to its file in `_brain/agents/` if the person agrees, add a row to its "Changes" table, and ask them to start it once by hand.
   - "Later": leave the item, move it to the end.
4. Remove every answered item from `REVIEW.md`.
5. Write the session note, run `python3 _brain/system/check.py`, commit with `Review YYYY-MM-DD` and push.

Five minutes is the target. If an item needs real work, make it a project or a note and move on.
