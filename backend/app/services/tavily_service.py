import json
from typing import Any

from tavily import TavilyClient

from app.core.config import settings


class TavilyService:
    def __init__(self) -> None:
        self._client: TavilyClient | None = None

    @property
    def client(self) -> TavilyClient:
        if self._client is None:
            if not settings.tavily_api_key:
                raise ValueError("TAVILY_API_KEY is not configured")
            self._client = TavilyClient(api_key=settings.tavily_api_key)
        return self._client

    def search(self, query: str, max_results: int = 5) -> list[dict[str, Any]]:
        response = self.client.search(
            query=query,
            search_depth="advanced",
            max_results=max_results,
            include_answer=True,
            include_raw_content=False,
        )
        results = []
        for item in response.get("results", []):
            results.append(
                {
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "snippet": item.get("content", "")[:500],
                    "score": item.get("score", 0.0),
                }
            )
        return results

    def search_multiple(self, queries: list[str], max_results: int = 3) -> list[dict[str, Any]]:
        all_results: list[dict[str, Any]] = []
        seen_urls: set[str] = set()
        for query in queries:
            for result in self.search(query, max_results=max_results):
                if result["url"] not in seen_urls:
                    seen_urls.add(result["url"])
                    result["query"] = query
                    all_results.append(result)
        return all_results


tavily_service = TavilyService()
