import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import click

from .core.project import (
    create_project,
    delete_project,
    list_projects,
    open_project,
    project_info,
    save_session,
)
from .core.agent import (
    agent_info,
    list_agent_tools,
    list_agent_types,
    run_planning_flow,
    run_single_agent,
)
from .core.export import export_session
from .core.session import Session
from .utils.repl_skin import ReplSkin

VERSION = "1.0.0"
SOFTWARE = "openmanus"


class Output:
    def __init__(self, json_mode: bool = False):
        self.json_mode = json_mode

    def emit(self, data: Any):
        if self.json_mode:
            print(json.dumps(data, indent=2, default=str))
        elif isinstance(data, dict):
            for k, v in data.items():
                if isinstance(v, (list, dict)):
                    print(f"  {k}: {json.dumps(v, default=str)}")
                else:
                    print(f"  {k}: {v}")
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, dict):
                    print(json.dumps(item, default=str))
                else:
                    print(item)
        else:
            print(data)


@click.group(invoke_without_command=True)
@click.option("--json", "json_flag", is_flag=True, help="JSON output mode")
@click.version_option(version=VERSION, prog_name=f"cli-anything-{SOFTWARE}")
@click.pass_context
def cli(ctx, json_flag):
    ctx.ensure_object(dict)
    ctx.obj["output"] = Output(json_mode=json_flag)
    ctx.obj["session"] = Session()
    if ctx.invoked_subcommand is None:
        ctx.invoke(repl)


# ---- project commands ----


@cli.group()
def project():
    """Manage agent projects/sessions"""


@project.command("new")
@click.argument("name")
@click.option("--overwrite", is_flag=True, help="Overwrite existing project")
@click.pass_context
def project_new(ctx, name, overwrite):
    """Create a new project"""
    try:
        result = create_project(name, overwrite=overwrite)
        ctx.obj["output"].emit(result)
    except FileExistsError as e:
        ctx.obj["output"].emit({"error": str(e)})
        sys.exit(1)


@project.command("list")
@click.pass_context
def project_list(ctx):
    """List all projects"""
    projects = list_projects()
    if not projects:
        ctx.obj["output"].emit("No projects found.")
        return
    ctx.obj["output"].emit(projects)


@project.command("open")
@click.argument("name")
@click.pass_context
def project_open(ctx, name):
    """Open an existing project"""
    try:
        data = open_project(name)
        ctx.obj["session"] = Session(name)
        for msg in data.get("messages", []):
            ctx.obj["session"].add_message(msg)
        ctx.obj["output"].emit(data)
    except FileNotFoundError as e:
        ctx.obj["output"].emit({"error": str(e)})
        sys.exit(1)


@project.command("info")
@click.argument("name")
@click.pass_context
def project_info_cmd(ctx, name):
    """Show project details"""
    try:
        data = project_info(name)
        ctx.obj["output"].emit(data)
    except FileNotFoundError as e:
        ctx.obj["output"].emit({"error": str(e)})
        sys.exit(1)


@project.command("delete")
@click.argument("name")
@click.option("--force", is_flag=True, help="Delete without confirmation")
@click.pass_context
def project_delete(ctx, name, force):
    """Delete a project"""
    if not force:
        click.confirm(f"Delete project '{name}'?", abort=True)
    try:
        result = delete_project(name)
        ctx.obj["output"].emit(result)
    except FileNotFoundError as e:
        ctx.obj["output"].emit({"error": str(e)})
        sys.exit(1)


@project.command("save")
@click.argument("name", required=False)
@click.pass_context
def project_save(ctx, name):
    """Save current session to project"""
    sess = ctx.obj["session"]
    proj = name or sess.project_name
    result = save_session(
        proj,
        messages=sess.messages,
        state="saved",
    )
    ctx.obj["output"].emit(result)


# ---- agent commands ----


@cli.group()
def agent():
    """Run and manage agents"""


@agent.command("run")
@click.argument("prompt", required=False)
@click.option("-t", "--agent-type", default="manus", help="Agent type")
@click.option("--max-steps", default=20, type=int, help="Max execution steps")
@click.option("--flow", is_flag=True, help="Use planning flow")
@click.pass_context
def agent_run(ctx, prompt, agent_type, max_steps, flow):
    """Run an agent with a prompt"""
    if not prompt:
        prompt = click.prompt("Enter your prompt")
    out = ctx.obj["output"]

    async def _run():
        if flow:
            return await run_planning_flow(
                prompt=prompt,
                agent_types=[agent_type],
            )
        else:
            return await run_single_agent(
                prompt=prompt,
                agent_type=agent_type,
                max_steps=max_steps,
            )

    try:
        result = asyncio.run(_run())
        out.emit(result)
        sess = ctx.obj["session"]
        sess.add_message({"role": "user", "content": prompt})
        sess.add_message({"role": "assistant", "content": result.get("result", "")})
    except Exception as e:
        out.emit({"error": str(e)})
        sys.exit(1)


