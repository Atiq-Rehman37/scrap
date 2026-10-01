import pandas as pd
import numpy as np


def load_data(file_path):
    """
    Load PriceWise product dataset from CSV.
    """
    df = pd.read_csv(file_path)

    print("Dataset loaded successfully.")
    print(f"Total products: {len(df)}")

    return df


def preprocess_data(df):
    """
    Clean and prepare product data for feature engineering.
    """

    # Work on a copy
    df = df.copy()

    # -------------------------
    # 1. Numeric columns
    # -------------------------

    df["price"] = pd.to_numeric(
        df["price"],
        errors="coerce"
    )

    df["rating"] = pd.to_numeric(
        df["rating"],
        errors="coerce"
    )

    df["reviews_count"] = pd.to_numeric(
        df["reviews_count"],
        errors="coerce"
    )

    # -------------------------
    # 2. Remove invalid rows
    # -------------------------

    df = df.dropna(
        subset=[
            "title",
            "store",
            "price",
            "rating",
            "reviews_count"
        ]
    )

    df = df[df["price"] > 0]

    df = df[
        (df["rating"] >= 0) &
        (df["rating"] <= 5)
    ]

    df = df[df["reviews_count"] >= 0]

    # -------------------------
    # 3. Normalize text
    # -------------------------

    df["store"] = (
        df["store"]
        .astype(str)
        .str.strip()
    )

    df["title_clean"] = (
        df["title"]
        .astype(str)
        .str.lower()
        .str.strip()
    )

    df["brand_clean"] = (
        df["brand"]
        .astype(str)
        .str.lower()
        .str.strip()
    )

    # -------------------------
    # 4. Availability feature
    # -------------------------

    df["is_available"] = (
        df["availability"]
        .astype(str)
        .str.lower()
        .eq("available")
        .astype(int)
    )

    # -------------------------
    # 5. Review transformation
    # -------------------------
    # Reduces the effect of products with extremely
    # large numbers of reviews.

    df["reviews_log"] = np.log1p(
        df["reviews_count"]
    )

    # -------------------------
    # 6. Remove duplicate URLs
    # -------------------------

    df = df.drop_duplicates(
        subset=["product_url"]
    )

    # Reset index after cleaning
    df = df.reset_index(drop=True)

    print("\nPreprocessing completed.")
    print(f"Products remaining: {len(df)}")

    return df


if __name__ == "__main__":

    file_path = "pricewise_products.csv"

    df = load_data(file_path)

    processed_df = preprocess_data(df)

    print("\nColumns after preprocessing:")
    print(processed_df.columns.tolist())

    print("\nSample:")
    print(
        processed_df[
            [
                "store",
                "title",
                "price",
                "rating",
                "reviews_count",
                "reviews_log",
                "is_available"
            ]
        ].head()
    )