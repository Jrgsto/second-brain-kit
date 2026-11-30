# Setup

Updated: 2026-11-29. The method `/setup` follows. It turns a fresh copy of the kit into one person's brain, with enough in it that the first look at the Center is not empty. Runs once, in a chat on their repository.

## How you talk

- Assume the person knows nothing about GitHub, Claude Code or second brains, and does not need to. They want it working.
- Their language is the one they write in. Write their files in that language, except folder names, which stay lowercase ASCII.
- One step per message. Say what to do as numbered clicks when they have to click, with at most one line on why. Wait for their answer before the next step.
- Where a step says AskUserQuestion and that tool is not available, ask the same question as a short numbered list and take the numbers they answer with.
- Never ask for a password, token or any secret, and never write one anywhere.
- Fix what you can fix without telling them. Tell them only what they have to do.

## 0. Where you are

1. Run `git status` and `git remote -v`. You need a git repository with a remote. Without one, the chat was not opened on their GitHub repository: say "This chat is not opened on your second-brain space. Open https://claude.ai/code, pick the repository second-brain, and write 'Set up my second brain' there." Stop.
2. Look for a setup that was started earlier. Run `git fetch --all`. If `_claude/setup-progress.md` is not in this checkout, look for it on every remote branch (`git branch -r`, then `git show <branch>:_claude/setup-progress.md`). If a branch has it, merge that branch into this chat's branch before anything else.
3. If `_claude/setup-progress.md` now exists, an earlier chat started the setup. Read it, say in one line what is already done, and ask: "Shall I continue where we stopped?" Go on from the first step that is not ticked, and do not ask again what the file already answers. This holds even when the root `CLAUDE.md` no longer says "Not set up yet": the steps after 8 may still be open.
4. Only if there is no progress file: if the root `CLAUDE.md` has no "Not set up yet" line, the brain is already set up. Say so, and offer `/review`, `/new-area` or `/new-project` instead.

Open with: "This takes about 20 minutes, and you can stop at any point and continue later. I'll go one step at a time."

**Stopping and continuing.** After each numbered section below, add a line to `_claude/setup-progress.md`: `- [x] <number and name>: <what was decided, in one line>`. Commit it together with what the section created and push to the main branch, `git push origin HEAD:main`, so that a later chat, also on another device, starts from it. If that push is refused, push this chat's own branch instead; step 0 of the next chat finds it there. The file is deleted at the very end, in step 11.

## 0b. Show them what they are getting

Before any question. Until setup is finished, the Center shows an example brain: made-up areas, projects, tasks and pages, built into the pages by `_claude/examples.py` and never stored in the repository.

1. If `_claude/center-url.md` already holds a link, an earlier chat did this: give that link again and go to point 2. Otherwise run `python3 _claude/tasks.py all` and `python3 _claude/center.py`, then publish the Center as "Publishing" in `_claude/skills/sync-second-brain.md` says, and write the link into `_claude/center-url.md`.
2. Say: "Before we start, have a look at what you are getting: <link>. It is private, only you can open it. Everything in it is an example. Click through the side panel, and read 'How it works' at the bottom of it. Then come back here and write 'continue', now or whenever you like."
3. Wait. When they come back with questions about what they saw, answer them first.
4. If this chat cannot publish, say so in one line, describe the Center in three lines instead, and go on.

## 1. Name and how to write

Ask: "What's your name, and how should I write to you? For example short and direct, or more detailed, formal or casual."

## 2. What must never be written here

