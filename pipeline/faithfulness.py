import asyncio
import logging
from functools import lru_cache

# Using Cross-Encoder instead of RAGAS
from sentence_transformers import CrossEncoder

logger = logging.getLogger(__name__)

# We use the singleton pattern again because loading the ML model takes a moment
# DeBERTa-v3 is the industry standard for NLI (Natural Language Inference)
@lru_cache(maxsize=1)
def get_nli_model():
    # This downloads a ~400MB model on first run, then runs entirely on your local CPU!
    return CrossEncoder('cross-encoder/nli-deberta-v3-base')

def _check_faithfulness_sync(draft_text: str, reference_material: str) -> dict:
    """
    Synchronous function for NLI (Natural Language Inference).
    It checks if the draft_text is logically entailed by the reference_material.
    """
    model = get_nli_model()
    
    # NLI models expect a pair of texts: (Premise, Hypothesis)
    # Premise = The truth (Reference Material)
    # Hypothesis = The claim (Draft Text)
    pair = [(reference_material, draft_text)]
    
    # The model outputs 3 scores: [Contradiction, Entailment, Neutral]
    scores = model.predict(pair)[0]
    
    contradiction_score = float(scores[0])
    entailment_score = float(scores[1])
    neutral_score = float(scores[2])
    
    # If entailment is the highest score, the text is faithful!
    # If contradiction is highest, it hallucinated fake facts.
    is_faithful = entailment_score > contradiction_score
    
    return {
        "faithfulness_score": entailment_score,
        "contradiction_risk": contradiction_score,
        "is_faithful": is_faithful,
        "model_used": "cross-encoder/nli-deberta-v3-base"
    }

async def check_faithfulness(draft_text: str, reference_material: str, max_retries: int = 1) -> dict:
    """
    Async wrapper for NLI.
    Because this runs entirely locally on our CPU, we DO NOT need Exponential Backoff!
    There are no API rate limits. We just run it in a thread so we don't freeze the server.
    """
    try:
        # Offload the heavy math computation to a background thread
        return await asyncio.to_thread(_check_faithfulness_sync, draft_text, reference_material)
    except Exception as e:
        logger.error(f"NLI evaluation failed: {e}")
        return {"error": f"Faithfulness check failed: {str(e)}"}
