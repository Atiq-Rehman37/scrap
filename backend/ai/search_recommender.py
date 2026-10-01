from difflib import SequenceMatcher

import numpy as np
import pandas as pd

from ai.feature_engineering import detect_product_type
from ai.recommender import predict_recommendations

from ai.reference_stats import (
    load_reference_stats,
    create_features_with_reference_stats,
)


# =============================================================
# PREPARE SEARCH PRODUCTS
# =============================================================

def prepare_search_products(products):
    """
    Convert scraper results into a DataFrame and prepare
    the fields required by the recommendation pipeline.
    """

    if not products:
        return pd.DataFrame()

    df = pd.DataFrame(products)

    if df.empty:
        return df

    # ---------------------------------------------------------
    # REQUIRED COLUMNS
    # ---------------------------------------------------------

    required_columns = [
        "title",
        "store",
        "price",
        "rating",
        "reviews_count",
        "availability",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing product columns: {missing_columns}"
        )

    # ---------------------------------------------------------
    # NUMERIC CLEANING
    # ---------------------------------------------------------

    df["price"] = pd.to_numeric(
        df["price"],
        errors="coerce",
    )

    df["rating"] = pd.to_numeric(
        df["rating"],
        errors="coerce",
    )

    df["reviews_count"] = pd.to_numeric(
        df["reviews_count"],
        errors="coerce",
    )

    # Remove invalid rows
    df = df.dropna(
        subset=[
            "title",
            "store",
            "price",
            "rating",
            "reviews_count",
        ]
    )

    # Valid price
    df = df[
        df["price"] > 0
    ]

    # Valid rating
    df = df[
        (df["rating"] >= 0)
        & (df["rating"] <= 5)
    ]

    # Valid reviews
    df = df[
        df["reviews_count"] >= 0
    ]

    # ---------------------------------------------------------
    # CLEAN TEXT
    # ---------------------------------------------------------

    df["title_clean"] = (
        df["title"]
        .astype(str)
        .str.lower()
        .str.strip()
    )

    # ---------------------------------------------------------
    # AVAILABILITY
    # ---------------------------------------------------------

    df["is_available"] = (
        df["availability"]
        .astype(str)
        .str.lower()
        .eq("available")
        .astype(int)
    )

    # ---------------------------------------------------------
    # REVIEW LOG
    # ---------------------------------------------------------

    df["reviews_log"] = np.log1p(
        df["reviews_count"]
    )

    # ---------------------------------------------------------
    # DETECT PRODUCT TYPE
    # ---------------------------------------------------------

    df["product_type"] = (
        df["title_clean"]
        .apply(detect_product_type)
    )

    return df.reset_index(
        drop=True
    )


# =============================================================
# DETECT USER SEARCH INTENT
# =============================================================

def detect_search_product_type(query):
    """
    Determine the type of product the user intended
    to search for.

    Examples:

        Samsung Galaxy A07 -> Mobile Phone
        Redmi 13C          -> Mobile Phone
        Gaming Mouse       -> Mouse
        Wireless Earbuds   -> Headphones
        Gaming Laptop      -> Laptop
        Smartwatch         -> Smartwatch
    """

    if not query:
        return None

    query_clean = (
        str(query)
        .lower()
        .strip()
    )

    detected_type = (
        detect_product_type(
            query_clean
        )
    )

    if detected_type != "Other":
        return detected_type

    return None


# =============================================================
# FIND DOMINANT PRODUCT TYPE
# =============================================================

def find_dominant_product_type(df):
    """
    Fallback when the query itself does not clearly identify
    a product type.

    Uses the most common classified product type among the
    scraper results.
    """

    if df.empty:
        return None

    valid_df = df[
        df["product_type"] != "Other"
    ]

    if valid_df.empty:
        return None

    counts = (
        valid_df["product_type"]
        .value_counts()
    )

    return counts.index[0]


# =============================================================
# FILTER RELEVANT PRODUCT TYPE
# =============================================================