@agent.command("tools")
@click.option("-t", "--agent-type", default="manus", help="Agent type")
@click.pass_context
def agent_tools(ctx, agent_type):
    """List available tools for an agent type"""
    try:
        tools = list_agent_tools(agent_type)
        ctx.obj["output"].emit(tools)
    except Exception as e:
        ctx.obj["output"].emit({"error": str(e)})
        sys.exit(1)


@agent.command("types")
@click.pass_context
def agent_types(ctx):
    """List available agent types"""
    types = list_agent_types()
    ctx.obj["output"].emit(types)


@agent.command("info")
@click.option("-t", "--agent-type", default="manus", help="Agent type")
@click.pass_context
def agent_info_cmd(ctx, agent_type):
    """Show agent type details"""
    try:
        info = agent_info(agent_type)
        ctx.obj["output"].emit(info)
    except Exception as e:
        ctx.obj["output"].emit({"error": str(e)})
        sys.exit(1)


# ---- session commands ----


@cli.group()
def session():
    """Manage conversation sessions"""


@session.command("show")
@click.option("-n", "--count", default=10, type=int, help="Messages to show")
@click.pass_context
def session_show(ctx, count):
    """Show recent session messages"""
    sess = ctx.obj["session"]
    msgs = sess.messages[-count:]
    out = ctx.obj["output"]
    for i, msg in enumerate(msgs):
        role = msg.get("role", "?").upper()
        content = (msg.get("content", "") or "")[:200]
        entry = {"index": len(sess.messages) - count + i, "role": role}
        if msg.get("tool_calls"):
            entry["tool_calls"] = True
        if content:
            entry["content"] = content
        out.emit(entry)


@session.command("undo")
@click.pass_context
def session_undo(ctx):
    """Undo last action"""
    sess = ctx.obj["session"]
    if sess.undo():
        ctx.obj["output"].emit({"status": "undone"})
    else:
        ctx.obj["output"].emit({"status": "nothing to undo"})


@session.command("redo")
@click.pass_context
def session_redo(ctx):
    """Redo previously undone action"""
    sess = ctx.obj["session"]
    if sess.redo():
        ctx.obj["output"].emit({"status": "redone"})
    else:
        ctx.obj["output"].emit({"status": "nothing to redo"})


@session.command("clear")
@click.pass_context
def session_clear(ctx):
    """Clear session messages"""
    ctx.obj["session"].clear()
    ctx.obj["output"].emit({"status": "cleared"})


# ---- export commands ----


@cli.command()
@click.argument("output_path")
@click.option("-f", "--format", "fmt", default="md", help="Output format (md|json)")
@click.pass_context
def export(ctx, output_path, fmt):
    """Export session to file"""
    sess = ctx.obj["session"]
    if not sess.messages:
        ctx.obj["output"].emit({"error": "No messages to export"})
        sys.exit(1)
    result = export_session(sess.messages, output_path, fmt)
    ctx.obj["output"].emit(result)


# ---- config command ----


@cli.command()
@click.pass_context
def config(ctx):
    """Show configuration info"""
    openmanus_root = os.environ.get("OPENMANUS_ROOT", "not set")
    projects_dir = Path.home() / ".local" / "share" / "cli-anything-openmanus" / "projects"
    ctx.obj["output"].emit({
        "openmanus_root": openmanus_root,
        "projects_dir": str(projects_dir),
        "version": VERSION,
    })


# ---- version command ----


@cli.command()
@click.pass_context
def version(ctx):
    """Show version information"""
    ctx.obj["output"].emit({
        "cli": f"cli-anything-{SOFTWARE}",
        "version": VERSION,
    })


# ---- repl command ----


