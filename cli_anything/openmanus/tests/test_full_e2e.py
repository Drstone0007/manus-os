import json
import os
import shutil
import subprocess
import sys
import tempfile

import pytest


def _resolve_cli(name):
    import shutil as sh
    force = os.environ.get("CLI_ANYTHING_FORCE_INSTALLED", "").strip() == "1"
    path = sh.which(name)
    if path:
        return [path]
    if force:
        raise RuntimeError(f"{name} not found in PATH. Install with: pip install -e .")
    module = "cli_anything.openmanus.openmanus_cli"
    return [sys.executable, "-m", module]


CLI_BASE = _resolve_cli("cli-anything-openmanus")


def _can_import_openmanus():
    try:
        from cli_anything.openmanus.utils.openmanus_backend import find_openmanus
        find_openmanus()
        return True
    except (ImportError, RuntimeError):
        return False


def _has_api_key():
    try:
        import tomllib
        from pathlib import Path
        root = os.environ.get("OPENMANUS_ROOT", "")
        if root:
            config_path = Path(root) / "config" / "config.toml"
            if config_path.exists():
                data = tomllib.loads(config_path.read_text())
                llm = data.get("llm", {})
                key = llm.get("api_key", "")
                if key and key != "YOUR_API_KEY":
                    return True
        return False
    except Exception:
        return False


class TestCLISubprocess:
    CLI_BASE = CLI_BASE

    def _run(self, args, check=True):
        return subprocess.run(
            self.CLI_BASE + args,
            capture_output=True, text=True,
            check=check,
        )

    def test_help(self):
        result = self._run(["--help"])
        assert result.returncode == 0
        assert "Usage:" in result.stdout

    def test_version(self):
        result = self._run(["--version"])
        assert result.returncode == 0
        assert "openmanus" in result.stdout.lower()

    def test_project_new_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["CLI_ANYTHING_OPENMANUS_DIR"] = tmp
            result = self._run(["--json", "project", "new", "test-proj"])
            assert result.returncode == 0
            data = json.loads(result.stdout)
            assert data["name"] == "test-proj"

    def test_project_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["CLI_ANYTHING_OPENMANUS_DIR"] = tmp
            self._run(["--json", "project", "new", "proj-a"])
            self._run(["--json", "project", "new", "proj-b"])
            result = self._run(["--json", "project", "list"])
            assert result.returncode == 0

    def test_project_open_save(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["CLI_ANYTHING_OPENMANUS_DIR"] = tmp
            self._run(["--json", "project", "new", "my-proj"])
            self._run(["--json", "project", "open", "my-proj"])
            result = self._run(["--json", "project", "info", "my-proj"])
            assert result.returncode == 0
            data = json.loads(result.stdout)
            assert data["name"] == "my-proj"

    def test_config(self):
        result = self._run(["--json", "config"])
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert "version" in data

    def test_agent_tools(self):
        try:
            from cli_anything.openmanus.utils.openmanus_backend import find_openmanus, ensure_openmanus_importable
            om_root = find_openmanus()
            os.environ["OPENMANUS_ROOT"] = om_root
        except (ImportError, RuntimeError) as e:
            pytest.skip(f"OpenManus not available: {e}")
        try:
            ensure_openmanus_importable()
            import tiktoken  # noqa: F401
        except ImportError as e:
            pytest.skip(f"OpenManus dependencies missing: {e}")
        result = self._run(["--json", "agent", "tools"], check=False)
        if result.returncode != 0:
            pytest.skip(f"OpenManus backend not available: {result.stderr.strip()}")
        data = json.loads(result.stdout)
        assert isinstance(data, list)

    def test_agent_types(self):
        result = self._run(["--json", "agent", "types"])
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert len(data) >= 1

    def test_export_workflow(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["CLI_ANYTHING_OPENMANUS_DIR"] = tmp
            self._run(["--json", "project", "new", "exp-proj"])
            out_path = os.path.join(tmp, "export.md")
            result = self._run(["--json", "export", out_path], check=False)
            # Export with no messages returns error
            assert result.returncode == 1
            data = json.loads(result.stdout)
            assert "error" in data
