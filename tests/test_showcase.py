import unittest
from src.mcp_server import MCPToolRegistry
from src.rag_schema import VECTOR_DIM, build_collection_spec


class TestRagAndMcp(unittest.TestCase):
    def test_768_dim_spec(self) -> None:
        spec = build_collection_spec("demo_v1")
        self.assertEqual(spec["vectors"]["size"], VECTOR_DIM)
        self.assertEqual(VECTOR_DIM, 768)

    def test_mcp_registry_invokes_registered_tool(self) -> None:
        reg = MCPToolRegistry()
        reg.register("ping", lambda args: {"pong": args.get("msg", "ok")})
        self.assertEqual(reg.list_tools(), ["ping"])
        res = reg.invoke("ping", {"msg": "hello"})
        self.assertEqual(res["result"]["pong"], "hello")


if __name__ == "__main__":
    unittest.main()