@cli.command()
@click.option("--project", "project_name", help="Project name to load")
@click.pass_context
def repl(ctx, project_name):
    """Start interactive REPL session"""
    out = ctx.obj["output"]
    skin = ReplSkin(SOFTWARE, VERSION)
    skin.print_banner()

    if project_name:
        try:
            data = open_project(project_name)
            ctx.obj["session"] = Session(project_name)
            for msg in data.get("messages", []):
                ctx.obj["session"].add_message(msg)
            skin.success(f"Loaded project: {project_name}")
        except FileNotFoundError:
            skin.error(f"Project '{project_name}' not found")

    sess = ctx.obj["session"]
    pt_session = skin.create_prompt_session()
    commands = {
        "run <prompt>": "Run agent with a prompt",
        "run --flow <prompt>": "Run planning flow",
        "session": "Show recent messages",
        "undo": "Undo last action",
        "redo": "Redo last action",
        "clear": "Clear session",
        "save [name]": "Save session to project",
        "project list": "List projects",
        "project new <name>": "Create new project",
        "export <path>": "Export session to file",
        "tools": "List available tools",
        "help": "Show this help",
        "exit": "Exit REPL",
    }

    while True:
        try:
            line = skin.get_input(
                pt_session,
                project=sess.project_name,
                messages=len(sess.messages),
            )
        except (EOFError, KeyboardInterrupt):
            skin.print_goodbye()
            break

        line = line.strip()
        if not line:
            continue
        if line in ("exit", "quit"):
            skin.print_goodbye()
            break
        if line in ("help", "?"):
            skin.help(commands)
            continue

        parts = line.split(maxsplit=1)
        cmd = parts[0].lower()
        rest = parts[1] if len(parts) > 1 else ""

        try:
            if cmd == "run":
                if not rest:
                    skin.error("Usage: run <prompt>")
                    continue
                is_flow = rest.startswith("--flow ")
                prompt = rest[7:] if is_flow else rest
                if is_flow:
                    result = asyncio.run(run_planning_flow(prompt=prompt))
                else:
                    result = asyncio.run(run_single_agent(prompt=prompt))
                sess.add_message({"role": "user", "content": prompt})
                sess.add_message({"role": "assistant", "content": result.get("result", "")})
                skin.success("Done")
                print(f"\n  {result.get('result', '')[:500]}")

            elif cmd == "session":
                msgs = sess.messages[-10:]
                if not msgs:
                    skin.info("No messages")
                else:
                    skin.table(
                        ["#", "Role", "Content"],
                        [
                            [str(i), m.get("role", "?"), (m.get("content", "") or "")[:80]]
                            for i, m in enumerate(msgs)
                        ],
                    )

            elif cmd == "undo":
                skin.success("Undone" if sess.undo() else "Nothing to undo")

            elif cmd == "redo":
                skin.success("Redone" if sess.redo() else "Nothing to redo")

            elif cmd == "clear":
                sess.clear()
                skin.success("Cleared")

            elif cmd == "save":
                proj = rest or sess.project_name
                save_session(proj, messages=sess.messages)
                skin.success(f"Saved as '{proj}'")

            elif cmd == "project":
                sub = rest.split()
                if not sub:
                    skin.error("Usage: project list|new|open|info|delete")
                elif sub[0] == "list":
                    projects = list_projects()
                    if projects:
                        skin.table(
                            ["Name", "Created", "Messages"],
                            [
                                [p.get("name", ""), p.get("created", "")[:10], str(p.get("message_count", 0))]
                                for p in projects
                            ],
                        )
                    else:
                        skin.info("No projects")
                elif sub[0] == "new" and len(sub) >= 2:
                    result = create_project(sub[1])
                    skin.success(f"Created '{sub[1]}'")
                elif sub[0] == "open" and len(sub) >= 2:
                    data = open_project(sub[1])
                    sess.messages = data.get("messages", [])
                    sess.project_name = sub[1]
                    skin.success(f"Opened '{sub[1]}' ({len(sess.messages)} messages)")
                else:
                    skin.error("Invalid project subcommand")

            elif cmd == "export":
                if not rest:
                    skin.error("Usage: export <path>")
                    continue
                result = export_session(sess.messages, rest)
                skin.success(f"Exported to {result['output']}")

            elif cmd == "tools":
                tools = list_agent_tools()
                skin.table(
                    ["Tool", "Description"],
                    [[t.get("name", ""), t.get("description", "")[:60]] for t in tools],
                )

            elif cmd == "config":
                out.emit({
                    "openmanus_root": os.environ.get("OPENMANUS_ROOT", "not set"),
                    "version": VERSION,
                })

            else:
                skin.error(f"Unknown command: {cmd}")
                skin.info("Type 'help' for available commands")

        except Exception as e:
            skin.error(str(e))
