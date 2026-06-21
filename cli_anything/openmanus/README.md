# cli-anything-openmanus

A CLI harness for the [OpenManus](https://github.com/FoundationAgents/OpenManus)
AI agent framework. Provides a structured command-line interface with project
management, session tracking, REPL mode, and JSON output.

## Prerequisites

- **Python 3.11+**
- **OpenManus** — This CLI wraps the actual OpenManus framework:
  ```bash
  git clone https://github.com/FoundationAgents/OpenManus.git
  cd OpenManus
  pip install -r requirements.txt
  export OPENMANUS_ROOT=$(pwd)
  ```
- **LLM API key** — Configure in `OpenManus/config/config.toml` (see OpenManus docs)

## Installation

```bash
pip install cli-anything-openmanus
```

Or from source:

```bash
cd agent-harness
pip install -e .
```

## Usage

### One-shot commands

```bash
# Run an agent task
cli-anything-openmanus agent run "Research quantum computing advances"

# With JSON output
cli-anything-openmanus --json agent run "Summarize the latest AI papers"

# Using planning flow
cli-anything-openmanus agent run --flow "Plan a marketing campaign"

# List available tools
cli-anything-openmanus agent tools

# Manage projects
cli-anything-openmanus project new my-research
cli-anything-openmanus project list
cli-anything-openmanus project open my-research
cli-anything-openmanus project info my-research
```

### REPL mode (default)

```bash
cli-anything-openmanus
```

Then use interactive commands: `run`, `session`, `undo`, `redo`, `save`, `export`, `help`, `exit`.

## Tests

```bash
pip install -e .
python -m pytest cli_anything/openmanus/tests/ -v --tb=no
```

## Output Formats

All commands support `--json` for machine-readable output:

```bash
cli-anything-openmanus --json agent tools
cli-anything-openmanus --json project list
```
