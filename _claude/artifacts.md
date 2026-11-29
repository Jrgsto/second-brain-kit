# Artifacts

Updated: YYYY-MM-DD. Every page published from this brain, one entry each. The Center's Artifact library and the "Artifacts" block of each project are built from this file. A chat that publishes an artifact adds its entry here; the nightly job adds any artifact link it finds in a project file that is missing here.

Format, one entry per artifact, the summary on the next line, indented:

    - [Title](https://claude.ai/artifact/...) · area/project · live · 2026-11-29 · tag, tag · pinned
      One line on what the page is.

After the link, in any order and all optional: the area or `area/project` it belongs to, the status (`live`, `draft`, `archived`, or `delete` for one waiting to be deleted), the date it was last published, tags separated by commas, and `pinned` for the starred ones, which show first.

The star and the archive button in the Artifact library set `pinned` and `archived` here. Archiving hides an entry from the library's main view and keeps it in the list; the published page itself stays online until it is deleted on claude.ai.

The Delete button, shown on archived entries only, sets `delete`. The page is deleted in a chat, after a yes, and the entry is removed then. The nightly job adds the tag `missing` to an entry whose page no longer exists; deleting such an entry just removes its line.

## Entries

