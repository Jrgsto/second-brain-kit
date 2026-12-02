# New area

Updated: 2026-11-29. The method `/new-area <name>` follows.

1. The folder is the name in lowercase, ASCII, hyphenated, no dates. If a folder with that name exists anywhere in the brain, stop and say so: names are unique across the whole brain.
2. If the person said what the area is for, that is its Purpose. Otherwise ask one question: what belongs here, and what does not? If it overlaps an existing area, say in both Purposes which one gets what.
3. Create `<folder>/CLAUDE.md` from `_brain/templates/area-CLAUDE.md`. Fill Digest, Purpose and `Updated:`. A `Group:` line under `Kind:` only if the person groups it with other areas.
4. Add the area to `_brain/INDEX.md`.
5. Run `python3 _brain/system/center.py` and `python3 _brain/system/check.py`, write the session note, commit and push.

Never create an area on your own initiative. Propose it; the person decides.
