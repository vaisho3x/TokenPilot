---
name: scope-guard
description: Declare and review task file scope
---

# scope-guard

Use `python "${CLAUDE_PLUGIN_ROOT}/scripts/pilot.py" ACTION --project "<project path>"` with the appropriate action. If the variable is unavailable, locate the installed plugin directory; do not guess.

Ask the user for allowed paths. With approval run scope --allow followed by those paths. Report out-of-scope edits; this is post-execution advisory only. Clear scope when finished.
