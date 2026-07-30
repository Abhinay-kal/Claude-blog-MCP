import asyncio
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from textblob import TextBlob

# Initialize VADER once at the module level.
# VADER is thread-safe and stateless, so we can share this single instance across all requests.
analyzer = SentimentIntensityAnalyzer()

def _analyze_sentiment_sync(text: str) -> dict:
    """
    Synchronous sentiment analysis using both VADER (great for social/informal text)
    and TextBlob (great for formal text subjectivity).
    """
    # 1. VADER Score (returns a dict with pos, neu, neg, and compound)
    # Compound score ranges from -1 (extremely negative) to +1 (extremely positive)
    vader_scores = analyzer.polarity_scores(text)
    compound = vader_scores['compound']
    
    # Classify the tone based on standard VADER thresholds
    if compound >= 0.05:
        tone = "positive"
    elif compound <= -0.05:
        tone = "negative"
    else:
        tone = "neutral"
        
    # 2. TextBlob Subjectivity
    # Subjectivity ranges from 0.0 (very objective) to 1.0 (very subjective)
    blob = TextBlob(text)
    subjectivity = blob.sentiment.subjectivity
    
    return {
        "tone": tone,
        "vader_compound_score": compound,
        "vader_detailed": {
            "positive": vader_scores['pos'],
            "neutral": vader_scores['neu'],
            "negative": vader_scores['neg']
        },
        "subjectivity_score": subjectivity,
        "is_opinionated": subjectivity > 0.5
    }

async def analyze_sentiment(text: str) -> dict:
    """
    Async wrapper for sentiment analysis.
    While VADER is fast, analyzing a 5,000-word blog post could cause a micro-stutter
    in our event loop, so we offload it to a thread just to be safe.
    """
    try:
        return await asyncio.to_thread(_analyze_sentiment_sync, text)
    except Exception as e:
        return {"error": f"Sentiment analysis failed: {str(e)}"}
