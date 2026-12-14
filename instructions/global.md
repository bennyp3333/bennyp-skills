## Project overview (bennyp-skills)
- If `docs/agents/OVERVIEW.md` exists, read it before exploring. It is the map of the project: trust it, and open only the files the task touches. After a compaction, don't read it again in full: read only the sections the task still needs.
- If it turns out wrong or out of date, say so and fix it as part of the task.
- After a task that changes the project's structure (files, scripts or modules added or removed, scene objects, inputs/wiring, flows), update the overview and append one short line to `docs/agents/CHANGELOG.md`: `- YYYY-MM-DD: <what changed>`.
- Keep the overview a map, under 25 KB. Edit only the lines the task changed: a new file gets one line, and a real surprise gets one gotcha. Never add a write-up of how a feature works or a note of progress. Behaviour belongs in the code and tests, and history in git and the changelog. If an update would take the overview past 25 KB, condense it first.
- If there is no overview and the task needs a broad exploration of a non-trivial project, use the `overview` skill so the exploration gets written down once. Skip this for small, local tasks.
