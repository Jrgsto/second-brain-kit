# New agent

Updated: 2026-11-29. The method `/new-agent <name>` follows.

An agent is a job Claude does on its own: either when a chat hands it work (on demand), or on a schedule (a routine on claude.ai). A skill is a method followed inside the chat; an agent works apart from the chat and reports back.

## Ready-made agents

Three come with the kit as templates in `_brain/templates/agents/`: `mirror` (a private monthly reflection), `inner-rollup` (a private monthly look back over the inner path) and `monthly-rollup` (where the month went, as a page). When the person asks for one of these, do not write a new file: follow "The three rollups" under "6b. Optional parts" in `_brain/skills/setup.md` for that one, then create its routine with the schedule that section's table gives.

## Where agents live

Every agent is one file, `_brain/agents/<name>.md`, whichever area or project it serves. Its `Area:` line ties it to one. Never an agent inside an area or project folder: Claude Code only finds agents at the top of the repository, and scattered agents get lost. The area or project sees its agents through the "Agents" block of its own `CLAUDE.md`, which this method fills.

## Steps

1. **Ask what it is for**, one question at a time, only what you cannot infer:
   - What should it produce, and from what?
   - On demand, or on a schedule? If scheduled: how often, at what time.
   - Which area or project does it serve?
2. **Name**: lowercase, ASCII, hyphenated, saying what it does: `weekly-review`, `trip-planner`. If `_brain/agents/<name>.md` exists, stop and say so.
3. **Write the file** from `_brain/templates/agent.md`. Fill every block; none is left as a placeholder.
   - "What it writes" is exact paths. An agent that may write anywhere is a risk. If it only needs to read, say "Nothing but its line in the run log."
   - "Checks before finishing" keeps the three fixed checks and gets at least one of its own.
   - "Stop conditions" names at least one.
   - In the run log lines, `<file name>` becomes the agent's name exactly as in the file name.
   - A scheduled agent gets a `Max gap:` line of about twice its interval, so a missed run shows up.
4. **Show it to the person** before wiring it: what it reads, what it writes, when it runs, in four lines. Change what they correct.
5. **Wire it.**
   - On demand: create the pointer `.claude/agents/<name>.md`, and the folder with it if this is the first one:

     ```
     ---
     name: <name>
     description: <when a chat should hand work to it, one or two sentences>
     ---

     Your instructions are in `_brain/agents/<name>.md`. Read it in full and follow it exactly. If it is missing, stop and say so.
     ```

     A new on-demand agent is available from the next chat, not in the one that created it. Say so.

   - Scheduled: create the routine yourself if a tool for routines is available; otherwise give the person the clicks at https://claude.ai/code/routines: the name, the schedule, this repository, the apps it reads, and the instruction `Read _brain/agents/<name>.md in full and follow it exactly.` The template's steps already have a scheduled agent mark its run with `_brain/.running-<name>` and commit and push at the end: keep both.
6. **Register it.** Add a row to the Agents table in `_brain/TOOLS.md`, and a line to the "Agents" block of the area or project `CLAUDE.md` it serves: `- <name>: what it does, when it runs`. For `Area: all`, only the tools table.
7. **Try it once.** On demand: hand it a small real piece of work. Scheduled: ask the person to start the routine by hand. Then read its line in `_brain/agents/runs.md` and what it wrote. Fix the file if the run shows a gap.
8. Run `python3 _brain/system/center.py` and `python3 _brain/system/check.py`, write the session note, commit and push.

## Changing an agent

Edit `_brain/agents/<name>.md`, move its `Updated:` date, and add a row to its "Changes" table with the reason. A change to what it reads or writes is shown to the person first.

## Removing an agent

Only when the person says so: delete the file, its pointer in `.claude/agents/`, its row in the tools table and its line in the area or project file, and tell the person to delete its routine on claude.ai.