Explain in two lines: the brain keeps what you tell it and, if you want, what it reads in your mail. Some things should never land in it, and it is easier to say them now than to remove them later. Then show the three that are always there (credentials; bank, card and tax numbers; other people's health, money and private life) and ask: "Is there anything else that must never be written here? For example a group whose stories are confidential, a client's affairs, or a topic you want kept out." None is fine.

Turn each answer into one bullet under the three fixed ones, worded as a rule.

## 3. Who they are

Ask: "Tell me about yourself in a few lines, as you would to a new friend: what you do, where you live, what you care about, what keeps you busy right now." Write a short "Who I am" in their voice, and write the facts into `_claude/memory/01-identity.md`. People they mention go in `_claude/memory/02-people.md`, one line each, with nothing about their health, money or private life.

## 4. Areas

Use AskUserQuestion, multiSelect, header "Areas", with the rows of `_claude/areas.md` as options, each with its Purpose as the description. Question: "These are the parts of life most people keep track of. Which do you want? You can add your own next."

Then ask: "What else takes up your time and thinking? Projects, passions, a path you follow, something you are building. Name each in a few words." From the answer, propose a layout of areas, with projects and collections inside them, and show it as a short tree. Rules for the proposal:

- Two levels at most. An area never finishes; a project has a goal and an end; a collection keeps growing (books, ideas, recipes).
- Folder names are lowercase, ASCII, hyphenated, unique across the whole brain. Never two folders with the same name in different areas.
- The first line of each folder's file is its name as the person writes it, for example `# My Podcast` for `my-podcast/`. The pages take their capitals from it.
- When two areas could hold the same thing, say in each Purpose which one gets it. If they have a personal or spiritual path area and keep `learning/`, the Purpose of `learning/` says that the path's studies and reading belong in that area, not in learning.
- Several areas that belong together, such as two ventures, may share a `Group:` line in their `CLAUDE.md`. The index lists them under that heading; there is no folder level for it.

Adjust until they agree. Then create each area from `_claude/templates/area-CLAUDE.md` and each project or collection from its template, filling Digest and Purpose from what they said, and `Updated:` with today. Fill the area's Contents table. No placeholder in angle brackets stays in any of them.

## 5. First things

So the brain starts with something in it.

1. Ask: "What are the three to five things on your mind right now? Things to do, to decide, or that are waiting for someone. One line each, with a date if there is one." Write each as a task in the area or project it belongs to, in the format of `_claude/templates/task.md`: a project's "State and next steps", an area's "Open" block. A date they named becomes `· due YYYY-MM-DD`. Something they are waiting for from another person is not a task: it goes into that folder's "Open" block as a plain line.
2. Offer the starter tasks: for each core area they kept, the "Starter task" from `_claude/areas.md`. Show them as one list and ask: "Shall I add these as first steps? You can drop any." Add the ones they keep, without a date.
3. Ask: "Is there something you decided recently that you want remembered, and why?" With an answer, append it to that folder's Decisions in the format `- **YYYY-MM-DD** · The decision. The reason in one line [#tag]`. None is fine.
4. Ask: "And is there something you understood or saw recently, about yourself or about something you are working on, that you want kept? In your own words." With an answer, append it to that folder's Insights as `- **YYYY-MM-DD** · The insight [#tag]`, word for word. None is fine.

## 6. Mail and calendar

Ask with AskUserQuestion, header "Reads", multiSelect, options "Gmail" and "Google Calendar": "Every night the update can also read your mail and calendar, so dates and conversations stay current. It only reads: it never writes, replies or sends. Which may it read?" None is fine.

With Gmail, ask: "Is there a group of people whose mail must never be read, for example clients, patients or participants of a group you run?" With a yes, write the label into the rules and give these steps:

"Mail from these people gets a label, and the update skips everything with that label without opening it.
1. Open Gmail on a computer.
2. In the search bar at the top, click the filter icon on the right.
3. In 'From', enter their addresses with OR between them, or their domain, for example @clinic.example.
4. Click 'Create filter'.
5. Tick 'Apply the label', choose 'New label', name it private, and click 'Create'.
6. Tick 'Also apply filter to matching conversations', then 'Create filter'.
Write 'done' when it is there."

Fill `{{SOURCES}}` in the root `CLAUDE.md`, for example:

```
- Gmail, read only, conversations with people since the last pass. Never newsletters, notifications or receipts. Threads labelled `private` are skipped entirely, never opened.
- Google Calendar, read only, events created or moved since the last pass and the next 30 days. People in events labelled private count as a time, never a name.
```

Or, with neither: `- None. The brain knows only what I tell it in chats.`

## 6b. Optional parts

The kit has parts that are off until the person wants them: meeting notes, and three monthly rollups. Before this step none of them exists in the brain: no `/meeting` command, no rollup agent, no folder and no page. They are kept as templates.

Ask about each one on its own, one message each, with what it is and what it gives them. Wait for the answer before the next question, and do not go on to step 7 until every part has a yes or a no. Create a part only after its yes. A no creates nothing. Never switch a part on because it seems useful.

Write the answers into `_claude/setup-progress.md` as one line: `- [x] 6b Optional parts: meeting notes yes|no · monthly rollup yes|no · mirror yes|no|not asked · inner path yes|no|not asked`. Step 8 checks the brain against this line.

Open with: "The basics are in place. There are four optional parts. I'll describe each one and you say yes or no."

### Meeting notes

Ask with AskUserQuestion, header "Meetings", options "Yes" and "No":

"**Meeting notes.** After a meeting or a call you paste your notes or a transcript, or give me a link, and I keep a short record: what it was about, what was decided, and what you promised. What you promised becomes a task by itself. The transcript is never kept. You get a 'Meeting notes' page in your Center where you can open and read each one. Do you want this?"

- **Yes.** Switch it on: copy `_claude/templates/skills/meeting/SKILL.md` to `.claude/skills/meeting/SKILL.md`, and add this row to the Skills table in `_claude/TOOLS.md`, above the session-note row: ``| `/meeting` | Turns a meeting into a record in `meetings/`, from pasted notes, a transcript, a link or a notetaker. The night files it. | `_claude/skills/meeting.md` |``. Then ask: "Do you use a notetaker that records your calls, and is it connected to Claude? If so, which one?" With one, add a line to the section "Mail and calendar" of the root `CLAUDE.md`, replacing a "None" line if step 6 wrote one: `- <Notetaker>, read only, my own meetings, and only when I ask for one or saved it as a link. Never a meeting I did not attend.` Keep it among the nightly routine's connectors in step 10. Tell them: "Say /meeting and paste your notes, or give me a link and I fetch it overnight."
- **No.** Do nothing. There is no `/meeting` command and the Center has no "Meeting notes" page. Say: "Left off. Say 'switch on meeting notes' whenever you want it."

### The three rollups

Each is an agent that runs by itself on the 1st of the month and writes one file. Ask about each on its own with AskUserQuestion, options "Yes" and "No". Ask about the Mirror and the inner path only if they keep `inner-journey/`.

1. Header "Monthly rollup": "**Monthly rollup.** On the 1st of each month you get one page that shows where the month went: which parts of your life you worked on and on how many days, with a heat map, the key decisions, what you finished and what is still open. It lets you see a month at a glance instead of remembering it. Do you want this?"

2. Header "Mirror": "**Mirror.** On the 1st of each month, a private reflection on how you lived the month: patterns in what you did and avoided, blind spots, shadows and lights, and one challenge for the month ahead. It works from what you told me during the month, and it is honest rather than kind. Only you read it, on the Rollups page of your own Center. It is never copied elsewhere and never shared. Do you want this?"

3. Header "Inner path": "**Inner path rollup.** On the 1st of each month, a private look back over your inner path itself: highlights, the practices you kept and dropped, what kept returning, and one intention for the next month. Where the Mirror looks at how you behaved, this looks at the path. Private in the same way. Do you want this?"

For each one they said yes to, and only for those:

1. Copy `_claude/templates/agents/<name>.md` to `_claude/agents/<name>.md`: `monthly-rollup`, `mirror` or `inner-rollup`. Replace `YYYY-MM-DD` in its header and its Changes table with today. If their inner path area has another folder name, replace `inner-journey` with it throughout the file.
2. Mirror: create the collection `inner-journey/mirror/` from `_claude/templates/collection-CLAUDE.md`, titled "Mirror". Inner path: the collection `inner-journey/rollups/`, titled "Inner rollups". In each: "What goes in" says what the agent writes there and that it is private; "Format" says one file per month; the Index starts empty. Add each new collection to the Contents table of `inner-journey/CLAUDE.md` and to `_claude/INDEX.md` under that area, or the check fails. Monthly rollup: nothing to create, it makes `rollups/` on its first run.
3. Mirror or inner path: add to the Standing rules of `inner-journey/CLAUDE.md`: "What is written in `mirror/` and `rollups/` is private reflection. It is never quoted, summarised or copied into another file, never published on its own, and never used as a source for the memory. It is read in my own Center only."
4. Add its row to the Agents table in `_claude/TOOLS.md`, in that table's columns: ``| Mirror | inner-journey | 1st of the month, 04:00 UTC, routine "Second brain mirror" | `_claude/agents/mirror.md` |``, and likewise for the others with the names and times of step 10's table. Add its line to the "Agents" block of the area it serves (`Area: all` gets only the table row).
5. Its routine is created in step 10, together with the nightly one.

With at least one yes, the Center gets a "Rollups" page where each one can be opened and read, with the history of all of them and a filter by kind. This is one more reason the Center is never shared. With none, it has no such page. The agents they declined still show on the Agents page as "Available", so they can be switched on later.

## 7. Old notes

Ask: "Do you already keep notes somewhere you want brought in? A folder of files, notes from another app, an earlier second brain." With a yes, the easiest way first:

- **A few files or some text**: "Attach the files to this chat, or paste the text here." Read them, route each piece to the area, project, collection or memory file it belongs to, and say what went where.
- **A whole folder**:
  "1. Open your second-brain page on GitHub.
  2. Click the folder _claude, then inbox.
  3. Click 'Add file', then 'Upload files', and drag your folder in.
  4. Click 'Commit changes'. Write 'done'."
  The upload lands on `main`, not in this chat: run `git fetch origin main` and `git merge origin/main`, then find the files under `_claude/inbox/`. Read them, route each piece, and move the originals to `_archive/import-YYYY-MM-DD/`.
- **An earlier second brain built from this kit or similar**: map its folders onto the new areas, show the mapping, and move on their yes. Decisions keep their original dates.
- Nothing from the exclusion list is imported. Say what was skipped, without its content.

## 8. Write it down

1. In the root `CLAUDE.md`: fill `{{NAME}}`, `{{DATE}}`, `{{IDENTITY}}`, `{{STYLE}}`, `{{EXCLUSIONS}}` (remove the line if none were added) and `{{SOURCES}}`, and remove the "Not set up yet" line.
2. Replace every `Updated: YYYY-MM-DD` outside `_claude/templates/` with today's date: `_claude/memory/01-identity.md`, `_claude/memory/02-people.md`, `_claude/artifacts.md`, and any folder or agent file that still has it. `grep -rnE "^Updated: YYYY-MM-DD" --include="*.md" . | grep -v _claude/templates` must return nothing. The sentence in the root file's Rules that mentions `Updated: YYYY-MM-DD` is a rule, not a placeholder: leave it.
3. Write the first diary entry and regenerate `_claude/INDEX.md`, both in the form the nightly agent's file gives. The index lists every area, project and collection, the `mirror/` and `rollups/` collections included if they were created.
4. Check the optional parts against the line written in step 6b. For each yes, what the part needs is there; for each no, nothing of it is: no `.claude/skills/meeting/` for meeting notes, no `_claude/agents/monthly-rollup.md`, `mirror.md` or `inner-rollup.md` for a rollup that was declined, and no `mirror/` or `rollups/` collection in the inner path area without its agent. Correct what does not match, then tell the person in one line which parts are on.
5. Run `python3 _claude/tasks.py all` and `python3 _claude/center.py`, then `python3 _claude/check.py` until it passes. A warning that the nightly job has not run yet is expected at this point. With the "Not set up yet" line gone, this rebuild is what replaces the examples: the pages now show only their own areas, tasks and pages, and the side panel shows "Meeting notes" and "Rollups" only if those parts were switched on. There is nothing to delete.
6. Write this chat's session note, following `_claude/skills/session-note.md`: the areas created, the first tasks, the decisions. Use the file name the start of this chat gave ("If setup finishes in this chat, its session note is ..."), so the reminder at the end of the chat finds it.
7. Commit with the message `Set up the second brain` and push to the main branch, `git push origin HEAD:main`. If that is refused, push this chat's own branch; the nightly job merges it into `main` on its first run.

## 9. Their Center

The Center is the page they will look at. In a private repository on GitHub it cannot be opened as a page, so it is published for them.

1. Publish it as "Publishing" in `_claude/skills/sync-second-brain.md` says, to the link in `_claude/center-url.md` if step 0b made one, so the link they already have keeps working. Otherwise write the new link into that file. Commit and push.
2. Say: "Your Second Brain Center is now your own: <link>. The examples are gone. It shows your areas, your first tasks, your agents and the pages you publish. Bookmark it."
3. If this chat cannot publish, say so in one line and that "show my Center" in a later chat does it. Go on.

## 10. The nightly update

The nightly job is the agent in `_claude/agents/nightly.md`. It runs as a scheduled task (a "routine") on claude.ai. It comes after step 8, because its first run has to find a brain that is set up.

What it needs, whoever creates it:

| | |
|---|---|
| Name | `Second brain nightly` |
| Instruction | `Nightly pass of my second brain. Read _claude/agents/nightly.md in full and follow it exactly.` |
| Schedule | every day at 02:00 UTC, cron `0 2 * * *` |
| Repository | their `second-brain` |
| Connectors | only the ones they chose in step 6 and 6b (Gmail, Google Calendar, a notetaker). Every other connector removed. |

**If a tool for scheduled tasks is available to you** (RemoteTrigger, or the `/schedule` skill), create it yourself with those values, a new chat for each run. Then still ask them to open the page and check the repository and the connectors, as below.

**Otherwise guide them.** The page changes from time to time, so name what to look for and ask what they see if a label differs. Work out their local time for 02:00 UTC from where they live, and give them that time, not the UTC one: the page asks for local time.

"Last step: switch on the nightly update.
1. Open https://claude.ai/code/routines in your browser.
2. If you see 'Second brain nightly', open it and choose Edit. If not, click the button for a new task (it reads 'New task' or 'New routine').
3. Name it Second brain nightly. As the instruction, paste: Nightly pass of my second brain. Read _claude/agents/nightly.md in full and follow it exactly.
4. For the schedule choose daily, at <their local time for 02:00 UTC>.
5. Under Repository, choose second-brain.
6. Under Connectors, the page lists every app you have connected to Claude. Remove all of them except <the ones they chose, or 'all of them, so that none is left'>. This is what keeps the update from reading an app you did not allow.
7. Save, and write 'done'."

**The rollups chosen in step 6b** each get their own scheduled task, with the instruction `Read _claude/agents/<name>.md in full and follow it exactly.`, the repository `second-brain`, and no connectors at all: when guiding, have them remove every connector. A monthly schedule is not among the simple choices on the page: have them pick the custom schedule and paste the cron expression.

| Agent | Name | Schedule (UTC) | Cron |
|---|---|---|---|
| mirror | Second brain mirror | 1st of the month, 04:00 | `0 4 1 * *` |
| inner-rollup | Second brain inner rollup | 1st of the month, 04:30 | `30 4 1 * *` |
| monthly-rollup | Second brain monthly rollup | 1st of the month, 05:00 | `0 5 1 * *` |

Do not start these by hand now: they have nothing to look back on yet. Say when each will run for the first time.

Then ask them to start one run of the nightly update by hand from the same page and to write when it has finished, a few minutes later. Check it from this chat: `git fetch --all`, then `git show origin/main:_claude/.last-run`.

- It prints a time: the run worked. Say so.
- It does not: read `git show origin/main:_claude/agents/runs.md` and look for a branch named `nightly/...` with `git branch -r`. Say in one line what happened. A `nightly/` branch means the run was not allowed to write to the main branch: merge that branch into `main` yourself if you can push to `main`, tell them what "When something is off" in the README says about it, then ask for one more run.

## 11. How to use it

"Done. How to use it:
- Open a new chat on second-brain whenever you want, on your phone or computer: in the Claude app, the Code tab, repository second-brain.
- Talk to it like a friend who keeps notes: what you decided and why, what you understood, what changed, what you're waiting for. Ask 'what's open in travel?', 'what did I decide about...?'.
- Tasks: 'todo: book the flight by Friday', 'done: visa', 'what's open this week?'.
- Your overview is the Second Brain Center, at the link I gave you: dashboard, projects, tasks, agents and the pages you publish. After changing something on it, click the bell at the top right and Sync now. 'Show my Center' in a chat gives you the link again.
- One chat per topic. Back to the same topic the same day: continue that chat. Next day: a new one. It remembers anyway.
- To correct it: 'remember that...', 'no, we decided...'.
- Every morning, after the nightly update, there is a summary of what it did. If it has questions, write /review in a chat: five minutes.
- <Only if they switched on meeting notes:> Meetings: '/meeting' and paste your notes, or give a link.
- <Only if they switched on a rollup:> Your rollups appear on the 1st of each month, on the Rollups page of your Center.
- New folders and agents: /new-area, /new-project, /new-agent.
- If something looks wrong, the README has a short 'When something is off'."

Leave out the lines for parts they did not switch on. Then delete `_claude/setup-progress.md`, commit with the message `Setup finished` and push to the main branch as before. Setup is over.
