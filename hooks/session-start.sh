#!/bin/sh
# SessionStart hook: prints the bennyp-skills instructions into every session.
# Plain stdout becomes session context. Keep total output well under 10,000
# characters, stay POSIX sh (Mac sh, Git Bash on Windows), and always exit 0.

root="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
dir="${CLAUDE_PROJECT_DIR:-$PWD}"

cat "$root/instructions/global.md" 2>/dev/null

# Everything below only applies to Lens Studio projects (a *.esproj in the root).
set -- "$dir"/*.esproj
[ -e "$1" ] || exit 0

echo
cat "$root/instructions/lens-studio.md" 2>/dev/null

# Offline scene parser, with an interpreter that actually runs. Skips the
# Windows Store "python3" stub, and the macOS /usr/bin/python3 stub, which pops
# an install dialog when the Command Line Tools are missing.
py=""
for candidate in python3 python py; do
  if [ "$candidate" = python3 ] && [ "$(uname -s)" = Darwin ] && [ "$(command -v python3)" = /usr/bin/python3 ] && ! xcode-select -p >/dev/null 2>&1; then
    continue
  fi
  if command -v "$candidate" >/dev/null 2>&1 && "$candidate" --version >/dev/null 2>&1; then
    py="$candidate"
    break
  fi
done
if [ -n "$py" ]; then
  echo "- Offline scene parser: \`$py \"$root/skills/overview/scene_tree.py\" \"$dir\"\` (add \`--inputs\` for script input wiring)."
else
  echo "- Offline scene parser: \`$root/skills/overview/scene_tree.py\` needs Python 3, which isn't on PATH."
fi

# lens-studio-core: only when the project imports Core.lspkg (file or folder).
core_pkg=$(find "$dir/Assets" "$dir/Packages" -maxdepth 4 -iname 'Core*.lspkg' 2>/dev/null | head -n 1)
if [ -n "$core_pkg" ]; then
  core_dir=$(printf '%s' "${CLAUDE_PLUGIN_OPTION_LENS_STUDIO_CORE:-}" | tr '\\' '/')
  if [ -n "$core_dir" ] && [ -f "$core_dir/CORE_AI_REFERENCE.md" ]; then
    echo "- This project imports \`Core.lspkg\` (lens-studio-core); its source isn't in the project. Before using or explaining its \`global.*\` APIs, read \`$core_dir/CORE_AI_REFERENCE.md\` (source files are in \`$core_dir\`)."
  else
    echo "- This project imports \`Core.lspkg\` (lens-studio-core); its source isn't in the project. Before using or explaining its \`global.*\` APIs, read its reference in full with \`curl -s https://raw.githubusercontent.com/bennyp3333/lens-studio-core/main/CORE_AI_REFERENCE.md\` (not WebFetch, which summarizes)."
  fi
fi

exit 0
