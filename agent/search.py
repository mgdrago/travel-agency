import os, requests
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"

def tavily_search(query: str, max_results: int = 3) -> List[Dict]:
    """Return [{title, url}] via Tavily, or mock if DEMO_MODE/no key."""
    if DEMO_MODE or not TAVILY_API_KEY:
        return [
            {"title": "Example Source A", "url": "https://example.com/a"},
            {"title": "Example Source B (PDF)", "url": "https://example.com/b.pdf"},
            {"title": "Example Source C", "url": "https://example.com/c"},
        ][:max_results]
    try:
        resp = requests.post(
            "https://api.tavily.com/search",
            json={
                "api_key": TAVILY_API_KEY,
                "query": query,
                "max_results": max_results,
                "include_answer": False,
                "search_depth": "basic"
            },
            timeout=30
        )
        resp.raise_for_status()
        data = resp.json()
        out = []
        for r in data.get("results", [])[:max_results]:
            out.append({"title": r.get("title") or r.get("url"), "url": r.get("url")})
        return out
    except Exception:
        return []
