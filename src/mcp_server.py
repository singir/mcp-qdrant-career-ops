"""Minimal, network-isolated MCP tool registry skeleton."""

from typing import Any, Callable, Dict, List


class MCPToolRegistry:
    def __init__(self) -> None:
        self._tools: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {}

    def register(self, name: str, handler: Callable[[Dict[str, Any]], Dict[str, Any]]) -> None:
        self._tools[name] = handler

    def list_tools(self) -> List[str]:
        return sorted(self._tools.keys())

    def invoke(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        if name not in self._tools:
            return {"status": "error", "error": f"Unknown tool: {name}"}
        return {"status": "ok", "result": self._tools[name](args)}
