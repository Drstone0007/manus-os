# OpenManus CLI Harness — SOP

## Overview

OpenManus is an open-source framework for building general-purpose AI agents,
developed by the MetaGPT community as an alternative to the invite-only Manus AI.
It follows a planner-driven multi-agent architecture: a planner decomposes tasks,
executors run tools (Python, browser, file editing, search), and an aggregator
synthesizes results.

**Repo:** https://github.com/FoundationAgents/OpenManus

## Architecture

### Agent System

- **BaseAgent** (app/agent/base.py): Abstract Pydantic model with state machine
  (IDLE → RUNNING → FINISHED/ERROR), memory (Message list), and a step loop.
  Subclasses implement `step()`.

- **ToolCallAgent** (app/agent/toolcall.py): Extends BaseAgent with LLM tool-calling.
  The `think()` method sends memory to the LLM and parses tool calls from the
  response; `act()` executes each tool call. This is the workhorse.

- **Manus** (app/agent/manus.py): The general-purpose agent. Loads tools:
  PythonExecute, BrowserUseTool, StrReplaceEditor, AskHuman, Terminate.
  Supports MCP servers (SSE/stdio) for dynamic tool addition.

- **Specialized agents**: DataAnalysis, BrowserAgent, SWE-agent, SandboxAgent.

### Flow System

- **BaseFlow** (app/flow/base.py): Orchestrates multiple agents.
- **PlanningFlow** (app/flow/planning.py): A planner-agent decomposes requests,
  assigns sub-tasks to specialized agents, and tracks completion.
- **FlowFactory** creates flows by type.

### Tool System

- **BaseTool** (app/tool/base.py): Abstract with `execute()` method and
  `to_param()` for OpenAI function-calling schema.
- **ToolCollection**: Manages a list of tools, provides combined schemas.
- Key tools: PythonExecute, BrowserUseTool, StrReplaceEditor, Terminate,
  AskHuman, web_search, file_operators, planning.

### Data Model

- **Message** (app/schema.py): role, content, tool_calls, tool_call_id, name.
- **Memory**: List of Message objects with max_messages limit.
- **AgentState**: IDLE, RUNNING, FINISHED, ERROR enum.

### Configuration

- **Config** singleton (app/config.py): Thread-safe singleton loaded from
  `config/config.toml`. Contains LLM settings, browser settings, sandbox
  settings, search settings, MCP settings.
- Values accessed via `config.llm`, `config.browser_config`, etc.

### Execution Modes

| Mode | Entry Point | Description |
|------|------------|-------------|
| Single agent | `python main.py` | Runs Manus agent with optional `--prompt` |
| Multi-agent flow | `python run_flow.py` | Planning flow with Manus + optional DataAnalysis |
| MCP server | `python run_mcp.py` | MCP tool agent |
| MCP standalone | `python run_mcp_server.py` | Standalone MCP server |
| Sandbox | `python sandbox_main.py` | Sandbox agent |

## CLI Architecture Design

### Command Groups

| Group | Description |
|-------|-------------|
| `project` | Create, open, save, list, info agent projects/sessions |
| `agent` | Run agent tasks (single or flow), inspect status |
| `config` | View/set LLM, browser, search configuration |
| `tool` | List available tools, inspect tool details |
| `session` | Manage conversation history, export/import |
| `export` | Export session results to files (markdown, JSON) |

### State Model

- **Project**: A named directory containing session.json (conversation history)
  and workspace/ (generated artifacts). Serialized as JSON.
- **Session**: In-memory conversation state with undo/redo support.
- State persisted to `~/.local/share/cli-anything-openmanus/projects/`.

### Backend Integration

The CLI wraps OpenManus's Python API directly (not a subprocess). The
`openmanus_backend.py` module provides:

- `create_agent(config_path)` — Initialize a Manus agent with LLM config
- `run_agent(agent, prompt)` — Execute agent.run() asynchronously
- `list_tools(agent)` — Return available tool descriptions
- `get_status(agent)` — Return agent state info

### Output Formats

- Human-readable: Tables, colors, formatted text
- Machine-readable: `--json` flag on all commands
