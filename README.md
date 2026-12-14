# bennyp-skills

A Claude Code plugin that gives every project a persistent **overview**, so new chats start from a map instead of re-exploring the codebase. It also adds Lens Studio helpers.

## Why

Agents understand a project well after exploring it: the scripts, the scene hierarchy and how things connect. But that exploration is expensive, it repeats in every new chat, and each chat ends up with its own slightly different picture. Chat history and built-in memory don't survive coming back to a project weeks later.

This plugin writes that understanding to disk once, inside the project, and has every session read it first.

## How it works

| Piece | What it does |
|---|---|
| **Session instructions** (`hooks/` + `instructions/`) | At the start of every session, tells Claude to read `docs/agents/OVERVIEW.md` if it exists, to keep it current, and to log structural changes in `docs/agents/CHANGELOG.md`. |
| **`overview` skill** (`skills/overview/`) | **Build:** explores the project once, asks you a few questions, and writes `OVERVIEW.md` + `CHANGELOG.md`. **Refresh:** checks an existing overview against the project and fixes what's stale. Run it with `/overview` (or `/bennyp-skills:overview`); Claude may also start it on its own when a project needs one. |
| **Lens Studio extras** (only in folders with a `*.esproj`) | Tells Claude to read the scene through the Lens Studio MCP, with an offline fallback (`scene_tree.py`) for when the MCP is flaky or Lens Studio is closed. If the project imports `Core.lspkg`, it points Claude at lens-studio-core's `CORE_AI_REFERENCE.md` automatically. |

Per project, you end up with:

```
<Lens project folder>/          # the folder with the .esproj
└── docs/agents/
    ├── OVERVIEW.md             # the map: what it does, scene tree, scripts + wiring, flow, gotchas
    └── CHANGELOG.md            # - 2026-12-10: Added ScoreManager.js on Game/Score
```

Commit `docs/agents/` with the project. Teammates' agents will find it even if they don't use this plugin.

## Install

Requirements:

- Claude Code (CLI or the VS Code extension).
- Windows: **Git Bash**. Claude Code uses it to run the hook, and it's normally already installed alongside Claude Code. On a Mac, the hook runs in the built-in `sh`, so there's nothing extra to install.
- Python 3, for the offline scene parser (optional). On a Mac, `python3` comes with Xcode's Command Line Tools (`xcode-select --install`), Homebrew or python.org.

The steps below use the `claude` command. If you only have the VS Code extension, which doesn't offer `/plugin`, use the copy of the CLI that the extension ships with. Run this once in each new terminal (Git Bash on Windows, Terminal on a Mac), and the `claude` commands in this README work as written:

```sh
claude() { "$(ls -td ~/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude* | head -n 1)" "$@"; }
```

### From GitHub (teammates, or any machine)

```sh
claude plugin marketplace add bennyp3333/bennyp-skills
claude plugin install bennyp-skills@bennyp-skills --scope user
```

### From a local clone (if you edit the plugin)

A local marketplace is loaded straight from disk. Your edits take effect in the next session, or after `/reload-plugins`, with no reinstall.

```sh
claude plugin marketplace add "D:/Nextcloud/Projects/Reference/bennyp-skills"   # your path to the clone
claude plugin install bennyp-skills@bennyp-skills --scope user
```

### Point it at your lens-studio-core clone (optional)

In projects that import `Core.lspkg`, Claude is told to read `CORE_AI_REFERENCE.md`:

- **With a local clone of [lens-studio-core](https://github.com/bennyp3333/lens-studio-core):** Claude reads the clone's copy and can open its sources.
- **Without one:** Claude downloads the copy on GitHub.

To set the clone's path, do either of these:

- Pass it at install time: `claude plugin install bennyp-skills@bennyp-skills --scope user --config lens_studio_core=D:/path/to/lens-studio-core`
- Set or change it later, from Git Bash or a Mac terminal (piping from Windows PowerShell 5.1 fails):
  `echo '{"lens_studio_core":"D:/path/to/lens-studio-core"}' | claude plugin configure bennyp-skills@bennyp-skills --values-stdin`

`claude plugin configure bennyp-skills@bennyp-skills` on its own shows whether it's set.

### Check it worked

Start a new session in a lens project folder and run `/context`. You should see the "Project overview (bennyp-skills)" text, and `overview` should appear in the `/` menu. `claude plugin list` should show `bennyp-skills@bennyp-skills` as enabled.

## Use

- **First time in a project:** run `/overview` (or `/bennyp-skills:overview`). Answer its questions (purpose, client, user flow), then commit `docs/agents/`.
- **Day to day:** just work. Claude reads the overview first, opens only the files the task needs, and updates the overview and changelog when it changes the project's structure. The overview stays a map under 25 KB, because every session reads it: Claude edits the lines a task changed instead of appending notes.
- **After a while, or after big changes:** run `/overview` again. It refreshes instead of rebuilding.
- **Offline scene parser** (also handy on its own):
  ```sh
  python3 skills/overview/scene_tree.py "<Lens project folder>" [--inputs]
  ```
  It prints the scene and prefab hierarchy with scripts resolved to files. `--inputs` adds what each script input is wired to. On Windows, use `python` or `py` if `python3` isn't found.

## Update

- **GitHub install:** run `claude plugin marketplace update bennyp-skills`, then `claude plugin update bennyp-skills@bennyp-skills`, and start a new session.
- **Local clone:** just pull or edit; there's nothing to update.

## Develop

```
.claude-plugin/        plugin.json (manifest + the lens_studio_core option), marketplace.json
hooks/                 hooks.json + session-start.sh (prints the instructions each session)
instructions/          global.md (every project), lens-studio.md (Lens Studio projects only)
skills/overview/       SKILL.md, OVERVIEW-TEMPLATE.md, LENS-STUDIO.md, scene-dump.ts, scene_tree.py
```

- After changes, run `claude plugin validate .` and `/reload-plugins`. To test the hook by hand:
  `CLAUDE_PLUGIN_ROOT=. CLAUDE_PROJECT_DIR="<lens project folder>" sh hooks/session-start.sh`
- Keep `instructions/` short. It's loaded into every session, and the hook's output must stay under 10,000 characters.
- Add new skills as `skills/<name>/SKILL.md`. Don't reuse names from [Matt Pocock's skills](https://github.com/mattpocock/skills) (`handoff`, `grill-me`, `grill-with-docs`, …), which work well alongside this plugin:
  `claude plugin install mattpocock-skills@claude-plugins-official`
- Want your own version? Fork it, change `instructions/` and the skill to fit how you work, and install your fork the same way.
