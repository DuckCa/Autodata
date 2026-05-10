import re

def strip_markdown_json(text: str) -> str:
    """Remove markdown code fences and optional language specifiers, return clean JSON string."""
    text = text.strip()
    if text.startswith("```"):
        # Remove opening fence (```json, ```, etc.)
        text = re.sub(r'^```[a-zA-Z]*\n?', '', text)
        # Remove closing fence
        text = re.sub(r'\n?```$', '', text)
    return text.strip()

def count_words(text: str) -> int:
    """Count words in a string, ignoring punctuation."""
    # Replace punctuation with spaces to avoid splitting issues
    clean = re.sub(r'[^\w\s]', ' ', text)
    return len(clean.split())

def remove_vietnamese_name(text: str, name: str) -> str:
    """Remove customer name from text to avoid false positive in language check."""
    # Normalize whitespace to handle extra spaces inserted by LLMs
    name_norm = ' '.join(name.split())
    text_norm = ' '.join(text.split())
    return text_norm.replace(name_norm, "")
