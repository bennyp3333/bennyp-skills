// Scene hierarchy dump for the Lens Studio MCP: pass this file's contents as
// the `code` argument of ExecuteEditorCode (Editor API, not the Lens API).
// Output: one line per SceneObject, indented by depth.
//   [x]          object disabled
//   {...}        component types
//   ScriptComponent(Name)    script asset name
//   Camera[RT:Name]          camera render target
const model = pluginSystem.findInterface(Editor.Model.IModel) as Editor.Model.IModel;
const scene = model.project.scene;
const lines: string[] = [];
function walk(o: Editor.Model.SceneObject, depth: number) {
  const comps = o.components.map((c: any) => {
    let t = c.getTypeName ? c.getTypeName() : (c.type || "?");
    if (t.indexOf("ScriptComponent") >= 0 && c.scriptAsset) t += "(" + c.scriptAsset.name + ")";
    if (t.indexOf("Camera") >= 0 && c.renderTarget) t += "[RT:" + c.renderTarget.name + "]";
    return t.replace("Component.", "");
  });
  lines.push("  ".repeat(depth) + (o.enabled ? "" : "[x] ") + o.name + "  {" + comps.join(", ") + "}");
  o.children.forEach((ch: Editor.Model.SceneObject) => walk(ch, depth + 1));
}
scene.rootSceneObjects.forEach((r: Editor.Model.SceneObject) => walk(r, 0));
return lines.join("\n");
