# Lens Studio: exploring for the overview

This file is for Lens Studio projects only (those with a `*.esproj` in the root). Lens Studio's managed `AGENTS.md` already covers runtime rules and APIs, so don't repeat those in the overview.

## Read

- **`*.esproj`:** `studioVersion` (the Lens Studio version), `lensName`, `targetPlatform`, `lensClientCompatibilities` (Mobile / CameraKit / Spectacles) and `activationCamera`.
- **`Assets/**/*.js` and `Assets/**/*.ts` (not `.d.ts`):** every project script. For each, note its `@input`s, the events it binds (OnStartEvent, UpdateEvent, taps, …), the `global.*` it defines or uses, and its `require`s and imports.
- **`Packages/` and any `*.lspkg` in `Assets/`:** record the package names only. Don't open compiled packages.
- **The git repo's root `README.md`,** usually one level up. On agency projects it has the client, campaign, links and deliverables.

## Skip

- `Cache/`, `Support/`, `Workspaces/`, `PluginsUserPreferences/`, `BackUp/`
- `*.meta`
- `.claude/`, `.codex/`, `.cursor/`, `.vscode/`, `jsconfig.json`, `tsconfig.json`
- Binary assets (textures, audio, meshes, ML models): record only the names and folders that matter.

## Scene hierarchy

1. **Try the MCP first.** Load the tool with `ToolSearch` (`select:mcp__lens-studio__ExecuteEditorCode`), then run the code in `scene-dump.ts`, which sits next to this file. It returns an indented tree: `[x]` marks a disabled object, `{…}` lists components, and `ScriptComponent(Name)` names a script.
2. **Fall back to the offline parser** if the MCP is missing or errors, or Lens Studio isn't open. Tell the user first, then run `scene_tree.py`, which sits next to this file. The session context shows the exact command with a working Python. It covers the scene plus every prefab in `Assets/`, groups look-alike prefabs, and resolves scripts to file paths.
3. **For wiring,** run the parser with `--inputs`. It lists each script input that points at an object, component, prefab or asset, and it's usually the fastest way to fill in what's wired to what. With the MCP, inspect specific objects instead of dumping every input.

Don't read `.scene` or `.prefab` files raw. They're large and linked by UUIDs.

## Core (lens-studio-core)

Most projects import `Core.lspkg`, and the session context gives the path or URL of its `CORE_AI_REFERENCE.md`. In the overview:

- Record which Core manager objects under `Core` are enabled and which are disabled (TouchBlocking, AudioManager, GlobalEvents, DelayManager, Utilities, SpawnManager, TextLogger).
- List the Core components the project uses (Fader, PushButton, CameraSwitcher, …).
- Point to the reference instead of describing Core.

## What matters in a lens overview

- **Context:** front or back camera; Snapchat, Camera Kit or Spectacles; whether it's an ads lens.
- **Rendering:** the cameras, render targets and layers that build the frame. Hierarchy order is render order.
- **Control:** the controller script(s) driving the experience, and the states they move through.
- **Tracking:** what's used (face/head binding, body/garment, world, hands, ML models) and where.
- **Editor-only setup:** things configured in the editor rather than in code, such as objects disabled at start and enabled by scripts, and inputs wired to specific objects.
