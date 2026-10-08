
from difflib import SequenceMatcher

from matching.query_analyzer import (
    analyze_query,
    normalize_text,
    extract_model_tokens,
)


ACCESSORY_KEYWORDS = {
    "case", "cover", "protector", "screen protector",
    "skin", "sleeve", "pouch", "grip", "holder",
    "stand", "mount", "replacement", "shell",
    "strap", "band", "tempered glass",
}


def is_accessory(title):
    """Check whether a title describes an accessory."""
    normalized = normalize_text(title)

    return any(
        keyword in normalized
        for keyword in ACCESSORY_KEYWORDS
    )


def match_product(query, product_title):
    """
    Compare a user's search query with a product title.

    Returns:
        match_type: exact_model, different_model,
                    accessory, or general
        match_score: 0.0 to 1.0
    """

    query_info = analyze_query(query)

    query_clean = query_info["normalized_query"]
    title_clean = normalize_text(product_title)

    query_tokens = set(query_info["tokens"])
    title_tokens = set(title_clean.split())

    query_models = set(query_info["model_tokens"])
    title_models = set(extract_model_tokens(product_title))

    # ---------------------------------------
    # BASIC TEXT SIMILARITY
    # ---------------------------------------

    overlap = (
        len(query_tokens & title_tokens) / len(query_tokens)
        if query_tokens else 0.0
    )

    similarity = SequenceMatcher(
        None, query_clean, title_clean
    ).ratio()

    score = 0.70 * overlap + 0.30 * similarity

    if query_clean and query_clean in title_clean:
        score += 0.20

    score = min(score, 1.0)

    # ---------------------------------------
    # ACCESSORY CHECK
    # ---------------------------------------

    if is_accessory(product_title) and not is_accessory(query):
        return {
            "match_type": "accessory",
            "match_score": round(min(score, 0.30), 4),
        }

    # ---------------------------------------
    # MODEL MATCHING
    # ---------------------------------------

    if query_models:

        if query_models.issubset(title_models):
            return {
                "match_type": "exact_model",
                "match_score": round(score, 4),
            }

        return {
            "match_type": "different_model",
            "match_score": round(min(score, 0.50), 4),
        }

    # ---------------------------------------
    # GENERAL PRODUCT MATCH
    # ---------------------------------------

    return {
        "match_type": "general",
        "match_score": round(score, 4),
    }


if __name__ == "__main__":

    query = "Samsung Galaxy A15"

    products = [
        "Samsung Galaxy A15 5G 128GB",
        "Samsung Galaxy A05",
        "Samsung Galaxy A17",
        "Samsung Galaxy A15 Silicone Case",
        "Samsung Galaxy A15 Screen Protector",
    ]

    for product in products:
        result = match_product(query, product)

        print(
            f"{product}\n"
            f"  Type: {result['match_type']}\n"
            f"  Score: {result['match_score']}\n"
        )
