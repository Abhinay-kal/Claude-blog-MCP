import asyncio

async def check_faithfulness(draft: str, source: str) -> dict:
    """Mock integration for RAGAS."""
    await asyncio.sleep(1.2)
    return {"score": 0.95}
