"""Network-isolated MCP tool registry with authenticated FastAPI HTTP transport."""

import hmac
import os
from typing import Any, Callable, Dict, List, Optional


class MCPToolRegistry:
    def __init__(self) -> None:
        self._tools: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {}

    def register(self, name: str, handler: Callable[[Dict[str, Any]], Dict[str, Any]]) -> None:
        self._tools[name] = handler

    def list_tools(self) -> List[str]:
        return sorted(self._tools.keys())

    def invoke(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        if name not in self._tools:
            return {"status": "error", "error_type": "not_found", "error": f"Unknown tool: {name}"}
        try:
            return {"status": "ok", "result": self._tools[name](args)}
        except Exception as exc:
            return {"status": "error", "error_type": "handler_error", "error": f"Tool execution failed: {type(exc).__name__}"}


def create_fastapi_app(registry: MCPToolRegistry, bearer_token: Optional[str] = None) -> Any:
    """Expose /health and fail-closed Bearer-authenticated /tools & /tools/invoke."""
    from fastapi import Depends, FastAPI, HTTPException, Request
    from pydantic import BaseModel, Field

    class ToolInvokeRequest(BaseModel):
        name: str = Field(min_length=1, max_length=128)
        arguments: Dict[str, Any] = Field(default_factory=dict)

    def _verify_auth(request: Request) -> None:
        expected = (bearer_token if bearer_token is not None else os.environ.get("MCP_AUTH_TOKEN", "")).strip()
        if not expected:
            raise HTTPException(status_code=401, detail="MCP auth token not configured")
        header = (request.headers.get("authorization") or "").strip()
        if not header.lower().startswith("bearer "):
            raise HTTPException(status_code=401, detail="Missing Bearer token")
        supplied = header[7:].strip()
        if not supplied or not hmac.compare_digest(supplied.encode("utf-8"), expected.encode("utf-8")):
            raise HTTPException(status_code=401, detail="Invalid Bearer token")

    app = FastAPI(title="Showcase MCP Server", version="1.0.0")

    @app.get("/health")
    def health() -> Dict[str, str]:
        return {"status": "ok"}

    @app.get("/tools", dependencies=[Depends(_verify_auth)])
    def list_tools() -> Dict[str, List[str]]:
        return {"tools": registry.list_tools()}

    @app.post("/tools/invoke", dependencies=[Depends(_verify_auth)])
    def invoke_tool(payload: ToolInvokeRequest) -> Dict[str, Any]:
        res = registry.invoke(payload.name, payload.arguments)
        if res.get("status") != "ok":
            if res.get("error_type") == "not_found":
                raise HTTPException(status_code=404, detail=res.get("error", "Unknown tool"))
            raise HTTPException(status_code=500, detail=res.get("error", "Tool execution failed"))
        return res

    return app
