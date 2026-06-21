import json
import os
import shutil
import tempfile
from pathlib import Path

import pytest

from cli_anything.openmanus.core.project import (
    create_project,
    delete_project,
    list_projects,
    open_project,
    project_info,
    save_session,
)
from cli_anything.openmanus.core.session import Session
from cli_anything.openmanus.core.agent import list_agent_types


# ---- Project Tests ----


@pytest.fixture
def tmp_projects_dir():
    old = os.environ.get("CLI_ANYTHING_OPENMANUS_DIR")
    tmp = tempfile.mkdtemp()
    os.environ["CLI_ANYTHING_OPENMANUS_DIR"] = tmp
    yield Path(tmp)
    shutil.rmtree(tmp)
    if old:
        os.environ["CLI_ANYTHING_OPENMANUS_DIR"] = old
    else:
        del os.environ["CLI_ANYTHING_OPENMANUS_DIR"]


def test_create_project(tmp_projects_dir):
    result = create_project("test-proj")
    assert result["name"] == "test-proj"
    assert (tmp_projects_dir / "test-proj" / "session.json").exists()


def test_create_project_duplicate(tmp_projects_dir):
    create_project("dup")
    with pytest.raises(FileExistsError):
        create_project("dup")


def test_create_project_overwrite(tmp_projects_dir):
    create_project("dup")
    result = create_project("dup", overwrite=True)
    assert result["name"] == "dup"


def test_list_projects(tmp_projects_dir):
    create_project("a")
    create_project("b")
    projects = list_projects()
    names = [p["name"] for p in projects]
    assert "a" in names
    assert "b" in names


def test_open_nonexistent(tmp_projects_dir):
    with pytest.raises(FileNotFoundError):
        open_project("nope")


def test_open_project(tmp_projects_dir):
    create_project("my-p")
    data = open_project("my-p")
    assert data["name"] == "my-p"
    assert "messages" in data
    assert "state" in data


def test_delete_project(tmp_projects_dir):
    create_project("del-me")
    assert (tmp_projects_dir / "del-me").exists()
    delete_project("del-me")
    assert not (tmp_projects_dir / "del-me").exists()


def test_save_session(tmp_projects_dir):
    create_project("save-test")
    msgs = [{"role": "user", "content": "hello"}]
    save_session("save-test", messages=msgs, state="saved")
    data = open_project("save-test")
    assert len(data["messages"]) == 1
    assert data["messages"][0]["content"] == "hello"


def test_project_info(tmp_projects_dir):
    create_project("info-test")
    info = project_info("info-test")
    assert info["name"] == "info-test"
    assert "workspace_files" in info


# ---- Session Tests ----


def test_session_add_message():
    s = Session()
    s.add_message({"role": "user", "content": "hi"})
    assert len(s.messages) == 1
    assert s.messages[0]["content"] == "hi"


def test_session_undo_redo():
    s = Session()
    s.add_message({"role": "user", "content": "first"})
    s.add_message({"role": "assistant", "content": "second"})
    assert len(s.messages) == 2
    assert s.undo() is True
    assert len(s.messages) == 1
    assert s.messages[0]["content"] == "first"
    assert s.redo() is True
    assert len(s.messages) == 2
    assert s.undo() is True
    assert len(s.messages) == 1
    assert s.undo() is True
    assert len(s.messages) == 0
    assert s.undo() is False


def test_session_clear():
    s = Session()
    s.add_message({"role": "user", "content": "x"})
    assert len(s.messages) == 1
    s.clear()
    assert len(s.messages) == 0


# ---- Agent Tests ----


def test_list_agent_types():
    types = list_agent_types()
    names = [t["name"] for t in types]
    assert "manus" in names
    assert "data_analysis" in names
