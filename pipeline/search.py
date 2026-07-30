import asyncio

async def search_tavily(query: str) -> dict:
    """Mock integration for Tavily search API."""
    await asyncio.sleep(0.8)
    return {"results": []}
