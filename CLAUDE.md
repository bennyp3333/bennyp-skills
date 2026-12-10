# bennyp-skills (this repo)

> **Temporary:** read `AGENT-HANDOFF.md` first. It holds this project's history, decisions and open tasks. Delete this line together with that file once its open tasks are done.

A Claude Code plugin that is also its own marketplace. README.md explains what it does and how to install it.

- `hooks/session-start.sh` prints `instructions/global.md` into every session. In Lens Studio projects it also prints `instructions/lens-studio.md` and a few computed lines. Every line costs context in every session, so keep the instructions short. Total output must stay well under 10,000 characters, or Claude Code cuts it down to a preview.
- The hook must stay POSIX `sh` (Mac `sh`, Git Bash on Windows) and always exit 0.
- Skills live in `skills/<name>/SKILL.md`. Don't reuse Matt Pocock's skill names (`handoff`, `grilling`, `grill-me`, `grill-with-docs`, `domain-modeling`, …).
- `skills/overview/scene_tree.py` is stdlib-only Python 3.8+. After changing it, test it on a real Lens Studio project, with and without `--inputs`.
- After any change, run `claude plugin validate .`, then `/reload-plugins` or start a new session. To test the hook by hand:
  `CLAUDE_PLUGIN_ROOT=. CLAUDE_PROJECT_DIR="<lens project folder>" sh hooks/session-start.sh`
