# <Project name>: Overview
Last verified: YYYY-MM-DD

<!-- Map for agents, not documentation: ~100–200 lines, never over 25 KB. No feature write-ups or progress notes. Paths are relative to this project's root.
     Sections marked (lens) are for Lens Studio projects; drop or adapt them elsewhere.
     Delete these comments when filling in. -->

## What it does
<2–5 lines: purpose, who it's for (client / campaign), and the user flow in one sentence.>

## Project facts (lens)
- Lens: <lensName> · Lens Studio <x.y.z> · <Snapchat / Camera Kit / Spectacles> · <front / back> camera
- Ads lens: <yes / no> · Client: <client> · Repo README: `../README.md`

## Structure
<Lens: the scene hierarchy, condensed. Show the important SceneObjects with their scripts and notable components, collapse repeated children, and mark disabled objects [x]. Say which Core managers are enabled.>
<Other projects: the key directories and modules, and what lives where.>

```text
Core                      enabled: TouchBlocking, Utilities, SpawnManager
Main                      {MainController.js}
Orthographic Camera
  Game Region
    [x] HUD               enabled by MainController on start
    Board                 {Fader}
      Grid                {GridManager.js}  24 cell slots
      Items               {Item.js} template, cloned at runtime
...
```

## Scripts / modules
### `Assets/Scripts/MainController.js`
<What it does, in 1–3 lines.>
- Inputs: `itemRef` → Items/Item (template), `timer` → Timer script, …
- Events / APIs: OnStartEvent, TapEvent, `global.events` "gameOver", …

<Repeat for each script or module. Group trivial helpers on one line.>

## Flow / state
<How the experience moves between states (e.g. intro → play → end → restart), and what triggers each transition.>

## Dependencies
- Packages: <Core.lspkg (see CORE_AI_REFERENCE.md), other packages>
- Notable assets: <ML models, render targets, key materials, audio>

## Gotchas
- <Quirks, workarounds, things that broke before, Lens Studio version caveats.>
