import unittest
from src.mcp_server import MCPToolRegistry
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

    def test_mcp_registry_invokes_registered_tool(self) -> None:
        reg = MCPToolRegistry()
        reg.register("ping", lambda args: {"pong": args.get("msg", "ok")})
        self.assertEqual(reg.list_tools(), ["ping"])
        res = reg.invoke("ping", {"msg": "hello"})
        self.assertEqual(res["result"]["pong"], "hello")


if __name__ == "__main__":
    unittest.main()
