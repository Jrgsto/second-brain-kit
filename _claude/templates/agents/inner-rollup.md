# Inner rollup

Kind: agent
Updated: YYYY-MM-DD
Runs: scheduled, on the 1st of every month at 04:30 UTC, after the Mirror, as the routine "Second brain inner rollup" on claude.ai/code/routines
Area: inner-journey
Max gap: 40 days

## What it is for

Once a month it looks back over the owner's inner path: what the month held, what kept returning, which challenges were taken up, what opened and what stayed closed. It is drawn from the month's Mirror review, if the Mirror is switched on, and from what was written in `inner-journey/` during the month. The Mirror looks at how the owner behaved; this looks at the path itself. The reader is the owner and nobody else.

## What it does not do

- It does not add findings of its own about the owner's behaviour. It gathers what the month's review and notes already say, and shows the line through them.
- It does not judge character, diagnose, or use the language of therapy.
- It does not say anything about another person.
- It does not feed the memory, and it does not publish, send or share anything.

## When it runs

On the 1st of each month, after the nightly agent. The window is the calendar month that just ended, named `YYYY-MM`.

## What it reads

| Kind | What |
|---|---|
| Files | The Mirror review of the month in `inner-journey/mirror/`, if there is one. Every file in `inner-journey/` changed during the month. The month's session notes that name `inner-journey` as their folder, and the month's diary entries. Decision, insight and learning lines dated in the month in `inner-journey/` and its folders: the insights are its main source. Last month's rollup in `inner-journey/rollups/`, and only that one. |
| Apps | None. |

## What it writes

- `inner-journey/rollups/YYYY-MM.md`, once per month, whole.
- One line in the Index of `inner-journey/rollups/CLAUDE.md`.
- Its lines in `_claude/agents/runs.md`, and the flag file `_claude/.running-inner-rollup` while it runs.

## Steps

1. Open the run as "Run log" below says: read your last lines, append `started`.
2. Create the empty file `_claude/.running-inner-rollup`.
3. `git pull`. Read the root `CLAUDE.md`: its exclusion list is binding. If `inner-journey/rollups/YYYY-MM.md` exists, write no second one and go to step 7.
4. Read the month's sources. Read last month's rollup for the intention it named.
5. Write the rollup:

   ```markdown
   # Inner path · YYYY-MM

   <Month> <year>. N notes, N entries in inner-journey, with or without the month's Mirror review.

   ## The month in a few lines

   ## Highlights

   What stood out, each with its day.

   ## Insights of the month

   The insights written down this month, in the owner's own words, each with its day. Quoted, not retold.

   ## What kept returning

   Themes that came up again and again in the notes, and patterns the Mirror named, and whether they loosened, held or grew.

   ## The month's challenge

   The challenge the Mirror set, and what came of it. Leave the heading out when the Mirror is not switched on.

   ## Shadows and lights

   ## Practices

   What was practised, what was kept up and what fell away, as the notes and tasks show.

   ## Last month's intention

   What became of it. "No previous rollup" on the first run.

   ## Carried into next month

   Open questions, and one intention proposed for the month ahead, marked as a proposal.

   ## Sources
   ```

   Every point names the review, note or day it rests on. A heading with nothing under it reads `Nothing this month.`
6. Add the Index line to `inner-journey/rollups/CLAUDE.md`: `- [YYYY-MM](YYYY-MM.md) · <Month> <year>`.
7. Run the checks under "Checks before finishing".
8. Append the closing line to the run log, remove `_claude/.running-inner-rollup`, commit with the message `Inner rollup YYYY-MM` and push. The commit message and the run log never carry a finding.

## Checks before finishing

1. Every file written is one that "What it writes" allows.
2. No placeholder in angle brackets is left in anything written.
3. Nothing from the exclusion list in the root `CLAUDE.md` is in anything written.
4. Every point names what it rests on, and nothing appears that no source says.
5. No sentence is about another person's feelings or character. No diagnosis, no therapy term.
6. The intention for next month is one thing and is marked as a proposal.

## Stop conditions

- The root `CLAUDE.md` is missing or says "Not set up yet", or there is no `inner-journey/rollups/` folder: stop.
- The month holds no Mirror review and nothing written in `inner-journey/`: write the rollup with its header and every heading reading `Nothing this month.`

## Limits

- Its rollups are private, like the Mirror's reviews: never published on their own, never quoted or summarised into another file, never a source for the memory or for another agent. The owner reads them in their own Center, on the Rollups page; the Center is never shared.
- It records and reflects. It sends nothing and answers nobody.
- It never widens what it reads or writes.
- Unattended, it never asks a question: it chooses the reading that claims less.

## Run log

The run log is `_claude/agents/runs.md`, one line per event, appended, never edited. The name in each line is this file's name without `.md`.

- **At the very start**, before reading anything: `- YYYY-MM-DDTHH:MMZ · inner-rollup · started`
- **At the very end**, also when the run produced nothing: `- YYYY-MM-DDTHH:MMZ · inner-rollup · ok · N reviews, N notes read, rollup written or not`
- **When a stop condition hits**: `- YYYY-MM-DDTHH:MMZ · inner-rollup · stopped: <why, in one line> · <what was done before stopping>`

**Picking up after a failure.** Before starting, read your own last lines in the run log. If the last one is `started` with no `ok` or `stopped` after it, that run died: redo its work as part of this run, and say so in the `ok` line. If the last one is `stopped`, try again from the top; the reason may be gone. Work is always done so that doing it twice changes nothing: if the file for this period already exists, write no second one.

**What an agent never does to heal itself.** It never edits its own file or another agent's, never widens what it reads or writes, and never deletes to get unstuck. A fault that keeps coming back is a question for the owner, raised by the nightly agent in `_claude/REVIEW.md` with a proposed fix.

## Changes

| Date | Change | Why |
|---|---|---|
| YYYY-MM-DD | created from the kit's template | |
