---
name: overview
description: Build or refresh docs/agents/OVERVIEW.md, the persistent map of a project (purpose, structure or scene hierarchy, scripts and their wiring, flow, dependencies, gotchas) that new sessions read instead of re-exploring. Use when a non-trivial project has no overview and the task needs a broad exploration, when the overview is stale or wrong, or when the user asks to build, refresh, update or verify the overview.
---

# Overview

Maintains two files under the project root:

- `docs/agents/OVERVIEW.md`: the map. Shape: [OVERVIEW-TEMPLATE.md](OVERVIEW-TEMPLATE.md).
- `docs/agents/CHANGELOG.md`: one dated line per structural change, `- YYYY-MM-DD: <what changed>`.

The project root is the working directory. For Lens Studio it is the folder holding the `*.esproj`. When a repo holds several Lens Studio projects, each gets its own `docs/agents/`.

Supporting files are in `${CLAUDE_SKILL_DIR}`.

If you started this skill on your own rather than from `/overview`, first tell the user in one line that you're building (or refreshing) the project overview.

## Pick the mode

- `docs/agents/OVERVIEW.md` is missing: **Build**.
- It exists: **Refresh**, unless the user asked for a rebuild.
- There is a `*.esproj` in the root: read [LENS-STUDIO.md](LENS-STUDIO.md) before exploring.

## Build

1. **Read existing docs first.** That means the README, docs folders, and the git-root README when the project sits in a subfolder of the repo.
2. **Explore the whole project once.** Cover entry points, source files, config, dependencies and, for Lens Studio, the scene hierarchy and script wiring. Skip generated, cache and vendor folders.
3. **Ask the user what the code can't tell you.** Usually that's purpose, client/campaign (is it an ads lens?) and the intended user flow. Put a few targeted questions in one message, and skip any the docs already answer.
4. **Write `docs/agents/OVERVIEW.md`** following the template and the writing rules below.
5. **Create `docs/agents/CHANGELOG.md`:**
   ```markdown
   # Changelog
   - YYYY-MM-DD: Overview created
   ```
6. **Tell the user the files are ready and worth committing,** so other people's agents find them too.

## Refresh

1. Read `OVERVIEW.md`.
2. Take a cheap inventory of the project as it is now: the list of source/script files and, for Lens Studio, the hierarchy (MCP dump or offline parser). Don't re-read every file.
3. Diff the inventory against what the overview claims: files or scripts added, removed or moved; hierarchy changes; inputs rewired; flow changes. Open individual files only where the diff shows a change.
4. Fix what's stale and set `Last verified:` to today. Append one changelog line summarizing the changes, or `- YYYY-MM-DD: Verified, no changes`.
5. Tell the user in a few lines what was out of date.

## Writing rules

- **A map, not documentation.** Aim for 100–200 lines.
- **Summarize, don't paste code.** Use project-relative paths so the next agent can jump straight to a file.
- **What and where, not line by line.** Name the key inputs, events and APIs, not every one.
- **Don't duplicate existing docs** (Lens Studio's `AGENTS.md`, `CORE_AI_REFERENCE.md`, READMEs); link to them instead.
- **Write down only facts you checked.** Mark anything inferred with `(unverified)`.
- **Gotchas** are things that surprised you, workarounds, and things that broke before. Ask the user whether they know of any.
