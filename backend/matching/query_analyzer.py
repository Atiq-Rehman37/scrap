import re


def normalize_text(text):
    """Normalize product text for matching."""
    text = str(text).lower().strip()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


def extract_model_tokens(text):
    """
    Extract alphanumeric model identifiers.

    Examples:
    Samsung Galaxy A15 -> ['a15']
    Logitech G502 HERO -> ['g502']
    iPhone 16 Pro -> []
    """
    normalized = normalize_text(text)

    return re.findall(
        r"\b(?=[a-z0-9]*[a-z])(?=[a-z0-9]*\d)[a-z0-9]+\b",
        normalized
    )


def analyze_query(query):
    """Extract useful information from a search query."""
    normalized = normalize_text(query)

    return {
        "original_query": query,
        "normalized_query": normalized,
        "tokens": normalized.split(),
        "model_tokens": extract_model_tokens(query),
    }


if __name__ == "__main__":
    queries = [
        "Samsung Galaxy A15",
        "Samsung Galaxy A07",
        "Logitech G502 HERO",
        "ASUS ROG Strix G16",
    ]

    for query in queries:
        print(analyze_query(query))
