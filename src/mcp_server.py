"""Network-isolated MCP tool registry with optional FastAPI HTTP transport."""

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


def create_fastapi_app(registry: MCPToolRegistry) -> Any:
    """Expose /health, /tools, and /tools/invoke when FastAPI is installed."""
    from fastapi import FastAPI, HTTPException

    app = FastAPI(title="Showcase MCP Server", version="1.0.0")

    @app.get("/health")
    def health() -> Dict[str, str]:
        return {"status": "ok"}

    @app.get("/tools")
    def list_tools() -> Dict[str, List[str]]:
        return {"tools": registry.list_tools()}

    @app.post("/tools/invoke")
    def invoke_tool(payload: Dict[str, Any]) -> Dict[str, Any]:
        name = str(payload.get("name", ""))
        args = payload.get("arguments") or {}
        res = registry.invoke(name, args)
        if res.get("status") != "ok":
            raise HTTPException(status_code=404, detail=res.get("error", "Unknown tool"))
        return res

    return app
