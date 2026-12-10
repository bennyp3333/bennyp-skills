#!/usr/bin/env python3
"""Print a compact tree of a Lens Studio project's scenes and prefabs, offline.

Fallback for when the Lens Studio MCP is unavailable. Reads the YAML-ish
Assets/**/*.scene and *.prefab files directly (no Lens Studio, no PyYAML),
resolves script assets to file paths via the .meta files, and prints one
line per SceneObject:

    [x] Name {ScreenTransform, Image, Script(Assets/Scripts/Product.js)}

[x] marks a disabled object or component. Unresolved scripts (e.g. from a
compiled .lspkg such as Core) show the component name instead of a path.

Usage:
    scene_tree.py [PROJECT_DIR] [--inputs] [--packages] [--max-similar N]

    PROJECT_DIR    Lens Studio project folder (contains *.esproj). Default: .
    --inputs       Also list script inputs that reference scene objects,
                   components, prefabs or assets, resolved to names/paths.
    --packages     Also print prefabs inside *.lspkg folders (skipped by default).
    --max-similar  Collapse runs of identical sibling leaves beyond N (default 3).

Stdlib only; Python 3.8+.
"""
import argparse
import os
import re
import sys
from pathlib import Path

NULL_ID = "00000000-0000-0000-0000-000000000000"
UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"

ENTRY_RE = re.compile(r"^- !<([A-Za-z0-9_.]+)/(" + UUID + r")>")
FIELD_RE = re.compile(r"^  ([A-Za-z0-9_]+):\s?(.*)$")
OWN_RE = re.compile(r"^    - !<own> (" + UUID + r")")
REF_RE = re.compile(r"!<reference[^>]*>\s*(" + UUID + r")")
INPUT_REF_RE = re.compile(
    r"^\s+(?:- )?([A-Za-z0-9_]+): !<reference\.([A-Za-z0-9_]+)(\[\])?>\s*(" + UUID + r")?\s*$"
)
INPUT_ITEM_RE = re.compile(r"^\s+- !<reference> (" + UUID + r")\s*$")
INPUT_KEY_RE = re.compile(r"^\s+(?:- )?[A-Za-z0-9_\"]+:")

SKIP_DIRS = {"Cache", "Support", "Workspaces", "PluginsUserPreferences", "BackUp",
             "node_modules", ".git"}


def unquote(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1].replace('\\"', '"')
    return value


def walk_files(root, suffixes, include_packages=True):
    """Yield files under root with one of the suffixes, skipping generated dirs."""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS
                       and (include_packages or not d.endswith(".lspkg"))]
        for name in filenames:
            if name.endswith(suffixes):
                yield Path(dirpath) / name


def parse_entries(path):
    """Parse a .scene/.prefab file into {uuid: entry}, preserving file order."""
    entries = {}
    cur = None
    section = None
    array_input = None  # (key, type) while reading a reference array input
    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            line = raw.rstrip("\r\n")
            m = ENTRY_RE.match(line)
            if m:
                cur = {"type": m.group(1), "id": m.group(2), "name": None, "enabled": True,
                       "children": [], "components": [], "objects": [], "script": None,
                       "inputs": [], "file": path}
                entries[cur["id"]] = cur
                section = None
                array_input = None
                continue
            if cur is None:
                continue
            fm = FIELD_RE.match(line)
            if fm:
                key, val = fm.group(1), fm.group(2)
                section = key
                array_input = None
                if key == "Name" and cur["name"] is None:
                    cur["name"] = unquote(val)
                elif key == "Enabled":
                    cur["enabled"] = val.strip() == "true"
                elif key == "ScriptAsset":
                    r = REF_RE.search(val)
                    cur["script"] = r.group(1) if r and r.group(1) != NULL_ID else None
                continue
            if section in ("Children", "Components", "objects"):
                om = OWN_RE.match(line)
                if om:
                    cur[section.lower()].append(om.group(1))
                continue
            if section == "ScriptInputs":
                im = INPUT_REF_RE.match(line)
                if im:
                    key, rtype, is_array, uid = im.groups()
                    if is_array and not uid:
                        array_input = (key, rtype)
                    else:
                        array_input = None
                        if uid and uid != NULL_ID:
                            cur["inputs"].append((key, rtype, uid))
                    continue
                item = INPUT_ITEM_RE.match(line)
                if item and array_input:
                    if item.group(1) != NULL_ID:
                        cur["inputs"].append((array_input[0], array_input[1], item.group(1)))
                    continue
                if INPUT_KEY_RE.match(line):
                    array_input = None
    return entries


