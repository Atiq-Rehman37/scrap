"""Live search recommendations for PriceWise."""

import numpy as np
import pandas as pd

from ai.feature_engineering import detect_product_type
from ai.recommender import predict_recommendations
from ai.reference_stats import (
    load_reference_stats,
    create_features_with_reference_stats,
)
from matching.product_matcher import match_product


def prepare_search_products(products):
    """Validate and prepare product data from the search controller."""
    if not products:
        return pd.DataFrame()

    df = pd.DataFrame(products)
    if df.empty:
        return df

    required_columns = [
        "title", "store", "price", "rating", "reviews_count", "availability"
    ]
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing product columns: {missing_columns}")

    for col in ("price", "rating", "reviews_count"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["title", "store", "price", "rating", "reviews_count"]).copy()
    df = df[
        (df["price"] > 0)
        & df["rating"].between(0, 5)
        & (df["reviews_count"] >= 0)
    ].copy()

    df["title_clean"] = df["title"].astype(str).str.lower().str.strip()
    df["is_available"] = (
        df["availability"].astype(str).str.lower().eq("available").astype(int)
    )
    df["reviews_log"] = np.log1p(df["reviews_count"])
    df["product_type"] = df["title_clean"].apply(detect_product_type)
    return df.reset_index(drop=True)


def detect_search_product_type(query):
    """Identify the category requested by the user, if recognized."""
    if not query:
        return None
    detected_type = detect_product_type(str(query).lower().strip())
    return detected_type if detected_type != "Other" else None


def find_dominant_product_type(df):
    """Fallback to the most common non-Other category in the results."""
    if df.empty:
        return None
    valid_df = df[df["product_type"] != "Other"]
    if valid_df.empty:
        return None
    return valid_df["product_type"].value_counts().index[0]


def filter_relevant_products(df, query=None):
    """Keep products from the detected search category."""
    if df.empty:
        return df, None

    target_type = detect_search_product_type(query)
    if target_type is None:
        target_type = find_dominant_product_type(df)
    if target_type is None:
        return df.reset_index(drop=True), None

    filtered_df = df[df["product_type"] == target_type].copy()
    return filtered_df.reset_index(drop=True), target_type


def add_query_match_score(df, query):
    """Use the product matcher to score relevance and prioritize exact models."""
    if df.empty:
        return df

    df = df.copy()
    if not query:
        df["query_match_score"] = 0.0
        df["match_type"] = "general"
        df["match_priority"] = 1
        return df

    matches = df["title"].apply(lambda title: match_product(query, title))
    df["query_match_score"] = matches.apply(lambda result: result["match_score"])
    df["match_type"] = matches.apply(lambda result: result["match_type"])

    priority = {
        "exact_model": 3,
        "general": 2,
        "different_model": 1,
        "accessory": 0,
    }
    df["match_priority"] = df["match_type"].map(priority).fillna(0).astype(int)
    return df


def create_search_features(df):
    """Generate model features using fixed training-reference statistics."""
    if df.empty:
        return df
    reference_stats = load_reference_stats()
    return create_features_with_reference_stats(df, reference_stats)


def apply_recommendation_model(df, query):
    """Predict XGBoost tiers, score query relevance and rank products."""
    if df.empty:
        return df

    df = predict_recommendations(df)
    df = add_query_match_score(df, query)

    # Main change: exact-model identity precedes fuzzy query similarity.
    # XGBoost tiers and confidence are tie-breakers within relevance groups.
    df = df.sort_values(
        by=[
            "match_priority",
            "query_match_score",
            "predicted_label",
            "prediction_confidence",
        ],
        ascending=[False, False, False, False],
    ).reset_index(drop=True)
    return df


def make_json_safe(value):
    """Convert pandas/NumPy scalars to JSON-compatible Python values."""
    if value is None:
        return None
    if isinstance(value, (list, dict, tuple)):
        return value
    if pd.isna(value):
        return None
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        return float(value)
    if isinstance(value, np.bool_):
        return bool(value)
    return value


def format_recommendations(df):
    """Serialize recommendation rows for the FastAPI response."""
    if df.empty:
        return []
    results = []
    for _, row in df.iterrows():
        product = {column: make_json_safe(row[column]) for column in df.columns}
        results.append(product)
    return results


def recommend_search_results(products, query=None, top_n=10):
    """Complete live search → category → XGBoost → model matching pipeline."""
    df = prepare_search_products(products)
    if df.empty:
        return {
            "product_type": None,
            "candidates_found": 0,
            "recommendations": [],
        }

    filtered_df, target_type = filter_relevant_products(df, query=query)
    if filtered_df.empty:
        return {
            "product_type": target_type,
            "candidates_found": 0,
            "recommendations": [],
        }

    filtered_df = create_search_features(filtered_df)
    ranked_df = apply_recommendation_model(filtered_df, query=query)
    ranked_df = ranked_df.head(top_n).copy()

    return {
        "product_type": target_type,
        "candidates_found": len(filtered_df),
        "recommendations": format_recommendations(ranked_df),
    }
