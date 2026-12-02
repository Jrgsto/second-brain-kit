# Second brain kit

A personal memory for Claude. You talk to Claude on your phone or computer as you would to a friend who keeps notes: what you decided, what changed, what you are waiting for. Every night Claude files it, together with your mail and calendar if you want, into a set of folders that are yours. The next day it knows.

Everything lives in a private space on GitHub that only you can see. Nothing is shared, and nothing is sent to anyone.

You look at it through one page, the Second Brain Center. Its side panel holds a dashboard, your projects as folders, the task board, the agents with their status, a library of the pages you published, the skills, and a one-page picture of how it all works. The setup publishes it as a private page and gives you the link.

## Start here

Four steps, about 20 minutes, no technical knowledge needed. The same steps on one page to print or pass on: [start-guide.pdf](start-guide.pdf).

You need a [paid Claude plan](https://claude.com/pricing) (Pro or Max), a GitHub account (free; step 1 creates it) and, for these first steps only, a browser on a computer. Afterwards your phone works just as well.

1. **Create a GitHub account** at https://github.com/signup. Already have one? Skip this. GitHub is a service that stores files; your brain lives there, in a space only you can see.
2. **Make your own copy.** On this page, click the green **Use this template** button, then **Create a new repository**. Name it `second-brain`, choose **Private**, and click **Create repository**.
3. **Connect Claude.** Open https://claude.ai/code. When asked, click **Authorize**, choose **Only select repositories**, pick `second-brain`, and click **Install**. If it suggests an environment, confirm it.
4. **Say the sentence.** Still at https://claude.ai/code, with `second-brain` selected under the message box, write: *Set up my second brain*

That is all. From here Claude leads you, one question at a time, in your own language. It has to be a chat on that repository: a normal Claude chat cannot reach your brain.

What the setup does, one step at a time:

- It gives you a link to the Center filled with examples, so you can look around and read how it works first.
- It asks who you are, what must never be written down, and which parts of your life you want to keep track of.
- It asks about four optional parts, one by one, and adds only the ones you say yes to: meeting notes, a monthly rollup, a private monthly mirror, and a private look back over your inner path.
- It asks whether the nightly update may read your mail and calendar. It only ever reads.
- It switches on the nightly update. For that it asks you for a few clicks on claude.ai.

You can stop at any point and continue in a later chat. When it is done, the examples are replaced by your own.

After that, open a new chat on `second-brain` whenever you want to think something through, plan, or tell it what happened. In the Claude app on your phone it is the Code tab, repository `second-brain`.

## Daily use

- **Talk.** "We decided...", "remember that...", "what did I plan for...?", "what is open in travel?".
- **Tasks.** "todo: book the flight by Friday", "what's open this week?", "done: visa".
- **The Center.** Open the link the setup gave you, or say "show my Center" in a chat. On it you can move tasks, add one, and star, archive or delete the pages you published. What you change there is counted by the bell at the top right; open it and click **Sync now** to write it into your files. The nightly update does the same by itself.
- **Mornings.** The nightly update leaves a summary of what it did. If it has questions, write `/review` in a chat: five minutes.
- **Optional parts.** If you switched them on: `/meeting` turns pasted notes, a transcript or a link into a meeting record, and what you promised becomes a task. The rollups arrive on the 1st of each month, on the Rollups page of your Center. To add one later, say "switch on meeting notes" or "add the monthly rollup".
- **Reading what is in a folder.** In the Center, the Content card of a project or collection opens a reader over the page: the pieces listed on the left, the chosen one on the right. It builds itself from the files. `Reader: off` in a folder's `CLAUDE.md` switches it off, `Reader: without drafts` trims it.
- **Updates.** Say "/update" or "is there a new version of the kit?". Claude shows what would change, asks, and replaces only the kit's own files: the pages, the skills, the scripts. Nothing you wrote is touched, and one `git revert` undoes it. The same command switches an optional part on later.
- **New things.** `/new-area`, `/new-project`, `/new-agent` create a folder or an agent from the templates.

Only chats opened on your `second-brain` repository reach your memory. A normal Claude chat does not.

## What is inside

```
CLAUDE.md          who you are, what must never be written here, the rules
.claude/           for Claude itself: one signpost per command. You can ignore it
<your areas>/      health, travel, learning, ... and your own themes
second-brain-center.html          the Center, built from everything below
second-brain-kit-design.html      the "How it works" page
_claude/
  memory/          facts that hold over time
  diary/           what happened, by day
  inbox/           one note per chat, filed every night
  skills/          how setup, tasks, syncing, review and new folders work
  agents/          the nightly job, and any agent you add
  templates/       area, project, collection, agent, task, and the pages' look
  areas.md         the areas the setup offers, with a starter task each
  artifacts.md     every page you published, with its project
  TODO.md          every open task, by date
  task-management-board.html       the same tasks as a board
  MORNING.md       what last night's update did
  REVIEW.md        questions it needs you for
  tasks.py         builds the task list and the board
  center.py        builds the Center, and writes changes made on it into the files
  examples.py      the example brain the pages show until setup is done
  check.py         checks that everything is wired correctly
  hooks/           what runs when a chat starts and ends
meetings/          one record per meeting, once you use /meeting
rollups/           the monthly rollup's pages, once you switch it on
_archive/          finished projects
```

Two folders have almost the same name. `.claude/` is for Claude: it is where the program looks to learn which commands exist, and each file in it only points to the method in `_claude/`. `_claude/` is for you: the methods, the agents, the memory, everything worth reading or changing.

Every file is plain text. You can read and edit all of it in any editor.

## When something is off

- **No morning summary.** Open https://claude.ai/code/routines, click "Second brain nightly" and look at its last run. Then say in a chat on your second brain: "the nightly update did not run, find out why". The Center's Agents page shows the same.
- **The nightly update says it could not write to the main branch.** It then leaves its work on a branch named `nightly/...`, and nothing is lost. Say in a chat on your second brain: "merge the nightly branch into main". If it happens every night, the routine is not allowed to write to the main branch: check the routine's and the repository's settings for a rule that protects `main`.
- **The bell keeps showing changes after a sync.** Reload the page. If they are still there, say "/sync-second-brain" in a chat.
- **Sync now opens a chat that does not know what to do.** That chat is not on your `second-brain` repository, or you are signed in to another Claude account. Open a chat on `second-brain` and paste: the changes were copied when you clicked.
- **Claude keeps asking for a "session note".** That is the short summary each chat leaves for the night. Say "write it" and it stops.
- **Something looks wrong in the files.** Say "check my second brain" in a chat. It runs the wiring check and fixes what it can.
- **The files on your computer are behind.** A chat on your computer fetches the latest files when it starts. Outside a chat, run `git pull` in the folder.

## Licence

The kit is under the MIT licence: use it, change it, share it, and keep the licence text with it. It comes without warranty. The short poems behind "Nurture your ♥" in the Center are not part of that: they are the author's own and stay his. See `LICENSE` and `NOTICE.md`.
