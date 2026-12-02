# Dates

Updated: 2026-11-30. The method `/dates` follows: birthdays and other dates to remember, where they are kept, and their calendar events. It needs the `relationships/` area; without it, offer `/new-area relationships` first.

## The file

`relationships/dates.md`, one line per date, sorted by month and day:

```
- 03-14 · Anna · birthday · call in the morning · in calendar
- 06-02 · Tom and Lea · wedding anniversary
```

- `MM-DD`, then the name, then what it is, then optionally what the owner wants to do. A year of birth only if they say they want it kept.
- ` · in calendar` at the end means its yearly event exists. It is written only after the event was created, never before.
- Only the date and what to do. Nothing about the person's health, money or private life, and never a participant of a group the owner runs: the root `CLAUDE.md` is binding here as everywhere.

The Center shows what is within 7 days at the left of its header, as a calendar mark with their number and the nearest one by name, highlighted when it is today, and the morning summary lists the same under "Coming up".

## Adding or changing a date

1. Write or change the line. Ask only for what is missing: the day, or whose it is.
   If the person has no file in `relationships/people/` yet, create `people/<first-name>.md` with their name as the title and the line `About: Birthday on <day> <month>` (or what the date is), so they show under People in the Center. Later notes about them, a gift idea, something promised, go into that file. If the file exists, keep its `About:` line in step with the date.
2. The calendar event, only if the root `CLAUDE.md` under "Mail and calendar" says that events for dates may be created, and this chat has the calendar connector:
   - One event per date, repeating yearly on that day, at 09:00 for 15 minutes in the calendar's own time zone, titled `<Name>: <what it is>`, with what the owner wants to do in the description.
   - One reminder, a notification at the start of the event, so it arrives at 9:00.
   - The owner's personal calendar, the account named in the root file. Never another account. If this chat is connected to a different account, create nothing and say so.
   - Look first for an existing event with that title on that day; if there is one, do not create a second.
   - Then add ` · in calendar` to the line.
3. When a date changes, change its event; when a line is removed, ask before deleting the event.
4. If the root file does not allow it, or the connector is missing, say that the date is saved and has no calendar event.
5. `python3 _brain/system/center.py`, session note, commit and push.

## Dates written by hand

No scheduled run is involved. The Center compares the dates with today when it is opened, and an event is created when a date is added in a chat. A line someone typed into the file themselves has no ` · in calendar` yet: whenever this skill runs, and on "put the birthdays in my calendar", create the events for such lines as above and mark them.

## Showing

"Whose birthday is coming up?": read the file and answer with the next ones, nearest first. Never read anything else about the person into the answer.
