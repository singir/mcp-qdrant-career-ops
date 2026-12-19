import unittest
from fastapi.testclient import TestClient

from src.mcp_server import MCPToolRegistry, create_fastapi_app
from src.rag_schema import VECTOR_DIM, build_collection_spec, build_point_payload


class TestRagAndMcp(unittest.TestCase):
    def test_768_dim_spec_and_point(self) -> None:
        spec = build_collection_spec("demo_v1")
        self.assertEqual(spec["vectors"]["size"], VECTOR_DIM)
        point = build_point_payload("doc-1", "Architecture", [0.0] * VECTOR_DIM, ["k3s"])
        self.assertEqual(point["payload"]["tags"], ["k3s"])

    def test_invalid_vector_dim_raises(self) -> None:
        with self.assertRaises(ValueError):
            build_point_payload("doc-2", "Bad", [0.0] * 10)

    def test_mcp_registry_and_error_handling(self) -> None:
        reg = MCPToolRegistry()
        reg.register("ping", lambda args: {"pong": args.get("msg", "ok")})
        reg.register("boom", lambda _args: (_ for _ in ()).throw(RuntimeError("secret stack")))
        self.assertEqual(reg.list_tools(), ["boom", "ping"])
        self.assertEqual(reg.invoke("ping", {"msg": "hello"})["result"]["pong"], "hello")
        err = reg.invoke("boom", {})
        self.assertEqual(err["status"], "error")
        self.assertNotIn("secret stack", err["error"])

    def test_fastapi_auth_validation_and_error_codes(self) -> None:
        reg = MCPToolRegistry()
        reg.register("ping", lambda args: {"pong": args.get("msg", "ok")})
        reg.register("boom", lambda _args: (_ for _ in ()).throw(ValueError("bad")))
        tok = "demo-mcp-val-99"
        client = TestClient(create_fastapi_app(reg, bearer_token=tok))
        self.assertEqual(client.get("/health").status_code, 200)
        self.assertEqual(client.get("/tools").status_code, 401)
        self.assertEqual(client.get("/tools", headers={"Authorization": "Bearer wrong"}).status_code, 401)
        auth = {"Authorization": f"Bearer {tok}"}
        self.assertEqual(client.get("/tools", headers=auth).json()["tools"], ["boom", "ping"])
        self.assertEqual(client.post("/tools/invoke", headers=auth, json={"name": "", "arguments": {}}).status_code, 422)
        self.assertEqual(client.post("/tools/invoke", headers=auth, json={"name": "missing"}).status_code, 404)
        self.assertEqual(client.post("/tools/invoke", headers=auth, json={"name": "boom"}).status_code, 500)
        ok = client.post("/tools/invoke", headers=auth, json={"name": "ping", "arguments": {"msg": "ok"}})
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.json()["result"]["pong"], "ok")

        unconfigured = TestClient(create_fastapi_app(reg, bearer_token=""))
        self.assertEqual(unconfigured.get("/tools", headers=auth).status_code, 401)


if __name__ == "__main__":
    unittest.main()
