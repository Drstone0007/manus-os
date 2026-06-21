from typing import Any, Dict, List, Optional

from ..utils.openmanus_backend import export_messages, get_agent_messages


def export_session(
    messages: List[Dict[str, Any]],
    output_path: str,
    fmt: str = "md",
) -> Dict[str, Any]:
    path = export_messages(messages, output_path, fmt)
    return {"output": path, "format": fmt}


def format_result(result: str, fmt: str = "text") -> str:
    if fmt == "json":
        import json
        return json.dumps({"result": result}, indent=2)
    return result
