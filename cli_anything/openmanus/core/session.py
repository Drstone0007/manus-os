import copy
import json
from typing import Any, Dict, List, Optional


class Session:
    def __init__(self, project_name: str = "default"):
        self.project_name = project_name
        self.messages: List[Dict[str, Any]] = []
        self._history: List[List[Dict[str, Any]]] = []
        self._future: List[List[Dict[str, Any]]] = []
        self._max_undo = 50

    def add_message(self, msg: Dict[str, Any]):
        self._history.append(copy.deepcopy(self.messages))
        self.messages.append(msg)
        self._future.clear()
        if len(self._history) > self._max_undo:
            self._history.pop(0)

    def undo(self) -> bool:
        if not self._history:
            return False
        self._future.append(copy.deepcopy(self.messages))
        self.messages = self._history.pop()
        return True

    def redo(self) -> bool:
        if not self._future:
            return False
        self._history.append(copy.deepcopy(self.messages))
        self.messages = self._future.pop()
        return True

    def clear(self):
        self._history.append(copy.deepcopy(self.messages))
        self.messages.clear()
        self._future.clear()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project": self.project_name,
            "message_count": len(self.messages),
            "undo_available": len(self._history) > 0,
            "redo_available": len(self._future) > 0,
            "messages": self.messages[-10:],
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, default=str)
