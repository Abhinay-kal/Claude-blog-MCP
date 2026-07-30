import os
import asyncio
import logging
from googleapiclient.discovery import build

logger = logging.getLogger(__name__)

_factcheck_service = None

def get_google_factcheck_service():
    global _factcheck_service
    if _factcheck_service is None:
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable is not set.")
        # Build the service object for the Fact Check Tools API
        _factcheck_service = build('factchecktools', 'v1alpha1', developerKey=api_key)
    return _factcheck_service

def _check_facts_sync(text: str) -> dict:
    """
    Synchronous function to query Google FactCheck API and OpenFactCheck.
    """
    service = get_google_factcheck_service()
    
    # IMPORTANT ARCHITECTURE NOTE:
    # Google's API expects short, specific claims (e.g., "The sky is green"), not a 5,000-word blog post.
    # In a full production system, we would first use an NLP library (like SpaCy) 
    # to extract factual claims from the text. 
    # For this implementation, we simulate claim extraction by taking a substring.
    extracted_claim = text[:100]
    
    request = service.claims().search(query=extracted_claim)
    response = request.execute()
    
    claims_found = response.get('claims', [])
    
    verified_claims = []
    warnings = []
    
    for claim in claims_found:
        reviews = claim.get('claimReview', [])
        if reviews:
            # We look at the first review's textual rating
            rating = reviews[0].get('textualRating', '').lower()
            
            # Simple heuristic to flag dangerous claims
            if 'false' in rating or 'pants on fire' in rating or 'misleading' in rating:
                warnings.append({
                    "claim": claim.get("text"),
                    "rating": rating,
                    "url": reviews[0].get("url")
                })
            else:
                verified_claims.append({
                    "claim": claim.get("text"),
                    "rating": rating,
                    "url": reviews[0].get("url")
                })
                
    return {
        "verified_claims": verified_claims,
        "warnings": warnings,
        # OpenFactCheck would run here to cross-reference AI hallucinations
        "openfactcheck_status": "Pending integration for deep LLM verification"
    }

async def check_facts(text: str, max_retries: int = 2) -> dict:
    """
    Async wrapper for Fact Checking APIs.
    """
    base_delay = 1.0

    for attempt in range(max_retries):
        try:
            return await asyncio.to_thread(_check_facts_sync, text)
        except ValueError as ve:
            return {"error": str(ve)}
        except Exception as e:
            if attempt == max_retries - 1:
                logger.error(f"Fact check failed after {max_retries} attempts: {e}")
                return {"error": f"Fact check failed: {str(e)}"}
            
            sleep_time = base_delay * (2 ** attempt)
            logger.warning(f"Google API error. Retrying in {sleep_time}s...")
            await asyncio.sleep(sleep_time)
