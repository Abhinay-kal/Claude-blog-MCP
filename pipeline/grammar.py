import asyncio
import language_tool_python
from functools import lru_cache

# We use a singleton pattern here so we don't start a new Java server for every request.
# With max 5 concurrent users, a single local server instance will easily handle the load.
@lru_cache(maxsize=1)
def get_tool():
    # Initializes a local LanguageTool server (requires Java to be installed)
    return language_tool_python.LanguageTool('en-US')

def _run_languagetool_sync(text: str) -> dict:
    """Synchronous function that actually does the heavy lifting."""
    tool = get_tool()
    matches = tool.check(text)
    
    # We can also automatically apply the corrections if we want
    corrected_text = language_tool_python.utils.correct(text, matches)
    
    # Format the issues for our JSON response
    issues = []
    for match in matches:
        issues.append({
            "message": match.message,
            "context": match.context,
            "replacements": match.replacements[:3], # Top 3 suggestions
            "ruleId": match.ruleId
        })
        
    return {
        "issues_found": len(matches),
        "corrected_text": corrected_text,
        "details": issues
    }

async def check_grammar(text: str) -> dict:
    """
    Async wrapper for LanguageTool.
    Since LanguageTool is synchronous and computationally heavy, we run it in a separate thread
    to prevent blocking the main asyncio event loop.
    """
    # Run the synchronous function in a thread pool
    try:
        return await asyncio.to_thread(_run_languagetool_sync, text)
    except Exception as e:
        return {"error": f"Grammar check failed: {str(e)}"}
