import os
import asyncio
import logging
from tavily import TavilyClient

logger = logging.getLogger(__name__)

# Initialize client lazily to ensure environment variables are loaded first
_tavily_client = None

def get_tavily_client():
    global _tavily_client
    if _tavily_client is None:
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            raise ValueError("TAVILY_API_KEY environment variable is not set.")
        _tavily_client = TavilyClient(api_key=api_key)
    return _tavily_client

def _search_tavily_sync(query: str) -> dict:
    """Synchronous function to query Tavily."""
    client = get_tavily_client()
    
    # We use search_depth="advanced" to get high quality sources for our blog,
    # and include_answer=True to get a synthesized response we can inject easily.
    response = client.search(
        query=query,
        search_depth="advanced",
        include_answer=True,
        max_results=3
    )
    
    return {
        "answer": response.get("answer"),
        "sources": [{"title": r.get("title"), "url": r.get("url")} for r in response.get("results", [])]
    }

async def search_tavily(query: str, max_retries: int = 2) -> dict:
    """
    Async wrapper for Tavily Search API.
    Handles network failures and missing API keys gracefully.
    """
    base_delay = 1.0

    for attempt in range(max_retries):
        try:
            return await asyncio.to_thread(_search_tavily_sync, query)
        except ValueError as ve:
            # Missing API key - fail fast without retrying
            return {"error": str(ve)}
        except Exception as e:
            # Network error or rate limit
            if attempt == max_retries - 1:
                logger.error(f"Tavily search failed after {max_retries} attempts: {e}")
                return {"error": f"Search failed: {str(e)}"}
            
            sleep_time = base_delay * (2 ** attempt)
            logger.warning(f"Tavily API error. Retrying in {sleep_time}s...")
            await asyncio.sleep(sleep_time)
