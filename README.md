# AI Ops, Custom MCP Servers & 768-d Qdrant RAG

> **Case Study:** [https://irongatelab.com/blog/ai-ops-custom-mcp-servers-qdrant-rag/](https://irongatelab.com/blog/ai-ops-custom-mcp-servers-qdrant-rag/)  
> **Author:** Michael Samuelson ([linkedin.com/in/mikeyitguy](https://www.linkedin.com/in/mikeyitguy/))

Network-Isolated MCP Tooling + Ollama Embeddings + Automated Pipelines

![Architecture Diagram](docs/architecture.png)

## Repository Layout
- `src/rag_schema.py` — Core sanitized reference implementation
- `docs/architecture.png` — High-level architecture diagram
- `tests/` — Unit tests executed in GitHub Actions CI
- `.github/workflows/ci.yml` — Automated verification pipeline

## Run Tests
```bash
python -m unittest discover -s tests -v
```