def build_asset_map(project):
    """Map asset uuid -> project-relative path using every .meta under Assets/."""
    assets = {}
    for meta in walk_files(project / "Assets", (".meta",)):
        rel = meta.relative_to(project).as_posix()[: -len(".meta")]
        try:
            with open(meta, encoding="utf-8", errors="replace") as fh:
                in_ids = False
                for line in fh:
                    if line.startswith("  ImportedAssetIds:"):
                        in_ids = True
                        continue
                    if line.startswith("  PrimaryAsset:"):
                        r = REF_RE.search(line)
                        if r:
                            assets.setdefault(r.group(1), rel)
                        in_ids = False
                        continue
                    if in_ids:
                        if line.startswith("    "):
                            r = REF_RE.search(line)
                            if r:
                                assets.setdefault(r.group(1), rel)
                        else:
                            in_ids = False
                    if line.startswith("  AssetDataMap:"):
                        break
        except OSError:
            continue
    return assets


def esproj_summary(project):
    esprojs = sorted(project.glob("*.esproj"))
    if not esprojs:
        return None
    text = esprojs[0].read_text(encoding="utf-8", errors="replace")

    def grab(pattern):
        m = re.search(pattern, text, re.M)
        return m.group(1).strip() if m else "?"

    version = "{}.{}.{}".format(grab(r"^\s+major:\s*(\d+)"), grab(r"^\s+minor:\s*(\d+)"),
                                grab(r"^\s+patch:\s*(\d+)"))
    parts = [esprojs[0].name, "Lens Studio " + version]
    lens = grab(r"^\s+lensName:\s*(.*)$")
    platform = grab(r"^targetPlatform:\s*(.*)$")
    if lens != "?":
        parts.append("lens '{}'".format(lens))
    if platform != "?":
        parts.append("platform " + platform)
    return " | ".join(parts)


