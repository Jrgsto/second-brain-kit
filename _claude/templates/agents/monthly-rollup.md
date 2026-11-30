# Monthly rollup

Kind: agent
Updated: YYYY-MM-DD
Runs: scheduled, on the 1st of every month at 05:00 UTC, as the routine "Second brain monthly rollup" on claude.ai/code/routines
Area: all
Max gap: 40 days

## What it is for

Once a month it shows the owner where the month went: which areas and projects were worked on and on how many days, what was decided, what was finished and what is still open, with a heat map of the month. It is written as a short text and built into one page, `rollups/YYYY-MM.html`, which is also published as a private artifact when this run can publish.

## What it does not do

- It does not measure hours. "Time spent" here means the days on which an area saw a chat, a decision or a finished task.
- It does not judge the month or the owner. It reports and points out.
- It does not open the private reflections in any `mirror/` folder or in `inner-journey/rollups/`. The inner path appears as a count of active days, never with content.
- It does not send or share anything. The published page is private to the owner.

## When it runs

On the 1st of each month, after the nightly agent. The window is the calendar month that just ended, named `YYYY-MM`.

## What it reads

| Kind | What |
|---|---|
| Files | The month's entries in `_claude/diary/`. Decision, insight and learning lines dated in the month, in every folder's `CLAUDE.md`, the inner path's insights excepted: those are counted, not quoted. Task lines: finished in the month, still open, past their date. The month's session notes, for their folder and one-line gist. The month's meeting records in `meetings/`: their summary and decisions, never the "How I showed up" block. `_claude/artifacts.md`, for pages published in the month. Last month's `rollups/YYYY-MM.md`, and only that one. Never a file under a `mirror/` folder or under `inner-journey/rollups/`. |
| Apps | None. |

## What it writes

- `rollups/YYYY-MM.md`, once per month.
- `rollups/YYYY-MM.html`, by running `python3 _claude/center.py rollup YYYY-MM`.
- One entry in `_claude/artifacts.md`, if the page was published.
- Its lines in `_claude/agents/runs.md`, and the flag file `_claude/.running-monthly-rollup` while it runs.

## Steps

1. Open the run as "Run log" below says: read your last lines, append `started`.
2. Create the empty file `_claude/.running-monthly-rollup`.
3. `git pull`. Read the root `CLAUDE.md`: its exclusion list is binding. If `rollups/YYYY-MM.md` exists, write no second one and go to step 6.
4. Gather the month from the sources above.
5. Write `rollups/YYYY-MM.md`, creating the folder `rollups/` if it is missing:

   ```markdown
   # <Month> <year>

   ## Summary

   Three to five sentences: what the month was about, in plain words.

   ## Highlights

   - What stood out, each with its area.

   ## Key decisions

   - YYYY-MM-DD · the decision, and its area or project.

   ## Insights

   - YYYY-MM-DD · an insight in the owner's words, and its area or project. Leave the heading out when there were none.

   ## Finished

   - What was completed, by area.

   ## Still open

   - What is past its date or has not moved all month.

   ## Next month

   - What is already dated for the month ahead.
   ```

   Use exactly these headings: the page is built from them. The numbers and the heat map are added by the script, so do not write them here.
6. Run `python3 _claude/center.py rollup YYYY-MM`. It writes `rollups/YYYY-MM.html` with the month's numbers and heat map and the text above.
7. If this run has the Artifact tool, publish `rollups/YYYY-MM.html` as a private page with the icon `calendar`, and add its entry to `_claude/artifacts.md`: `- [<Month> <year>, monthly rollup](<link>) · live · YYYY-MM-DD · rollup` with the summary line "Where the month went". If it cannot publish, say so in the run log: the page is still in `rollups/` and linked from the Center.
8. Run the checks under "Checks before finishing".
9. Append the closing line to the run log, remove `_claude/.running-monthly-rollup`, commit with the message `Monthly rollup YYYY-MM` and push.

## Checks before finishing

1. Every file written is one that "What it writes" allows.
2. No placeholder in angle brackets is left in anything written.
3. Nothing from the exclusion list in the root `CLAUDE.md` is in anything written, and nothing from a `mirror/` folder or from `inner-journey/rollups/`.
4. Every decision listed is a decision line that exists, with its date.
5. `rollups/YYYY-MM.html` exists and carries the month's name.

## Stop conditions

- The root `CLAUDE.md` is missing or says "Not set up yet": stop.
- The month holds nothing at all: write the text with every heading reading `Nothing this month.` and build the page.

## Limits

- It records and reports. It sends nothing and answers nobody.
- It never shares the published page, and never publishes anything but the month's page.
- It never widens what it reads or writes.
- Unattended, it never asks a question: it chooses the reading that writes less.

## Run log

The run log is `_claude/agents/runs.md`, one line per event, appended, never edited. The name in each line is this file's name without `.md`.

- **At the very start**, before reading anything: `- YYYY-MM-DDTHH:MMZ · monthly-rollup · started`
- **At the very end**, also when the run produced nothing: `- YYYY-MM-DDTHH:MMZ · monthly-rollup · ok · N decisions, N tasks finished, page built, published or not`
- **When a stop condition hits**: `- YYYY-MM-DDTHH:MMZ · monthly-rollup · stopped: <why, in one line> · <what was done before stopping>`

**Picking up after a failure.** Before starting, read your own last lines in the run log. If the last one is `started` with no `ok` or `stopped` after it, that run died: redo its work as part of this run, and say so in the `ok` line. If the last one is `stopped`, try again from the top; the reason may be gone. Work is always done so that doing it twice changes nothing: if the file for this period already exists, write no second one.

**What an agent never does to heal itself.** It never edits its own file or another agent's, never widens what it reads or writes, and never deletes to get unstuck. A fault that keeps coming back is a question for the owner, raised by the nightly agent in `_claude/REVIEW.md` with a proposed fix.

## Changes

| Date | Change | Why |
|---|---|---|
| YYYY-MM-DD | created from the kit's template | |
