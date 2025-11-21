import re
import html

def clean_text(text: str) -> str:
    """Cleans and normalizes review text."""
    if not text:
        return ""
    
    # Decode HTML entities
    text = html.unescape(text)
    
    # Remove URLs
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    
    # Remove special characters but keep punctuation that matters for sentiment
    # We keep . , ! ? ' and alphanumeric
    text = re.sub(r'[^a-zA-Z0-9\s.,!?\']', '', text)
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text
