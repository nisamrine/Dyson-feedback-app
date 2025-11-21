from textblob import TextBlob
from typing import Dict, Any

def analyze_sentiment(text: str) -> Dict[str, Any]:
    """Analyzes sentiment of the text using TextBlob.
    
    Returns:
        Dict containing polarity (-1 to 1) and subjectivity (0 to 1).
    """
    if not text:
        return {"polarity": 0.0, "subjectivity": 0.0}
        
    blob = TextBlob(text)
    return {
        "polarity": blob.sentiment.polarity,
        "subjectivity": blob.sentiment.subjectivity
    }

def extract_keywords(text: str, top_n: int = 5) -> list:
    """Extracts noun phrases as keywords."""
    if not text:
        return []
    
    blob = TextBlob(text)
    # Simple keyword extraction using noun phrases
    # In a real app, we might use TF-IDF or RAKE
    return list(blob.noun_phrases)[:top_n]