class Printer:
    def __init__(self, entries, assets, project, show_inputs, max_similar):
        self.entries = entries
        self.assets = assets
        self.project = project
        self.show_inputs = show_inputs
        self.max_similar = max_similar
        self.owner = {}  # component uuid -> SceneObject entry
        for e in entries.values():
            for cid in e["components"]:
                self.owner[cid] = e

    def script_label(self, comp):
        path = self.assets.get(comp["script"]) if comp["script"] else None
        return path if path else (comp["name"] or "?")

    def comp_label(self, comp):
        if comp["type"] == "ScriptComponent":
            label = "Script({})".format(self.script_label(comp))
        else:
            label = comp["type"]
        return label if comp["enabled"] else "[x] " + label

    def signature(self, obj):
        comps = [self.entries[c] for c in obj["components"] if c in self.entries]
        return tuple(self.comp_label(c) for c in comps)

    def describe(self, rtype, uid):
        e = self.entries.get(uid)
        if e:
            if e["type"] == "SceneObject":
                return '"{}"'.format(e["name"])
            if e["type"] in ("ObjectPrefab", "Scene"):
                return e["file"].relative_to(self.project).as_posix()
            owner = self.owner.get(uid)
            where = '"{}"'.format(owner["name"]) if owner else "?"
            if e["type"] == "ScriptComponent":
                return "{}.Script({})".format(where, self.short_script(e))
            return "{}.{}".format(where, e["type"])
        if uid in self.assets:
            return self.assets[uid]
        return "<{} {}>".format(rtype, uid[:8])

    def short_script(self, comp):
        return Path(self.script_label(comp)).stem

    def input_lines(self, comp, indent):
        grouped = {}
        for key, rtype, uid in comp["inputs"]:
            grouped.setdefault(key, []).append(self.describe(rtype, uid))
        out = []
        for key, targets in grouped.items():
            shown = targets[:4]
            more = " (+{} more)".format(len(targets) - 4) if len(targets) > 4 else ""
            out.append("{}  - {}.{} -> {}{}".format(indent, self.short_script(comp), key,
                                                    ", ".join(shown), more))
        return out

    def node(self, uid, depth, lines):
        obj = self.entries.get(uid)
        if not obj:
            lines.append("{}<missing {}>".format("  " * depth, uid[:8]))
            return
        indent = "  " * depth
        sig = self.signature(obj)
        lines.append("{}{}{}{}".format(indent, "" if obj["enabled"] else "[x] ",
                                       obj["name"] or "?",
                                       " {" + ", ".join(sig) + "}" if sig else ""))
        if self.show_inputs:
            for cid in obj["components"]:
                comp = self.entries.get(cid)
                if comp and comp["type"] == "ScriptComponent" and comp["inputs"]:
                    lines.extend(self.input_lines(comp, indent))
        self.children(obj["children"], depth + 1, lines)

    def children(self, ids, depth, lines):
        """Print children, collapsing long runs of identical leaf siblings."""
        i = 0
        while i < len(ids):
            obj = self.entries.get(ids[i])
            if obj and not obj["children"] and not (self.show_inputs and self.has_inputs(obj)):
                sig = (obj["enabled"], self.signature(obj))
                j = i
                while j + 1 < len(ids):
                    nxt = self.entries.get(ids[j + 1])
                    if not nxt or nxt["children"] or (nxt["enabled"], self.signature(nxt)) != sig:
                        break
                    if self.show_inputs and self.has_inputs(nxt):
                        break
                    j += 1
                run = j - i + 1
                if run > self.max_similar:
                    for k in range(i, i + self.max_similar):
                        self.node(ids[k], depth, lines)
                    lines.append("{}... +{} more like the above".format(
                        "  " * depth, run - self.max_similar))
                    i = j + 1
                    continue
            self.node(ids[i], depth, lines)
            i += 1

    def has_inputs(self, obj):
        return any(self.entries.get(c, {}).get("inputs") for c in obj["components"])

    def shape(self, ids):
        """Name-independent structure of a subtree, used to group look-alike prefabs."""
        out = []
        for uid in ids:
            obj = self.entries.get(uid)
            if obj:
                out.append((obj["enabled"], self.signature(obj), self.shape(obj["children"])))
        return tuple(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("project", nargs="?", default=".")
    ap.add_argument("--inputs", action="store_true")
    ap.add_argument("--packages", action="store_true")
    ap.add_argument("--max-similar", type=int, default=3)
    args = ap.parse_args()

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

    project = Path(args.project).resolve()
    if not (project / "Assets").is_dir():
        sys.exit("No Assets/ folder in {} - pass the Lens Studio project folder "
                 "(the one containing *.esproj).".format(project))

    files = sorted(walk_files(project / "Assets", (".scene", ".prefab"), args.packages),
                   key=lambda p: (p.suffix != ".scene", p.as_posix().lower()))
    if not files:
        sys.exit("No .scene or .prefab files under {}/Assets".format(project))

    parsed = []
    entries = {}
    for f in files:
        e = parse_entries(f)
        parsed.append((f, e))
        entries.update(e)
    assets = build_asset_map(project)
    printer = Printer(entries, assets, project, args.inputs, args.max_similar)

    summary = esproj_summary(project)
    if summary:
        print(summary)
    # Group prefabs that share a structure (ignoring names) so e.g. 100 variant
    # prefabs print once, followed by the names of the look-alikes.
    groups = {}
    order = []
    for f, file_entries in parsed:
        root_ids = [uid for e in file_entries.values()
                    if e["type"] in ("Scene", "ObjectPrefab") for uid in e["objects"]]
        key = ("scene", f) if f.suffix == ".scene" else printer.shape(root_ids)
        if key not in groups:
            groups[key] = []
            order.append(key)
        groups[key].append((f, file_entries, root_ids))

    for key in order:
        (f, file_entries, root_ids), *alikes = groups[key]
        objs = sum(1 for e in file_entries.values() if e["type"] == "SceneObject")
        scripts = sum(1 for e in file_entries.values() if e["type"] == "ScriptComponent")
        print("\n== {} ({} objects, {} scripts)".format(
            f.relative_to(project).as_posix(), objs, scripts))
        lines = []
        printer.children(root_ids, 0, lines)
        print("\n".join(lines) if lines else "(empty)")
        if alikes:
            names = [a[0].name for a in alikes]
            shown = ", ".join(names[:12])
            more = ", ... (+{} more)".format(len(names) - 12) if len(names) > 12 else ""
            print("   (+{} more prefabs with the same structure: {}{})".format(
                len(names), shown, more))


if __name__ == "__main__":
    main()
