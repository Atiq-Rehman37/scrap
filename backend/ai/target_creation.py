import pandas as pd

from ai.preprocessing import load_data, preprocess_data
from ai.feature_engineering import (
    create_features,
    create_recommendation_features,
)


# =============================================================
# CREATE BASELINE RECOMMENDATION SCORE
# =============================================================

def create_baseline_score(df):
    """
    Create a transparent heuristic recommendation score.

    IMPORTANT:
    This score is not real user preference ground truth.

    It is a pseudo-label based on:
        35% price competitiveness
        35% rating quality
        20% review confidence
        10% availability
    """

    df = df.copy()

    # ---------------------------------------------------------
    # WEIGHTS
    # ---------------------------------------------------------

    PRICE_WEIGHT = 0.35
    RATING_WEIGHT = 0.35
    REVIEWS_WEIGHT = 0.20
    AVAILABILITY_WEIGHT = 0.10

    # ---------------------------------------------------------
    # BASELINE SCORE
    # ---------------------------------------------------------

    df["baseline_score"] = (
        PRICE_WEIGHT * df["price_score"]
        + RATING_WEIGHT * df["rating_score"]
        + REVIEWS_WEIGHT * df["reviews_score"]
        + AVAILABILITY_WEIGHT * df["availability_score"]
    )

    # Keep score safely between 0 and 1
    df["baseline_score"] = (
        df["baseline_score"]
        .clip(0, 1)
    )

    print("\nBaseline recommendation score created.")

    return df


# =============================================================
# CREATE CATEGORY-RELATIVE PERCENTILE
# =============================================================

def create_category_percentile(df):
    """
    Rank each product relative to products belonging
    to the same product category.

    Higher percentile = stronger recommendation candidate.
    """

    df = df.copy()

    df["category_percentile"] = (
        df.groupby("product_type")["baseline_score"]
        .rank(
            method="average",
            pct=True
        )
    )

    print(
        "Category-relative recommendation percentile created."
    )

    return df


# =============================================================
# CREATE RECOMMENDATION LABEL
# =============================================================

def assign_recommendation_label(percentile):
    """
    Convert category percentile into recommendation classes.

    Class 2 = High recommendation
    Class 1 = Medium recommendation
    Class 0 = Low recommendation
    """

    if percentile >= 0.75:
        return 2

    elif percentile >= 0.40:
        return 1

    else:
        return 0


def create_recommendation_labels(df):
    """
    Create supervised pseudo-labels for model training.

    Labels are based on ranking within each product category,
    not across the entire dataset.
    """

    df = df.copy()

    df["recommendation_label"] = (
        df["category_percentile"]
        .apply(assign_recommendation_label)
    )

    print(
        "Recommendation labels created."
    )

    return df


# =============================================================
# SHOW LABEL DISTRIBUTION
# =============================================================

def show_label_distribution(df):
    """
    Display overall label counts.
    """

    print(
        "\nRecommendation label distribution:"
    )

    distribution = (
        df["recommendation_label"]
        .value_counts()
        .sort_index()
    )

    print(distribution)

    print("\nLabel meaning:")
    print("0 = Low recommendation")
    print("1 = Medium recommendation")
    print("2 = High recommendation")


# =============================================================
# SHOW LABEL DISTRIBUTION BY CATEGORY
# =============================================================

def show_category_distribution(df):
    """
    Display recommendation labels for each product category.
    """

    print(
        "\nRecommendation labels by product type:"
    )

    distribution = pd.crosstab(
        df["product_type"],
        df["recommendation_label"]
    )

    distribution.columns = [
        "Low",
        "Medium",
        "High"
    ]

    print(distribution)


# =============================================================
# SHOW TOP RECOMMENDATIONS
# =============================================================

def show_top_products(df, count=20):
    """
    Display products with the highest baseline scores.
    """

    print(
        "\nTop recommendation candidates:"
    )

    columns = [
        "store",
        "product_type",
        "title",
        "price",
        "rating",
        "reviews_count",
        "price_score",
        "rating_score",
        "reviews_score",
        "availability_score",
        "baseline_score",
        "category_percentile",
        "recommendation_label",
    ]

    top_products = (
        df.sort_values(
            "baseline_score",
            ascending=False
        )
        .head(count)
    )

    print(
        top_products[columns]
        .to_string(index=False)
    )


# =============================================================
# SHOW BASELINE STATISTICS
# =============================================================

def show_baseline_statistics(df):
    """
    Display baseline score statistics.
    """

    print(
        "\nBaseline score statistics:"
    )

    print(
        df["baseline_score"]
        .describe()
        .round(4)
    )


# =============================================================
# EXPORT TRAINING DATA
# =============================================================

def export_training_data(df):
    """
    Save prepared dataset for the upcoming XGBoost model.
    """

    output_columns = [
        "id",
        "store",
        "title",
        "brand",
        "product_type",
        "price",
        "rating",
        "reviews_count",
        "availability",
        "price_score",
        "rating_score",
        "reviews_score",
        "availability_score",
        "baseline_score",
        "category_percentile",
        "recommendation_label",
        "product_url",
        "image_url",
    ]

    training_df = df[output_columns].copy()

    training_df.to_csv(
        "pricewise_training_data.csv",
        index=False
    )

    print(
        "\nTraining dataset saved as:"
    )

    print(
        "pricewise_training_data.csv"
    )

    print(
        f"Training rows: {len(training_df)}"
    )


# =============================================================
# MAIN
# =============================================================

if __name__ == "__main__":

    file_path = "pricewise_products.csv"

    # ---------------------------------------------------------
    # STEP 1: LOAD ORIGINAL DATA
    # ---------------------------------------------------------

    df = load_data(file_path)

    # ---------------------------------------------------------
    # STEP 2: PREPROCESS
    # ---------------------------------------------------------

    df = preprocess_data(df)

    # ---------------------------------------------------------
    # STEP 3: PRODUCT TYPE
    # ---------------------------------------------------------

    df = create_features(df)

    # ---------------------------------------------------------
    # STEP 4: RECOMMENDATION FEATURES
    # ---------------------------------------------------------

    df = create_recommendation_features(df)

    # ---------------------------------------------------------
    # STEP 5: BASELINE SCORE
    # ---------------------------------------------------------

    df = create_baseline_score(df)

    # ---------------------------------------------------------
    # STEP 6: CATEGORY PERCENTILE
    # ---------------------------------------------------------

    df = create_category_percentile(df)

    # ---------------------------------------------------------
    # STEP 7: RECOMMENDATION LABEL
    # ---------------------------------------------------------

    df = create_recommendation_labels(df)

    # ---------------------------------------------------------
    # STEP 8: INSPECT RESULTS
    # ---------------------------------------------------------

    show_label_distribution(df)

    show_category_distribution(df)

    show_baseline_statistics(df)

    show_top_products(df)

    # ---------------------------------------------------------
    # STEP 9: EXPORT TRAINING DATA
    # ---------------------------------------------------------

    export_training_data(df)