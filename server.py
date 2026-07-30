import asyncio
import json
from mcp.server.fastmcp import FastMCP
from pipeline.orchestrator import run_pipeline

# Initialize FastMCP server
mcp = FastMCP("BlogRewriter")

@mcp.tool()
async def rewrite_and_verify_blog(draft_text: str, reference_material: str = "") -> str:
    """
    Rewrites and verifies a draft blog post by running it through a comprehensive NLP pipeline.
    It checks for grammar, facts, safety, sentiment, and faithfulness to the original source.
    
    Args:
        draft_text: The blog post draft to be rewritten and verified.
        reference_material: Optional source material to check faithfulness against.
        
    Returns:
        A JSON string containing the polished text, analysis results, and any warnings.
    """
    try:
        result = await run_pipeline(draft_text, reference_material)
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)})

if __name__ == "__main__":
    # Starts an HTTP server on port 8000 using Server-Sent Events (SSE)
    # This allows 50 remote laptops to connect via HTTP instead of SSH.
    # Note: FastMCP run_sse automatically binds to 0.0.0.0:8000 by default.
    mcp.run_sse_async()