def filter_relevant_products(
    df,
    query=None,
):
    """
    Keep products matching the user's intended product type.

    Priority:

        1. Detect product type from user query.
        2. If unknown, use dominant scraper-result type.
    """

    if df.empty:
        return df, None

    # ---------------------------------------------------------
    # QUERY INTENT FIRST
    # ---------------------------------------------------------

    target_type = (
        detect_search_product_type(
            query
        )
    )

    # ---------------------------------------------------------
    # FALLBACK TO RESULT DISTRIBUTION
    # ---------------------------------------------------------

    if target_type is None:
        target_type = (
            find_dominant_product_type(
                df
            )
        )

    # Could not determine type
    if target_type is None:
        return (
            df.reset_index(drop=True),
            None,
        )

    # ---------------------------------------------------------
    # KEEP ONLY TARGET TYPE
    # ---------------------------------------------------------

    filtered_df = df[
        df["product_type"]
        == target_type
    ].copy()

    return (
        filtered_df.reset_index(
            drop=True
        ),
        target_type,
    )


# =============================================================
# QUERY RELEVANCE SCORE
# =============================================================

def add_query_match_score(
    df,
    query,
):
    """
    Measure how closely every product title matches
    the user's actual search query.

    Score:

        0.0 -> weak/unrelated match
        1.0 -> very strong match

    The score uses:

        70% query-word overlap
        30% text similarity
        + exact query bonus
    """

    if df.empty:
        return df

    if not query:
        df = df.copy()
        df["query_match_score"] = 0.0
        return df

    query_clean = (
        str(query)
        .lower()
        .strip()
    )

    query_words = set(
        query_clean.split()
    )

    def calculate_score(title):

        title_clean = (
            str(title)
            .lower()
            .strip()
        )

        title_words = set(
            title_clean.split()
        )

        # -----------------------------------------------------
        # WORD OVERLAP
        # -----------------------------------------------------

        if query_words:

            matched_words = (
                query_words
                .intersection(
                    title_words
                )
            )

            word_score = (
                len(matched_words)
                / len(query_words)
            )

        else:
            word_score = 0.0

        # -----------------------------------------------------
        # TEXT SIMILARITY
        # -----------------------------------------------------

        similarity_score = (
            SequenceMatcher(
                None,
                query_clean,
                title_clean,
            ).ratio()
        )

        # -----------------------------------------------------
        # EXACT QUERY BONUS
        # -----------------------------------------------------

        exact_bonus = 0.0

        if query_clean in title_clean:
            exact_bonus = 0.20

        # -----------------------------------------------------
        # FINAL QUERY SCORE
        # -----------------------------------------------------

        score = (
            (0.70 * word_score)
            + (0.30 * similarity_score)
            + exact_bonus
        )

        # Never allow score > 1
        score = min(
            score,
            1.0,
        )

        return round(
            score,
            4,
        )

    df = df.copy()

    df["query_match_score"] = (
        df["title"]
        .apply(calculate_score)
    )

    return df


# =============================================================
# CREATE RECOMMENDATION FEATURES
# =============================================================

def create_search_features(df):
    """
    Create the features required by the trained XGBoost model
    using the SAME historical category statistics used during
    model training.

    This avoids recalculating category statistics from only
    the current live-search results.

    Model features:

        price_score
        rating_score
        reviews_score
        availability_score
    """

    if df.empty:
        return df

    # ---------------------------------------------------------
    # LOAD HISTORICAL TRAINING STATISTICS
    # ---------------------------------------------------------

    reference_stats = (
        load_reference_stats()
    )

    # ---------------------------------------------------------
    # CREATE FEATURES USING FIXED REFERENCE STATISTICS
    # ---------------------------------------------------------

    df = (
        create_features_with_reference_stats(
            df,
            reference_stats,
        )
    )

    return df


# =============================================================
# APPLY AI MODEL + FINAL RANKING
# =============================================================

