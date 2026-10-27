
"""Live search recommendations for PriceWise."""

import numpy as np
import pandas as pd

from ai.feature_engineering import detect_product_type
from ai.recommender import predict_recommendations
from ai.reference_stats import (
    load_reference_stats,
    create_features_with_reference_stats,
)
from ai.product_reliability import assess_product_reliability

from matching.product_matcher import match_product


# =========================================================
# PREPARE SEARCH PRODUCTS
# =========================================================

def prepare_search_products(products):
    """Validate and prepare products from all stores."""

    if not products:
        return pd.DataFrame()

    df = pd.DataFrame(products)

    if df.empty:
        return df

    required_columns = [
        "title",
        "store",
        "price",
        "rating",
        "reviews_count",
        "availability",
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing product columns: {missing_columns}"
        )

    for col in ("price", "rating", "reviews_count"):
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    df = df.dropna(
        subset=[
            "title",
            "store",
            "price",
            "rating",
            "reviews_count",
        ]
    ).copy()

    df = df[
        (df["price"] > 0)
        & df["rating"].between(0, 5)
        & (df["reviews_count"] >= 0)
    ].copy()

    if df.empty:
        return df.reset_index(drop=True)

    df["title_clean"] = (
        df["title"]
        .astype(str)
        .str.lower()
        .str.strip()
    )

    df["is_available"] = (
        df["availability"]
        .astype(str)
        .str.lower()
        .str.strip()
        .isin([
            "available",
            "in stock",
            "instock",
            "true",
            "1",
        ])
        .astype(int)
    )

    df["reviews_log"] = np.log1p(
        df["reviews_count"]
    )

    df["product_type"] = (
        df["title_clean"]
        .apply(detect_product_type)
    )

    return df.reset_index(drop=True)


# =========================================================
# DETECT SEARCH CATEGORY
# =========================================================

def detect_search_product_type(query):
    """Detect product category from search query."""

    if not query:
        return None

    detected_type = detect_product_type(
        str(query).lower().strip()
    )

    if detected_type == "Other":
        return None

    return detected_type


def find_dominant_product_type(df):
    """Find the most common recognized product category."""

    if df.empty:
        return None

    valid_df = df[
        df["product_type"] != "Other"
    ]

    if valid_df.empty:
        return None

    return (
        valid_df["product_type"]
        .value_counts()
        .index[0]
    )


# =========================================================
# FILTER PRODUCT CATEGORY
# =========================================================

def filter_relevant_products(df, query=None):
    """Filter products using detected category."""

    if df.empty:
        return df, None

    target_type = detect_search_product_type(query)

    if target_type is None:
        target_type = find_dominant_product_type(df)

    if target_type is None:
        return df.reset_index(drop=True), None

    filtered_df = df[
        df["product_type"] == target_type
    ].copy()

    return filtered_df.reset_index(drop=True), target_type


# =========================================================
# PRODUCT MATCHING AND RELEVANCE FILTERING
# =========================================================

def add_query_match_score(df, query):
    """Calculate relevance and remove irrelevant products."""

    if df.empty:
        return df

    df = df.copy()

    if not query:
        df["query_match_score"] = 0.0
        df["match_type"] = "general"
        df["match_priority"] = 1

        return df

    matches = df["title"].apply(
        lambda title: match_product(query, title)
    )

    df["query_match_score"] = matches.apply(
        lambda result: result["match_score"]
    )

    df["match_type"] = matches.apply(
        lambda result: result["match_type"]
    )

    priority = {
        "exact_model": 3,
        "general": 2,
        "different_model": 1,
        "accessory": 0,
        "irrelevant": 0,
    }

    df["match_priority"] = (
        df["match_type"]
        .map(priority)
        .fillna(0)
        .astype(int)
    )

    df = df[
        ~df["match_type"].isin([
            "accessory",
            "irrelevant",
        ])
    ].copy()

    return df.reset_index(drop=True)


# =========================================================
# FEATURE ENGINEERING
# =========================================================

def create_search_features(df):
    """Generate features using training reference stats."""

    if df.empty:
        return df

    reference_stats = load_reference_stats()

    return create_features_with_reference_stats(
        df,
        reference_stats
    )


# =========================================================
# XGBOOST RECOMMENDATION
# =========================================================

def apply_recommendation_model(df, query=None):
    """Predict recommendation tiers and rank relevant products."""

    if df.empty:
        return df

    df = predict_recommendations(df)

    df = df.sort_values(
        by=[
            "match_priority",
            "predicted_label",
            "query_match_score",
            "prediction_confidence",
        ],
        ascending=[
            False,
            False,
            False,
            False,
        ],
    ).reset_index(drop=True)

    return df


# =========================================================
# PRODUCT RELIABILITY
# =========================================================

def add_product_reliability(df):
    """
    Add reliability indicators without changing
    XGBoost predictions or ranking.

    Price comparisons require confirmed equivalent
    product models, so automatic price comparison
    is not enabled yet.
    """

    if df.empty:
        return df

    df = df.copy()

    reliability_results = []

    for _, row in df.iterrows():

        product = row.to_dict()

        reliability = assess_product_reliability(
            product,
            comparable_prices=None
        )

        reliability_results.append(reliability)

    df["reliability"] = reliability_results

    return df


# =========================================================
# JSON SERIALIZATION
# =========================================================

def make_json_safe(value):
    """Convert pandas and NumPy values to JSON-safe types."""

    if value is None:
        return None

    if isinstance(value, np.integer):
        return int(value)

    if isinstance(value, np.floating):
        return float(value)

    if isinstance(value, np.bool_):
        return bool(value)

    if isinstance(value, dict):
        return {
            key: make_json_safe(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [
            make_json_safe(item)
            for item in value
        ]

    if pd.isna(value):
        return None

    return value


def format_recommendations(df):
    """Convert recommendation rows to API response data."""

    if df.empty:
        return []

    results = []

    for _, row in df.iterrows():

        product = {
            column: make_json_safe(row[column])
            for column in df.columns
        }

        results.append(product)

    return results


# =========================================================
# MAIN RECOMMENDATION FUNCTION
# =========================================================

def recommend_search_results(
    products,
    query=None,
    top_n=10
):
    """Run the complete PriceWise recommendation pipeline."""

    # Step 1: Prepare products
    df = prepare_search_products(products)

    if df.empty:
        return {
            "product_type": None,
            "candidates_found": 0,
            "recommendations": [],
        }

    # Step 2: Filter by category
    filtered_df, target_type = filter_relevant_products(
        df,
        query=query
    )

    if filtered_df.empty:
        return {
            "product_type": target_type,
            "candidates_found": 0,
            "recommendations": [],
        }

    # Step 3: Product matching
    filtered_df = add_query_match_score(
        filtered_df,
        query
    )

    if filtered_df.empty:
        return {
            "product_type": target_type,
            "candidates_found": 0,
            "recommendations": [],
        }

    # Step 4: Feature engineering
    filtered_df = create_search_features(
        filtered_df
    )

    # Step 5: XGBoost prediction and ranking
    ranked_df = apply_recommendation_model(
        filtered_df,
        query=query
    )

    # Step 6: Select top recommendations
    ranked_df = ranked_df.head(
        top_n
    ).copy()

    # Step 7: Add reliability indicators
    ranked_df = add_product_reliability(
        ranked_df
    )

    # Step 8: Return API response
    return {
        "product_type": target_type,
        "candidates_found": len(filtered_df),
        "recommendations": format_recommendations(
            ranked_df
        ),
    }
