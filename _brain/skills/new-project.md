# New project or collection

Updated: 2026-11-29. The method `/new-project <area>/<name>` follows. Collections are made the same way.

1. The area must exist. If it does not, offer `/new-area` first.
2. Project or collection? A project has a goal and an end; a collection keeps growing. If it is unclear, ask.
3. The folder name is lowercase, ASCII, hyphenated, no dates, and unique across the whole brain. If it exists anywhere, stop and say so.
4. Ask nothing you can infer. With only a name, ask one question: what is it and why now.
5. Create `<area>/<folder>/CLAUDE.md` from `_brain/templates/project-CLAUDE.md` or `collection-CLAUDE.md`. Fill what you know, dated. Keep every heading, even empty: the check looks for them.
6. Add a row to the area's Contents table and to `_brain/INDEX.md`.
7. Run `python3 _brain/system/center.py` and `python3 _brain/system/check.py`, write the session note, commit and push.

A collection has four blocks: Digest, What goes in, Format, Index. After them it may carry `## Decisions`, `## Insights` and `## Open`, the last for its tasks, written like a project's. To turn a project into a collection, keep its dated decisions and its task lines word for word and fold the rest into the four blocks.

Never a third level: a project that grows gets more files, not sub-folders with their own `CLAUDE.md`. A thread that ends within a week is not a project; it is a note.