def apply_recommendation_model(
    df,
    query,
):
    """
    Apply XGBoost and rank products using:

        1. Query relevance
        2. XGBoost recommendation class
        3. XGBoost prediction confidence

    This prevents a highly rated but unrelated phone from
    appearing above the model the user actually searched for.
    """

    if df.empty:
        return df

    # ---------------------------------------------------------
    # XGBOOST PREDICTION
    # ---------------------------------------------------------

    df = (
        predict_recommendations(
            df
        )
    )

    # ---------------------------------------------------------
    # QUERY RELEVANCE
    # ---------------------------------------------------------

    df = (
        add_query_match_score(
            df,
            query,
        )
    )

    # ---------------------------------------------------------
    # FINAL RANKING
    # ---------------------------------------------------------

    df = (
        df.sort_values(
            by=[
                "query_match_score",
                "predicted_label",
                "prediction_confidence",
            ],
            ascending=[
                False,
                False,
                False,
            ],
        )
        .reset_index(
            drop=True
        )
    )

    return df


# =============================================================
# JSON SAFE CONVERSION
# =============================================================

def make_json_safe(value):
    """
    Convert NumPy and pandas values into normal Python values
    so FastAPI can safely serialize the result.
    """

    if pd.isna(value):
        return None

    if isinstance(
        value,
        np.integer,
    ):
        return int(value)

    if isinstance(
        value,
        np.floating,
    ):
        return float(value)

    if isinstance(
        value,
        np.bool_,
    ):
        return bool(value)

    return value


# =============================================================
# FORMAT RECOMMENDATIONS
# =============================================================

def format_recommendations(df):
    """
    Convert recommendation DataFrame rows into dictionaries
    for the FastAPI JSON response.
    """

    if df.empty:
        return []

    results = []

    for _, row in df.iterrows():

        product = {}

        for column in df.columns:

            product[column] = (
                make_json_safe(
                    row[column]
                )
            )

        results.append(
            product
        )

    return results


# =============================================================
# MAIN LIVE SEARCH RECOMMENDATION PIPELINE
# =============================================================

def recommend_search_results(
    products,
    query=None,
    top_n=10,
):
    """
    Complete PriceWise live recommendation pipeline.

    Flow:

        User Search Query
                ↓
        Amazon / Daraz / PriceOye
                ↓
        Clean Products
                ↓
        Product Type Detection
                ↓
        Search Intent Detection
                ↓
        Relevant Category Filtering
                ↓
        Historical Reference Statistics
                ↓
        Recommendation Feature Engineering
                ↓
        XGBoost Prediction
                ↓
        Query Relevance Score
                ↓
        Final Ranking
                ↓
        Top Recommendations
    """

    # ---------------------------------------------------------
    # STEP 1
    # PREPARE PRODUCTS
    # ---------------------------------------------------------

    df = (
        prepare_search_products(
            products
        )
    )

    if df.empty:

        return {
            "product_type": None,
            "candidates_found": 0,
            "recommendations": [],
        }

    # ---------------------------------------------------------
    # STEP 2
    # FILTER PRODUCT TYPE
    # ---------------------------------------------------------

    filtered_df, target_type = (
        filter_relevant_products(
            df,
            query=query,
        )
    )

    if filtered_df.empty:

        return {
            "product_type": target_type,
            "candidates_found": 0,
            "recommendations": [],
        }

    # ---------------------------------------------------------
    # STEP 3
    # CREATE FEATURES USING TRAINING REFERENCE STATS
    # ---------------------------------------------------------

    filtered_df = (
        create_search_features(
            filtered_df
        )
    )

    # ---------------------------------------------------------
    # STEP 4
    # XGBOOST + QUERY RELEVANCE
    # ---------------------------------------------------------

    ranked_df = (
        apply_recommendation_model(
            filtered_df,
            query=query,
        )
    )

    # ---------------------------------------------------------
    # STEP 5
    # TOP N PRODUCTS
    # ---------------------------------------------------------

    ranked_df = (
        ranked_df
        .head(top_n)
        .copy()
    )

    # ---------------------------------------------------------
    # STEP 6
    # FORMAT FOR FASTAPI
    # ---------------------------------------------------------

    recommendations = (
        format_recommendations(
            ranked_df
        )
    )

    return {
        "product_type": target_type,
        "candidates_found": len(
            filtered_df
        ),
        "recommendations": recommendations,
    }