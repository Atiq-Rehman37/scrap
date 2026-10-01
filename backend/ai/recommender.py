import os
import joblib
import pandas as pd


# =============================================================
# MODEL PATH
# =============================================================

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "models",
    "xgboost_recommender.pkl"
)


# =============================================================
# LOAD MODEL PACKAGE
# =============================================================

def load_recommender():
    """
    Load the trained PriceWise XGBoost model.
    """

    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Model not found at: {MODEL_PATH}"
        )

    model_package = joblib.load(
        MODEL_PATH
    )

    model = model_package["model"]
    features = model_package["features"]
    labels = model_package["labels"]

    return model, features, labels


# Load model only once
model, MODEL_FEATURES, LABELS = load_recommender()


# =============================================================
# PREDICT RECOMMENDATION
# =============================================================

def predict_recommendations(df):
    """
    Predict recommendation class and probabilities.

    Expected input dataframe must contain:

        price_score
        rating_score
        reviews_score
        availability_score
    """

    df = df.copy()

    # ---------------------------------------------------------
    # VALIDATE FEATURES
    # ---------------------------------------------------------

    missing_features = [
        feature
        for feature in MODEL_FEATURES
        if feature not in df.columns
    ]

    if missing_features:
        raise ValueError(
            f"Missing model features: {missing_features}"
        )

    # ---------------------------------------------------------
    # MODEL INPUT
    # ---------------------------------------------------------

    X = df[MODEL_FEATURES].copy()

    # ---------------------------------------------------------
    # CLASS PREDICTIONS
    # ---------------------------------------------------------

    predictions = model.predict(X)

    # ---------------------------------------------------------
    # CLASS PROBABILITIES
    # ---------------------------------------------------------

    probabilities = model.predict_proba(X)

    # ---------------------------------------------------------
    # ADD RESULTS
    # ---------------------------------------------------------

    df["predicted_label"] = predictions

    df["recommendation_tier"] = (
        df["predicted_label"]
        .map(LABELS)
    )

    df["probability_low"] = (
        probabilities[:, 0]
    )

    df["probability_medium"] = (
        probabilities[:, 1]
    )

    df["probability_high"] = (
        probabilities[:, 2]
    )

    # Confidence of whichever class the model predicted
    df["prediction_confidence"] = (
        probabilities.max(axis=1)
    )

    return df


# =============================================================
# RANK PRODUCTS
# =============================================================

def rank_recommendations(df):
    """
    Rank products using:

    1. Predicted recommendation class
    2. Confidence in predicted class
    3. Baseline score when available
    """

    df = df.copy()

    sort_columns = [
        "predicted_label",
        "prediction_confidence",
    ]

    ascending = [
        False,
        False,
    ]

    # Use baseline score as an additional tie breaker
    if "baseline_score" in df.columns:

        sort_columns.append(
            "baseline_score"
        )

        ascending.append(
            False
        )

    df = df.sort_values(
        by=sort_columns,
        ascending=ascending,
    )

    df = df.reset_index(
        drop=True
    )

    return df


# =============================================================
# RECOMMEND PRODUCTS
# =============================================================

def recommend_products(
    df,
    top_n=10
):
    """
    Predict and return the highest-ranked products.
    """

    if df.empty:
        return df

    predicted_df = (
        predict_recommendations(df)
    )

    ranked_df = (
        rank_recommendations(
            predicted_df
        )
    )

    return ranked_df.head(
        top_n
    )


# =============================================================
# LOCAL TEST
# =============================================================

if __name__ == "__main__":

    DATASET_PATH = (
        "pricewise_training_data.csv"
    )

    print(
        "================================"
    )

    print(
        "PRICEWISE RECOMMENDER TEST"
    )

    print(
        "================================"
    )

    # ---------------------------------------------------------
    # LOAD DATA
    # ---------------------------------------------------------

    df = pd.read_csv(
        DATASET_PATH
    )

    print(
        f"\nProducts loaded: {len(df)}"
    )

    # ---------------------------------------------------------
    # TEST ONLY MOBILE PHONES
    # ---------------------------------------------------------

    test_products = df[
        df["product_type"]
        == "Mobile Phone"
    ].copy()

    print(
        f"Mobile phones found: "
        f"{len(test_products)}"
    )

    # ---------------------------------------------------------
    # GET TOP 10
    # ---------------------------------------------------------

    recommendations = (
        recommend_products(
            test_products,
            top_n=10
        )
    )

    # ---------------------------------------------------------
    # DISPLAY RESULTS
    # ---------------------------------------------------------

    display_columns = [
        "store",
        "title",
        "price",
        "rating",
        "reviews_count",
        "price_score",
        "rating_score",
        "reviews_score",
        "recommendation_tier",
        "probability_high",
        "prediction_confidence",
    ]

    print(
        "\nTop 10 Recommended Mobile Phones:"
    )

    print(
        recommendations[
            display_columns
        ].to_string(
            index=False
        )
    )

    print(
        "\n================================"
    )

    print(
        "RECOMMENDER TEST COMPLETED"
    )

    print(
        "================================"
    )