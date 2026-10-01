import json
import os

import numpy as np
import pandas as pd


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

STATS_PATH = os.path.join(
    BASE_DIR,
    "models",
    "recommendation_stats.json",
)


def create_reference_stats(df):
    """
    Create reference statistics for every product type.

    These statistics are calculated from the historical
    training dataset and later reused during live search.

    This keeps feature engineering consistent between
    training and inference.
    """

    required_columns = [
        "product_type",
        "price",
        "reviews_log",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns for reference statistics: "
            f"{missing_columns}"
        )

    stats = {}

    grouped = df.groupby("product_type")

    for product_type, group in grouped:

        median_price = group["price"].median()

        max_reviews_log = group["reviews_log"].max()

        stats[str(product_type)] = {
            "median_price": float(median_price),
            "max_reviews_log": float(max_reviews_log),
        }

    return stats


def save_reference_stats(
    df,
    file_path=STATS_PATH,
):
    """
    Calculate and save reference statistics as JSON.
    """

    stats = create_reference_stats(df)

    os.makedirs(
        os.path.dirname(file_path),
        exist_ok=True,
    )

    with open(
        file_path,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            stats,
            file,
            indent=4,
        )

    print("\nReference statistics saved successfully.")
    print(f"Path: {file_path}")
    print(f"Product types: {len(stats)}")

    return stats


def load_reference_stats(
    file_path=STATS_PATH,
):
    """
    Load previously saved training reference statistics.
    """

    if not os.path.exists(file_path):
        raise FileNotFoundError(
            "Recommendation reference statistics were "
            f"not found at:\n{file_path}"
        )

    with open(
        file_path,
        "r",
        encoding="utf-8",
    ) as file:
        stats = json.load(file)

    return stats


def create_features_with_reference_stats(
    df,
    stats,
):
    """
    Create recommendation features using statistics
    calculated from the historical training dataset.

    Model features:

        price_score
        rating_score
        reviews_score
        availability_score
    """

    if df.empty:
        return df

    df = df.copy()

    # ---------------------------------------------
    # REFERENCE MEDIAN PRICE
    # ---------------------------------------------

    df["category_median_price"] = (
        df["product_type"].map(
            lambda product_type: (
                stats.get(
                    str(product_type),
                    {},
                ).get(
                    "median_price",
                    np.nan,
                )
            )
        )
    )

    # ---------------------------------------------
    # REFERENCE MAX REVIEWS
    # ---------------------------------------------

    df["category_max_reviews_log"] = (
        df["product_type"].map(
            lambda product_type: (
                stats.get(
                    str(product_type),
                    {},
                ).get(
                    "max_reviews_log",
                    np.nan,
                )
            )
        )
    )

    # ---------------------------------------------
    # PRICE SCORE
    # ---------------------------------------------

    df["price_ratio"] = (
        df["price"]
        / df["category_median_price"]
    )

    df["price_score"] = (
        1 / (1 + df["price_ratio"])
    )

    df["price_score"] = (
        df["price_score"]
        .replace(
            [np.inf, -np.inf],
            np.nan,
        )
        .fillna(0)
        .clip(0, 1)
    )

    # ---------------------------------------------
    # RATING SCORE
    # ---------------------------------------------

    df["rating_score"] = (
        df["rating"] / 5.0
    )

    df["rating_score"] = (
        df["rating_score"]
        .fillna(0)
        .clip(0, 1)
    )

    # ---------------------------------------------
    # REVIEWS SCORE
    # ---------------------------------------------

    df["reviews_score"] = (
        df["reviews_log"]
        / df["category_max_reviews_log"]
    )

    df["reviews_score"] = (
        df["reviews_score"]
        .replace(
            [np.inf, -np.inf],
            np.nan,
        )
        .fillna(0)
        .clip(0, 1)
    )

    # ---------------------------------------------
    # AVAILABILITY SCORE
    # ---------------------------------------------

    df["availability_score"] = (
        df["is_available"]
        .fillna(0)
        .clip(0, 1)
    )

    return df