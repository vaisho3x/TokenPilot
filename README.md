# TokenPilot 2.0

Local execution diagnostics for Claude Code. Five skills: loop-breaker, token-forensics, scope-guard, context-doctor, efficiency-dashboard.

## Install
Requires Python 3.9+ on PATH and Claude Code. From your target project run `claude --plugin-dir /absolute/path/to/tokenpilot-v2`. Marketplace manifest included; compatibility not verified. Hooks automatically collect metadata when enabled. Review hooks before installation.

## Usage
Use `/tokenpilot:loop-breaker`, `/tokenpilot:token-forensics`, `/tokenpilot:scope-guard`, `/tokenpilot:context-doctor`, `/tokenpilot:efficiency-dashboard`.

CLI: `python scripts/pilot.py report --project PATH`, `doctor --project PATH`, `dashboard --project PATH --output report.html`, `scope --project PATH --allow src tests`, `clear-scope --project PATH`, `purge --project PATH --yes`.

## Privacy and limitations
Hooks store local SQLite metadata in ~/.tokenpilot (override TOKENPILOT_HOME). Session/project identifiers and tool inputs are hashed, not encrypted; tool names, timestamps, response sizes and failure flags are stored. Scope files contain approved paths in plaintext. No network calls. Disable hooks to stop collection. Purge removes project event rows; SQLite deletion is not secure erasure. Reports cover collected project history, not actual subscription quota or billed tokens. Repeated inputs may be legitimate. Scope checks cover direct edit tools only, after execution, not shell edits. Doctor scans selected instruction files, not all MCP or plugin configurations. No automatic blocking or model switching. Hook integration and marketplace installation need live Claude Code testing.

## Tests
`python -m unittest discover -s tests`

Author: Vaishnavi Naidu. License pending.

## Live Meter (v2.1)
Claude Code terminal status line, opt-in after plugin installation. From a stable extracted or cloned plugin directory run:

```sh
python scripts/setup_meter.py --enable
```

Restart Claude Code if needed. The installer preserves unrelated settings, backs up existing settings, and refuses to replace an existing status line unless `--replace` is explicitly supplied. It uses an absolute script path; keep the plugin directory in place. To disable, use Claude Code `/statusline` and request removal, or restore only the previous `statusLine` field from the backup. Uninstalling the plugin does not automatically remove this user setting.

The meter displays reported context input, last output, context percentage, cache reads and optional subscription limit percentages. These are not cumulative session token totals or remaining token quota. Missing telemetry is marked unavailable or omitted. The meter makes no API calls and stores no data. It does not modify Claude.ai web or Desktop chat UI. See https://code.claude.com/docs/en/statusline. Live integration and Windows shell execution still require testing.
