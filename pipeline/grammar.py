import asyncio
import logging
import language_tool_python
from functools import lru_cache

logger = logging.getLogger(__name__)

@lru_cache(maxsize=1)
def get_public_tool():
    # Uses the public API instead of a local Java server
    return language_tool_python.LanguageToolPublicAPI('en-US')

def _run_languagetool_sync(text: str) -> dict:
    """Synchronous function that calls the public API."""
    tool = get_public_tool()
    matches = tool.check(text)
    
    corrected_text = language_tool_python.utils.correct(text, matches)
    
    issues = []
    for match in matches:
        issues.append({
            "message": match.message,
            "context": match.context,
            "replacements": match.replacements[:3],
            "ruleId": match.ruleId
        })
        
    return {
        "issues_found": len(matches),
        "corrected_text": corrected_text,
        "details": issues
    }

async def check_grammar(text: str, max_retries: int = 3) -> dict:
    """
    Async wrapper for LanguageTool Public API with Exponential Backoff.
    This strategy helps avoid being permanently blocked if we hit rate limits.
    """
    base_delay = 2.0  # seconds

    for attempt in range(max_retries):
        try:
            return await asyncio.to_thread(_run_languagetool_sync, text)
        except Exception as e:
            error_msg = str(e).lower()
            # If it's a rate limit (HTTP 429) or connection error, we back off and retry
            if "429" in error_msg or "too many requests" in error_msg or "connection" in error_msg:
                if attempt == max_retries - 1:
                    return {"error": "Grammar check failed: Rate limit exceeded after retries."}
                
                # Exponential backoff: 2s, 4s, 8s...
                sleep_time = base_delay * (2 ** attempt)
                logger.warning(f"LanguageTool rate limit hit. Retrying in {sleep_time} seconds...")
                await asyncio.sleep(sleep_time)
            else:
                # If it's a different error (e.g. invalid text), fail immediately
                return {"error": f"Grammar check failed: {str(e)}"}
