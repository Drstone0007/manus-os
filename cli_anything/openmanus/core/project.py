import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


def _projects_dir() -> Path:
    return Path(
        os.environ.get(
            "CLI_ANYTHING_OPENMANUS_DIR",
            str(Path.home() / ".local" / "share" / "cli-anything-openmanus" / "projects"),
        )
    )


def _project_path(name: str) -> Path:
    return _projects_dir() / name


def _session_path(name: str) -> Path:
    return _project_path(name) / "session.json"


def _workspace_path(name: str) -> Path:
    return _project_path(name) / "workspace"


def list_projects() -> List[Dict[str, Any]]:
    pd = _projects_dir()
    if not pd.exists():
        return []
    projects = []
    for d in sorted(pd.iterdir()):
        if d.is_dir():
            sess = _session_path(d.name)
            meta = {}
            if sess.exists():
                try:
                    data = json.loads(sess.read_text())
                    meta = {
                        "created": data.get("created", ""),
                        "modified": data.get("modified", ""),
                        "message_count": len(data.get("messages", [])),
                    }
                except (json.JSONDecodeError, OSError):
                    pass
            projects.append({"name": d.name, **meta})
    return projects


def create_project(name: str, overwrite: bool = False) -> Dict[str, Any]:
    path = _project_path(name)
    if path.exists() and not overwrite:
        raise FileExistsError(
            f"Project '{name}' already exists. Use --overwrite to replace."
        )
    path.mkdir(parents=True, exist_ok=True)
    ws = _workspace_path(name)
    ws.mkdir(exist_ok=True)

    now = datetime.now(timezone.utc).isoformat()
    session = {
        "project": name,
        "created": now,
        "modified": now,
        "messages": [],
        "state": "idle",
    }
    sp = _session_path(name)
    with open(sp, "w") as f:
        json.dump(session, f, indent=2)

    return {"name": name, "path": str(path), "created": now}


def open_project(name: str) -> Dict[str, Any]:
    path = _project_path(name)
    if not path.exists():
        raise FileNotFoundError(f"Project '{name}' not found.")
    sp = _session_path(name)
    if not sp.exists():
        return {"name": name, "path": str(path), "messages": [], "state": "idle"}
    data = json.loads(sp.read_text())
    return {
        "name": name,
        "path": str(path),
        "messages": data.get("messages", []),
        "state": data.get("state", "idle"),
        "created": data.get("created", ""),
        "modified": data.get("modified", ""),
    }


def save_session(
    name: str,
    messages: List[Dict[str, Any]],
    state: str = "idle",
) -> Dict[str, Any]:
    path = _project_path(name)
    path.mkdir(parents=True, exist_ok=True)
    sp = _session_path(name)
    now = datetime.now(timezone.utc).isoformat()

    existing = {}
    if sp.exists():
        existing = json.loads(sp.read_text())

    session = {
        "project": name,
        "created": existing.get("created", now),
        "modified": now,
        "messages": messages,
        "state": state,
    }
    with open(sp, "w") as f:
        json.dump(session, f, indent=2)

    return {"name": name, "saved": True}


def delete_project(name: str) -> Dict[str, Any]:
    path = _project_path(name)
    if not path.exists():
        raise FileNotFoundError(f"Project '{name}' not found.")
    shutil.rmtree(path)
    return {"name": name, "deleted": True}


def project_info(name: str) -> Dict[str, Any]:
    data = open_project(name)
    ws = _workspace_path(name)
    files = []
    if ws.exists():
        files = [f.name for f in ws.iterdir() if f.is_file()]
    data["workspace_files"] = files
    return data
