import asyncio
from typing import Any, Dict, List, Optional

from ..utils.openmanus_backend import (
    create_agent,
    get_agent_status,
    get_agent_messages,
    get_agent_tools,
    run_agent,
    run_flow,
)


async def run_single_agent(
    prompt: str,
    agent_type: str = "manus",
    max_steps: int = 20,
    config_path: Optional[str] = None,
) -> Dict[str, Any]:
    agent = await create_agent(agent_type, config_path, max_steps)
    try:
        result = await run_agent(agent, prompt)
        return {
            "result": result or "(no output)",
            "status": get_agent_status(agent),
            "messages": get_agent_messages(agent),
        }
    finally:
        await agent.cleanup()


async def run_planning_flow(
    prompt: str,
    agents: Optional[Dict[str, Any]] = None,
    agent_types: Optional[List[str]] = None,
    config_path: Optional[str] = None,
) -> Dict[str, Any]:
    if agents is None:
        agents = {}
        types = agent_types or ["manus"]
        for at in types:
            agents[at] = await create_agent(at, config_path)

    result = await run_flow(agents, "planning", prompt)
    return {
        "result": result or "(no output)",
        "agent_count": len(agents),
    }


def list_agent_tools(agent_type: str = "manus") -> List[Dict[str, str]]:
    async def _inner():
        agent = await create_agent(agent_type)
        try:
            return get_agent_tools(agent)
        finally:
            await agent.cleanup()

    return asyncio.run(_inner())


def agent_info(agent_type: str = "manus") -> Dict[str, Any]:
    async def _inner():
        agent = await create_agent(agent_type)
        try:
            return {
                "type": agent_type,
                "status": get_agent_status(agent),
                "tools": get_agent_tools(agent),
            }
        finally:
            await agent.cleanup()

    return asyncio.run(_inner())


def list_agent_types() -> List[Dict[str, str]]:
    return [
        {"name": "manus", "description": "General-purpose agent with all tools"},
        {"name": "data_analysis", "description": "Specialized data analysis agent"},
    ]
