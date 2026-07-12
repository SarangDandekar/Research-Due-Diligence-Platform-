import httpx

from app.core.config import settings


class MCPClient:
    """Client for calling the project's MCP research server."""

    def __init__(self, base_url: str | None = None) -> None:
        self.base_url = (base_url or settings.mcp_server_url).rstrip("/")

    async def search_web(self, query: str, max_results: int = 5) -> list[dict]:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.base_url}/tools/search_web",
                json={"query": query, "max_results": max_results},
            )
            response.raise_for_status()
            return response.json().get("results", [])

    async def get_research_status(self, session_id: int) -> dict:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{self.base_url}/tools/research_status/{session_id}")
            response.raise_for_status()
            return response.json()


mcp_client = MCPClient()
