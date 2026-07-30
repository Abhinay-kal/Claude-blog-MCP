import asyncio

async def check_safety(text: str) -> dict:
    """Mock integration for AuditNLG."""
    await asyncio.sleep(0.6)
    return {"is_safe": True, "flags": []}
