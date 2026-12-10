## Lens Studio project
- Read the scene hierarchy through the `lens-studio` MCP (`ExecuteEditorCode`; a ready-made hierarchy dump is in the overview skill's `scene-dump.ts`). If the MCP is unavailable or erroring, say so and use the offline parser below rather than reading `.scene`/`.prefab` files raw: they are large and linked by UUIDs.
