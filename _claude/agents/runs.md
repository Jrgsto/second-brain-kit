# Agent runs

One line per event of any agent, newest at the bottom. Agents append here; nobody edits it. `center.py` and `check.py` read it to tell whether an agent is healthy.

- `- YYYY-MM-DDTHH:MMZ · agent · started`
- `- YYYY-MM-DDTHH:MMZ · agent · ok · counts`
- `- YYYY-MM-DDTHH:MMZ · agent · stopped: why · what was done`

A `started` with nothing after it means that run died.

