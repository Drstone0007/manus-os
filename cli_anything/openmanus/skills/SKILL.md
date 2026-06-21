---
name: "cli-anything-openmanus"
description: "Structured CLI harness for the OpenManus AI Agent framework — run agents, manage projects/sessions, export results, with both REPL and one-shot modes."
---

# cli-anything-openmanus

A structured command-line interface for the [OpenManus](https://github.com/FoundationAgents/OpenManus) AI Agent framework.

## Prerequisites

- Python 3.11+
- OpenManus installed and its dependencies (`pip install -r requirements.txt`)
- LLM API key configured in `OpenManus/config/config.toml`
- `OPENMANUS_ROOT` environment variable pointing to the OpenManus directory

## Installation

```bash
pip install cli-anything-openmanus
```

## Command Groups

| Command | Description |
|---------|-------------|
| `agent run <prompt>` | Run an agent with a prompt (single or planning flow) |
| `agent tools` | List available tools for an agent type |
| `agent types` | List available agent types |
| `agent info` | Show agent type details |
| `project new <name>` | Create a new project |
| `project list` | List all projects |
| `project open <name>` | Open an existing project |
| `project info <name>` | Show project details |
| `project save [name]` | Save current session to project |
| `project delete <name>` | Delete a project |
| `session show` | Show recent session messages |
| `session undo` | Undo last action |
| `session redo` | Redo last action |
| `session clear` | Clear session |
| `export <path>` | Export session to file (md or json) |
| `config` | Show configuration info |
| `repl` | Start interactive REPL |

## Usage

### One-shot (scripting)

```bash
# Run agent with a prompt
cli-anything-openmanus agent run "Research quantum computing advances"

# Run with planning flow
cli-anything-openmanus agent run --flow "Create a marketing plan"

# JSON output for agent consumption
cli-anything-openmanus --json agent tools
cli-anything-openmanus --json project list
```

### REPL (default)

```bash
cli-anything-openmanus
```

REPL supports: `run`, `session`, `undo`, `redo`, `clear`, `save`, `export`,
`project`, `tools`, `help`, `exit`.

### Agent Usage

```bash
# Save agent output to a project
cli-anything-openmanus project new my-research
cli-anything-openmanus project open my-research
cli-anything-openmanus agent run "Research topic X"
cli-anything-openmanus project save

# Export session for sharing
cli-anything-openmanus export output.md
```

## JSON Output

All commands support `--json` for machine-readable output:

```json
$ cli-anything-openmanus --json project list
[{"name": "my-research", "created": "2026-06-21T...", "message_count": 5}]
```

## Error Handling

- Missing OpenManus: Returns clear install instructions
- Missing project: FileNotFoundError with project name
- API errors: Returns error message in JSON or text
