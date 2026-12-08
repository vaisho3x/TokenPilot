# TokenPilot

![Version](https://img.shields.io/badge/version-2.1.0-blue)
![Claude Code](https://img.shields.io/badge/Claude-Code-orange)
![Python](https://img.shields.io/badge/Python-3.9%2B-yellow)
![Skills](https://img.shields.io/badge/skills-5-green)
![Storage](https://img.shields.io/badge/storage-SQLite-lightgrey)
![Status](https://img.shields.io/badge/status-early_development-blueviolet)

**Monitor your tokens. Detect wasted work. Make every Claude session count.**

TokenPilot is a local-first execution intelligence plugin for Claude Code that helps developers identify repeated operations, failed attempts, unnecessary context overhead and out-of-scope edits. It combines five specialised skills, execution monitoring hooks, a Python analytics engine, an HTML report and an optional live token meter.

## Why TokenPilot?

TokenPilot focuses on how Claude executes tasks rather than duplicating native conversation compression or memory. It provides diagnostic evidence to help developers identify inefficient workflows and make informed decisions about their AI usage.

## Features

| Feature | Description |
|---|---|
| Live Token Meter | Displays Claude Code's reported token counters and context utilisation below the terminal prompt |
| Loop Breaker | Flags identical repeated tool operations and tracks failures |
| Token Forensics | Analyses operation counts, repeat candidates and response-size estimates |
| Scope Guard | Flags direct edits outside explicitly approved paths after execution |
| Context Doctor | Finds oversized and byte-identical selected Claude instruction files |
| Efficiency Dashboard | Generates a local HTML report of recorded project activity |
| Local analytics | Stores execution metadata in SQLite without an external analytics service |

## Requirements

- Claude Code with plugin and hook support
- Python 3.9 or later, available as `python` on PATH
- Git (for cloning)
- No additional Python packages or separate API key required by TokenPilot

## Installation

### Method 1: Claude Code Marketplace

Run these commands inside Claude Code:

```text
/plugin marketplace add vaisho3x/tokenpilot
/plugin install tokenpilot@tokenpilot-marketplace
```

Reload or restart Claude Code if necessary. The marketplace manifest is included; live marketplace installation has not yet been verified.

### Method 2: Local installation (recommended for development)

Clone the repository from your terminal:

```bash
git clone https://github.com/vaisho3x/tokenpilot.git
```

Launch Claude Code from the project you want to monitor, using the absolute path to the cloned plugin:

```bash
claude --plugin-dir /absolute/path/to/tokenpilot
```

Windows PowerShell example (adjust the path):

```powershell
claude --plugin-dir "D:\downloads\tokenpilot-v2.1"
```

You can also download and extract the repository ZIP instead of cloning. Keep the plugin in a stable location, especially if enabling the live meter.

### Method 3: Ask Claude Code to guide installation

Paste this prompt into Claude Code:

> Inspect https://github.com/vaisho3x/tokenpilot, including its plugin manifest, hooks and Python scripts. Help me install TokenPilot using a supported method, verify its five skills and explain how to opt in to the live token meter. Ask before modifying my user settings.

Direct installation depends on available tools and permissions. Review the hooks before enabling the plugin, since they collect metadata automatically when active.

## Available Skills

| Command | Purpose |
|---|---|
| `/tokenpilot:loop-breaker` | Investigate repeated operations and failures |
| `/tokenpilot:token-forensics` | Analyse potential execution overhead |
| `/tokenpilot:scope-guard` | Declare approved paths and review out-of-scope edits |
| `/tokenpilot:context-doctor` | Audit selected Claude instruction files |
| `/tokenpilot:efficiency-dashboard` | Generate a local HTML execution report |

Use the namespaced commands in Claude Code. Short command aliases may depend on the environment.

## Live Token Meter

The optional status line displays telemetry supplied by Claude Code itself, without making additional API calls.

Illustrative terminal output (not a captured screenshot):

```text
> Review my application

TokenPilot | Context input 24,500/200,000 | Last output 1,200
[###-------] 32% context | Cache read 18,000 | 5h limit 24%
```

| Metric | Meaning |
|---|---|
| Context input / capacity | Reported `total_input_tokens` and context window size |
| Output | Reported `total_output_tokens` (currently labelled Last output by the script) |
| Context percentage | Claude Code's reported context utilisation |
| Cache read | Reported cache-read input tokens, when available |
| 5h / 7d limit | Reported rate-limit utilisation, when available |
| HIGH CONTEXT | Warning when reported context utilisation reaches 85% |

The script forwards reported counters; it does not independently count tokens, calculate billed usage or establish remaining subscription quota. The precise semantics of the input/output counters depend on Claude Code's telemetry schema. Missing values are marked unavailable or omitted.

### Enable the meter

From a stable cloned or extracted TokenPilot directory, run:

```powershell
python scripts/setup_meter.py --enable
```

Restart Claude Code if needed. This opt-in command updates `~/.claude/settings.json`, preserves unrelated settings and backs up an existing settings file. It refuses to overwrite an existing status line unless you explicitly use:

```powershell
python scripts/setup_meter.py --enable --replace
```

Only use `--replace` if you want to replace your existing status line. Keep the plugin directory in place because the configuration references an absolute script path.

### Disable the meter

Use Claude Code's `/statusline` command to request removal, or restore only the previous `statusLine` field from the settings backup. If there was no previous field, remove the added `statusLine` field. Uninstalling the plugin alone does not remove this setting.

### Interface compatibility

| Interface | Support |
|---|---|
| Claude Code terminal | Intended target; live verification pending |
| Claude Code in VS Code integrated terminal | Intended target; live verification pending |
| Claude.ai web chat | Not supported |
| Claude Desktop regular chat | Not supported |
| Claude mobile chat | Not supported |

## Usage Examples

Run Claude Code inside the target project with TokenPilot loaded. Perform normal development tasks to collect execution events, then invoke the skills.

### Loop Breaker

```text
/tokenpilot:loop-breaker
```

Ask: Identify repeated operations and failed attempts in my project history and suggest alternatives.

The hook warns when three identical operations with the same failure status appear within the latest 12 recorded events in a session/project. Identical operations may be legitimate; warnings are advisory.

### Token Forensics

```text
/tokenpilot:token-forensics
```

Ask: Analyse recorded operations, response sizes and repeat candidates. Distinguish estimates from actual telemetry.

### Scope Guard

```text
/tokenpilot:scope-guard
```

Ask: Set the approved scope to `src` and `tests` after confirming with me, and report direct edits outside those paths.

Scope Guard detects direct edit-tool activity after execution. It does not block edits or cover arbitrary shell modifications.

### Context Doctor

```text
/tokenpilot:context-doctor
```

Ask: Audit my project and user-level Claude instruction files for duplicates and oversized files. Recommend changes without editing them.

The scanner checks selected CLAUDE.md, rules and skills Markdown files. Files over 20,000 bytes are flagged as large; files over 2,000,000 bytes are not hashed. Duplicate detection uses exact content hashes.

### Efficiency Dashboard

```text
/tokenpilot:efficiency-dashboard
```

Ask: Generate an HTML report of recorded project activity, failures, repeat candidates and scope warnings.

## Command-Line Utilities

Run these commands from the TokenPilot directory. Replace `PATH` with your target project path.

## Available Skills & Commands

TokenPilot provides five specialised skills that can be accessed directly through Claude's slash command interface.

| Short Command | Full Plugin Command | Description |
|---|---|---|
| `/loop-breaker` | `/tokenpilot:loop-breaker` | Detect repeated operations, failed attempts and execution loops |
| `/token-forensics` | `/tokenpilot:token-forensics` | Analyse redundant operations and estimated token overhead |
| `/scope-guard` | `/tokenpilot:scope-guard` | Detect unnecessary file modifications and scope expansion |
| `/context-doctor` | `/tokenpilot:context-doctor` | Identify oversized and duplicate Claude instructions |
| `/efficiency-dashboard` | `/tokenpilot:efficiency-dashboard` | Generate a local HTML execution analytics dashboard |

Short command availability depends on the Claude environment and installation method. Use the full namespaced commands in Claude Code if short commands are unavailable.

## Usage Examples

Once TokenPilot is installed and enabled, type `/` in Claude to discover the available skills.

### 1. Loop Breaker

```
/tokenpilot:loop-breaker
```

Detects repeated tool calls, failed operations and inefficient execution patterns, and recommends alternative approaches.

### 2. Token Forensics

```
/tokenpilot:token-forensics
```

Analyses recorded execution activity and identifies potential sources of unnecessary processing and context overhead.

### 3. Scope Guard

```
/tokenpilot:scope-guard Allow changes only in src and tests.
```

Defines the approved project scope and detects direct file modifications outside the specified paths.

### 4. Context Doctor

```
/tokenpilot:context-doctor
```

Audits Claude instruction files for oversized content, duplicate instructions and potential context overhead.

### 5. Efficiency Dashboard

```
/tokenpilot:efficiency-dashboard
```

Generates a local HTML dashboard containing execution statistics, repeated operations, failed attempts and efficiency insights.

## Live Token Meter

TokenPilot includes a custom status line that displays available token and context usage metrics below the Claude Code prompt area.

### Enable the Live Meter

Run the following command from the TokenPilot plugin directory:

```bash
python scripts/setup_meter.py --enable
```

Restart Claude Code after enabling the meter.

### Displayed Metrics

- Reported input tokens
- Reported output tokens
- Cache-read tokens
- Context window utilisation
- Context capacity
- Visual context progress bar
- High context utilisation warnings
- Five-hour usage percentage, when available
- Weekly usage percentage, when available

The Live Token Meter runs locally without additional API calls. It requires one-time opt-in configuration and is currently intended for Claude Code's terminal interface.

## Natural Language Usage

TokenPilot skills can also be requested using natural language.

> Use TokenPilot to detect repeated operations and unnecessary processing in my current session.

> Use TokenPilot's Context Doctor to identify unnecessary context overhead in my Claude configuration.

> Use TokenPilot to generate an efficiency dashboard for my current project.

> Use TokenPilot's Scope Guard to monitor modifications outside my approved project directories.

## Advanced CLI Usage

TokenPilot also provides Python command-line utilities for developers who prefer direct access to the monitoring engine.

| Command | Purpose |
|---|---|
| `python scripts/pilot.py report --project PATH` | Print project analytics as JSON |
| `python scripts/pilot.py doctor --project PATH` | Audit instruction files |
| `python scripts/pilot.py dashboard --project PATH --output report.html` | Generate HTML report |
| `python scripts/pilot.py scope --project PATH --allow src tests` | Save approved project paths |
| `python scripts/pilot.py clear-scope --project PATH` | Remove scope configuration |
| `python scripts/pilot.py purge --project PATH --yes` | Delete recorded project event rows |
| `python scripts/setup_meter.py --enable` | Enable the live status line |

Replace `PATH` with your actual project directory.

Regular users can primarily interact with TokenPilot through its five slash commands without manually executing the analytics scripts.

```powershell
python scripts/pilot.py dashboard --project "D:\projects\my-app" --output report.html
Start-Process .\report.html
```

## How It Works

```mermaid
flowchart TD
    A[Claude Code tool activity] --> B[PostToolUse / PostToolUseFailure hooks]
    B --> C[Python monitoring engine]
    C --> D[(Local SQLite metadata)]
    D --> E[Loop and scope diagnostics]
    D --> F[JSON and HTML reports]
    G[Claude Code status telemetry] --> H[Live Meter]
    H --> I[Terminal status line]
    J[Selected Claude instruction files] --> K[Context Doctor]
```

The live meter and execution analytics are separate: the meter uses supplied status telemetry, while the analytics engine records tool-event metadata and computes approximate response-size metrics.

## Project Structure

```text
tokenpilot/
├── .claude-plugin/
│   ├── plugin.json
│   └── marketplace.json
├── hooks/
│   └── hooks.json
├── skills/
│   ├── loop-breaker/SKILL.md
│   ├── token-forensics/SKILL.md
│   ├── scope-guard/SKILL.md
│   ├── context-doctor/SKILL.md
│   └── efficiency-dashboard/SKILL.md
├── scripts/
│   ├── pilot.py
│   ├── live_meter.py
│   └── setup_meter.py
├── tests/
│   ├── test_pilot.py
│   └── test_meter.py
├── .gitignore
└── README.md
```

## Testing

From the plugin directory:

```bash
python -m unittest discover -s tests
```

The bundled tests exercise selected monitoring and meter behaviour. They do not establish end-to-end Claude Code compatibility.

## Working Samples & Demonstrations

Live screenshots and reproducible benchmarks will be added after runtime validation.

| Demonstration | Status |
|---|---|
| Live Token Meter | Runtime demonstration pending |
| Loop Breaker | Runtime demonstration pending |
| Token Forensics | Runtime demonstration pending |
| Scope Guard | Runtime demonstration pending |
| Context Doctor | Runtime demonstration pending |
| Efficiency Dashboard | Runtime demonstration pending |

## Privacy & Security

- The bundled Python scripts make no network calls.
- Hooks collect metadata automatically when enabled, including tool names, timestamps, failure flags and response sizes.
- Session/project identifiers and tool inputs are hashed, not encrypted. Raw tool input and response bodies are not stored by the monitoring engine.
- Scope configuration contains approved paths in plaintext.
- Local data is stored in `~/.tokenpilot`, or the directory specified by `TOKENPILOT_HOME`.
- The live meter stores no telemetry itself.
- Disable hooks to stop collection. Use the purge command to delete project event rows; this is not secure erasure and does not remove scope files or exported reports.
- Do not commit local analytics, private reports or personal Claude settings.

## Limitations

TokenPilot is an advisory diagnostic toolkit, not an enforced security boundary. It cannot increase subscription limits, guarantee token savings, automatically switch models or accurately attribute billed tokens to individual operations. Response character counts divided by four are only a rough proxy. Reports aggregate collected project history, not necessarily a single session. Scope checks are post-execution and limited to selected direct edit tools. Context Doctor does not audit every MCP or plugin configuration. Live hook, marketplace and Windows integration still require validation.

## Development Roadmap

### v2.1 — Execution Intelligence

- [x] Five specialised skills
- [x] Python monitoring engine and SQLite storage
- [x] Hook configuration
- [x] Local HTML report
- [x] Opt-in live token meter
- [x] Bundled unit tests
- [ ] Live Claude Code and Windows validation
- [ ] Marketplace installation verification
- [ ] Working screenshots and reproducible benchmarks

### v2.2 — Advanced Diagnostics (planned)

- [ ] Improved failure signature analysis
- [ ] Session-specific analytics and comparisons
- [ ] Expanded configuration and MCP auditing
- [ ] Improved telemetry labels and attribution
- [ ] Interactive analytics dashboard

### v3.0 — Adaptive Execution (planned)

- [ ] Optional pre-execution safeguards
- [ ] Model selection recommendations
- [ ] Validated tool-result caching
- [ ] Adaptive execution planning

## Contributing

Feedback, bug reports and feature suggestions are welcome through [GitHub Issues](https://github.com/vaisho3x/tokenpilot/issues). Include your operating system, Claude Code version and reproducible steps. Redact private paths, credentials and session data before sharing diagnostics.



**Vaishnavi Naidu** — [@vaisho3x](https://github.com/vaisho3x)


## References

- [Claude Code status line documentation](https://code.claude.com/docs/en/statusline)
- [Claude Code hooks documentation](https://code.claude.com/docs/en/hooks)

---

If TokenPilot helps your workflow, consider starring the repository and sharing your feedback.
