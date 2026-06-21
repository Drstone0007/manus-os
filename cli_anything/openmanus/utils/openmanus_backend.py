import asyncio
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional


def find_openmanus() -> str:
    for p in [
        os.environ.get("OPENMANUS_ROOT", ""),
        os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", ".."),
        os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."),
        str(Path.home() / "OpenManus"),
        "/tmp/OpenManus",
    ]:
        if p and os.path.isfile(os.path.join(p, "main.py")):
            return p
    raise RuntimeError(
        "OpenManus not found. Install it:\n"
        "  git clone https://github.com/FoundationAgents/OpenManus.git\n"
        "  cd OpenManus && pip install -r requirements.txt\n"
        "  export OPENMANUS_ROOT=$(pwd)"
    )


def ensure_openmanus_importable():
    root = find_openmanus()
    if root not in sys.path:
        sys.path.insert(0, root)
    return root


def get_agent_class(agent_type: str = "manus"):
    ensure_openmanus_importable()
    if agent_type == "manus":
        from app.agent.manus import Manus
        return Manus
    elif agent_type == "data_analysis":
        from app.agent.data_analysis import DataAnalysis
        return DataAnalysis
    else:
        raise ValueError(f"Unknown agent type: {agent_type}")


def get_flow_class(flow_type: str = "planning"):
    ensure_openmanus_importable()
    from app.flow.flow_factory import FlowFactory, FlowType
    ft_map = {
        "planning": FlowType.PLANNING,
    }
    return FlowFactory, ft_map.get(flow_type, FlowType.PLANNING)


async def create_agent(
    agent_type: str = "manus",
    config_path: Optional[str] = None,
    max_steps: int = 20,
) -> Any:
    AgentClass = get_agent_class(agent_type)
    if config_path:
        os.environ.setdefault("OPENMANUS_CONFIG", config_path)
    agent = await AgentClass.create(max_steps=max_steps)
    return agent


async def run_agent(agent: Any, prompt: str) -> str:
    result = await agent.run(prompt)
    return result or "No result returned"


async def run_flow(
    agents: Dict[str, Any],
    flow_type: str = "planning",
    prompt: str = "",
) -> str:
    ensure_openmanus_importable()
    FlowFactory, ft = get_flow_class(flow_type)
    flow = FlowFactory.create_flow(
        flow_type=ft,
        agents=agents,
    )
    result = await flow.execute(prompt)
    return result


def get_agent_tools(agent: Any) -> List[Dict[str, Any]]:
    tool_list = []
    if hasattr(agent, "available_tools") and hasattr(agent.available_tools, "tool_map"):
        for name, tool in agent.available_tools.tool_map.items():
            tool_list.append({
                "name": name,
                "description": getattr(tool, "description", ""),
            })
    return tool_list


def get_agent_status(agent: Any) -> Dict[str, Any]:
    return {
        "name": getattr(agent, "name", "unknown"),
        "state": str(getattr(agent, "state", "unknown")),
        "current_step": getattr(agent, "current_step", 0),
        "max_steps": getattr(agent, "max_steps", 0),
        "memory_size": len(getattr(agent, "messages", [])),
    }


def get_agent_messages(agent: Any) -> List[Dict[str, Any]]:
    messages = []
    for msg in getattr(agent, "messages", []):
        messages.append({
            "role": getattr(msg, "role", "unknown"),
            "content": (getattr(msg, "content", "") or "")[:500],
            "tool_calls": bool(getattr(msg, "tool_calls", None)),
        })
    return messages


def export_messages(messages: List[Dict[str, Any]], output_path: str, fmt: str = "md"):
    ext = ".md" if fmt == "md" else ".json"
    path = Path(output_path)
    if path.suffix == "":
        path = path.with_suffix(ext)

    if fmt == "json":
        import json
        with open(path, "w") as f:
            json.dump(messages, f, indent=2, default=str)
    else:
        with open(path, "w") as f:
            f.write(f"# OpenManus Session Export\n\n")
            for i, msg in enumerate(messages):
                role = msg.get("role", "?").upper()
                content = msg.get("content", "")
                f.write(f"## Message {i+1} ({role})\n\n")
                if content:
                    f.write(f"{content}\n\n")
                if msg.get("tool_calls"):
                    f.write("_[Tool calls present]_ \n\n")
        f.write("\n---\n\n*Exported by cli-anything-openmanus*\n")
    return str(path)
