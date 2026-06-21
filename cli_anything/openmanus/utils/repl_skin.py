import os
import shutil
import textwrap
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

try:
    from prompt_toolkit import PromptSession
    from prompt_toolkit.history import InMemoryHistory
    from prompt_toolkit.styles import Style
    HAS_PROMPT_TOOLKIT = True
except ImportError:
    HAS_PROMPT_TOOLKIT = False


class ReplSkin:
    def __init__(self, software: str, version: str = "1.0.0"):
        self.software = software
        self.version = version
        self._skill_path = self._find_skill_path()

    def _find_skill_path(self) -> str:
        pkg_skill = os.path.join(
            os.path.dirname(__file__), "..", "skills", "SKILL.md"
        )
        if os.path.exists(pkg_skill):
            return os.path.abspath(pkg_skill)
        monorepo_skill = os.path.join(
            os.path.dirname(__file__), "..", "..", "..", "..",
            "skills", f"cli-anything-{self.software}", "SKILL.md",
        )
        if os.path.exists(monorepo_skill):
            return os.path.abspath(monorepo_skill)
        return pkg_skill

    def print_banner(self):
        border = "=" * 60
        name = f"cli-anything-{self.software}"
        print(f"\n{border}")
        print(f"  {name} v{self.version}")
        print(f"  AI Agent CLI for {self.software}")
        print(f"{border}")
        print(f"  Skill file: {self._skill_path}")
        print(f"  Type 'help' for commands, 'exit' to quit")
        print(f"{border}\n")

    def create_prompt_session(self):
        if HAS_PROMPT_TOOLKIT:
            style = Style.from_dict({
                "prompt": "ansicyan bold",
            })
            return PromptSession(
                history=InMemoryHistory(),
                style=style,
            )
        return None

    def get_input(self, session=None, **status):
        parts = [f"({self.software})"]
        for k, v in status.items():
            label = k.replace("_", " ").title()
            if isinstance(v, bool):
                parts.append(f"[{'*' if v else ' '}] {label}")
            else:
                parts.append(f"{label}:{v}")
        prompt_str = " ".join(parts) + " > "
        if session and HAS_PROMPT_TOOLKIT:
            return session.prompt(prompt_str)
        return input(prompt_str)

    def help(self, commands: Dict[str, str]):
        print(f"\n{self.software.upper()} CLI Commands")
        print("-" * 50)
        for cmd, desc in sorted(commands.items()):
            print(f"  {cmd:<30} {desc}")
        print()

    def success(self, msg: str):
        print(f"\u2713 {msg}")

    def error(self, msg: str):
        print(f"\u2717 {msg}")

    def warning(self, msg: str):
        print(f"\u26a0 {msg}")

    def info(self, msg: str):
        print(f"\u25cf {msg}")

    def status(self, key: str, value: str):
        print(f"  {key}: {value}")

    def table(self, headers: List[str], rows: List[List[str]]):
        if not rows:
            self.info("No data")
            return
        col_widths = [
            max(len(str(row[i])) if i < len(row) else 0 for row in rows + [headers])
            for i in range(len(headers))
        ]
        sep = " | "
        header = sep.join(h.ljust(w) for h, w in zip(headers, col_widths))
        print(f"  {header}")
        print(f"  {'-' * len(header)}")
        for row in rows:
            line = sep.join(
                str(row[i]).ljust(col_widths[i]) if i < len(row) else " " * col_widths[i]
                for i in range(len(headers))
            )
            print(f"  {line}")

    def progress(self, current: int, total: int, label: str = ""):
        pct = int(current / total * 100) if total > 0 else 0
        bar_len = 20
        filled = int(bar_len * current / total) if total > 0 else 0
        bar = "\u2588" * filled + "\u2591" * (bar_len - filled)
        label_str = f" {label}" if label else ""
        print(f"  [{bar}] {current}/{total} ({pct}%){label_str}")

    def print_goodbye(self):
        print(f"\nGoodbye from cli-anything-{self.software}!\n")
