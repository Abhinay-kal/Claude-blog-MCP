import asyncio
from pipeline.grammar import check_grammar
from pipeline.fact_check import check_facts
from pipeline.search import search_tavily
from pipeline.safety import check_safety
from pipeline.sentiment import analyze_sentiment
from pipeline.faithfulness import check_faithfulness

async def run_pipeline(draft_text: str, reference_material: str = "") -> dict:
    """
    Coordinates the execution of all verification and rewriting modules concurrently.
    """
    # We kick off all the API calls simultaneously so we don't hit the Claude timeout
    grammar_task = asyncio.create_task(check_grammar(draft_text))
    facts_task = asyncio.create_task(check_facts(draft_text))
    safety_task = asyncio.create_task(check_safety(draft_text))
    sentiment_task = asyncio.create_task(analyze_sentiment(draft_text))
    
    # RAGAS only makes sense if we have reference material
    faithfulness_task = None
    if reference_material:
        faithfulness_task = asyncio.create_task(check_faithfulness(draft_text, reference_material))

    # Wait for all core tasks to finish at the same time
    results = await asyncio.gather(
        grammar_task, 
        facts_task, 
        safety_task, 
        sentiment_task
    )
    
    grammar_result, facts_result, safety_result, sentiment_result = results
    faithfulness_result = await faithfulness_task if faithfulness_task else None

    # We can use Tavily search independently here if fact checking flags something,
    # but for now we'll mock an automatic search integration.
    search_result = await search_tavily(draft_text[:50])

    return {
        "status": "success",
        "original_text": draft_text,
        "polished_text": "This is a placeholder for the final rewritten text.",
        "analysis": {
            "grammar": grammar_result,
            "sentiment": sentiment_result,
            "fact_check": facts_result,
            "safety": safety_result,
            "faithfulness": faithfulness_result,
            "search_context": search_result
        }
    }
